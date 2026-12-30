import os
import uuid
from pathlib import Path

import httpx
from fastapi import Request
from fastapi.responses import FileResponse, Response
from pydantic import Field

from common.clients import authorised_case
from common.runtime import Actor, Fault, Model, app_for, repository, write

app = app_for("web-bff")
repo = repository("conversations")
TARGETS = {"cases": "CASE_API_URL", "rules": "CASE_API_URL",
           "evidence": "EVIDENCE_API_URL", "predictions": "SCORING_API_URL"}


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.api_route("/api/{service}/{path:path}", methods=["GET", "POST", "PUT"], include_in_schema=False)
@app.api_route("/api/{service}", methods=["GET", "POST", "PUT"], include_in_schema=False)
async def proxy(service: str, request: Request, actor: Actor, path: str = ""):
    if service not in TARGETS or ".." in path or "//" in path:
        raise Fault(404, "NOT_FOUND", "Unknown pilot route")
    base = os.getenv(TARGETS[service])
    if not base:
        raise Fault(503, "DEPENDENCY_UNAVAILABLE", "Pilot backend is not configured")
    headers = {"X-Pilot-Persona": actor, "X-Correlation-ID": request.state.correlation}
    if request.headers.get("Idempotency-Key"):
        headers["Idempotency-Key"] = request.headers["Idempotency-Key"]
    headers["Content-Type"] = "application/json"
    content = await request.body()
    if len(content) > 750000:
        raise Fault(413, "PAYLOAD_TOO_LARGE", "Synthetic pilot request exceeds limit")
    try:
        # Local ML has a bounded longer cold-import budget, not an unlimited retry.
        timeout = 30 if service == "predictions" and request.method == "POST" else 4
        async with httpx.AsyncClient(timeout=httpx.Timeout(timeout, connect=1)) as client:
            response = await client.request(
                request.method, f"{base}/v1/{service}" + (f"/{path}" if path else ""),
                params=request.query_params, headers=headers, content=content,
            )
    except httpx.HTTPError:
        raise Fault(503, "DEPENDENCY_UNAVAILABLE", "Pilot backend unavailable; contact pilot staff")
    return Response(response.content, status_code=response.status_code,
                    media_type="application/json")


class Guidance(Model):
    caseId: str = Field(pattern=r"^[a-f0-9-]{36}$")
    question: str = Field(min_length=1, max_length=2000)


@app.post("/v1/guidance")
def guidance(body: Guidance, request: Request, actor: Actor):
    authorised_case(body.caseId, actor, request.state.correlation)

    def action(db):
        record = {"id": str(uuid.uuid4()), "version": 1, "owner": actor,
                  "caseId": body.caseId, "status": "FOUNDRY_UNAVAILABLE",
                  "answer": "Hosted agent is not connected in this pilot. Ask a pilot caseworker for review.",
                  "citations": [], "limitations": ["No model inference or guidance retrieval was performed"],
                  "nextAction": "HUMAN_REVIEW", "promptVersion": "pilot-agent.v1"}
        # Store ownership/status only, not claimant text or fabricated model answers.
        repo.put(db, record["id"], record)
        return record

    return write(repo, request, actor, body.model_dump(), action)
