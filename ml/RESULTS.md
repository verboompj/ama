# build-ml author evidence — pilot advisory

## Assignment / input acceptance

- Request: `build-ml`, Paul Verboom, 30 December 2026; synthetic M1 seasonal
  features, genuinely fitted CPU classifier, Sweden Central; local execution
  authorised. No accuracy floor, no real-world accuracy claim.
- Exclusive writes: `ml/**`, `contracts/scoring/**`. No commit/push, datasets,
  authenticated Azure access, mutation, deployment or independent verdict.
- Methodological inputs: `AGENTS.md`; `docs/delivery/README.md`; repository skills
  `ama-context`, `ama-ml-lifecycle`, `ama-handoff`; crop training procedure and
  public-data prototype plan; `delivery/ai-ml-checks.md` ML01–ML08; release,
  handoff and advisory-mode operating contracts.
- Base revision: `5e812c3af411f4488b5e6936eb04590bd9f6d4d4`.
  Existing unrelated modifications were left untouched.
- The bounded user assignment is accepted as local pilot authoring authority.
  Separate architect release/actual-plan references and non-author reviews were
  not supplied: recorded advisory gaps, not invented approvals.
- Higher-tier technical specialist task; actual runtime model identity is not
  exposed by the tool host, so no claimed model-routing verification.

## Stable attempt ledger (maximum 5 total, no reset)

| Loop | Attempt | Scope | Result |
|---|---:|---|---|
| build-ml-dependencies | 1 | external venv + pinned packages, configured mirror | FAIL: mirror PEP 658 NumPy metadata HTTP 404; venv creation succeeded |
| build-ml-dependencies | 2 | same packages, direct PyPI | FAIL: TLS handshake to files.pythonhosted.org; no TLS verification bypass |
| build-ml-dependencies | 3 | mirror binary wheels, legacy resolver to skip broken metadata | PASS: all requested packages installed |
| build-ml-author-local | 1 | end-to-end train/freeze/report, unchanged replay, pytest, scoring CLI | FAIL overall: train/replay/CLI/pip check passed; pytest collection exit 2, reserved fixture name `request` |
| build-ml-author-local | 2 | corrected author tests against unchanged frozen candidate; no model/feature/calibration/threshold change | pytest PASS, 20 tests, exit 0; inspection found replay run-ID includes the now-corrected test-file hash |
| build-ml-author-local | 3 | publish final candidate-v2 with current test/default-path source hashes, repeat identical modeling, full replay/tests/CLI | PASS: train/replay/pytest/CLI/pip check all exit 0; 20 tests passed |
| build-ml-evidence-integrity | 1 | verify published bytes against generation inventory (raw data resolved in ignored run directory); extract final evidence hashes | PASS: all 18 inventory entries matched; exit 0 |

Dependency attempts used 3/5; author loop used 3/5; evidence-integrity used 1/5.
This is author evidence, not a compliance-standard or
independent acceptance review.

## Environment/bootstrap commands

Working directory `C:\github\ama`, Windows ARM64, Python 3.14.11. External venv:
`C:\Users\paverboo\AppData\Local\Temp\ama-ml-venv`.

```powershell
python --version
py -0p
python -m pip --version
git rev-parse HEAD
python -m venv C:\Users\paverboo\AppData\Local\Temp\ama-ml-venv
```

These probes/venv creation returned exit 0. Bootstrap install commands (each
prefixed by `& C:\Users\paverboo\AppData\Local\Temp\ama-ml-venv\Scripts\python.exe`):

```text
-m pip install --only-binary=:all: numpy==2.4.0 scipy==1.17.0 scikit-learn==1.8.0 joblib==1.5.3 threadpoolctl==3.6.0 pytest==9.0.2 jsonschema==4.26.0 PyYAML==6.0.3
-m pip install --index-url https://pypi.org/simple --only-binary=:all: numpy==2.4.0 scipy==1.17.0 scikit-learn==1.8.0 joblib==1.5.3 threadpoolctl==3.6.0 pytest==9.0.2 jsonschema==4.26.0 PyYAML==6.0.3
-m pip install --use-deprecated=legacy-resolver --only-binary=:all: numpy==2.4.0 scipy==1.17.0 scikit-learn==1.8.0 joblib==1.5.3 threadpoolctl==3.6.0 pytest==9.0.2 jsonschema==4.26.0 PyYAML==6.0.3
```

Exit codes respectively **1, 1, 0**. Runtime pip version 26.3.
Resolved transitive packages are pinned in requirements/environment; full freeze
will be in the candidate bundle. No source was sent to a public query service;
only generic Azure ML YAML documentation was consulted.

## Exact local execution commands / exit codes

All commands below ran from `C:\github\ama` with
`C:\Users\paverboo\AppData\Local\Temp\ama-ml-venv\Scripts\python.exe`.
No stdout redirection was used.

| Attempt | Arguments after Python executable | Exit / observed result |
|---|---|---|
| 1 | `-m ml.pipeline --output ml/outputs/run-v1 --publish ml/artifacts/candidate-v1` | 0; fitted, frozen, author-evaluated; 570,790-byte model |
| 1 | `-m ml.pipeline --output ml/outputs/replay-v1 --compare ml/artifacts/candidate-v1/metrics.json` | 0; all metrics replay PASS at absolute tolerance `1e-10`; identical model SHA-256 |
| 1 | `-m pytest ml/tests -q` | 2; collection failed: `request` is a reserved pytest fixture name |
| 1 | `-m ml.scoring.score --artifacts ml/artifacts/candidate-v1 --request ml/artifacts/candidate-v1/example-request.json` | 0; valid non-abstained OTHER response |
| 1 | `-m pip check` | 0; no broken requirements |
| 1 | `-m pip freeze` | 0; versions captured in bundle |
| 2 | `-m pytest ml/tests -q` | 0; 20 passed in 7.87s |
| 3 | `-m ml.pipeline --output ml/outputs/run-v2 --publish ml/artifacts/candidate-v2` | 0; final source-aligned revision, identical modeling and decisions |
| 3 | `-m ml.pipeline --output ml/outputs/replay-v2 --compare ml/artifacts/candidate-v2/metrics.json` | 0; all metrics replay PASS at absolute tolerance `1e-10`; identical model SHA-256 |
| 3 | `-m pytest ml/tests -q` | 0; **20 passed in 8.21s** |
| 3 | `-m ml.scoring.score --artifacts ml/artifacts/candidate-v2 --request ml/artifacts/candidate-v2/example-request.json` | 0; valid OTHER score, probability 0.9757658707323554, inference performed |
| 3 | `-m pip check` | 0; no broken requirements |

Attempt 2 fixed author-test scaffolding only. The first bundle's run ID includes
the original test hash, so replay after that fix would change its provenance.
It remains preserved untouched as history. Attempt 3 publishes a **new revision**,
not an overwritten freeze. Only the test fixture/assertion and scorer's default
artifact directory changed; generator, predictors, fitting code, configuration,
models' numerical parameters, calibration and thresholds were not tuned.
The numerical metric structures of revisions 1 and 2 compare **exactly equal**
after excluding their different `trainingRunId` provenance fields. No test result
was used to select a candidate or change a quality threshold.

The author test scope covers seeded determinism; all-cutoff acquisition/availability
prefix replay; forbidden predictors; holding/spatial/geometry integrity; fitted
estimators; frozen test/decision/model hashes; schema validation; repeatable scoring;
unsupported date/season/geometry; insufficient data; low quality; low confidence;
opaque reference resolution/hash mismatch; feature-version/availability mismatch;
NaN/target-field rejection; calibration normalization; replay tolerance and YAML/pin
consistency. These are adjacent **author** checks, not independent test verdicts.

## Final candidate and measured synthetic-domain results

- **Final offered bundle:** `ml/artifacts/candidate-v2/` (1,884,016 bytes total).
- Model version: `crop-synthetic-gb-v1`; training run:
  `synthetic-a5758f6de4bb9acb`.
- Model SHA-256:
  `0aa86ca413f9fa95a9e31f5bbc2d54455b0ae64b21ff22e63b5940b236c4c6ee`.
- `metrics.json` SHA-256:
  `236659c9a022133452a6ae26097d948681893225336aa4400beac2c15363c3dc`.
- Split manifest SHA-256:
  `2d296953ad0ad41e1e436a92a1d418ffb75c7652cbbed648d6dd2d4d44c2f030`.
- Calibration manifest SHA-256:
  `136cb08df7f959e342ae3cdd1284ae331c124403544a7fcf9d540a5ba64e93a9`.
- Contract SHA-256:
  `4b9f6537ce7758fbc29146ea02230272ba943151a2677d67ee35caec605b7ae7`.
- Final author-test source SHA-256:
  `77461b3dff72e544bd4f3ae245fb3ef75a0c93e851344a0043cf0710a0549154`.

180 generated holdings / 720 analysis units / 18,000 observations / four cutoffs.
108 train holdings (432 units), 36 validation (144), 36 test (144). Calibration
and threshold selection use 18 validation holdings (72 units) each, disjoint.
No low-quality units were silently excluded from the metric denominator.

**No real-world crop accuracy is claimed.** All rows below refer to 144
synthetic test units per cutoff. Accuracy/F1 are over **all units**, before
abstention; retained accuracy is over the separately shown retained count.
Probabilistic calibration does not change the top predicted class.

| Cutoff | Majority accuracy | Logistic accuracy | GB accuracy | Macro-F1 | Abstention | Retained n | Retained accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2025-05-31 | 0.131944 | 0.506944 | 0.506944 | 0.505920 | 0.861111 | 20 | 0.700000 |
| 2025-06-30 | 0.131944 | 0.694444 | 0.708333 | 0.701896 | 0.826389 | 25 | 0.960000 |
| 2025-07-31 | 0.131944 | 0.791667 | 0.812500 | 0.804727 | 0.409722 | 85 | 0.941176 |
| 2025-09-30 | 0.131944 | 0.694444 | 0.722222 | 0.695887 | 0.437500 | 81 | 0.839506 |

| Cutoff | Selected temperature | Selected threshold | Test multiclass Brier | Test ECE (10 bins) | Insufficient / low-confidence / low-quality |
|---|---:|---:|---:|---:|---|
| May 31 | 1.60 | 0.80 | 0.615752 | 0.122514 | 30 / 94 / 0 |
| June 30 | 1.25 | 0.90 | 0.383280 | 0.036736 | 28 / 91 / 0 |
| July 31 | 1.25 | 0.80 | 0.303738 | 0.077469 | 26 / 33 / 0 |
| September 30 | 1.25 | 0.70 | 0.391829 | 0.098482 | 21 / 36 / 6 |

September is worse than July on this synthetic test set; later availability does
not automatically improve this feature/model family. Early-season retained
coverage is low. These honest results require no corrective test-driven tuning
because the approved target has **no numerical accuracy floor**.

Full per-class precision/recall/F1, confusion matrices, log loss, calibration bins,
Brier/ECE, top-2, errors, per-cutoff/slice/partition denominators are in
`artifacts/candidate-v2/metrics.json`. The companion Markdown is the concise summary.
Slice dimensions: crop, size, stress, coverage, boundary, confidence, region,
season and label source. Validation metrics are selection-biased, not acceptance.
The repeated test reports are deterministic author replay, not an untouched
blinded independent reserve or an independent acceptance verdict.

## Reproducibility / evidence integrity

Exact dependency versions:
Python **3.14.11**, pip **26.3**; numpy **2.4.0**, scipy **1.17.0**,
scikit-learn **1.8.0**, joblib **1.5.3**, threadpoolctl **3.6.0**,
pytest **9.0.2**, jsonschema **4.26.0**, PyYAML **6.0.3**.
All transitive versions are in `requirements.txt`, `environment/conda.yml` and the
bundle's `requirements-freeze.txt`. One native thread, seed **4701**.
The tolerance `1e-10` is a local engineering replay assumption, not a crop-quality
or operational acceptance threshold agreed on behalf of domain owners.

The final `manifests/run.json` pins exact training/scoring/test code, configuration,
requirements and environment hashes. `candidate-freeze.json` predates test
prediction and pins the model, decisions and frozen partition.
`artifact-inventory.json` hashes all generated files except itself. Its `data/*`
entries intentionally refer to the ignored `ml/outputs/run-v2/data/` files, **not**
raw data inside the small published bundle. Published inventory verification:
18/18 entries matched; model replay produced the identical SHA-256.

The integrity/extraction command was the following PowerShell here-string piped
to the external venv Python (exit **0**; no output file redirection):

```powershell
@'
from pathlib import Path
from ml.common import file_hash, read_json, digest
from ml.pipeline import compare_metrics
p=Path('ml/artifacts/candidate-v2')
inventory=read_json(p/'artifact-inventory.json')
count=0
for rel, expected in inventory['files'].items():
    actual=(Path('ml/outputs/run-v2')/rel) if rel.startswith('data/') else p/rel
    assert file_hash(actual)==expected, rel
    count+=1
print('INTEGRITY PASS:', count, 'inventory entries, including ignored raw data')
a=read_json('ml/artifacts/candidate-v1/metrics.json'); b=read_json(p/'metrics.json')
a.pop('trainingRunId'); b.pop('trainingRunId')
compare_metrics(a,b,0)
print('REVISION COMPARISON: identical metrics (absolute difference 0); only run provenance changed')
for rel in ['candidate.joblib','candidate-freeze.json','metrics.json','manifests/split.json','manifests/calibration.json','manifests/run.json','crop-score.v1.schema.json','artifact-inventory.json']:
    print(rel, file_hash(p/rel), (p/rel).stat().st_size)
print('TEST SOURCE',file_hash('ml/tests/test_pipeline.py'))
cal=read_json(p/'manifests/calibration.json')
for cutoff,d in cal['decisions'].items():
    m=b['cutoffs'][cutoff]['test']['models']
    c=m['calibratedCandidate']
    print(cutoff, 'temperature=',d['temperature'],'threshold=',d['threshold'],'majority=',m['majority']['accuracy'],'brier=',c['multiclassBrier'],'ece=',c['ece10'],'counts=',b['cutoffs'][cutoff]['test']['reasonCounts'])
print('BUNDLE TOTAL BYTES',sum(f.stat().st_size for f in p.rglob('*') if f.is_file()))
'@ | & C:\Users\paverboo\AppData\Local\Temp\ama-ml-venv\Scripts\python.exe -
```

This is local author integrity checking, not protected snapshot preservation or
an independent release signature. `RESULTS.md`, the handoff and explanatory
Markdown are outside the frozen training-input hash set.

## ML01–ML08 scope and advisory findings

| Check | Local author evidence / honest status | Outstanding owner/action |
|---|---|---|
| ML01 | PASS scoped synthetic generator/geometry/taxonomy/lineage manifests, hashes, no third-party records | Real Copernicus/CLMS acquisition/licence/product QA NOT RUN, outside authorisation |
| ML02 | PASS holding/spatial/duplicate/geometry and cutoff grouping checks | Out-of-time/out-of-region NOT RUN; missing real coverage is a limitation, not passed |
| ML03 | PASS four-cutoff prefix mutation/replay and predictor deny-list checks | Numeric-feature ancestry still requires trusted producer; schema cannot prove it |
| ML04 | PASS author freeze/isolation assertions; no test-driven tuning | Independent evaluation/acceptance NOT RUN; tester to agree protocol, not treat this exposed author set as a blinded reserve |
| ML05 | PASS scoped engineering target: fitted baseline/GB, metrics, calibration and abstention reported | No real-data quality claim or floor; high early abstention and September degradation remain visible |
| ML06 | PASS local author replay at `1e-10`, same model hash | Independent replay and Linux/Azure execution NOT RUN |
| ML07 | PASS author schema/CLI/inventory checks, card and consumer guidance published | App engineer contract acceptance, architect meaning acceptance, protected snapshot/promotion/rollback review pending |
| ML08 | NOT RUN | No registration, remote job, endpoint, deployment, promotion, operational monitoring or human operational release approval |

Advisory gaps do not block this synthetic pilot delivery; none are relabelled as
an independent pass. No compliance agent or compliance-standard validation used.
The architect's separate scoped design/plan release was not provided. The local
assignment does not replace operational approvals by geospatial/data science,
CAP operations, legal/compliance, data protection/AI risk and security/platform.

Azure YAML/Conda were inspected by local author tests only, not submitted. Image
digest, Linux dependency resolution, actual CPU-cluster resource geography/cost,
identity, mounts and remote replay remain NOT RUN. The uploaded code-root adapter
`ml/run.py` is authored but its Azure-isolated execution remains NOT RUN.
The job uploads only `ml/`; attach the published scoring contract to a retrieved
Azure bundle before using it as a complete consumer package.

No datasets were downloaded, no cloud jobs or authenticated `az` commands ran,
no model was registered/promoted/deployed, and nothing was committed or pushed.
Other agents' untracked work appeared during execution and was not edited.

## Handoff / session bookkeeping

Offered to the coordinator: final revision `candidate-v2`, paths and next owners in
`ml/HANDOFF.md`. Current local author task is complete; no independent/operational
release is claimed. **Session SQL tooling was unavailable**: the requested
`UPDATE todos SET status='done' WHERE id='build-ml'` was **not executed**.
