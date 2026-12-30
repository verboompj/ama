"""Foreground local launcher. --smoke runs a bounded HTTP journey then stops all children."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import uuid

import httpx

ROOT = Path(__file__).resolve().parent
SERVICES = ("case-api", "evidence-api", "scoring-adapter", "web-bff")


def smoke(urls):
    def call(service, path, method="GET", body=None, actor="farmer-1"):
        response = httpx.request(method, urls[service] + path, json=body, timeout=40,
                                 headers={"X-Pilot-Persona": actor,
                                          "Idempotency-Key": str(uuid.uuid4()),
                                          "X-Correlation-ID": "local-smoke-v1"})
        response.raise_for_status()
        return response.json()

    example = ROOT.parent / "ml/artifacts/candidate-v1/example-request.json"
    score = json.loads(example.read_text()) if example.exists() else {
        "analysisUnitId": "synthetic-smoke", "geometryVersion": "v1", "season": 2026,
        "asOfDate": "2026-10-01", "features": {},
    }
    c = call("web-bff", "/api/cases", "POST", {
        "analysisUnitId": "synthetic-smoke", "geometryVersion": score["geometryVersion"],
        "season": score["season"],
    })
    case_path = f"/api/cases/{c['id']}"
    data = b"Synthetic observation; not entitlement or independent validation"
    e = call("web-bff", "/api/evidence", "POST", {
        "caseId": c["id"], "objects": [{"name": "observation.txt", "version": "v1",
                                      "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}],
    })
    ep = f"/api/evidence/{e['id']}"
    call("web-bff", ep + "/objects", "PUT",
         {"name": "observation.txt", "version": "v1", "contentBase64": base64.b64encode(data).decode()})
    call("web-bff", ep + "/pin", "POST", {})
    call("evidence-api", f"/v1/evidence/{e['id']}/scan", "POST", {}, actor="scanner-1")
    call("web-bff", ep + "/finalise", "POST", {})
    c = call("web-bff", case_path + "/evidence", "POST",
             {"expectedVersion": c["version"], "evidenceId": e["id"]})
    c = call("web-bff", case_path + "/commands", "POST",
             {"expectedVersion": c["version"], "action": "submit", "reason": "Synthetic smoke"})
    score.update(analysisUnitId=c["analysisUnitId"], caseId=c["id"])
    prediction = call("web-bff", "/api/predictions", "POST", score, actor="staff-1")
    assert prediction["status"] in ("AVAILABLE", "UNKNOWN")
    c = call("web-bff", case_path + "/commands", "POST", {
        "expectedVersion": c["version"], "action": "approve", "reason": "Human smoke check",
        "controlsCompleted": True, "approvalReference": "synthetic-human-smoke-1",
    }, actor="staff-1")
    settled = call("web-bff", case_path + "/treasury/mock-reconcile", "POST", {
        "expectedVersion": c["version"], "transactionReference": "MOCK-smoke-1",
        "status": "SETTLED_MOCK",
    }, actor="staff-1")
    fallback = call("web-bff", "/v1/guidance", "POST",
                    {"caseId": c["id"], "question": "Synthetic next step?"})
    assert settled["payment"] == "SETTLED_MOCK"
    assert fallback["nextAction"] == "HUMAN_REVIEW"
    print(json.dumps({"localHttpSmoke": "PASS", "evidence": "FINALISED",
                      "payment": "SETTLED_MOCK", "scoring": prediction["status"],
                      "scoringReason": prediction["reason"],
                      "hostedAgent": fallback["status"]}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    processes = []
    ports = {}
    for service, default in zip(SERVICES, (8001, 8002, 8003, 8000)):
        if args.smoke:
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                ports[service] = sock.getsockname()[1]
        else:
            ports[service] = default
    urls = {name: f"http://127.0.0.1:{port}" for name, port in ports.items()}
    with tempfile.TemporaryDirectory(prefix="ama-smoke-") as temp:
        try:
            for service in SERVICES:
                env = {**os.environ, "PYTHONPATH": str(ROOT), "PILOT_MODE": "synthetic",
                       "DATA_DIR": str(Path(temp) / service) if args.smoke else str(ROOT / ".data" / service),
                       "CASE_API_URL": urls["case-api"], "EVIDENCE_API_URL": urls["evidence-api"],
                       "SCORING_API_URL": urls["scoring-adapter"]}
                processes.append(subprocess.Popen(
                    [sys.executable, "-m", "uvicorn", "app:app", "--app-dir", str(ROOT / service),
                     "--host", "127.0.0.1", "--port", str(ports[service]), "--no-access-log",
                     "--log-level", "warning"], env=env, cwd=ROOT.parent,
                ))
            for service in SERVICES:
                deadline = time.monotonic() + 20
                while True:
                    try:
                        if httpx.get(urls[service] + "/healthz", timeout=.5).status_code == 200:
                            break
                    except httpx.HTTPError:
                        pass
                    if time.monotonic() > deadline:
                        raise RuntimeError(f"{service} did not become ready")
                    time.sleep(.1)
            if args.smoke:
                smoke(urls)
            else:
                print("Synthetic pilot: http://127.0.0.1:8000 — Ctrl+C stops all four services.")
                while all(p.poll() is None for p in processes):
                    time.sleep(.5)
        except KeyboardInterrupt:
            pass
        finally:
            for process in processes:
                if process.poll() is None:
                    process.terminate()
            for process in processes:
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)


if __name__ == "__main__":
    main()
