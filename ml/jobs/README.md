# Later Azure ML CPU command job — authored, NOT submitted

`generate-and-train.yml` uses a single existing `cpu-cluster` target (the overridable
`compute` field), no GPU, one node, 30 minute timeout. No cluster is created by this
specification. The script writes into `outputs.artifacts/run` on the `rw_mount`
output folder. There are no remote data inputs. Seeds/configuration live in
`ml/config.json`; runtime/dependency versions and code hashes are captured in outputs.
`code: ..` is relative to this YAML and uploads **only `ml/`**; `.amlignore`
excludes generated runs and local candidates. `run.py` preserves local imports.

The script has the same behaviour locally:

```powershell
python ml/run.py --output ml/outputs/aml-layout-check
```

An authorised operator may later override the compute field to an approved CPU
cluster. Compute is a top-level command-job field, not a string command input.
Do not submit merely because this file exists: workspace/identity, Sweden Central
resource availability, permissions, cost and job execution need separate approval.
No authenticated `az` commands were run for this assignment.

The pinned base-image tag, Linux Conda resolution, remote schema acceptance,
output mount behaviour and cross-architecture numerical replay are **NOT RUN**.
The image is version-tagged, not digest-locked; the operator must verify/pin its
resolved digest and environment asset before operational use. The venv-tested
host is Windows ARM64; the job is intended for Linux CPU. Platform libraries and
container OS packages are not fully lockfile-pinned by the pip pins alone.

The published scoring JSON Schema lives outside the uploaded `ml/` code root in
`contracts/scoring/`. Local publication includes it in the candidate directory.
For an Azure-produced scoring bundle, copy that versioned contract alongside
`candidate.joblib` after retrieval, and verify its version/hash with the consumer;
do not infer the remote job published a contract it could not access. Raw synthetic
datasets are generated under the output `data/` directory, not registered assets.

References consulted (public technical documentation only):
- [Command-job YAML](https://learn.microsoft.com/azure/machine-learning/reference-yaml-job-command)
- [Command component/environment examples](https://learn.microsoft.com/azure/machine-learning/how-to-create-component-pipeline-python)
- [Read/write outputs and modes](https://learn.microsoft.com/azure/machine-learning/how-to-read-write-data-v2)
