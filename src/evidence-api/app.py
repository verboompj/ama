import base64
import binascii
import hashlib
import json
import uuid
from typing import Literal

from fastapi import Request
from pydantic import Field, model_validator

from common.clients import authorised_case
from common.runtime import Actor, Fault, Model, app_for, repository, require, write

app = app_for("evidence-api")
repo = repository("evidence")


class ObjectPin(Model):
    name: str = Field(pattern=r"^[A-Za-z0-9_-]{1,60}\.txt$")
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    size: int = Field(ge=0, le=65536)
    version: str = Field(pattern=r"^[A-Za-z0-9_-]{1,60}$")


class Manifest(Model):
    caseId: str = Field(pattern=r"^[a-f0-9-]{36}$")
    manifestVersion: Literal["1"] = "1"
    objects: list[ObjectPin] = Field(min_length=1, max_length=8)

    @model_validator(mode="after")
    def unique(self):
        if len({o.name for o in self.objects}) != len(self.objects):
            raise ValueError("Duplicate object names")
        return self


class Upload(Model):
    name: str = Field(max_length=80)
    version: str = Field(max_length=60)
    contentBase64: str = Field(max_length=87384)


class Empty(Model):
    pass


def authorised(evidence_id, actor, correlation, scan=False):
    record = repo.read(str(evidence_id))
    if scan:
        require(actor, ("scanner",))
    else:
        authorised_case(record["caseId"], actor, correlation)
    return record


@app.post("/v1/evidence")
def create(body: Manifest, request: Request, actor: Actor):
    require(actor, ("farmer", "staff"))
    authorised_case(body.caseId, actor, request.state.correlation)

    def action(db):
        record = {"id": str(uuid.uuid4()), **body.model_dump(), "version": 1,
                  "state": "QUARANTINE", "uploaded": {}, "scans": {},
                  "scanMode": "synthetic-fixture-only"}
        repo.put(db, record["id"], record)
        return public(record)

    return write(repo, request, actor, body.model_dump(), action)


def public(record):
    return {k: v for k, v in record.items() if k != "uploaded"}


def validate_bytes(pin, content):
    if len(content) != pin["size"] or hashlib.sha256(content).hexdigest() != pin["sha256"]:
        raise Fault(409, "HASH_MISMATCH", "Object does not match the immutable manifest")


@app.put("/v1/evidence/{evidence_id}/objects")
def upload(evidence_id: uuid.UUID, body: Upload, request: Request, actor: Actor):
    require(actor, ("farmer", "staff"))
    authorised(evidence_id, actor, request.state.correlation)
    try:
        content = base64.b64decode(body.contentBase64, validate=True)
        content.decode("utf-8")
    except (ValueError, binascii.Error, UnicodeError):
        raise Fault(422, "INVALID_OBJECT", "Pilot accepts base64 UTF-8 synthetic text only")

    def action(db):
        record = repo.get(db, str(evidence_id))
        if record["state"] != "QUARANTINE":
            raise Fault(409, "MANIFEST_LOCKED", "Pinned/finalised evidence cannot change")
        pin = next((p for p in record["objects"] if p["name"] == body.name), None)
        if not pin or body.version != pin["version"]:
            raise Fault(409, "OBJECT_NOT_PINNED", "Object/version is not in the expected manifest")
        validate_bytes(pin, content)
        record["uploaded"][body.name] = body.contentBase64
        repo.put(db, record["id"], record)
        return public(record)

    return write(repo, request, actor, body.model_dump(), action)


@app.post("/v1/evidence/{evidence_id}/{operation}")
def progress(evidence_id: uuid.UUID, operation: str, body: Empty, request: Request, actor: Actor):
    if operation not in ("pin", "scan", "finalise"):
        raise Fault(404, "NOT_FOUND", "Unknown operation")
    if operation != "scan":
        require(actor, ("farmer", "staff"))
    authorised(evidence_id, actor, request.state.correlation, scan=operation == "scan")

    def action(db):
        record = repo.get(db, str(evidence_id))
        if operation == "pin":
            if record["state"] != "QUARANTINE":
                raise Fault(409, "INVALID_TRANSITION", "Only quarantine evidence can be pinned")
            if set(record["uploaded"]) != {p["name"] for p in record["objects"]}:
                raise Fault(409, "INCOMPLETE_MANIFEST", "All expected objects must be uploaded")
            record["manifestHash"] = hashlib.sha256(
                json.dumps(record["objects"], sort_keys=True).encode()
            ).hexdigest()
            record["state"] = "PINNED"
        elif operation == "scan":
            if record["state"] != "PINNED":
                raise Fault(409, "INVALID_TRANSITION", "Pin complete manifest before synthetic scan")
            record["scans"] = {
                name: ("REJECTED" if b"EICAR" in base64.b64decode(data).upper() else "CLEAN_SYNTHETIC")
                for name, data in record["uploaded"].items()
            }
        else:
            if record["state"] != "PINNED":
                raise Fault(409, "NOT_PINNED", "Evidence must be pinned first")
            for pin in record["objects"]:
                if record["scans"].get(pin["name"]) != "CLEAN_SYNTHETIC":
                    raise Fault(409, "SCAN_REQUIRED", "Every object needs a clean synthetic scan")
                validate_bytes(pin, base64.b64decode(record["uploaded"][pin["name"]]))
            record["state"] = "FINALISED"
        record["version"] += 1
        repo.put(db, record["id"], record)
        return public(record)

    return write(repo, request, actor, body.model_dump(), action)


@app.get("/v1/evidence/{evidence_id}/accepted")
def accepted(evidence_id: uuid.UUID, request: Request, actor: Actor):
    record = authorised(evidence_id, actor, request.state.correlation)
    if record["state"] != "FINALISED":
        raise Fault(409, "EVIDENCE_QUARANTINED", "Downstream use requires finalised evidence")
    if record.get("manifestHash") != hashlib.sha256(
        json.dumps(record["objects"], sort_keys=True).encode()
    ).hexdigest():
        raise Fault(409, "MANIFEST_CHANGED", "Manifest integrity check failed; escalate to pilot staff")
    for pin in record["objects"]:
        validate_bytes(pin, base64.b64decode(record["uploaded"][pin["name"]]))
    return public(record)


@app.get("/v1/evidence/{evidence_id}")
def status(evidence_id: uuid.UUID, request: Request, actor: Actor):
    return public(authorised(evidence_id, actor, request.state.correlation))
