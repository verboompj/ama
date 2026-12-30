import importlib.util
import sys
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))


@pytest.fixture
def services(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setenv("PILOT_MODE", "synthetic")
    modules = {}
    clients = {}
    for service in ("case-api", "evidence-api", "scoring-adapter", "web-bff"):
        sys.path.insert(0, str(ROOT / service))
        spec = importlib.util.spec_from_file_location(service.replace("-", "_"), ROOT / service / "app.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        modules[service] = mod
        clients[service] = TestClient(mod.app, raise_server_exceptions=False)
        sys.path.pop(0)
    from common import clients as wire

    def service_get(base, path, actor, correlation):
        mapping = {"CASE_API_URL": "case-api", "EVIDENCE_API_URL": "evidence-api",
                   "SCORING_API_URL": "scoring-adapter"}
        response = clients[mapping[base]].get(
            path, headers={"X-Pilot-Persona": actor, "X-Correlation-ID": correlation}
        )
        if response.status_code != 200:
            error = response.json()["error"]
            raise wire.Fault(response.status_code, error["code"], error["message"])
        return response.json()

    monkeypatch.setattr(wire, "service_get", service_get)
    monkeypatch.setattr(modules["case-api"], "service_get", service_get)
    yield modules, clients
    for client in clients.values():
        client.close()


def headers(actor="farmer-1", key=None):
    return {"X-Pilot-Persona": actor, "Idempotency-Key": key or str(uuid.uuid4()),
            "X-Correlation-ID": "author-check-1"}


@pytest.fixture
def case(services):
    _, clients = services
    response = clients["case-api"].post("/v1/cases", headers=headers(), json={
        "analysisUnitId": "synthetic-parcel-1", "geometryVersion": "v1", "season": 2026,
    })
    assert response.status_code == 200, response.text
    return response.json()
