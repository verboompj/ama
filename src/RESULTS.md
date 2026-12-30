# build-app — author results / handoff ledger

Scope: user-authorised synthetic pilot, advisory validation, 30 December 2026.
Input base commit: `5e812c3af411f4488b5e6936eb04590bd9f6d4d4`.
Working architecture: AKS-centred §§5/9, DA-2026-11-11-r2, business process;
user decisions in the build-app assignment override obsolete AKS agent hosting.
No independent acceptance, compliance-standard review, deployment or remote inference.
Model: host-selected model; actual provider/version not independently observable.

## Stable loop BUILD-APP-AUTHOR (maximum 5 total)

No existing build-app loop found in the repository ledger. This in-scope ledger
supplies counts to the coordinator; unrelated exhausted WP-001 loops are unchanged.

| Attempt | Scope / exact command | Result |
|---|---|---|
| 1 | `python -m venv "$env:TEMP/ama-build-app-venv"` then `& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" -m pip install -r src/requirements-dev.txt` | FAIL: host only has Python 3.14.11 ARM64; pydantic 2.11.4's core had no matching wheel; native build failed (MSVC linker unavailable). No tests ran. |
| 2 | Dependency install / pytest / pip check / kustomize / Docker probe; full commands below | PASS: dependency install, 25 author tests (3.70s, 421 upstream deprecation warnings), pip check; kustomize rendered 461 lines. BLOCKED: Docker daemon pipe missing, so no image builds. |
| 3 | ML runtime install / pytest / HTTP smoke / pip check / whitespace; full commands below | PASS: ML runtime install, 29 author tests (18.30s, 507 warnings), published ML consumer, pip check, whitespace. FAIL: actual four-process HTTP smoke reached scoring but BFF's 4s timeout expired during first numerical-runtime cold import (503). Processes stopped in finally. Fixed with explicit 30s scoring POST timeout (no retries); other BFF operations retain 4s. Duplicate BFF proxy OpenAPI operation warnings removed by keeping this pass-through out of generated service schemas. |
| 4 | Complete suite / actual HTTP journey / pip check / final template and contract checks; full commands below | PASS: **34 author tests**, no skips, 10.89s; **actual four-process HTTP smoke PASS**; pip check clean; kustomize 461 lines; whitespace clean; five-role export executed without any Azure call. 526 upstream deprecation warnings remain. |

Attempts consumed: **4/5**, remaining **1**. Stop on this valid local pass; no fifth
execution requested. Counts include the initial failed dependency setup and failed
HTTP smoke; neither was erased by the successful recheck.

## Exact reproducible commands / observed outputs

All commands ran from `C:\github\ama` with PowerShell; venv outside the repository.
Host Python 3.14.11 ARM64; pytest 8.3.5; kubectl v1.36.1 / kustomize v5.8.1.
`src/requirements-lock.txt` pins the captured runtime dependency set; optional
numerical dependencies match the ML writer's versions.

Attempt 1 commands are recorded verbatim above. Attempt 2:

```powershell
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" -m pip install --only-binary=:all: -r src/requirements-dev.txt
$env:PYTHONPATH="$PWD/src"
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" -m pytest src -q -p no:cacheprovider
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" -m pip check
kubectl kustomize deploy/apps | Measure-Object -Line
docker version --format '{{.Server.Version}}'
```

Attempt 3 installed the optional ML consumer dependencies once:

```powershell
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" -m pip install --only-binary=:all: -r src/scoring-adapter/requirements-ml.txt
```

The following exact validation commands were run once in attempt 3 and once in
attempt 4 after the fixes; the failed attempt 3 smoke is retained in the table:

```powershell
$env:PYTHONPATH="$PWD/src"
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" -m pytest src -q -p no:cacheprovider
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" src/run_local.py --smoke
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" -m pip check
git --no-pager diff --check -- src deploy/apps contracts/api
```

Additional attempt 4 packaging/configuration commands:

```powershell
kubectl kustomize deploy/apps | Measure-Object -Line
& "$env:TEMP/ama-build-app-venv/Scripts/python.exe" src/agent/definitions.py | ConvertFrom-Json | Select-Object -ExpandProperty configuration
Get-FileHash contracts/scoring/crop-score.v1.schema.json,ml/scoring/score.py,ml/artifacts/candidate-v1/candidate.joblib -Algorithm SHA256 | Format-List Path,Hash
```

Final HTTP smoke output (no mocked service transport; four local uvicorn children):

```json
{"localHttpSmoke":"PASS","evidence":"FINALISED","payment":"SETTLED_MOCK","scoring":"AVAILABLE","scoringReason":null,"hostedAgent":"FOUNDRY_UNAVAILABLE"}
```

The smoke sends farmer/staff operations through the BFF and scans through the
separate synthetic scanner persona. It exercises create, upload, complete pin,
scan, finalise, downstream acceptance, submit, local ML inference, human approval,
mock reconciliation and explicit hosted-agent escalation. All children were stopped
and reaped; disposable smoke stores were removed. Normal local runs are not left up.
Metadata logs showed `local-smoke-v1` propagated across BFF, case, evidence and
scoring calls. `pip check`: `No broken requirements found.`

Warnings: Starlette's deprecated AnyIO BlockingPortal alias and FastAPI's
`asyncio.iscoroutinefunction` use on Python 3.14. These are not test failures.
No independent dependency vulnerability scan or container image scan was run.
`git diff --check` does not inspect untracked files; all authored files are
uncommitted/untracked, so this is not a content/quality acceptance verdict.

## AI01–AI06 author assertions

| Check | Actual result / bounded evidence |
|---|---|
| AI01 | **PASS, author subset**: combined OpenAPI route/method and request-field coverage, case/error receipts, journal schema, atomic concurrent idempotency, conflicts, ML-owned published request/response validation and concrete `Scorer.score` consumer, missing/invalid/stale/abstained UNKNOWN handling. No independent full API certification. |
| AI02 | **PASS, author subset**: case/persona access, invalid/stale transitions, injected actor refusal, agent review-tool dispatch, no agent outcome/payment, human safeguards and mock-only treasury reconciliation. Personas deliberately have no real authentication. |
| AI03 | **PASS, author subset**: untrusted text cannot grant authority; expected-object/version/hash pinning, completeness, clean synthetic scan gating, immutable finalisation and corruption recheck; unsafe tool names/arguments denied. Scanner is not production malware scanning. |
| AI04 | **PASS, deterministic safety/configuration subset**: five versioned prompts/tool schemas, citation/escalation instructions, Global processing configuration rejected, unsafe tools refused. **NOT RUN**: real-model answer quality/groundedness or human-approved quality targets, because no remote inference is authorised. Empty-citation fallback is explicitly not a model answer. |
| AI05 | **PASS, author subset**: synthetic dependency timeout/quota/invalid JSON/denial, scoring exception/incompatibility/abstention, explicit Foundry-unavailable fallback, correlation/trace metadata; actual loopback HTTP smoke. Search integration is **NOT APPLICABLE** to this bounded no-retrieval slice (`none-pilot.v1`), not an observed successful Search service. |
| AI06 | **NOT RUN**: no Azure deployment, live identity/ingress/scoring/telemetry, paid models or hosted-agent evaluation. Local mock/smoke results do not supply this pass. |

These are author-side advisory results only. No compliance-standard validation or
compliance agent was used; no tester verdict or independent result was edited.

## Read-only ML input identities observed in attempts 3 and 4

| Input | SHA-256 |
|---|---|
| `contracts/scoring/crop-score.v1.schema.json` | `4b9f6537ce7758fbc29146ea02230272ba943151a2677d67ee35caec605b7ae7` |
| `ml/scoring/score.py` | `9b4ecddcbfcd0a383bbd17108fe791f9b34f6b4a4097b0fa728e7de489a80a35` |
| `ml/artifacts/candidate-v1/candidate.joblib` | `c4e507ba49c066f3c972ad5973066c9c9be5126354485c2fd92c404c3744d83f` |

Application consumer acceptance is offered for **this schema and synthetic
Scorer interface only**, not model quality, candidate promotion or real-data use.
ML source, taxonomy, feature definitions and thresholds were not edited.
The scorer's own freeze/hash check ran while loading its trusted local bundle.

## Artifacts / next owner

- Runtime: `src/{case-api,evidence-api,scoring-adapter,web-bff,agent,common}/`.
- Versioned interfaces: `contracts/api/pilot.v1.openapi.yaml`,
  `contracts/api/material-event.v1.schema.json`, `src/agent/definitions.py`.
- Packaging: five adjacent Dockerfiles and `deploy/apps/*.yaml` plus kustomization.
- Run/assumption guide: `src/README.md`; reproducible foreground/smoke launcher:
  `src/run_local.py`; inert manifest renderer: `src/render_manifests.py`.
- `src/CANDIDATE.sha256` identifies the authored candidate bytes for the coordinator.
  It is an author inventory, **not** an independent snapshot or preservation result.
  Lifecycle evidence (`RESULTS.md`) and the inventory itself are excluded from that
  input hash set. Next owner: coordinator → authorised snapshot producer/tester,
  if a frozen-candidate review is requested. Writers stop on handoff.

### Remaining advisory findings / assumptions

1. **BLOCKED**: Docker daemon unavailable (`dockerDesktopLinuxEngine` pipe missing).
   No Docker build, image scan, Python 3.12/Linux execution or AKS rollout observed.
   Operator owns later image/OS verification; base images use version tags, not digests.
2. **NOT RUN**: hosted Foundry orchestration, actual Entra/managed-identity
   integration, private tool routing and EU processing verification. Only inert
   versioned definitions are supplied; SDK-neutral manifest needs a separately
   authorised publisher/runtime binding. No silent AKS LLM runtime substitution.
3. Synthetic persona headers, scan fixtures, free-text approval references and
   inline feature lineage are **not** production security or legal evidence.
   The case workflow is fictional; treasury never transfers funds.
4. SQLite deliberately chooses low-volume persistence over HA/scalability. PVC/CSI,
   four-disk attachment capacity, backups/restores, policy interactions, actual
   foundation-node fit and rollback verification remain operator-owned.
5. Local native ML inference has no hard process cancellation deadline; BFF
   explicitly bounds its wait (30s scoring POST). A timed-out scoring request can
   finish server-side; retry only with its original key/body to obtain its receipt.
6. API and prompt evidence is author-owned, not independent review. Frozen
   preservation and any independent acceptance remain next-owner tasks.
7. Agent/model availability and real-model quality targets are not inferred from
   configuration. Search, notifications, appeals/reassessment UI, drones and
   payment scheduling are outside this deliberately small pilot slice.

No commits/pushes, Azure authentication/mutation, paid inference, data acquisition,
training, promotion, Bicep edits or workflow creation were performed by this writer.
Other concurrent writers' worktree changes were left untouched.

**Session SQL:** no session-SQL tool/connection is exposed in this environment.
`UPDATE todos SET status='done' WHERE id='build-app'` was therefore **not executed**.
Application task disposition offered to coordinator: **done**, with the advisory
findings above; no deployment/production readiness claim.
