import os

import httpx

from common.runtime import Fault


def service_get(base, path, actor, correlation):
    """Bounded call, no automatic retry; caller can safely retry by idempotency key."""
    try:
        response = httpx.get(
            os.getenv(base) + path, timeout=httpx.Timeout(3, connect=1),
            headers={"X-Pilot-Persona": actor, "X-Correlation-ID": correlation},
        )
    except (httpx.HTTPError, TypeError):
        raise Fault(503, "DEPENDENCY_UNAVAILABLE", "Dependency unavailable; human review remains available")
    if response.status_code in (401, 403, 404, 409):
        raise Fault(response.status_code, "DEPENDENCY_REJECTED", "Dependency rejected the operation")
    if response.status_code != 200:
        raise Fault(503, "DEPENDENCY_UNAVAILABLE", "Dependency failed; retry or seek human review")
    try:
        return response.json()
    except ValueError:
        raise Fault(503, "DEPENDENCY_INVALID", "Dependency returned invalid JSON")


def authorised_case(case_id, actor, correlation):
    return service_get("CASE_API_URL", f"/v1/cases/{case_id}", actor, correlation)


def service_post(base, path, body, actor, correlation, key):
    try:
        response = httpx.post(
            os.getenv(base) + path, json=body, timeout=httpx.Timeout(3, connect=1),
            headers={"X-Pilot-Persona": actor, "X-Correlation-ID": correlation,
                     "Idempotency-Key": key or ""},
        )
    except (httpx.HTTPError, TypeError):
        raise Fault(503, "DEPENDENCY_UNAVAILABLE", "Tool dependency unavailable; seek human review")
    if response.status_code != 200:
        status = response.status_code if response.status_code in (400, 401, 403, 404, 409, 422) else 503
        raise Fault(status, "TOOL_REJECTED", "Service rejected tool action; seek human review")
    try:
        return response.json()
    except ValueError:
        raise Fault(503, "DEPENDENCY_INVALID", "Tool dependency returned invalid JSON")
