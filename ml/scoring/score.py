"""Deterministic importable scorer and JSON stdin/file CLI; no HTTP/network I/O."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import sys

import joblib
from jsonschema import Draft202012Validator, FormatChecker
import numpy as np
from threadpoolctl import threadpool_limits

from ml.common import ROOT, canonical, digest, file_hash, read_json
from ml.data import end_of_day, quality_reason
from ml.metrics import temperature_scale

DEFAULT_ARTIFACTS = ROOT / "artifacts/candidate-v2"


class Scorer:
    """Load ONLY a trusted local artifact directory: joblib is executable pickle.

    A feature_resolver is an explicit caller-owned function(ref)->inline envelope.
    No URI/path is opened by this scorer. SHA-256 covers canonical JSON envelope.
    """

    def __init__(self, artifact_dir=DEFAULT_ARTIFACTS, schema_path=None):
        self.path = Path(artifact_dir)
        freeze = read_json(self.path / "candidate-freeze.json")
        self.model_hash = file_hash(self.path / "candidate.joblib")
        if self.model_hash != freeze["modelHash"]:
            raise ValueError("Artifact integrity mismatch")
        self.bundle = joblib.load(self.path / "candidate.joblib")
        self.cfg = self.bundle["config"]
        schema_path = schema_path or self.path / "crop-score.v1.schema.json"
        if not Path(schema_path).exists():
            schema_path = ROOT.parent / "contracts/scoring/crop-score.v1.schema.json"
        schema = read_json(schema_path)
        self.validators = {name: Draft202012Validator(
            {"$schema": schema["$schema"], "$defs": schema["$defs"], "$ref": f"#/$defs/{name}"},
            format_checker=FormatChecker()) for name in ["request", "response", "inlineFeatures"]}

    def score(self, request, feature_resolver=None):
        canonical(request)  # Reject NaN/Infinity, even if a JSON parser accepted them.
        self.validators["request"].validate(request)
        cfg = self.cfg
        response = {k: request[k] for k in ["analysisUnitId", "geometryVersion", "season", "asOfDate"]}
        response.update({
            "probabilities": {c: 0.0 for c in cfg["classes"]}, "topClass": "UNKNOWN", "alternatives": [],
            "quality": {"inferencePerformed": False, "opticalCount": None, "radarCount": None,
                        "missingFraction": None, "boundaryFraction": None},
            "abstained": True, "abstentionReason": None, "nonAuthoritative": True, "syntheticDomainOnly": True,
            "provenance": {**{k: cfg[k] for k in ["modelVersion", "calibrationVersion", "featureOrderVersion", "taxonomyVersion"]},
                           "trainingRunId": self.bundle["trainingRunId"], "modelSha256": self.model_hash,
                           "featurePayloadSha256": None}})

        def finish(reason):
            response["abstentionReason"] = reason
            response["abstained"] = reason is not None
            self.validators["response"].validate(response)
            return response

        if request["season"] != cfg["season"]:
            return finish("UNSUPPORTED_SEASON")
        if request["asOfDate"] not in cfg["cutoffs"]:
            return finish("UNSUPPORTED_WINDOW")
        if request["geometryVersion"] != cfg["geometryVersion"]:
            return finish("INVALID_GEOMETRY_VERSION")
        features = request["features"]
        if "ref" in features:
            if feature_resolver is None:
                return finish("FEATURE_REFERENCE_UNRESOLVED")
            resolved = feature_resolver(features["ref"])
            if resolved is None:
                return finish("FEATURE_REFERENCE_UNRESOLVED")
            if digest(resolved) != features["sha256"]:
                return finish("FEATURE_REFERENCE_HASH_MISMATCH")
            self.validators["inlineFeatures"].validate(resolved)
            features = resolved
        response["provenance"]["featurePayloadSha256"] = digest(features)
        if features["featureOrderVersion"] != cfg["featureOrderVersion"]:
            return finish("FEATURE_VERSION_MISMATCH")
        availability = datetime.fromisoformat(features["availabilityCutoff"].replace("Z", "+00:00"))
        # This version permits EXACTLY end-of-day availability, not a later replay.
        if (features["asOfDate"] != request["asOfDate"] or availability != end_of_day(request["asOfDate"])):
            return finish("FEATURE_CUTOFF_MISMATCH")
        values = features["values"]
        expected_days = (end_of_day(request["asOfDate"]) -
                         datetime(cfg["season"], 3, 1, tzinfo=availability.tzinfo)).total_seconds() / 86400
        if abs(values["prefix_days"] - expected_days) > 1e-8:
            return finish("FEATURE_CUTOFF_MISMATCH")
        response["quality"].update({"opticalCount": values["optical_count"], "radarCount": values["radar_count"],
                                    "missingFraction": values["missing_fraction"], "boundaryFraction": values["boundary_fraction"]})
        reason = quality_reason(values, cfg)
        if reason:
            return finish(reason)
        required_optical = ["ndvi_mean", "ndvi_max_so_far", "ndvi_last", "ndvi_change", "ndvi_integral_so_far", "ndre_mean", "ndmi_mean"]
        if any(values[k] is None for k in required_optical + ["vv_mean", "vh_mean", "radar_change", "cloud_fraction"]):
            return finish("INSUFFICIENT_DATA")
        # Bounded physical plausibility, NOT a validated real-data OOD detector.
        if any(abs(values[k]) > 1.5 for k in ["ndvi_mean", "ndvi_last", "ndvi_max_so_far", "ndre_mean", "ndmi_mean"]) or any(
                not -45 <= values[k] <= 10 for k in ["vv_mean", "vh_mean"]):
            return finish("OUT_OF_DOMAIN")
        x = np.array([[np.nan if values[k] is None else values[k] for k in self.bundle["featureOrder"]]])
        cutoff = request["asOfDate"]
        decision = self.bundle["decisions"][cutoff]
        with threadpool_limits(limits=1):
            raw = self.bundle["models"][cutoff]["gradientBoosting"].predict_proba(x)
        p = temperature_scale(raw, decision["temperature"])[0]
        response["probabilities"] = {c: float(prob) for c, prob in zip(cfg["classes"], p)}
        response["quality"]["inferencePerformed"] = True
        ranked = sorted(response["probabilities"], key=lambda c: (-response["probabilities"][c], c))
        low_confidence = float(p.max()) < decision["threshold"]
        response["alternatives"] = [{"class": c, "probability": response["probabilities"][c]}
                                    for c in (ranked if low_confidence else ranked[1:])[:2]]
        if low_confidence:
            return finish("LOW_CONFIDENCE")
        response["topClass"] = ranked[0]
        return finish(None)


def score_request(request, artifact_dir=DEFAULT_ARTIFACTS, feature_resolver=None):
    """Simple application entry; cache Scorer yourself for repeated requests."""
    return Scorer(artifact_dir).score(request, feature_resolver)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifacts", default=str(DEFAULT_ARTIFACTS))
    parser.add_argument("--request", help="JSON file; omitted means stdin")
    args = parser.parse_args()
    try:
        payload = read_json(args.request) if args.request else json.load(sys.stdin)
        print(json.dumps(score_request(payload, args.artifacts), sort_keys=True, allow_nan=False))
    except Exception as exc:
        # Machine-readable explicit failure, never a fabricated successful score.
        print(json.dumps({"error": type(exc).__name__, "message": str(exc)}), file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()
