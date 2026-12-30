# Crop scoring v1 — offered consumer contract

`crop-score.v1.schema.json` (JSON Schema 2020-12) has `request` and `response`
definitions; the root accepts either. Consumer acceptance by the application
engineer and architecture meaning acceptance are **pending**.

Call `ml.scoring.score.Scorer(artifact_dir).score(request)` or
`python -m ml.scoring.score --artifacts ml/artifacts/candidate-v2 --request <file>`.
No HTTP framework, server, Azure SDK, credentials or network access is required.
`score_request` is the convenience import. Reuse a `Scorer` for batches.

Scope: **synthetic-domain only**, Sweden Central, season 2025, geometry
`synthetic-grid-v1`. Only May 31, June 30, July 31 and September 30 supported.
An unsupported date/season/version returns `UNKNOWN` with an explicit reason.
All timestamps are timezone-aware; availability equals the as-of date's inclusive
UTC end-of-day (`23:59:59.999999Z`). Acquisition and availability must both obey
that bound at feature production. No interpolation from future observations.

Features: either a complete `values` envelope in the published feature order, or
`{ref, sha256}`. References are opaque: the scorer **never fetches or opens them**.
The application may inject a trusted resolver returning the complete inline
envelope. Its hash is SHA-256 of sorted-key compact UTF-8 JSON (no NaN/Infinity).
An unresolved reference abstains; hash mismatch abstains. The caller must enforce
analysis-unit/geometry identity and authorised reference access; v1 cannot prove
that supplied numeric features genuinely came from the requested unit.

Probabilities cover five fitted crop classes; `OTHER` is a heterogeneous trained
class, **not** a reliable real-world unknown detector. `UNKNOWN` is a routing
outcome; `INSUFFICIENT_DATA` is an abstention reason, not a sixth/seventh probability.
When inference ran, probabilities sum to 1 (floating tolerance `1e-10`), even if
low confidence caused abstention. When inference did not run, they are all zero:
consumers **must** inspect `quality.inferencePerformed` and `abstained`.
On abstention `topClass=UNKNOWN`. Alternatives are deterministic descending
probability, lexical ties; up to two, excluding the top on a non-abstained score.

Malformed payloads raise validation errors (CLI exit 2); they are not valid unknown
predictions. Missing observations in an otherwise valid envelope abstain.
This pilot has plausibility guards but **no validated distribution-shift detector**.
All responses identify the model, calibration, order, taxonomy, run and hashes.
Models are trusted local joblib/pickle artifacts; never load untrusted models.

These are experimental crop evidence, not LPIS/IACS data, inspected accuracy,
scheme eligibility, payment advice, a declaration comparison or a CAP decision.
No release/promotion, endpoint provisioning or operational approval is implied.
