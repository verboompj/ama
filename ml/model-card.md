# crop-synthetic-gb-v1 — experimental model card

## Intended use and explicit non-use

**SYNTHETIC-DOMAIN RESULTS ONLY. No claim of real-world crop accuracy.**
This genuinely fitted CPU gradient-boosted classifier demonstrates deterministic
seasonal-feature training, calibration, abstention and an importable scoring
contract. It is not a mock, raster classifier, Sentinel processor, inspected
Hungarian/Swedish crop validation or authority for a CAP decision. It must not be
used for claimant processing, eligibility, declarations, payment or sanctions.
No actual Copernicus/CLMS or public agricultural records were acquired.

Owner-approved pilot targets (Paul Verboom, assignment `build-ml`): reproducible
training, reported metrics and abstention behaviour; **no numerical accuracy floor**.
There is no requirement or claim that gradient boosting beats logistic regression.
The user-approved M1 simulation replaces the public-data plan's acquisition,
Hungarian geography and weak-label route for this assignment only. Its public-data
definition of done is **not** satisfied by simulation.

## Domain, taxonomy and geometry

- Fictional Sweden Central, season 2025, no real farms or parcel boundaries.
- 180 synthetic holdings, four generated rectangular analysis units each.
  EPSG:3035 grid coordinates are illustrative, not geolocated official parcels.
- Geometry version `synthetic-grid-v1`; holdings/spatial clusters are 10 km apart,
  rectangles do not overlap; geometry checks are specific to these rectangles.
  No general-purpose polygon repair/reprojection or real geospatial QA is claimed.
- Fitted classes: BARLEY, GRASS, MAIZE, OTHER, WHEAT. `OTHER` is a heterogeneous
  latent simulated class. MIXED, legal crop subtypes and non-agricultural cases are
  unsupported; UNKNOWN is a routing outcome, INSUFFICIENT_DATA a routing reason.
- Synthetic latent-class confidence=1 is **target metadata only**. It does not mean
  scientific label certainty. No declaration, label confidence, class proportions,
  identifiers or inspection outcomes enter predictors.

## Data, splits and features

`data.py` generates noisy S1/S2-like per-observation NDVI/NDRE/NDMI and VV/VH,
acquisition/publication latency, cloud masking, missing sensors and holding effects.
Analytic signals are deliberately class-dependent and simplified; this makes
synthetic separability possible and says nothing about actual remote sensing.
No raster extraction, radiometric calibration or real crop phenology is simulated
faithfully. Licence/provenance, hashes, exclusions and counts are machine-readable
in `artifacts/candidate-v2/manifests/`.

The holding/spatial grouped split is 60% train / 20% validation / 20% frozen test.
Validation holdings are split again into disjoint calibration/threshold halves.
All cutoff snapshots of a unit remain together. Duplicate/overlap/neighbour checks
apply before training. Only one season/region exists: no out-of-time/out-of-region
evidence; synthetic stress slices do not replace these reserves.

Supported UTC end-of-day as-of dates: **2025-05-31, 2025-06-30, 2025-07-31,
2025-09-30**. March 1 season start. Both acquisition and availability must be within
the prefix. Means, maxima-so-far, integrals, changes, counts and gaps are recomputed
from each prefix independently. Later observations cannot fill earlier gaps.
The published `seasonal-prefix-v1` feature order has 17 numeric/missingness features.

## Fitting and selection

Each cutoff has a separate scikit-learn HistGradientBoostingClassifier, seed 4701,
60 iterations, 11 maximum leaves, learning rate .08, L2=1; early stopping disabled.
No hyperparameter search on test, no automatic candidate selection against test.
Baseline: training-prior majority classifier and median-imputation/scaled logistic
regression (preprocessing fitted on train only). CLMS reference is NOT APPLICABLE
because no CLMS labels/products exist. Rule/signature and S2-only ablations are
deferred beyond the assignment's agreed baseline comparison.

Per-cutoff temperature calibration minimizes log loss on calibration-half validation.
Confidence thresholds minimize retained mistakes plus `0.15 * abstentions` on the
other validation half (quality abstention included). The cost is a transparent
**synthetic engineering assumption**, not an operational farmer-harm cost.
Exact grids, chosen temperatures/thresholds, configuration and freeze hashes are
published. Test labels are used only for the post-freeze **author** metric report.
No independent final-test acceptance verdict has been supplied.

## Quality, calibration and abstention

See `artifacts/candidate-v2/metrics.md`, `metrics.json`, `manifests/calibration.json`
and `RESULTS.md` for measured results. Reports include all-unit accuracy, per-class
precision/recall/F1, macro/weighted F1, confusion matrices, balanced accuracy,
top-2 accuracy, log loss, multiclass Brier, ten-bin ECE, abstention and retained
accuracy. Slices: crop, cutoff, region, season, size, boundary, coverage, confidence,
label source and cloud stress; small slices have unstable estimates.
Validation reporting includes calibration/threshold selection records and is not
an unbiased acceptance estimate. Error lists are unreviewed synthetic-model errors,
not adjudicated agronomic diagnoses. Class scores include abstained units;
retained accuracy has its own explicit denominator.

Less than three optical or radar observations => INSUFFICIENT_DATA; excessive
boundary/missingness => LOW_QUALITY; insufficient confidence => LOW_CONFIDENCE.
Other unsupported/mismatched windows and feature references abstain explicitly.
Basic plausibility guards are **not a validated OOD detector**. Apparently plausible
real or adversarial features can still yield confident nonsense. Schema validation
cannot establish observation lineage or correct unit/geometry identity.

## Bundle, replay and operation

Candidate `artifacts/candidate-v2/candidate.joblib` includes genuinely fitted
estimators, preprocessing, calibration decisions, versions and feature order.
The freeze document and inventories record SHA-256 integrity references (not a
cryptographic signature or protected release). Never load untrusted pickle/joblib.
Replay commands and proposed absolute tolerance `1e-10` are in `README.md` and
`RESULTS.md`. Local replay is author evidence, not independent reproducibility.
Cross-platform/Linux/Azure replay remains unmeasured.

Scoring schema: `../contracts/scoring/crop-score.v1.schema.json`; callable:
`ml.scoring.score.Scorer.score`. No endpoint is provisioned. Consumer acceptance,
architect acceptance, independent checks and protected snapshot preservation are
pending; this is an **offered local pilot candidate**, not an operational release.
No monitoring or drift performance has been observed. Rollback for the local demo:
stop using the candidate and return UNKNOWN/unavailable; retain frozen artifacts;
any future promoted version requires a separately approved rollback protocol.

Operational release still requires the training procedure's named human roles:
geospatial/data science, CAP operations, legal/compliance, data protection/AI risk
and security/platform. None of those approvals is invented or supplied here.
