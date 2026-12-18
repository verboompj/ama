# AMA case support: comparable projects and reported outcomes

**Research and access date:** 18 December 2026  
**Status:** Supporting research; not an approved business case or design change.  
**Scope:** Public precedents for satellite-based CAP verification, exception
handling and farmer guidance, supporting point 2 of the
[presentation recovery plan](README.md#5-point-2-research-comparable-cases-and-learnings).

## 1. Main finding

There are close operational precedents for satellite-based CAP checks and
agricultural activity detection. There is also adjacent evidence for generative-AI
farmer guidance. The sources reviewed do not establish the benefits of a complete
five-agent CAP claims workflow or validate AMA's particular Azure architecture.

The defensible presentation position is:

> Satellite monitoring is an established capability. AMA proposes to build on it
> with evidence collection and case-resolution support. The additional value of
> that support must be measured against the existing workflow.

The [original AMA brief](../../case/case-study-47.md) describes a fictional case.
Its agency scale, historical corrections and expected benefits are case premises
or targets, not verified facts about a real Hungarian paying agency.

## 2. Comparable-case and outcome matrix

The dates below distinguish the operating or evaluation period from publication.
Historical results demonstrate precedents, not necessarily current performance.

| Case and period | Problem and intervention | Reported outcome and denominator | Evidence and limitations | Transferability to AMA |
|---|---|---|---|---|
| **Denmark: CAP checks by monitoring.** Implementation described for 2019 in the ECA's 2020 report. | Sentinel monitoring of declared parcels, followed by administrative review or field inspection of flagged cases. | **506,717 parcels over 2,537,188 hectares** monitored; **0.1% of monitored parcels required field inspection**. | Independent public audit reporting, Table 3 [S1]. This is a parcel follow-up proportion, not a before/after inspection-cost reduction. The table does not establish total agency savings or faster payments. | Strong precedent for broad monitoring with targeted follow-up. Do not convert the 0.1% figure into a Hungarian cost-saving percentage. |
| **Belgium, Flanders: CAP checks by monitoring.** Implementation described for 2019 in the ECA's 2020 report. | Automated satellite analysis with follow-up of uncertain or potentially non-compliant parcels. | **397,568 parcels over 599,545 hectares** monitored; **1.0% of monitored parcels required field inspection**. | Independent public audit reporting, Table 3 [S1]. The ECA attributes differences between implementations to factors including parcel size, activities and methodology. No comparable total-cost result is established here. | Useful counterpoint to Denmark: residual inspection workload depends on local conditions and cannot be assumed away. |
| **Spain, Castilla y Leon: CAP monitoring and ITACyL crop mapping.** Early monitoring reported in 2020; map results concern 2021 and provisional 2022 products. | Crop and land-cover classification supports CAP controls; the early monitoring implementation checked requirements across nine schemes. | ECA: **128,479 parcels over 329,029 hectares**, with **0.2% requiring field inspection**. Separately, ITACyL reports **94% overall map classification accuracy in 2021**, **95% for the provisional 2022 map**, and **over 96% for the provisional 2022 irrigation map**. | ECA Table 3 [S1] and the implementing institute's project page [S2]. Monitoring and map metrics concern different periods and scopes. Classification accuracy is not entitlement accuracy, inspection savings or correction avoidance. | Close precedent for the crop-classification component. Local class-specific, seasonal and independent validation remains necessary. |
| **Estonia: SATIKAS and related mowing-detection research.** Project account published January 2019; related study published in 2022 using 2018 field data. | Sentinel-1 radar and Sentinel-2 optical time series support mowing detection and integration into paying-agency information systems. Farmer reminders are part of the described use. | The project account describes a functioning processing chain, but problems with partial mowing, grazing and exceptional cases. The related study uses data from **2,000 Estonian fields** and reports **94.8% end-of-season accuracy** versus **73.3% mowing-event accuracy**. | Implementer account [S3] and peer-reviewed research [S4]. The study is not a nationwide financial evaluation, and its model results must not be attributed automatically to the deployed SATIKAS version. End-of-season and event accuracy answer different questions. | Supports activity detection and explicit handling of uncertainty. End-of-season performance does not establish accuracy at an earlier payment cutoff. |
| **Czech Republic: national Area Monitoring System.** Audited implementation and operation; audit release published 7 December 2026. | Satellite monitoring introduced to support agricultural subsidy controls and reduce inspection burden. | The national auditor reports **more than CZK 517 million** spent on implementation and operation, largely used effectively, and fewer or narrower inspections. However, it found **no demonstrable reduction in agency administrative burden**, substantial manual processing, and failure to achieve intended complete monitoring through satellite-data analysis. | Independent national audit release [S5]. It reports expenditure and mixed outcomes, not a transferable unit-cost or ROI estimate. It also identifies missing benefit indicators and documentation weaknesses. | Strong caution against equating fewer visits with lower overall workload. Measure manual exception work, replacement evidence costs and realised benefits. This is later evidence, not proof of outcomes already known in 2025. |
| **FarmerChat: agricultural guidance in Kenya, India, Ethiopia and Nigeria.** Deployment reported in a 2024 paper. | Multilingual generative-AI advice addresses limited access to timely, contextual agricultural information. | The project paper reports **15,000+ farmers engaged** and **300,000+ queries answered** across four countries. | Project-authored preprint [S6]. These are reported reach and usage measures, not independent evidence of CAP advice correctness, subsidy-processing savings or payment acceleration. | An adjacent precedent for the Farmer Guidance Agent only. Different rules, languages, users and administrative consequences limit transferability. |

## 3. What the evidence supports, and what it does not

| AMA proposition | Evidence-backed treatment |
|---|---|
| Satellite-based parcel monitoring is technically and operationally feasible. | **Supported as a precedent.** Multiple paying agencies were operating checks by monitoring before 2025 [S1]. This does not establish local coverage or accuracy for every condition. |
| Physical follow-up can be limited to a small share of monitored parcels. | **Supported in the cited implementations and schemes.** Retain their denominators and historical context. These rates are not universal benchmarks. |
| Uncertain observations and exceptions remain important. | **Supported.** The Estonia account identifies difficult cases; the Czech audit identifies substantial manual work [S3, S5]. |
| Exception-resolution support is AMA's main incremental value. | **Working hypothesis.** The evidence motivates investigation, but does not quantify the local bottleneck or prove that agents outperform conventional workflow. |
| Inspection costs will fall by 40%. | **Unvalidated case target.** Fewer visits do not establish lower total inspection or agency costs. Include retained controls, fixed costs, office review and new operating costs. |
| Payments will arrive two months earlier. | **Not established by these sources.** Measure case readiness separately from authorisation, treasury execution and actual payment dates. |
| Most financial corrections will be avoided. | **Not established by these sources.** Identify addressable correction causes and evaluate the relevant controls; classification accuracy is not correction avoidance. |
| Farmer satisfaction will improve. | **Not established for AMA.** Usage of an advisory service is not a substitute for measured satisfaction, accessibility or lower administrative burden. |
| A complete agentic CAP workflow is proven. | **Not established by this research.** Component precedents do not demonstrate end-to-end outcomes or the incremental contribution of LLM agents. |

Monitoring coverage, classification accuracy, correct eligibility assessment,
inspection workload, payment timing and financial corrections are different
measures. They must not be substituted for one another.

## 4. Implications for the presentation and business case

1. **Start from the existing monitoring baseline.** Do not present satellite
   checking itself as a new 2026 capability. The remaining operational problem
   must be shown separately.
2. **Locate the proposed additional value in the unresolved cases.** Test whether
   clearer evidence requests, better response handling and traceable review
   reduce effort or delays. Compare AI assistance with deterministic workflow
   and process improvements, not only with manual work.
3. **Present mixed evidence.** Denmark demonstrates limited field follow-up;
   the Czech audit demonstrates that administrative savings do not follow
   automatically.
4. **Keep the headline benefits conditional.** The 40% cost and two-month payment
   targets remain hypotheses pending a defined baseline and evaluation.
5. **Preserve authority and assurance boundaries.** Monitoring and guidance
   support evidence and case readiness. They do not establish autonomous legal
   entitlement, sanction or payment authority. Retain the
   [maintained business-process boundaries](../../docs/architecture/business-process-flow.md)
   and required independent validation.

### Suggested slide wording

> European paying agencies already use satellites to check agricultural parcels.
> A European Court of Auditors report recorded field follow-up for 0.1% of
> monitored parcels in Denmark and 1% in Flanders. But a later Czech audit found
> no demonstrable reduction in agency administrative burden. AMA therefore
> targets the work after detection: obtaining evidence and supporting timely,
> traceable case resolution. Its additional benefits still require validation.

Use the historical periods and sources in the slide notes. Do not describe the
figures as current cross-country performance or directly comparable cost savings.

## 5. Evidence gaps and measurement needed

This file is a bounded comparison, not completion of every research question in
the recovery plan. In particular:

| Gap | Evidence required before a stronger claim |
|---|---|
| Real Hungarian baseline and capabilities already operating by 2025 | Hungarian agency and independent sources on coverage, follow-up, farmer evidence and operational results. No Hungary-specific outcome is established here. |
| Current legal coverage requirements | Current official legislation and approved interpretation. Historical implementation examples do not establish today's legal obligations. |
| Materiality of the exception-resolution bottleneck | Exception volumes, causes, repeat requests, handling time, farmer effort and deadline impacts by comparable cohort. |
| Incremental contribution of agents | Controlled or otherwise credible comparison against existing workflow, including deterministic automation, with quality and harm measures. |
| Net economics | Baseline and replacement costs, retained inspections and assurance, staff capacity versus cash savings, and ongoing platform/model costs. |
| Payment acceleration | Comparable-cohort actual payment dates and attribution separating case resolution from other payment dependencies. |
| Correction avoidance | Historical correction causes, the addressable share and evidence that proposed controls prevent those causes. |
| Farmer outcomes | Satisfaction, accessibility, response burden, successful resolution and complaints, not query counts alone. |
| Classifier performance at the decision date | Independent local validation at approved as-of cutoffs, class-specific errors, abstention and resulting review workload. |

No financial assumptions, architecture decisions, slides or approval gates are
changed by this support file.

## 6. Source register and retrieval limitations

All sources were researched on **18 December 2026**. Source strength is attached
to the particular claim, not to the entire proposed AMA solution.

| ID | Publisher, title and date | Relevant location and retrieval basis |
|---|---|---|
| S1 | **European Court of Auditors**, *Using new imaging technologies to monitor the Common Agricultural Policy: steady progress overall, but slower for climate and environment monitoring*, Special Report 04/2020. | [English report](https://op.europa.eu/webpub/eca/special-reports/new-tech-in-agri-monitoring-4-2020/en/index.html), especially **Table 3** and discussion of implementation differences. Country rows and context were retrieved through search-indexed excerpts of the official report. Direct full-page retrieval returned HTTP 403; the full report was not read during this research. |
| S2 | **ITACyL**, *Castile and Leon crops and natural land map*, project home page; publication/update date not stated in retrieved text. | [Project page](https://mcsncyl.itacyl.es/en/inicio). Full page text retrieved; accuracy paragraphs concern 2021 and provisional 2022 maps. Metrics are institute-reported. |
| S3 | **University of Tartu / Tartu Observatory**, *Information system SATIKAS helps to detect mowing by using satellite data*, **24 January 2019**. | [Project account](https://kosmos.ut.ee/en/content/information-system-satikas-helps-detect-mowing-using-satellite-data). Full page text retrieved; sections on integration, the processing chain and exceptional cases. Implementer account, not an independent benefits audit. |
| S4 | **Scientific Reports**, *Exploiting time series of Sentinel-1 and Sentinel-2 to detect grassland mowing events using deep learning with reject region*, **2022**. | [Article](https://www.nature.com/articles/s41598-022-04932-6), [PDF](https://www.nature.com/articles/s41598-022-04932-6.pdf). Dataset and accuracy findings retrieved through search-indexed article/PDF excerpts. Direct article retrieval returned HTTP 406; full evaluation methods were not reviewed. |
| S5 | **Supreme Audit Office, Czech Republic**, *Satellite monitoring of agricultural land cost over half a billion. It failed to deliver some of the expected benefits*, press release on **Audit 25/30, 7 December 2026**. | [Audit release](https://nku.gov.cz/en/for-media/press-releases/satellite-monitoring-of-agricultural-land-cost-over-half-a-billion--it-failed-to-deliver-some-of-the-expected-benefits-id16158/). Full release text retrieved; underlying full audit report not reviewed. |
| S6 | **Singh et al.**, *Farmer.Chat: Scaling AI-Powered Agricultural Services for Smallholder Farmers*, arXiv:2409.08916, submitted **13 September 2024**, revised **8 October 2024**. | [Paper record and abstract](https://arxiv.org/abs/2409.08916). Abstract retrieved directly for deployment reach and query counts. Project-authored preprint; full evaluation methods and causal benefit claims were not assessed. |

Before using these findings in externally published material, check the full
source tables and evaluation methods, preserve dates and denominators, and review
the exact claim being made. No local outcome or independent acceptance is implied.
