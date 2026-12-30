"""ML-owned contract consumer. Never invent taxonomy, features or thresholds."""
import importlib.util
import json
import os
import sys
from pathlib import Path
from typing import Protocol

from jsonschema import Draft202012Validator, FormatChecker


class Unavailable(Exception):
    pass


class Scorer(Protocol):
    def score(self, request: dict) -> dict: ...


class LocalMLScorer:
    """Local Python scoring only; this adapter never calls a remote model."""

    def __init__(self):
        self.loaded = None

    def score(self, request):
        source = Path(os.getenv("ML_SCORER_PATH", "ml/scoring/score.py")).resolve()
        schema = Path(os.getenv("ML_SCHEMA_PATH", "contracts/scoring/crop-score.v1.schema.json")).resolve()
        if not source.is_file() or not schema.is_file():
            raise Unavailable("SCORER_UNAVAILABLE")
        contract = json.loads(schema.read_text(encoding="utf-8"))
        definitions = contract.get("$defs", {})
        if not {"request", "response"}.issubset(definitions):
            raise Unavailable("SCORER_INCOMPATIBLE")

        def validate(kind, value):
            Draft202012Validator(
                {"$schema": contract["$schema"], "$defs": definitions,
                 "$ref": f"#/$defs/{kind}"}, format_checker=FormatChecker(),
            ).validate(value)

        try:
            validate("request", request)
        except Exception:
            raise Unavailable("SCORER_REQUEST_INVALID")
        artifact_dir = Path(os.getenv(
            "ML_ARTIFACT_DIR", str(source.parents[1] / "artifacts" / "candidate-v1")
        )).resolve()
        if not (artifact_dir / "candidate.joblib").is_file():
            raise Unavailable("SCORER_UNAVAILABLE")
        signature = (str(source), str(schema), str(artifact_dir))
        if self.loaded is None or self.loaded[0] != signature:
            # Only trusted local code/artifacts may be installed by an operator.
            # Neither a URL, upload, nor tool argument can select these paths.
            sys.path.insert(0, str(source.parents[2]))
            try:
                spec = importlib.util.spec_from_file_location("ama_ml_score", source)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                engine = module.Scorer(artifact_dir=artifact_dir, schema_path=schema)
            finally:
                sys.path.pop(0)
            self.loaded = (signature, engine)
        result = self.loaded[1].score(request)
        validate("response", result)
        if any(result.get(key) != request[key] for key in
               ("analysisUnitId", "geometryVersion", "season", "asOfDate")):
            raise Unavailable("SCORER_SCOPE_MISMATCH")
        return result


def interpret(result):
    required = {"probabilities", "topClass", "alternatives", "quality",
                "abstained", "abstentionReason", "provenance"}
    if not isinstance(result, dict) or not required.issubset(result):
        return "UNKNOWN", "SCORER_INCOMPATIBLE"
    if not isinstance(result["abstained"], bool):
        return "UNKNOWN", "SCORER_INCOMPATIBLE"
    if result["abstained"]:
        return "UNKNOWN", result["abstentionReason"] or "ABSTAINED"
    # No app-owned crop confidence threshold: only ML owner approves that policy.
    if (not result["probabilities"] or result["topClass"] in (None, "", "UNKNOWN")
        or not result["provenance"] or result["quality"].get("inferencePerformed") is False):
        return "UNKNOWN", "SCORER_INCOMPATIBLE"
    return "AVAILABLE", None
