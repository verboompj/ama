# Field & File — deliberately small synthetic pilot

**Not production, national eID, CAP eligibility software, real treasury integration,
malware certification or an operational Foundry deployment.** Authorised by Paul
Verboom in assignment `build-app`, 30 December 2026; advisory validation mode.
Only `src/**`, `contracts/api/**`, `deploy/apps/**` are application-owned.
No Azure resources, pipelines or ML models are created by this application.

## What runs

| Component | Local port | Responsibility / durable state |
|---|---:|---|
| `case-api` | 8001 | Synthetic claim, versioned commands, evidence references, human outcome, mock reconciliation / `cases.sqlite` |
| `case-api/rules.py` | within API | Separate deterministic `synthetic-workflow.v1` policy; no invented CAP thresholds |
| `evidence-api` | 8002 | Immutable expected objects → quarantine → pinned complete manifest → synthetic scanner → finalisation / `evidence.sqlite` |
| `scoring-adapter` | 8003 | ML-owned schema/`Scorer.score` consumer, prediction-only store / `predictions.sqlite` |
| `web-bff` | 8000 | Same-origin farmer/staff UI, fixed backend proxy, explicit hosted-agent fallback / `conversations.sqlite` |
| `agent` | **not AKS** | Five versioned logical Foundry role definitions and typed narrow tool dispatcher; export only |

### Persistence decision

Separate SQLite **files**, not one shared case/prediction/conversation database.
`common/runtime.py::Repository` is the replaceable persistence interface. Each
service owns a separate PVC on the existing AKS disk CSI driver. Evidence bytes
are base64 in its own SQLite file for this text-only slice (8 objects, 64 KiB each).
No extra Azure service is required. Transactions atomically persist material
changes, idempotency receipts and journal entries before acknowledging success.
Correlation and UTC journal timestamps survive restarts. Session deletion cannot
delete a case. No session-deletion API is exposed in this slice.

**One replica, Recreate strategy, one worker per service.** No HPA, shared-disk SQLite,
HA, queue/outbox delivery, migration framework or tamper-resistant ledger is claimed.
AKS default disk CSI/storage class `managed-csi` is assumed available; four 1 GiB
claims may be billed at the provider's minimum disk size. Back up through SQLite's
online backup API or stop the writer before copying; do not copy a live DB alone.
Recovery, retention, disk attachment limits and restore tests remain operator work.
Do not delete PVCs for an application rollback. Idempotency receipts have no expiry
in this deliberately low-volume pilot.

## Run locally (PowerShell, repository root)

Python **3.12** is the container target; local author results use the only installed
runtime, Python **3.14.11 ARM64**. Direct and transitive runtime pins are provided.

```powershell
python -m venv "$env:TEMP/ama-build-app-venv"
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" -m pip install --only-binary=:all: -r src/requirements-dev.txt
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" -m pip install --only-binary=:all: -r src/scoring-adapter/requirements-ml.txt
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" -m pytest src -q -p no:cacheprovider
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" src/run_local.py --smoke
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" src/run_local.py
```

The last command stays in the foreground on loopback; visit `http://127.0.0.1:8000`
manually. Ctrl+C terminates all four child processes. Normal runs preserve synthetic
state under ignored `src/.data/<service>/`; smoke uses disposable outside-repo stores,
ephemeral ports and always terminates its children. No browser is opened automatically.
Each direct service exposes `/docs` and `/openapi.json`; published cross-service
contracts are in [`../contracts/api`](../contracts/api).

### Personas, not authentication

The backend only accepts the header `X-Pilot-Persona` with these fixed values.
No request body, retrieved passage, prompt or upload can set a role.

| Persona | Deterministic authority |
|---|---|
| `farmer-1`, `farmer-2` | Create/submit/read **own** synthetic cases, upload/finalise own evidence, request review |
| `staff-1` | Read all synthetic pilot cases, confirm controls, human approve/adverse outcome, mock reconcile |
| `agent-decision` | Explicit synthetic service mandate: read pilot cases/accepted evidence, request review, request ML score; **no outcome/payment authority** |
| `scanner-1` | Synthetic scan operation only, across pilot evidence; no case reading/outcomes |

Anyone with network access can deliberately select a demo persona. **This is not a
security boundary for real users or data.** Never expose the pilot publicly. The
user explicitly deferred real national eID, workforce and service-token validation.
Workload-identity annotations do not authenticate incoming HTTP requests.
`PILOT_MODE` other than `synthetic` refuses persona access. Synthetic-content
labelling is a usage restriction, not a PII detector; operators must not enter real data.

### Farmer → staff walkthrough

1. Select `farmer-1`, create a synthetic claim and retain its receipt ID.
2. Optional: upload a synthetic text observation; UI hashes bytes with SHA-256,
   uploads the expected object version and pins the complete manifest.
3. Use a separate scanner fixture operation (not a real anti-malware engine).
   From a second terminal, with the evidence receipt substituted:

   ```text
   curl.exe -X POST http://127.0.0.1:8002/v1/evidence/EVIDENCE_RECEIPT/scan -H "X-Pilot-Persona: scanner-1" -H "Idempotency-Key: synthetic-scan-1" -H "Content-Type: application/json" --data "{}"
   ```

4. Finalise/attach the evidence in the UI, then submit. Incomplete, changed,
   mismatched or unclean objects remain quarantined. `EICAR` in synthetic text
   exercises rejection; all other accepted text is labelled `CLEAN_SYNTHETIC`,
   **not** certified malware-free. Raw content is not returned downstream.
5. Select `staff-1`, load that case, review/request review and optionally score.
   The simple UI uses a deliberately unsupported 2026 request / empty features:
   it demonstrates an honest UNKNOWN, not a fabricated crop result.
6. Tick synthetic control confirmation and provide a human approval reference.
   API adverse outcomes additionally require notice, response-review and appeal
   references. These strings are synthetic records, not proof of legal due process.
7. Mock reconcile only after human approval: result is `SETTLED_MOCK`, never an
   actual payment. Conflicting/duplicate transactions cannot create a second result.

Farmer evidence is optional; crop results never establish entitlement or cancel an
independent sample. State changes use optimistic `expectedVersion`; stale commands
return 409. Each mutation requires `Idempotency-Key`; preserve it and the exact body
on retry. No automatic retry of dependency failures or unsafe calls.

## ML consumer boundary

Read-only inputs: `contracts/scoring/crop-score.v1.schema.json` and
`ml/scoring/score.py`. The concrete adapter invokes
`Scorer(artifact_dir, schema_path).score(request)`, caches that engine and validates
the published request and response definitions including dates and scope echoes.
No taxonomy, feature, calibration or confidence threshold is app-owned.

The ML pilot currently supports **season 2025**, geometry `synthetic-grid-v1`,
and its own published cutoff list—not arbitrary 2026 observations.
`run_local.py --smoke` uses the ML owner's published example with a synthetic case.
The scorer neither resolves arbitrary feature URLs nor opens claimant files.
Application scoring requires staff or the fixed synthetic agent mandate.
Inline feature lineage cannot be proven by this pilot, and inference is
non-authoritative. The UI intentionally shows UNKNOWN for its empty feature input.

`ML_SCORER_PATH`, `ML_SCHEMA_PATH`, `ML_ARTIFACT_DIR` are **trusted operator
configuration**, never API/tool arguments. Missing source/model/dependencies,
malformed schema/result, scope mismatch, stale geometry/as-of and ML abstention
produce explicit UNKNOWN/reason plus human review. Model hashes and provenance
remain in the prediction store, not case decisions. Local inference does not
train/promote or contact an Azure endpoint. A CPU-bound scorer runs in the request
worker; no hard process deadline is implemented for a hung native inference call.

## Foundry definitions, not a local agent runtime

`agent/definitions.py` exports `pilot-agent.v1`: Farmer Guidance, Parcel Monitoring,
Decision Support (the baseline Discrepancy Resolution role), Inspection Prioritisation
and Audit Evidence. `agent/tools.py` is a narrow schema-validating dispatcher:
case/rule reads, finalised-evidence reads, existing ML result reads and review requests.
Represented persona/mandate and idempotency key come from the trusted caller, not
model arguments. Deterministic backend controls, not prompts, grant authority.
No generic URL/SQL/shell, outcome or payment tool exists.

```powershell
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" src/agent/definitions.py
```

The exported manifest is SDK-neutral (tool descriptors use the function envelope);
it is **not** an already registered agent or a full hosted workflow image.
Configuration reads `FOUNDRY_PROJECT_ENDPOINT`, `FOUNDRY_MODEL_DEPLOYMENT`,
`AZURE_REGION=swedencentral`, `FOUNDRY_PROCESSING=Regional|EUDataZone`.
Global is refused. No API key, Azure credential acquisition, SDK network call or
remote model call is implemented. A later authorised publisher must map to the
selected Foundry hosting API and use Entra managed identity, pinned agent/model
versions and verified private tool reachability. There is deliberately **no**
AKS-hosted reasoning fallback.

The BFF always returns `FOUNDRY_UNAVAILABLE`, empty citations and human escalation.
Conversation storage records ownership/status, not claimant questions. Retrieval
index is `none-pilot.v1`; Search is not integrated. No answer-quality, hosted
orchestration, identity or processing-geography verification is claimed.

## Packaging / private AKS

Five Dockerfiles are adjacent to the four services and definition exporter. Build
from repository root, for example:

```text
docker build -f src/case-api/Dockerfile -t ama/case-api:pilot-v1 .
docker build -f src/evidence-api/Dockerfile -t ama/evidence-api:pilot-v1 .
docker build -f src/scoring-adapter/Dockerfile -t ama/scoring-adapter:pilot-v1 .
docker build -f src/web-bff/Dockerfile -t ama/web-bff:pilot-v1 .
docker build -f src/agent/Dockerfile -t ama/agent-definitions:pilot-v1 .
```

The scoring Dockerfile final `with-ml` stage includes the trusted ML-owned
`candidate-v1` artifact and pinned numerical runtime; `--target runtime` builds an
UNKNOWN-only image with no model. Rebuild an explicitly reviewed image to change
the model; do not replace a pickle bundle from an upload. Base images use a pinned
version tag, not a verified immutable digest. Image builds/scans remain unverified
when Docker is unavailable.

[`deploy/apps`](../deploy/apps) contains namespace, network policy, four service
accounts, deployments, ClusterIP services and distinct PVCs. No public ingress,
NodePort, LoadBalancer, Azure resource or agent-runtime deployment is created.
Four application requests total **200m CPU / 384 MiB**, limits 1200m / 1024 MiB,
on the user pool only; actual fitting beside foundation components is unmeasured.
Non-root, restricted pod security, read-only root, dropped capabilities, health
probes and Recreate rollouts are specified. The default deny policy allows only
namespace-internal service calls and kube-system DNS; no external model egress.

Local-only template preparation:

```text
kubectl kustomize deploy/apps
python src/render_manifests.py
```

Set `ACR_LOGIN_SERVER`, `APP_TAG`, `CASE_CLIENT_ID`, `EVIDENCE_CLIENT_ID`,
`SCORING_CLIENT_ID`, `BFF_CLIENT_ID`, `FOUNDRY_PROJECT_ENDPOINT`,
`FOUNDRY_MODEL_DEPLOYMENT` first. The last two may be empty in this offline pilot;
client IDs must be UUIDs. The renderer prints all 19 parameter-substituted YAML
documents to stdout and refuses missing/unsafe values. It neither writes files nor
deploys. `kubectl kustomize` retains placeholders for an envsubst-style operator step.

**Later, separately authorised operator only:** publish images into the private ACR,
configure per-service workload-identity federation/RBAC, review rendered manifests
and preserve as `rendered.yaml`. For a private API, the documented operation is:

```text
az aks command invoke --resource-group <approved-rg> --name <approved-cluster> --command "kubectl apply -f rendered.yaml" --file rendered.yaml
```

This command is guidance, **not executed or authorised here**. Run-command permission,
private image pulls/DNS, disk CSI, identity webhook and network readiness remain
platform prerequisites. It does not tunnel the web portal: a connected private
workstation can later use `kubectl -n ama-pilot port-forward service/web-bff 8000:8000`.
No public fallback or private ILB is supplied. No real-data use before replacing
demo identity, scanner and synthetic workflow and independently reviewing them.

## Checks and limitations

See [`RESULTS.md`](RESULTS.md) for exact executed commands, outcomes, attempt counts,
AI01–AI06 mapping and handoff. Adjacent tests are **author checks**, not independent
acceptance. The launcher smoke exercises actual loopback HTTP across all four
processes, not Azure. Dependency timeouts and invalid results fail explicitly;
request IDs propagate through BFF/services and durable journal. BFF timeouts are
1s connect / 4s operation, except local scoring POST has a 30s cold-import budget.
Operational
telemetry is metadata-only; no claimant text or raw reasoning is logged.

Public technical references consulted 30 December 2026:
- [Foundry agent runtime components](https://learn.microsoft.com/azure/foundry/agents/concepts/runtime-components)
- [Foundry function tools / model router examples](https://learn.microsoft.com/azure/foundry/openai/how-to/model-router-agents)
- [AKS workload identity service accounts](https://learn.microsoft.com/azure/aks/workload-identity-deploy-cluster)
- [Private AKS run command](https://learn.microsoft.com/azure/aks/access-private-cluster)
