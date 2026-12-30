import copy
import os
from pathlib import Path

import numpy as np
import pytest
from jsonschema import Draft202012Validator, ValidationError
import yaml

from ml.common import ROOT, config, digest, file_hash, read_json
from ml.data import (FEATURE_ORDER, assert_integrity, end_of_day, generate,
                     prefix_features, split_units)
from ml.metrics import temperature_scale
from ml.pipeline import compare_metrics, source_inventory
from ml.scoring.score import Scorer


@pytest.fixture(scope="module")
def data():
    cfg = config()
    return cfg, generate(cfg)


@pytest.fixture(scope="module")
def artifact_path():
    return Path(os.environ.get("AMA_ML_ARTIFACTS", ROOT / "artifacts/candidate-v2"))


@pytest.fixture()
def scorer(artifact_path):
    return Scorer(artifact_path)


@pytest.fixture()
def payload(artifact_path):
    return read_json(artifact_path / "example-request.json")


def test_seeded_data_determinism(data):
    cfg, generated = data
    assert digest(generated) == digest(generate(cfg))
    changed = dict(cfg, seed=cfg["seed"] + 1)
    assert digest(generated) != digest(generate(changed))


def test_group_split_and_geometry_integrity(data):
    cfg, (units, _, _) = data
    split = split_units(units, cfg)
    assert split == split_units(units, cfg)
    assert_integrity(units, split)
    assert {s: sum(r["split"] == s for r in split["rows"]) for s in ["train", "validation", "test"]} == {
        "train": 432, "validation": 144, "test": 144}
    tampered = copy.deepcopy(split)
    tampered["rows"][0]["split"] = "alien"
    with pytest.raises(AssertionError, match="leakage"):
        assert_integrity(units, tampered)


@pytest.mark.parametrize("cutoff", config()["cutoffs"])
def test_prefix_no_acquisition_or_availability_leakage(data, cutoff):
    _, (units, _, observations) = data
    unit = units[0]
    own = [o for o in observations if o["analysisUnitId"] == unit["analysisUnitId"]]
    before = prefix_features(unit, own, cutoff)
    end = end_of_day(cutoff).isoformat()
    # Mutate EVERY excluded record; acquired-in-time but delayed availability is covered.
    mutated = copy.deepcopy(own)
    for o in mutated:
        if o["acquiredAt"] > end or o["availableAt"] > end:
            o.update(ndvi=99999, vv=99999, opticalValid=True, radarValid=True)
    assert before == prefix_features(unit, mutated, cutoff)
    only_prefix = [o for o in own if o["acquiredAt"] <= end and o["availableAt"] <= end]
    assert before == prefix_features(unit, only_prefix, cutoff)
    assert list(before["values"]) == FEATURE_ORDER


def test_target_and_declarations_not_predictors(data):
    cfg, (units, labels, obs) = data
    before = prefix_features(units[0], obs, cfg["cutoffs"][0])
    unit = dict(units[0], target="WHEAT", targetConfidence=999, declaration="MAIZE")
    labelled_obs = [dict(o, target="OTHER", targetConfidence=-100, declaration="BARLEY") for o in obs]
    assert before == prefix_features(unit, labelled_obs, cfg["cutoffs"][0])
    forbidden = {"target", "targetConfidence", "declaration", "holdingId", "analysisUnitId", "labelSource"}
    assert not forbidden.intersection(FEATURE_ORDER)
    assert all("target" not in o for o in obs)
    assert labels[0]["labelSource"] == "synthetic-latent-class-v1"


def test_frozen_candidate_and_manifest(data, artifact_path, scorer):
    cfg, (units, _, _) = data
    frozen = read_json(artifact_path / "candidate-freeze.json")
    assert frozen["modelHash"] == file_hash(artifact_path / "candidate.joblib")
    assert not frozen["testPredictionsPerformedBeforeFreeze"]
    split = read_json(artifact_path / "manifests/split.json")
    assert split == split_units(units, cfg)
    assert frozen["testPartitionHash"] == split["partitionHashes"]["test"]
    assert frozen["decisionsHash"] == digest(scorer.bundle["decisions"])
    for cutoff, models in scorer.bundle["models"].items():
        gb = models["gradientBoosting"]
        assert gb.n_iter_ == cfg["gradientBoosting"]["max_iter"]
        assert gb.n_features_in_ == len(FEATURE_ORDER)
        assert models["logistic"].named_steps["logisticregression"].coef_.shape == (5, len(FEATURE_ORDER))
    run = read_json(artifact_path / "manifests/run.json")
    # Author-test fixes do not change/retrain the already frozen candidate.
    actual = source_inventory()
    for path, expected_hash in run["codeHashesRelativeToMl"].items():
        if not path.startswith("tests/"):
            assert actual[path] == expected_hash, f"candidate code changed: {path}"


def test_schema_and_repeatable_scoring(scorer, payload):
    schema = read_json(ROOT.parent / "contracts/scoring/crop-score.v1.schema.json")
    Draft202012Validator.check_schema(schema)
    a = scorer.score(payload)
    assert a == scorer.score(payload)
    Draft202012Validator(schema).validate(payload)
    Draft202012Validator(schema).validate(a)
    expected_sum = 1 if a["quality"]["inferencePerformed"] else 0
    assert abs(sum(a["probabilities"].values()) - expected_sum) <= 1e-10
    assert a["nonAuthoritative"] and a["syntheticDomainOnly"]
    if not a["abstained"]:
        assert a["topClass"] == max(a["probabilities"], key=a["probabilities"].get)


@pytest.mark.parametrize("field,value,reason", [
    ("season", 2024, "UNSUPPORTED_SEASON"),
    ("asOfDate", "2025-08-31", "UNSUPPORTED_WINDOW"),
    ("geometryVersion", "official-lpis", "INVALID_GEOMETRY_VERSION"),
])
def test_unsupported_abstains(scorer, payload, field, value, reason):
    payload[field] = value
    result = scorer.score(payload)
    assert result["abstained"] and result["topClass"] == "UNKNOWN"
    assert result["abstentionReason"] == reason
    assert not result["quality"]["inferencePerformed"]


def test_insufficient_data(scorer, payload):
    payload["features"]["values"]["optical_count"] = 0
    result = scorer.score(payload)
    assert result["abstentionReason"] == "INSUFFICIENT_DATA"
    assert sum(result["probabilities"].values()) == 0


def test_quality_abstains(scorer, payload):
    values = payload["features"]["values"]
    values.update(optical_count=5, radar_count=5, boundary_fraction=.9)
    assert scorer.score(payload)["abstentionReason"] == "LOW_QUALITY"


def test_low_confidence_route(scorer, payload, data):
    cfg, (units, _, observations) = data
    cutoff = payload["asOfDate"]
    # Exercise the branch with a deliberately strict IN-MEMORY test threshold only.
    # Does not alter serialized candidate or tune it on test outcomes.
    scorer.bundle["decisions"][cutoff]["threshold"] = 1.0
    for unit in units[:20]:
        payload["features"] = prefix_features(unit, observations, cutoff)
        result = scorer.score(payload)
        if result["quality"]["inferencePerformed"]:
            assert result["abstentionReason"] == "LOW_CONFIDENCE"
            assert abs(sum(result["probabilities"].values()) - 1) < 1e-10
            return
    pytest.fail("No eligible synthetic fixture")


def test_references_are_not_fetched(scorer, payload):
    inline = payload["features"]
    payload["features"] = {"ref": "opaque://authorised/synthetic-features", "sha256": digest(inline)}
    assert scorer.score(payload)["abstentionReason"] == "FEATURE_REFERENCE_UNRESOLVED"
    assert scorer.score(payload, lambda _: inline) == scorer.score(dict(payload, features=inline))
    payload["features"]["sha256"] = "0" * 64
    assert scorer.score(payload, lambda _: inline)["abstentionReason"] == "FEATURE_REFERENCE_HASH_MISMATCH"


def test_future_envelope_and_feature_version(scorer, payload):
    payload["features"]["availabilityCutoff"] = "2026-01-01T00:00:00Z"
    assert scorer.score(payload)["abstentionReason"] == "FEATURE_CUTOFF_MISMATCH"
    payload["features"]["featureOrderVersion"] = "future-v9"
    assert scorer.score(payload)["abstentionReason"] == "FEATURE_VERSION_MISMATCH"


def test_malformed_and_target_inputs_rejected(scorer, payload):
    payload["features"]["values"]["targetConfidence"] = .99
    with pytest.raises(ValidationError):
        scorer.score(payload)
    del payload["features"]["values"]["targetConfidence"]
    payload["features"]["values"]["ndvi_mean"] = float("nan")
    with pytest.raises(ValueError):
        scorer.score(payload)


def test_temperature_and_replay_tolerance():
    p = temperature_scale(np.array([[.2, .5, .1, .1, .1]]), 1.25)
    assert np.isclose(p.sum(), 1)
    compare_metrics({"a": 1.0}, {"a": 1.0 + 1e-12}, 1e-10)
    with pytest.raises(AssertionError):
        compare_metrics({"a": 1.0}, {"a": 1.1}, 1e-10)


def test_job_and_environment_pins():
    job = yaml.safe_load((ROOT / "jobs/generate-and-train.yml").read_text())
    assert job["compute"] == "azureml:cpu-cluster"
    assert job["outputs"]["artifacts"]["mode"] == "rw_mount"
    assert "${{outputs.artifacts}}" in job["command"]
    assert job["code"] == ".."
    conda = yaml.safe_load((ROOT / "environment/conda.yml").read_text())
    conda_pip = next(d["pip"] for d in conda["dependencies"] if isinstance(d, dict))
    assert conda_pip == (ROOT / "requirements.txt").read_text().splitlines()
