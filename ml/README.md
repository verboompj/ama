# Synthetic crop-classifier pilot (M1)

**Synthetic-domain only; non-authoritative.** No external datasets or Azure calls.
Python 3.14.11; pinned packages in `requirements.txt`. Run from repository root.
Use a venv **outside** the repository:

```powershell
python -m venv "$env:TEMP\ama-ml-venv"
& "$env:TEMP\ama-ml-venv\Scripts\python.exe" -m pip install -r ml/requirements.txt
& "$env:TEMP\ama-ml-venv\Scripts\python.exe" -m ml.pipeline --output ml/outputs/run-v2 --publish ml/artifacts/candidate-v2
& "$env:TEMP\ama-ml-venv\Scripts\python.exe" -m ml.pipeline --output ml/outputs/replay-v2 --compare ml/artifacts/candidate-v2/metrics.json
& "$env:TEMP\ama-ml-venv\Scripts\python.exe" -m pytest ml/tests -q
& "$env:TEMP\ama-ml-venv\Scripts\python.exe" -m ml.scoring.score --artifacts ml/artifacts/candidate-v2 --request ml/artifacts/candidate-v2/example-request.json
```

The commands above are the initial build sequence, already executed in this
workspace. Runs require new empty directories. Never overwrite the frozen candidate.
To reproduce the delivered candidate now, use a fresh output name, for example:

```powershell
& "$env:TEMP\ama-ml-venv\Scripts\python.exe" -m ml.pipeline --output ml/outputs/my-replay-001 --compare ml/artifacts/candidate-v2/metrics.json
```

For another published build, use a **new** versioned publish directory, then pass
that path to the scorer. `candidate-v2` is the final offered revision; `candidate-v1`
is preserved author-attempt history, not the current replay reference. Both use
model version `crop-synthetic-gb-v1`; only author-check/default-path source metadata
changed, with identical modeling configuration, decisions and numerical metrics.
For pytest,
set `AMA_ML_ARTIFACTS` to that directory (default: `ml/artifacts/candidate-v2`).
Replay compares the entire metric structure at absolute tolerance `1e-10`; it
does not tune models. Frozen partition hashes and code/dependency manifests
identify the run. `outputs/` contains ignored raw synthetic datasets and features;
the small `artifacts/` bundle contains fitted models, contracts and evidence only.
Generated model publication is local file copying, **not** model registration.

Application import (see offered scoring contract for semantics):

```python
from ml.scoring.score import Scorer
scorer = Scorer("ml/artifacts/candidate-v2")
result = scorer.score(request)
```

See [model card](model-card.md), [author evidence](RESULTS.md),
[job specification](jobs/README.md), [contract](../contracts/scoring/README.md).
The public-data prototype plan and training procedure informed the leakage and
as-of design; acquisition/real-data QA are deliberately not implemented under this
synthetic-only assignment. Nothing here determines scheme eligibility or payments.
