import pytest

from conftest import headers


def request(case):
    return {k: case[k] for k in ("analysisUnitId", "geometryVersion", "season")} | {
        "caseId": case["id"], "asOfDate": "2026-10-01", "features": {},
    }


def test_ai01_missing_scoring_is_unknown(services, case, monkeypatch):
    modules, clients = services
    monkeypatch.setenv("ML_SCORER_PATH", "nonexistent-trusted-scorer.py")
    response = clients["scoring-adapter"].post("/v1/predictions", headers=headers("staff-1"),
                                              json=request(case))
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "UNKNOWN"
    assert response.json()["reason"] == "SCORER_UNAVAILABLE"
    assert response.json()["nextAction"] == "HUMAN_REVIEW"
    assert modules["scoring-adapter"].repo.path != modules["case-api"].repo.path


@pytest.mark.parametrize("result,reason", [
    ({}, "SCORER_INCOMPATIBLE"),
    ({"probabilities": {}, "topClass": None, "alternatives": [], "quality": {},
      "abstained": True, "abstentionReason": "LOW_QUALITY", "provenance": {}}, "LOW_QUALITY"),
])
def test_ai01_invalid_low_quality_are_unknown(services, case, monkeypatch, result, reason):
    modules, clients = services
    monkeypatch.setattr(modules["scoring-adapter"].scorer, "score", lambda _: result)
    response = clients["scoring-adapter"].post("/v1/predictions", headers=headers("staff-1"),
                                              json=request(case)).json()
    assert response["status"] == "UNKNOWN"
    assert response["reason"] == reason
    if reason == "SCORER_INCOMPATIBLE":
        assert response["result"] is None


def test_ai01_stale_prediction_not_reused(services, case, monkeypatch):
    modules, clients = services
    result = {"probabilities": {"fixture": 1.0}, "topClass": "fixture",
              "alternatives": [], "quality": {"status": "fixture"}, "abstained": False,
              "abstentionReason": None, "provenance": {"modelVersion": "fixture-only"}}
    monkeypatch.setattr(modules["scoring-adapter"].scorer, "score", lambda _: result)
    c = clients["scoring-adapter"]
    body = request(case)
    record = c.post("/v1/predictions", headers=headers("staff-1"), json=body).json()
    assert record["status"] == "AVAILABLE"
    path = f"/v1/predictions/{record['id']}?asOfDate=2026-09-01"
    stale = c.get(path, headers=headers()).json()
    assert stale["status"] == "UNKNOWN" and stale["result"] is None
    body["geometryVersion"] = "old-geometry"
    assert c.post("/v1/predictions", headers=headers("staff-1"), json=body).json()["status"] == "UNKNOWN"
    assert c.get(path, headers=headers("farmer-2")).status_code == 403


def test_ai05_scoring_timeout_safe_fallback(services, case, monkeypatch):
    modules, clients = services

    def timeout(_):
        raise TimeoutError("synthetic scoring timeout")

    monkeypatch.setattr(modules["scoring-adapter"].scorer, "score", timeout)
    response = clients["scoring-adapter"].post("/v1/predictions", headers=headers("staff-1"),
                                              json=request(case))
    assert response.json()["reason"] == "SCORER_INVALID_OR_FAILED"
    assert response.headers["X-Correlation-ID"] == "author-check-1"
