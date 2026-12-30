import httpx
import pytest

from common import clients
from common.runtime import Fault


@pytest.mark.parametrize("failure,expected", [
    ("timeout", "DEPENDENCY_UNAVAILABLE"), ("invalid", "DEPENDENCY_INVALID"),
    ("quota", "DEPENDENCY_UNAVAILABLE"), ("denied", "DEPENDENCY_REJECTED"),
])
def test_ai05_dependency_errors_are_explicit(monkeypatch, failure, expected):
    monkeypatch.setenv("CASE_API_URL", "http://synthetic.invalid")

    def fake(*args, **kwargs):
        assert kwargs["timeout"].connect == 1
        assert kwargs["headers"]["X-Correlation-ID"] == "trace-test"
        if failure == "timeout":
            raise httpx.ConnectTimeout("Synthetic timeout")
        if failure == "invalid":
            return httpx.Response(200, content=b"not JSON")
        return httpx.Response(429 if failure == "quota" else 403)

    monkeypatch.setattr(clients.httpx, "get", fake)
    with pytest.raises(Fault) as error:
        clients.service_get("CASE_API_URL", "/v1/rules", "agent-decision", "trace-test")
    assert error.value.code == expected
