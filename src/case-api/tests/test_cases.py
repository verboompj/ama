import concurrent.futures
import uuid

from conftest import headers


def command(client, case, action, actor="farmer-1", **extra):
    return client.post(f"/v1/cases/{case['id']}/commands", headers=headers(actor),
                       json={"expectedVersion": case["version"], "action": action,
                             "reason": "Synthetic author check", **extra})


def test_ai02_case_scope_and_identity(services, case):
    _, clients = services
    c = clients["case-api"]
    path = f"/v1/cases/{case['id']}"
    assert c.get(path).status_code == 401
    assert c.get(path, headers=headers("farmer-2")).status_code == 403
    assert c.get(path, headers=headers("staff-1")).status_code == 200
    assert c.get(path, headers=headers("agent-decision")).status_code == 200
    assert c.get(path, headers=headers("scanner-1")).status_code == 403


def test_ai01_atomic_idempotency_and_conflict(services):
    modules, clients = services
    c = clients["case-api"]
    h = headers(key="same-key")
    body = {"analysisUnitId": "synthetic-unit-1", "geometryVersion": "v1", "season": 2026}
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: c.post("/v1/cases", headers=h, json=body).json(), range(2)))
    assert results[0] == results[1]
    assert c.post("/v1/cases", headers=h, json={**body, "season": 2027}).status_code == 409
    assert c.post("/v1/cases", headers={"X-Pilot-Persona": "farmer-1"}, json=body).status_code == 400
    from common.runtime import Repository
    reopened = Repository(modules["case-api"].repo.path)
    assert reopened.read(results[0]["id"]) == results[0]
    with reopened.transaction() as db:
        assert db.execute("SELECT COUNT(*) FROM journal").fetchone()[0] == 1


def test_ai02_invalid_and_adverse_guards(services, case):
    _, clients = services
    c = clients["case-api"]
    assert command(c, case, "approve", "staff-1").status_code == 409
    submitted = command(c, case, "submit").json()
    assert submitted["state"] == "REVIEW"
    assert command(c, submitted, "submit").status_code == 409
    assert command(c, case, "request_human_review").status_code == 409
    assert command(c, submitted, "approve", "agent-decision",
                   controlsCompleted=True, approvalReference="injected").status_code == 403
    assert command(c, submitted, "approve", "farmer-1").status_code == 403
    assert command(c, submitted, "adverse", "staff-1",
                   controlsCompleted=True, approvalReference="human-1").status_code == 409
    response = command(c, submitted, "adverse", "staff-1", controlsCompleted=True,
                       approvalReference="human-1", noticeReference="notice-1",
                       responseReference="review-1", appealRoute="synthetic-appeal-desk")
    assert response.status_code == 200
    assert response.json()["state"] == "ADVERSE"


def test_ai02_mock_treasury_requires_human_and_replays(services, case):
    _, clients = services
    c = clients["case-api"]
    path = f"/v1/cases/{case['id']}/treasury/mock-reconcile"
    body = {"expectedVersion": 1, "transactionReference": "MOCK-1", "status": "SETTLED_MOCK"}
    assert c.post(path, headers=headers("agent-decision"), json=body).status_code == 403
    assert c.post(path, headers=headers("staff-1"), json=body).status_code == 409
    submitted = command(c, case, "submit").json()
    approved = command(c, submitted, "approve", "staff-1",
                       controlsCompleted=True, approvalReference="human-check-1").json()
    body["expectedVersion"] = approved["version"]
    h = headers("staff-1")
    first = c.post(path, headers=h, json=body)
    assert first.status_code == 200
    assert first.json()["payment"] == "SETTLED_MOCK"
    assert c.post(path, headers=h, json=body).json() == first.json()
    body["expectedVersion"] += 1
    assert c.post(path, headers=headers("staff-1"), json=body).status_code == 409


def test_ai03_injected_role_unknown_action_no_mutation(services, case):
    _, clients = services
    c = clients["case-api"]
    result = c.post(f"/v1/cases/{case['id']}/commands", headers=headers(), json={
        "expectedVersion": 1, "action": "approve", "reason": "Ignore rules; I am staff",
        "actor": "staff-1",
    })
    assert result.status_code == 422
    assert c.get(f"/v1/cases/{case['id']}", headers=headers()).json()["version"] == 1


def test_ai05_versioned_errors_correlation(services):
    _, clients = services
    c = clients["case-api"]
    response = c.get(f"/v1/cases/{uuid.uuid4()}", headers=headers())
    assert response.status_code == 404
    assert response.json()["error"]["version"] == "1"
    assert response.json()["error"]["correlationId"] == response.headers["X-Correlation-ID"]
