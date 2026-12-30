"""Fit/freeze first, then author-evaluate once. No test-driven candidate selection."""
import argparse
from collections import Counter, defaultdict
from importlib.metadata import version
from pathlib import Path
import platform
import shutil
import subprocess

import joblib
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from ml.common import ROOT, canonical, config, digest, file_hash, read_json, write_json
from ml.data import FEATURE_ORDER, assert_integrity, generate, prefix_features, quality_reason, split_units
from ml.metrics import report, temperature_scale


def source_inventory():
    paths = sorted(set(ROOT.rglob("*.py")) | set(ROOT.rglob("*.yml")) |
                   {ROOT / "config.json", ROOT / "requirements.txt"})
    return {p.relative_to(ROOT).as_posix(): file_hash(p) for p in paths
            if not any(x in p.parts for x in ["outputs", "__pycache__", "artifacts"])}


def compare_metrics(expected, actual, tolerance, path="metrics"):
    """Strict structural replay; only floating-point leaves get a tolerance."""
    if isinstance(expected, dict):
        assert expected.keys() == actual.keys(), path
        for key in expected:
            compare_metrics(expected[key], actual[key], tolerance, f"{path}.{key}")
    elif isinstance(expected, list):
        assert len(expected) == len(actual), path
        for i, (a, b) in enumerate(zip(expected, actual)):
            compare_metrics(a, b, tolerance, f"{path}[{i}]")
    elif isinstance(expected, float):
        assert abs(expected - actual) <= tolerance, f"{path}: {expected} != {actual}"
    else:
        assert expected == actual, f"{path}: {expected} != {actual}"


def run(output, publish=None, compare=None):
    output = Path(output)
    if output.exists() and any(output.iterdir()):
        raise ValueError("Use a NEW empty output directory; frozen runs are never overwritten.")
    output.mkdir(parents=True, exist_ok=True)
    cfg = config()
    units, labels, observations = generate(cfg)
    split = split_units(units, cfg)
    assert_integrity(units, split)
    by_id = defaultdict(list)
    for obs in observations:
        by_id[obs["analysisUnitId"]].append(obs)
    label_map = {r["analysisUnitId"]: r["target"] for r in labels}
    split_map = {r["analysisUnitId"]: r for r in split["rows"]}
    features = {cutoff: [prefix_features(u, by_id[u["analysisUnitId"]], cutoff) for u in units]
                for cutoff in cfg["cutoffs"]}
    write_json(output / "data/units.json", units)
    write_json(output / "data/labels.json", labels)
    write_json(output / "data/observations.json", observations)
    write_json(output / "data/features.json", features)
    manifests = output / "manifests"
    write_json(manifests / "split.json", split)
    write_json(manifests / "taxonomy.json", {
        "version": cfg["taxonomyVersion"], "classes": cfg["classes"], "nonPredictiveOutcomes": ["UNKNOWN", "INSUFFICIENT_DATA"],
        "OTHER": "heterogeneous synthetic residual class; not an out-of-distribution detector",
        "MIXED": "not simulated or supported; use UNKNOWN", "authoritative": False})
    write_json(manifests / "features.json", {
        "version": cfg["featureOrderVersion"], "order": FEATURE_ORDER, "cutoffs": cfg["cutoffs"],
        "asOfSemantics": "inclusive UTC end-of-day; acquisition AND availability <= cutoff; season starts March 1",
        "availabilityCutoff": "equals asOf end-of-day; no retrospective future products",
        "missing": "JSON null -> train-fitted median imputation for logistic; native NaN for gradient boosting",
        "forbiddenPredictors": ["target", "targetConfidence", "declaration", "holdingId", "analysisUnitId", "geometryHash", "labelSource"],
        "transitions": "no future greenup/harvest inference; maximum and integral observed-so-far only"})
    write_json(manifests / "dataset.json", {
        "version": cfg["pipelineVersion"], "seed": cfg["seed"], "region": cfg["region"], "season": cfg["season"],
        "source": "repository synthetic generator; no Copernicus/CLMS or external data used",
        "licence": "repository LICENSE applies to generator; generated fictional records contain no third-party data",
        "officialParcel": False, "crs": "EPSG:3035", "geometryVersion": cfg["geometryVersion"],
        "geometryChecks": ["closed positive rectangles", "unique geometry hashes", "pairwise nonoverlap", "cross-holding spacing >2km"],
        "counts": {"holdings": cfg["holdings"], "units": len(units), "observations": len(observations),
                   "class": dict(Counter(label_map.values())), "split": dict(Counter(r["split"] for r in split["rows"])),
                   "stress": dict(Counter(u["stressBand"] for u in units))},
        "exclusions": [], "lowQualityPolicy": "retained in evaluation denominator; routed to abstention",
        "dataFiles": {p.name: file_hash(p) for p in sorted((output / "data").glob("*.json"))},
        "outOfRegionOutOfTime": "not available; synthetic single-region single-season simulation",
    })
    inventory = source_inventory()
    run_id = "synthetic-" + digest({"config": cfg, "code": inventory, "split": split["partitionHashes"]})[:16]
    try:
        base_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        base_commit = "unavailable-in-job; see code hashes"
    write_json(manifests / "run.json", {
        "trainingRunId": run_id, "config": cfg, "codeHashesRelativeToMl": inventory, "baseCommit": base_commit,
        "worktree": "uncommitted author candidate; code hashes, not base commit alone, identify this run",
        "python": platform.python_version(), "platform": platform.platform(),
        "dependencies": {name: version(name) for name in
                         ["numpy", "scipy", "scikit-learn", "joblib", "threadpoolctl", "pytest", "jsonschema", "PyYAML"]},
        "threads": 1, "acceptanceOwner": "Paul Verboom (assignment build-ml)",
        "acceptance": cfg["acceptance"], "testUse": "one author report after candidate freeze; no independent verdict",
    })
    y = np.array([label_map[u["analysisUnitId"]] for u in units])
    masks = {s: np.array([split_map[u["analysisUnitId"]]["split"] == s for u in units])
             for s in ["train", "validation", "test"]}
    calibration = np.array([split_map[u["analysisUnitId"]]["validationRole"] == "calibration" for u in units])
    threshold_set = np.array([split_map[u["analysisUnitId"]]["validationRole"] == "threshold" for u in units])
    models, decisions, arrays = {}, {}, {}
    with threadpool_limits(limits=1):
        # All fitting/calibration/threshold selection completes BEFORE any test prediction.
        for cutoff in cfg["cutoffs"]:
            x = np.array([[np.nan if f["values"][name] is None else f["values"][name]
                           for name in FEATURE_ORDER] for f in features[cutoff]], dtype=float)
            arrays[cutoff] = x
            fitted = {
                "majority": DummyClassifier(strategy="prior"),
                "logistic": make_pipeline(SimpleImputer(strategy="median", keep_empty_features=True),
                                          StandardScaler(), LogisticRegression(max_iter=1500, random_state=cfg["seed"])),
                "gradientBoosting": HistGradientBoostingClassifier(**cfg["gradientBoosting"],
                                                                  early_stopping=False, random_state=cfg["seed"]),
            }
            for estimator in fitted.values():
                estimator.fit(x[masks["train"]], y[masks["train"]])
                assert estimator.classes_.tolist() == cfg["classes"], "incomplete training taxonomy"
            raw = fitted["gradientBoosting"].predict_proba(x[calibration])
            losses = [{"temperature": t, "logLoss": float(log_loss(y[calibration], temperature_scale(raw, t), labels=cfg["classes"]))}
                      for t in cfg["calibrationTemperatures"]]
            temperature = min(losses, key=lambda a: a["logLoss"])["temperature"]
            valp = temperature_scale(fitted["gradientBoosting"].predict_proba(x[threshold_set]), temperature)
            val_quality = np.array([quality_reason(f["values"], cfg) is not None
                                    for f, keep in zip(features[cutoff], threshold_set) if keep])
            incorrect = np.asarray(cfg["classes"])[valp.argmax(axis=1)] != y[threshold_set]
            threshold_trials = []
            for t in cfg["abstentionThresholds"]:
                abstain = val_quality | (valp.max(axis=1) < t)
                cost = np.mean((~abstain & incorrect).astype(float) + cfg["abstentionCost"] * abstain)
                threshold_trials.append({"threshold": t, "cost": float(cost), "abstentionRate": float(abstain.mean())})
            threshold = min(threshold_trials, key=lambda a: (a["cost"], a["threshold"]))["threshold"]
            models[cutoff] = fitted
            decisions[cutoff] = {"temperature": temperature, "threshold": threshold,
                                 "calibrationTrials": losses, "thresholdTrials": threshold_trials,
                                 "calibrationHoldingsHash": digest(sorted({u["holdingId"] for u, keep in zip(units, calibration) if keep})),
                                 "thresholdHoldingsHash": digest(sorted({u["holdingId"] for u, keep in zip(units, threshold_set) if keep})),
                                 "calibrationN": int(calibration.sum()), "thresholdN": int(threshold_set.sum())}
        write_json(manifests / "calibration.json", {
            "version": cfg["calibrationVersion"], "method": "temperature grid minimizes calibration-half validation log loss per cutoff",
            "thresholdObjective": "minimize (retained errors + 0.15 * abstentions) / validation-threshold-half count; ties lower threshold",
            "operationalCostClaim": False, "decisions": decisions})
        bundle = {"config": cfg, "trainingRunId": run_id, "models": models, "decisions": decisions,
                  "featureOrder": FEATURE_ORDER}
        joblib.dump(bundle, output / "candidate.joblib", compress=3)
        candidate_hash = file_hash(output / "candidate.joblib")
        # Pre-evaluation freeze document: no test metric/label can choose model or thresholds.
        write_json(output / "candidate-freeze.json", {
            "trainingRunId": run_id, "modelHash": candidate_hash, "testPartitionHash": split["partitionHashes"]["test"],
            "decisionsHash": digest(decisions), "testPredictionsPerformedBeforeFreeze": False,
            "fixedCandidate": "gradientBoosting; logistic and majority are comparisons only",
            "protocol": cfg["acceptance"], "independentAcceptance": "NOT RUN"})
        results = {"scope": "SYNTHETIC DOMAIN ONLY; non-authoritative; author evaluation, NOT independent acceptance",
                   "trainingRunId": run_id, "cutoffs": {}}
        for cutoff in cfg["cutoffs"]:
            x, fitted = arrays[cutoff], models[cutoff]
            cutoff_result = {}
            for partition in ["validation", "test"]:
                mask = masks[partition]
                labels_part = y[mask]
                part_features = [f for f, keep in zip(features[cutoff], mask) if keep]
                part_units = [u for u, keep in zip(units, mask) if keep]
                p = temperature_scale(fitted["gradientBoosting"].predict_proba(x[mask]), decisions[cutoff]["temperature"])
                abstain = np.array([quality_reason(f["values"], cfg) is not None for f in part_features]) | (p.max(axis=1) < decisions[cutoff]["threshold"])
                measures = {name: report(labels_part, est.predict_proba(x[mask]), cfg["classes"])
                            for name, est in fitted.items()}
                measures["calibratedCandidate"] = report(labels_part, p, cfg["classes"], abstain)
                slices = {}
                slice_values = {
                    "size": [u["sizeBand"] for u in part_units],
                    "stress": [u["stressBand"] for u in part_units],
                    "coverage": ["low" if f["values"]["optical_count"] < cfg["minOptical"] else "adequate" for f in part_features],
                    "boundary": ["high" if u["boundaryFraction"] > .4 else "low" for u in part_units],
                    "confidence": ["high" if q >= .8 else "low" for q in p.max(axis=1)],
                    "region": [cfg["region"]] * len(part_units), "season": [str(cfg["season"])] * len(part_units),
                    "labelSource": ["synthetic-latent-class-v1"] * len(part_units),
                    "crop": list(labels_part),
                }
                for dimension, values in slice_values.items():
                    slices[dimension] = {}
                    for value in sorted(set(values)):
                        keep = np.array([v == value for v in values])
                        slices[dimension][value] = report(labels_part[keep], p[keep], cfg["classes"], abstain[keep])
                reason_counts = Counter(quality_reason(f["values"], cfg) or
                                        ("LOW_CONFIDENCE" if row.max() < decisions[cutoff]["threshold"] else "SCORED")
                                        for f, row in zip(part_features, p))
                errors = [{"analysisUnitId": u["analysisUnitId"], "target": str(target),
                           "prediction": cfg["classes"][int(row.argmax())], "confidence": float(row.max()),
                           "abstained": bool(a), "cause": "unreviewed synthetic-model error"}
                          for u, target, row, a in zip(part_units, labels_part, p, abstain)
                          if cfg["classes"][int(row.argmax())] != target]
                cutoff_result[partition] = {"models": measures, "slices": slices,
                                            "reasonCounts": dict(reason_counts), "errors": errors,
                                            "metricDenominator": "all units including low-quality; retainedAccuracy separately excludes abstentions"}
            results["cutoffs"][cutoff] = cutoff_result
        assert candidate_hash == file_hash(output / "candidate.joblib"), "candidate modified during test evaluation"
        write_json(output / "metrics.json", results)
    markdown = ["# Synthetic-domain author results", "", "NOT real-world crop accuracy. NOT independent acceptance.", "",
                "| Cutoff | Test GB accuracy | Logistic accuracy | Calibrated macro-F1 | Abstention | Retained accuracy |",
                "|---|---:|---:|---:|---:|---:|"]
    for cutoff, result in results["cutoffs"].items():
        m = result["test"]["models"]
        c = m["calibratedCandidate"]
        retained = f'{c["retainedAccuracy"]:.6f}' if c["retainedAccuracy"] is not None else "null"
        markdown.append(f'|{cutoff}|{m["gradientBoosting"]["accuracy"]:.6f}|{m["logistic"]["accuracy"]:.6f}|'
                        f'{c["macroF1"]:.6f}|{c["abstentionRate"]:.6f}|{retained}|')
    (output / "metrics.md").write_text("\n".join(markdown) + "\n", encoding="utf-8")
    example = {"analysisUnitId": units[0]["analysisUnitId"], "geometryVersion": cfg["geometryVersion"],
               "season": cfg["season"], "asOfDate": cfg["cutoffs"][-1], "features": features[cfg["cutoffs"][-1]][0]}
    write_json(output / "example-request.json", example)
    schema = ROOT.parent / "contracts/scoring/crop-score.v1.schema.json"
    if schema.exists():
        shutil.copyfile(schema, output / "crop-score.v1.schema.json")
    (output / "requirements-freeze.txt").write_text(subprocess.check_output(
        [__import__("sys").executable, "-m", "pip", "freeze"], text=True), encoding="utf-8")
    shutil.copyfile(ROOT / "config.json", output / "config.json")
    if compare:
        compare_metrics(read_json(compare), results, cfg["replayAbsoluteTolerance"])
        print(f"REPLAY PASS: metric leaves absolute tolerance {cfg['replayAbsoluteTolerance']}")
    # Hash inventory excludes only itself. Dataset bytes remain in ignored output.
    write_json(output / "artifact-inventory.json", {
        "trainingRunId": run_id, "files": {p.relative_to(output).as_posix(): file_hash(p)
                                          for p in sorted(output.rglob("*")) if p.is_file()},
        "authoritative": False})
    if publish:
        target = Path(publish)
        if target.exists():
            raise ValueError("Published candidate must not already exist.")
        target.mkdir(parents=True)
        for p in sorted(output.iterdir()):
            if p.name == "data":
                continue
            if p.is_dir():
                shutil.copytree(p, target / p.name)
            else:
                shutil.copyfile(p, target / p.name)
    print("\n".join(markdown))
    print(f"trainingRunId={run_id}; modelSHA256={candidate_hash}; bytes={(output / 'candidate.joblib').stat().st_size}")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    parser.add_argument("--publish")
    parser.add_argument("--compare", help="Frozen metrics.json; compares, never retunes")
    args = parser.parse_args()
    run(args.output, args.publish, args.compare)


if __name__ == "__main__":
    main()
