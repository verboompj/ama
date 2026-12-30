import uuid
from datetime import date
from typing import Any

from fastapi import Request
from pydantic import Field, field_validator

from adapter import LocalMLScorer, Unavailable, interpret
from common.clients import authorised_case
from common.runtime import Actor, Fault, Model, app_for, repository, require, write

app = app_for("scoring-adapter")
repo = repository("predictions")
scorer = LocalMLScorer()


class ScoreRequest(Model):
    caseId: str = Field(pattern=r"^[a-f0-9-]{36}$")
    analysisUnitId: str = Field(min_length=1, max_length=80)
    geometryVersion: str = Field(min_length=1, max_length=80)
    season: int = Field(ge=2020, le=2100)
    asOfDate: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    features: dict[str, Any]

    @field_validator("asOfDate")
    @classmethod
    def valid_date(cls, value):
        date.fromisoformat(value)
        return value


@app.post("/v1/predictions")
def predict(body: ScoreRequest, request: Request, actor: Actor):
    require(actor, ("staff", "agent"))
    case = authorised_case(body.caseId, actor, request.state.correlation)
    payload = body.model_dump()

    def action(db):
        if any(case.get(key) != payload[key] for key in ("analysisUnitId", "geometryVersion", "season")):
            status, reason, result = "UNKNOWN", "STALE_CASE_GEOMETRY_OR_SEASON", None
        else:
            try:
                result = scorer.score({k: v for k, v in payload.items() if k != "caseId"})
                status, reason = interpret(result)
                if reason == "SCORER_INCOMPATIBLE":
                    result = None
            except Unavailable as exc:
                status, reason, result = "UNKNOWN", str(exc), None
            except Exception:
                status, reason, result = "UNKNOWN", "SCORER_INVALID_OR_FAILED", None
        record = {"id": str(uuid.uuid4()), "version": 1, "caseId": body.caseId,
                  "analysisUnitId": body.analysisUnitId, "geometryVersion": body.geometryVersion,
                  "season": body.season, "asOfDate": body.asOfDate,
                  "status": status, "reason": reason, "result": result,
                  "nextAction": "HUMAN_REVIEW" if status == "UNKNOWN" else "CONTINUE_OTHER_CONTROLS",
                  "contractVersion": "crop-score.v1", "correlationId": request.state.correlation}
        repo.put(db, record["id"], record)
        return record

    return write(repo, request, actor, payload, action)


@app.get("/v1/predictions/{prediction_id}")
def get_prediction(prediction_id: uuid.UUID, request: Request, actor: Actor, asOfDate: str):
    record = repo.read(str(prediction_id))
    case = authorised_case(record["caseId"], actor, request.state.correlation)
    if record.get("contractVersion") != "crop-score.v1":
        return {**record, "status": "UNKNOWN", "reason": "SCORER_INCOMPATIBLE",
                "result": None, "nextAction": "HUMAN_REVIEW", "contractVersion": "crop-score.v1"}
    if (record["asOfDate"] != asOfDate or
        any(record[key] != case.get(key) for key in ("analysisUnitId", "geometryVersion", "season"))):
        return {**record, "status": "UNKNOWN", "reason": "STALE_PREDICTION",
                "result": None, "nextAction": "HUMAN_REVIEW"}
    return record
