import hashlib
import importlib.util
import json
import os
from pathlib import Path

import pytest

from conftest import headers

ROOT = Path(__file__).resolve().parents[3]


def test_ai01_published_ml_contract_consumer(services, monkeypatch):
    source = ROOT / "ml/scoring/score.py"
    example = ROOT / "ml/artifacts/candidate-v1/example-request.json"
    if not source.exists() or not example.exists():
        pytest.skip("ML-owned scoring bundle not yet published; explicit unavailable path tested separately")
    if importlib.util.find_spec("sklearn") is None:
        pytest.skip("Optional ML runtime dependencies not installed")
    modules, clients = services
    monkeypatch.setenv("ML_SCORER_PATH", str(source))
    monkeypatch.setenv("ML_SCHEMA_PATH", str(ROOT / "contracts/scoring/crop-score.v1.schema.json"))
    payload = json.loads(example.read_text())
    c = clients["case-api"].post("/v1/cases", headers=headers(), json={
        "analysisUnitId": "synthetic-consumer-1", "geometryVersion": payload["geometryVersion"],
        "season": payload["season"],
    }).json()
    payload["analysisUnitId"] = c["analysisUnitId"]
    response = clients["scoring-adapter"].post(
        "/v1/predictions", headers=headers("staff-1"), json={**payload, "caseId": c["id"]},
    )
    assert response.status_code == 200, response.text
    value = response.json()
    assert value["result"] is not None, value
    assert value["result"]["syntheticDomainOnly"] is True
    assert value["result"]["nonAuthoritative"] is True
    assert value["result"]["provenance"]["modelSha256"]
    # Repeat through the concrete adapter, including its response schema validator.
    result = modules["scoring-adapter"].scorer.score(payload)
    assert result == value["result"]
