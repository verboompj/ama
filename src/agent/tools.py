"""Deterministic dispatch allowlist, separate from prompts and model output."""
from datetime import date
from uuid import UUID

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

from common.clients import service_get, service_post
from common.runtime import Fault


def read_tool(name, arguments, actor, correlation):
    if name == "request_human_review":
        raise Fault(403, "TOOL_REFUSED", "Read-only invocation cannot mutate case state")
    return dispatch(name, arguments, actor, correlation)


def dispatch(name, arguments, actor, correlation, idempotency_key=None):
    # Caller identity/mandate comes from the invocation adapter, NEVER arguments.
    # Each backing service rechecks case access, current state and action authority.
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("ama_agent_definitions", Path(__file__).with_name("definitions.py"))
    definitions = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(definitions)
    schemas = {t["function"]["name"]: t["function"]["parameters"] for t in definitions.TOOLS}
    if name not in schemas:
        raise Fault(403, "TOOL_REFUSED", "Tool is not allowlisted; seek human review")
    try:
        Draft202012Validator(schemas[name], format_checker=FormatChecker()).validate(arguments)
    except ValidationError:
        raise Fault(422, "TOOL_ARGUMENTS_INVALID", "Arguments do not match the pinned tool schema")
    if name == "get_cap_rule":
        return service_get("CASE_API_URL", "/v1/rules", actor, correlation)
    case_id = str(UUID(arguments["caseId"]))
    case = service_get("CASE_API_URL", f"/v1/cases/{case_id}", actor, correlation)
    if name == "get_case_status":
        return case
    if name == "request_human_review":
        return service_post("CASE_API_URL", f"/v1/cases/{case_id}/commands", {
            "expectedVersion": arguments["expectedVersion"], "action": "request_human_review",
            "reason": arguments["reason"],
        }, actor, correlation, idempotency_key)
    if name == "get_parcel_evidence":
        result = service_get("EVIDENCE_API_URL",
                             f"/v1/evidence/{UUID(arguments['evidenceId'])}/accepted", actor, correlation)
    else:
        cutoff = date.fromisoformat(arguments["asOfDate"]).isoformat()
        result = service_get("SCORING_API_URL",
                             f"/v1/predictions/{UUID(arguments['predictionId'])}?asOfDate={cutoff}",
                             actor, correlation)
    if result.get("caseId") != case["id"]:
        raise Fault(403, "CASE_FORBIDDEN", "Tool result belongs to a different case")
    return result
