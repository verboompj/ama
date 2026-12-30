# build-ml → coordinator — offered local pilot candidate

**Status:** implementation and local author checks complete. Pilot advisory mode.
Not independent acceptance, design release, deployment readiness or model promotion.
Decision/target owner: Paul Verboom, assignment `build-ml`, 30 December 2026.
Input base: `5e812c3af411f4488b5e6936eb04590bd9f6d4d4` plus the bounded user assignment
and methodology/skills listed in `RESULTS.md`. No separate architect release supplied.
Technical specialist model identity is not exposed by the host; no routing claim.

## Deliverables / final revision

| Artifact | Path |
|---|---|
| Versioned synthetic data and feature pipeline | `ml/data.py`, `ml/pipeline.py`, `ml/config.json` |
| Fitted final candidate (570,790 bytes) | `ml/artifacts/candidate-v2/candidate.joblib` |
| Freeze / model and partition hashes | `ml/artifacts/candidate-v2/candidate-freeze.json` |
| Data, split, taxonomy, order, code/environment, calibration manifests | `ml/artifacts/candidate-v2/manifests/` |
| Full per-class/cutoff/slice metrics and unreviewed synthetic errors | `ml/artifacts/candidate-v2/metrics.json`, `metrics.md` |
| Model limitations and non-use | `ml/model-card.md` |
| Offered versioned consumer contract | `contracts/scoring/crop-score.v1.schema.json`, `README.md` |
| Importable scorer / JSON stdin-or-file CLI | `ml/scoring/score.py` |
| Later CPU job / environment / upload exclusions | `ml/jobs/`, `ml/environment/conda.yml`, `ml/.amlignore` |
| Pinned dependencies and author tests | `ml/requirements.txt`, `ml/tests/test_pipeline.py` |
| Exact executed commands, exits, attempts, findings | `ml/RESULTS.md` |
| Replay instructions | `ml/README.md` |

Final training run: `synthetic-a5758f6de4bb9acb`; semantic model version
`crop-synthetic-gb-v1`. Model SHA-256:
`0aa86ca413f9fa95a9e31f5bbc2d54455b0ae64b21ff22e63b5940b236c4c6ee`.
The machine-readable run manifest identifies all numerical code and dependencies.
`candidate-v1` is untouched history from before an author-test fixture fix.
Revision 2 did **not** tune on test outcomes; numerical results and thresholds are
exactly equal to revision 1. It incorporates corrected test/default-path provenance.
Raw generated data remain in gitignored `ml/outputs/`; no real datasets were acquired.

## Observed results — synthetic domain only

Four test cutoffs (May/June/July/September): GB all-unit accuracy
**0.506944 / 0.708333 / 0.812500 / 0.722222**; abstention
**0.861111 / 0.826389 / 0.409722 / 0.437500**. No numerical accuracy floor was set.
These are not real-world crop accuracy or inspected Hungarian/Swedish evidence.

Final train, replay, pytest, CLI and pip consistency commands: exit **0**.
**20 tests passed**. Local replay: absolute tolerance **1e-10**, same model hash.
Published inventory integrity: **18/18** entries matched.
Preserved failures: bootstrap mirror metadata/TLS failures; initial pytest
collection failure (reserved fixture name). All details/versions are in `RESULTS.md`.

Stable loop usage (maximum five total each, retained across fixes/revisions):
- `build-ml-dependencies`: **3/5**, PASS, 2 remaining.
- `build-ml-author-local`: **3/5**, PASS, 2 remaining.
- `build-ml-evidence-integrity`: **1/5**, PASS, 4 remaining.

## Advisory gaps / next owners

1. **Coordinator/architect:** record the offered candidate, missing separate
   design/plan-release references and architecture meaning acceptance. No human
   operational approval is implied.
2. **Application engineer:** accept/reject the v1 consumer contract; enforce unit,
   geometry and feature-reference authorisation/lineage. The scorer performs no
   feature URI retrieval. Integration has not been independently exercised.
3. **Independent tester:** preserve the complete scoped bytes/hashes under the
   repository snapshot protocol; agree an independent evaluation protocol.
   Author-observed test metrics are not a still-blinded independent reserve.
   Do not use final-test outcomes for tuning.
4. **Future authorised operator:** verify Linux Conda/base-image digest,
   Sweden Central availability, compute/identity/cost and mounted outputs before
   submitting the command job. No Azure operations were authorised/executed.
5. **Data/domain owners:** real geospatial QA, real data/labels, transfer coverage,
   real OOD detection and operational harm costs remain absent. High early
   abstention, small retained samples and September degradation are explicit.
6. **Named human operational owners:** geospatial/data science, CAP operations,
   legal/compliance, data protection/AI risk, security/platform must approve any
   later operational release under the training procedure. No promotion here.

Writes were confined to `ml/**` and `contracts/scoring/**`. No commits/pushes,
application/case/infrastructure edits, cloud jobs, endpoints or external data.
**SQL unavailable:** coordinator must execute
`UPDATE todos SET status='done' WHERE id='build-ml'` using its session SQL tool.
