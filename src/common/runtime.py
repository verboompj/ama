import hashlib
import json
import logging
import os
import re
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Header, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict
from starlette.exceptions import HTTPException

TRACE = logging.getLogger("ama")
TRACE.setLevel(logging.INFO)
TRACE.propagate = False
if not TRACE.handlers:
    TRACE.addHandler(logging.StreamHandler())


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Fault(Exception):
    def __init__(self, status, code, message):
        self.status, self.code, self.message = status, code, message


# Deliberately selectable demo personas. This is NOT authentication.
PERSONAS = {
    "farmer-1": "farmer",
    "farmer-2": "farmer",
    "staff-1": "staff",
    "agent-decision": "agent",
    "scanner-1": "scanner",
}


def identity(x_pilot_persona: Annotated[str, Header()] = "") -> str:
    if os.getenv("PILOT_MODE", "synthetic") != "synthetic":
        raise Fault(503, "PILOT_ONLY", "Only synthetic pilot mode is implemented")
    if x_pilot_persona not in PERSONAS:
        raise Fault(401, "PERSONA_REQUIRED", "Select a documented synthetic pilot persona")
    return x_pilot_persona


Actor = Annotated[str, Depends(identity)]


def require(actor, roles):
    if PERSONAS[actor] not in roles:
        raise Fault(403, "FORBIDDEN", "Persona cannot perform this operation")


def case_access(case, actor):
    if actor != case["owner"] and PERSONAS[actor] not in ("staff", "agent"):
        raise Fault(403, "CASE_FORBIDDEN", "Persona has no access to this synthetic case")


def app_for(service):
    app = FastAPI(title=f"AMA pilot {service}", version="1.0.0")

    @app.middleware("http")
    async def correlation(request: Request, call_next):
        supplied = request.headers.get("X-Correlation-ID", "")
        request.state.correlation = (
            supplied if re.fullmatch(r"[a-zA-Z0-9._-]{1,80}", supplied) else str(uuid.uuid4())
        )
        response = await call_next(request)
        response.headers["X-Correlation-ID"] = request.state.correlation
        # Metadata only: never payloads, prompts, upload content, or persona headers.
        TRACE.info(
            "service=%s method=%s status=%s correlation=%s",
            service, request.method, response.status_code, request.state.correlation,
        )
        return response

    def error(request, status, code, message):
        return JSONResponse(status_code=status, content={
            "error": {"version": "1", "code": code, "message": message,
                      "correlationId": request.state.correlation}
        })

    @app.exception_handler(Fault)
    async def fault(request, exc):
        return error(request, exc.status, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return error(request, 422, "INVALID_REQUEST", "Request does not match the v1 contract")

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        return error(request, exc.status_code, "HTTP_ERROR", "HTTP request rejected")

    @app.exception_handler(Exception)
    async def unexpected(request, exc):
        return error(request, 503, "SERVICE_UNAVAILABLE", "Service failed; retry or contact pilot staff")

    @app.get("/healthz")
    def health():
        return {"status": "ok", "mode": "synthetic", "service": service}

    return app


class Repository:
    """Single-writer SQLite JSON repository with atomic receipts and durable journal."""

    def __init__(self, path):
        self.path = str(path)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.transaction() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS records(id TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS receipts(
                  scope TEXT PRIMARY KEY, digest TEXT NOT NULL, result TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS journal(
                  seq INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT NOT NULL);
            """)

    @contextmanager
    def transaction(self):
        db = sqlite3.connect(self.path, timeout=5)
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    @staticmethod
    def get(db, key):
        row = db.execute("SELECT body FROM records WHERE id=?", (key,)).fetchone()
        if not row:
            raise Fault(404, "NOT_FOUND", "Record not found")
        return json.loads(row[0])

    @staticmethod
    def put(db, key, body):
        db.execute("INSERT OR REPLACE INTO records VALUES(?,?)", (key, json.dumps(body)))

    def read(self, key):
        with self.transaction() as db:
            return self.get(db, key)

    def mutate(self, actor, route, key, payload, action, correlation):
        if not key or not re.fullmatch(r"[a-zA-Z0-9._-]{1,100}", key):
            raise Fault(400, "IDEMPOTENCY_REQUIRED", "Supply a 1-100 character Idempotency-Key")
        scope = json.dumps([actor, route, key])
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        with self.transaction() as db:
            previous = db.execute(
                "SELECT digest,result FROM receipts WHERE scope=?", (scope,)
            ).fetchone()
            if previous:
                if previous[0] != digest:
                    raise Fault(409, "IDEMPOTENCY_CONFLICT", "Key was used with a different payload")
                return json.loads(previous[1])
            result = action(db)
            db.execute("INSERT INTO receipts VALUES(?,?,?)",
                       (scope, digest, json.dumps(result)))
            db.execute("INSERT INTO journal(body) VALUES(?)", (json.dumps({
                "version": "1", "eventId": str(uuid.uuid4()), "actor": actor,
                "operation": route, "correlationId": correlation,
                "recordId": result.get("id"), "recordVersion": result.get("version"),
                "recordedAt": datetime.now(timezone.utc).isoformat(),
            }),))
            return result


def repository(name):
    return Repository(Path(os.getenv("DATA_DIR", ".data")) / f"{name}.sqlite")


def write(repo, request, actor, payload, action):
    return repo.mutate(actor, request.url.path, request.headers.get("Idempotency-Key"),
                       payload, action, request.state.correlation)
