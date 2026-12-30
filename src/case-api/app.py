import uuid
from typing import Literal

from fastapi import Request
from pydantic import Field

from common.clients import service_get
from common.runtime import Actor, Fault, Model, app_for, case_access, repository, require, write
from rules import RULE_VERSION, transition

app = app_for("case-api")
repo = repository("cases")


class CreateCase(Model):
    analysisUnitId: str = Field(pattern=r"^synthetic-[A-Za-z0-9-]{1,60}$")
    geometryVersion: str = Field(min_length=1, max_length=80)
    season: int = Field(ge=2020, le=2100)


class Command(Model):
    expectedVersion: int = Field(ge=1)
    action: Literal["submit", "request_human_review", "approve", "adverse"]
    reason: str = Field(min_length=1, max_length=1000)
    controlsCompleted: bool = False
    approvalReference: str = Field(default="", max_length=200)
    noticeReference: str = Field(default="", max_length=200)
    responseReference: str = Field(default="", max_length=200)
    appealRoute: str = Field(default="", max_length=200)


class EvidenceReference(Model):
    expectedVersion: int = Field(ge=1)
    evidenceId: str = Field(pattern=r"^[a-f0-9-]{36}$")


class Reconcile(Model):
    expectedVersion: int = Field(ge=1)
    transactionReference: str = Field(pattern=r"^MOCK-[A-Za-z0-9-]{1,80}$")
    status: Literal["SETTLED_MOCK", "FAILED_MOCK"]


@app.post("/v1/cases")
def create(body: CreateCase, request: Request, actor: Actor):
    require(actor, ("farmer",))

    def action(db):
        record = {"id": str(uuid.uuid4()), "version": 1, "state": "DRAFT",
                  "owner": actor, **body.model_dump(), "ruleVersion": RULE_VERSION,
                  "evidenceIds": [], "history": [], "payment": "NOT_SUBMITTED",
                  "synthetic": True}
        repo.put(db, record["id"], record)
        return record

    return write(repo, request, actor, body.model_dump(), action)


@app.get("/v1/cases/{case_id}")
def get_case(case_id: uuid.UUID, actor: Actor):
    record = repo.read(str(case_id))
    case_access(record, actor)
    return record


@app.post("/v1/cases/{case_id}/commands")
def command(case_id: uuid.UUID, body: Command, request: Request, actor: Actor):
    def action(db):
        record = repo.get(db, str(case_id))
        case_access(record, actor)
        record["state"] = transition(record, body, actor)
        record["version"] += 1
        record["history"].append({"actor": actor, **body.model_dump(),
                                  "correlationId": request.state.correlation})
        repo.put(db, record["id"], record)
        return record

    return write(repo, request, actor, body.model_dump(), action)


@app.post("/v1/cases/{case_id}/evidence")
def attach(case_id: uuid.UUID, body: EvidenceReference, request: Request, actor: Actor):
    record = get_case(case_id, actor)
    require(actor, ("farmer", "staff"))
    evidence = service_get("EVIDENCE_API_URL", f"/v1/evidence/{body.evidenceId}/accepted",
                           actor, request.state.correlation)
    if evidence.get("caseId") != record["id"] or evidence.get("state") != "FINALISED":
        raise Fault(409, "EVIDENCE_NOT_FINALISED", "Only finalised evidence from this case is accepted")

    def action(db):
        current = repo.get(db, str(case_id))
        case_access(current, actor)
        if current["version"] != body.expectedVersion:
            raise Fault(409, "VERSION_CONFLICT", "Reload the case")
        if current["state"] not in ("DRAFT", "REVIEW"):
            raise Fault(409, "INVALID_TRANSITION", "Reassessment requires human workflow")
        if body.evidenceId not in current["evidenceIds"]:
            current["evidenceIds"].append(body.evidenceId)
            current["version"] += 1
        repo.put(db, current["id"], current)
        return current

    return write(repo, request, actor, body.model_dump(), action)


@app.post("/v1/cases/{case_id}/treasury/mock-reconcile")
def reconcile(case_id: uuid.UUID, body: Reconcile, request: Request, actor: Actor):
    require(actor, ("staff",))

    def action(db):
        record = repo.get(db, str(case_id))
        if record["version"] != body.expectedVersion:
            raise Fault(409, "VERSION_CONFLICT", "Reload the case")
        if record["state"] != "APPROVED":
            raise Fault(409, "HUMAN_APPROVAL_REQUIRED", "Mock reconciliation requires human approval")
        if record.get("transactionReference"):
            raise Fault(409, "ALREADY_RECONCILED", "Mock transaction already reconciled")
        record.update(payment=body.status, transactionReference=body.transactionReference)
        record["version"] += 1
        repo.put(db, record["id"], record)
        return record

    return write(repo, request, actor, body.model_dump(), action)


@app.get("/v1/rules")
def rules(actor: Actor):
    return {"version": RULE_VERSION, "synthetic": True, "farmerEvidenceMandatory": False,
            "humanOutcomeRequired": True, "treasury": "mock-only",
            "UNKNOWN": "Human review; never infer non-compliance or entitlement"}
