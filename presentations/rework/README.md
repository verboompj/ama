# Field & File: presentation recovery plan

**Date:** 18 December 2026

**Status:** Proposed approach; research and presentation rework have not started.

**Scope:** Establish the value proposition and evidence before changing the story,
business case or technical presentation.

## 1. Purpose and boundaries

Recover the presentation by answering three questions in order:

1. Where is incremental value actually created?
2. What can comparable implementations teach us about that value?
3. What business case and solution choices follow from the evidence?

This is not another cosmetic slide pass or an exercise in justifying the existing
technology choices after the fact. The presentation should lead with the business
problem, demonstrate one claim end to end, and explain consequential trade-offs.

This document records the agreed planning approach only. It does not authorise
slide edits, changes to financial assumptions, architecture changes, deployments,
data acquisition or model execution. Research execution and subsequent rework
remain separate next steps for user agreement.

Preserve the then-current [presentation 1.2](../field-and-file/old/Field%20%26%20File%20-%20Agentic%20CAP%20Verification%201.2.pptx),
the [original case brief](../../case/case-study-47.md), source scan and rubric.
Existing participant documents are inputs to challenge, not public evidence about
a real Hungarian paying agency.

## 2. Feedback translated into work

| Feedback | Required response |
|---|---|
| Biggest point the audience should take away | Identify the operational value, beneficiary and mechanism in one sentence. |
| Business problem first | Establish the existing process and unresolved bottleneck before introducing services or agents. |
| Public references; satellite checking in 2025 | Research comparable cases and what was already operational by 2025; distinguish this from later developments. |
| Is 40% inspection-cost reduction achievable? | Test the metric, baseline and causal mechanism; do not treat the case target as a demonstrated result. |
| Technical questions | Capture the actual questions and trace answers to requirements, evidence and decisions. |
| Demonstrate the flow through a single case | Follow one claim through resolution, authority and payment handoff, including an unresolved-evidence branch. |
| Show trade-offs where due | Derive the relevant alternatives from the conclusions of the evidence-backed business case. |

## 3. Agreed sequence and dependencies

```text
1. Value hypothesis + 2. Comparable-case research
                         |
                         v
             3. Evidence-backed conclusions
                 and defensible business case
                         |
                         v
             5. Requirements, solution choices
                    and trade-offs
                         |
                         v
             4. Single-case demonstration
                         |
                         v
             Presentation structure and rework
```

The numbers retain the original discussion references. Point 3 depends on both
points 1 and 2. Point 5 follows from point 3, not from a preselected Azure
component list. The demonstration must reflect those conclusions.

Point 1 may frame the research initially; research can disprove or refine it.
Do not lock a benefit percentage or preferred intervention before that synthesis.

## 4. Point 1: locate the actual value

### Working hypothesis, not a finding

> Value is created when an unresolved observation becomes a correctly resolved
> claim, with less effort, less delay and defensible evidence.

Satellite imagery, a crop classifier and an agent are potential enablers, not
benefits in themselves. The research must establish whether exception resolution
is a material bottleneck and whether the proposed intervention improves it.

| Candidate value-creation point | Potential beneficiary and outcome | Evidence needed |
|---|---|---|
| Distinguish genuine discrepancies from uncertain observations | Farmers and controls staff: fewer unnecessary requests or visits | Existing false-discrepancy burden, uncertainty handling and avoidable follow-up |
| Obtain the right evidence the first time | Farmers and caseworkers: less rework and repeated contact | Request/response quality, repeat requests, handling time and accessibility |
| Resolve exceptions before relevant deadlines | Farmers and operations: earlier case readiness, potentially earlier payment | Delay causes, comparable-cohort resolution times and actual payment dependencies |
| Preserve evidence and decision lineage | Agency and auditors: less reconstruction effort and preventable control failures | Audit preparation effort, correction causes and traceable control improvements |

For each candidate, identify the affected process step, beneficiary, counterfactual
existing workflow, measurable outcome and additional work introduced elsewhere.
Do not assume detection is the bottleneck, that AI is necessary, or that faster
case readiness automatically produces an earlier payment.

**Output:** A short value map and one primary value proposition, with explicit
unknowns and conditions that would invalidate it.

**Gate:** Agree which operational problem is material enough to investigate and
which measures would demonstrate improvement.

## 5. Point 2: research comparable cases and learnings

### Research questions

- What satellite-based CAP checks and Area Monitoring System capabilities were
  already required, operational and evaluated by 2025?
- What can be established specifically for Hungary, separately from EU-wide
  capability or another country's implementation?
- After satellite monitoring, where did unresolved work remain?
- Which interventions improved resolution: process redesign, clearer requests,
  geotagged evidence, better models, deterministic workflow or AI assistance?
- What measurable benefits, costs, failure modes and farmer impacts were reported?
- What independent controls, human decisions and field checks remained necessary?

### Search order

1. Comparable CAP paying-agency implementations and independent evaluations.
2. European Commission, JRC, ESA/Copernicus and relevant national-agency material.
3. Independent audits, research and evaluations that test operational outcomes.
4. Adjacent agricultural evidence or claim-resolution systems, clearly labelled
   as indirect comparisons.
5. Vendor case studies as leads or attributed claims, not independent validation.

Seek mixed and negative results as well as successes. Distinguish publication date,
operational period and scheme year. A later publication describing a 2025 system
is different from a capability introduced after 2025.

Use public technical and domain terms in searches. Do not send repository source
text, confidential material or claimant data to public services.

### Comparable-case extraction

For each useful case, record:

| Field | What to capture |
|---|---|
| Provenance | Public URL, publisher, title, publication/access dates and page or section |
| Context | Country/agency, scheme, operating period, scale and baseline maturity |
| Problem and intervention | Existing bottleneck and the actual change, including non-AI process changes |
| Outcomes | Metric definition, denominator, baseline, comparison, timeframe and reported result |
| Economics | Cost scope, fixed/variable costs, new work introduced and cash savings versus capacity |
| Assurance | Independent validation, human authority, residual inspections and evidence quality |
| Limitations | Attribution, uncertainty, excluded cohorts, failures and possible reporting bias |
| Transferability | What applies to this fictional case, what does not, and why |

Do not borrow a percentage without matching its scope and denominator. In
particular, distinguish classification accuracy, parcels monitored, inspection
visits avoided, inspection costs reduced and total agency costs reduced.

**Output:** A sourced comparison and learning matrix, with evidence gaps and
transferability assessments. No research findings are asserted by this plan.

**Gate:** The evidence is sufficient to support or reject the value hypothesis,
or the remaining uncertainty is explicit and requires pilot measurement. Missing
evidence must not become an invented baseline.

## 6. Point 3: derive conclusions and the business case from points 1 and 2

### Classify every material claim

| Classification | Presentation treatment |
|---|---|
| Fictional case premise | Attribute to the original case; do not present as a verified agency fact |
| Publicly reported result | Cite the source, context and limitations |
| Transferable inference | Explain the reasoning and uncertainty; do not imply a measured local result |
| Proposed target or planning assumption | Label explicitly and identify how it will be tested |
| Unsupported claim | Remove, narrow or retain only as an open hypothesis |

### Test the major benefit assumptions

**40% inspection-cost reduction**

- Define the baseline cost and which inspections could actually be displaced.
- Retain required independent sampling and controls.
- Distinguish fewer visits from lower cost; account for fixed costs, replacement
  evidence, review effort and operating overhead.
- Separate cashable savings from released staff capacity.
- Conclude whether to retain, narrow, replace or reject the target.

**Correction avoidance and ROI**

- Identify which correction causes the intervention could prevent.
- Do not assume the whole historical corrections baseline is addressable.
- Test coverage, effectiveness, adoption and timing against that addressable share.
- Keep risk-related benefits, realised budget effects and operating savings distinct.
- Do not equate public classification benchmarks with correction avoidance.
- Reassess the existing 95% avoidance assumption with the same discipline as 40%.
- Recalculate scenarios only after agreeing the revised evidence and assumptions.

**Payment timing and farmer value**

- Measure against comparable historical payment dates, not the end of a legal
  payment window.
- Keep case readiness, authorisation, paid status and reconciliation distinct.
- Treat farmer liquidity as farmer value, not automatic agency revenue.
- Keep the December-settlement KPI separate from correction avoidance.

Avoid double counting across inspection effort, administrative capacity,
correction avoidance and the subsidy flow. Microsoft funding and Factory support
are conditional delivery offsets, not operating benefits or substitutes for
evidence of value.

**Outputs:** A claims register, an evidence-to-benefit chain, a defensible scenario
model and a retain/revise/remove decision for each major claim.

**Gate:** Agree the primary value claim, addressable scope, metric definitions,
assumptions, sensitivities and remaining measurement needs before deriving design
choices or rewriting the presentation.

## 7. Point 5: derive requirements and trade-offs from point 3

Do not start with a generic list of Azure alternatives. For each business-case
conclusion, identify the requirement and then the consequential decision.

Use this decision structure:

```text
Evidence -> business conclusion -> requirement -> alternatives
         -> proposed choice -> downside -> mitigation -> validation
```

Examples to test, not predetermined decisions:

- If missing evidence is the bottleneck, prioritise request/response workflow
  before improving classifier accuracy.
- If deterministic rules and conventional workflow suffice, justify any agent
  separately through incremental capability and cost.
- If false discrepancies drive burden, balance automation coverage against
  abstention, review workload and farmer harm.
- If operational simplicity matters most, compare platform flexibility against
  hosting and support complexity rather than assuming AKS is essential.

Include security, privacy, accessibility, auditability, regional feasibility and
human authority in the consequences, not as disconnected component lists.

Maintain the [current architecture](../../docs/architecture/aks-centered-foundry-architecture.md)
as the baseline. Research may recommend alternatives, but any change requires an
explicit decision; this plan does not silently replace it.

**Output:** A small set of evidence-linked decisions and a technical Q&A register.
Capture actual feedback questions; identify unanswered questions instead of
inventing answers.

**Gate:** Every major technology choice addresses a demonstrated requirement,
states a meaningful downside and has a validation route.

## 8. Point 4: demonstrate one claim end to end

Select a representative synthetic case based on the conclusions above:

```text
Claim submitted -> satellite discrepancy -> uncertainty assessed
                -> focused evidence request -> farmer response
                -> caseworker decision -> authorised payment handoff
                -> traceable audit record
```

Add one exception branch: the response is insufficient, so an authorised control
owner considers an independent field check before reassessment.

At each step show the business problem, evidence available, system contribution,
reason for AI or deterministic logic, accountable owner and measurable value.
Identify what would happen under the existing workflow for comparison.

Keep dates, savings and outcomes illustrative unless supported by evidence.
Do not manufacture a successful live demo, remove appeal rights or imply an LLM
makes entitlement, adverse or payment decisions. A single walkthrough explains
the mechanism; it does not prove population-level benefits.

**Output:** A storyboard and demonstration script with a normal resolution and
an unresolved-evidence branch.

**Gate:** The audience can explain where value is created, why the solution is
needed and where human authority remains, without reading a deployment diagram.

## 9. Presentation rework, after the evidence gates

Proposed narrative, subject to the preceding conclusions:

1. Business problem and affected people.
2. Existing satellite-monitoring baseline and the remaining gap.
3. Primary value proposition and supporting comparable-case evidence.
4. One claim through the proposed workflow.
5. Requirements, design choices and consequential trade-offs.
6. Evidence-backed economics, uncertainties and measurement plan.
7. Staged delivery and the decision being requested.

Place detailed deployment diagrams, service inventories, sources, assumptions and
technical Q&A in supporting material where appropriate. Preserve the full-season
pilot, independent assurance and phased rollout described in the
[pilot design](../../case/casestudy/solution-design-answers.md#16-pilot-design).

Before publication, check source traceability, numerical consistency, the
single-case flow, authority boundaries and visible readability. Use a fixed
revision for review, record attempt counts, and obtain user agreement before
committing or pushing.

## 10. Current state and next decision

| Work | State |
|---|---|
| Record the agreed recovery approach | Documented here; awaiting user agreement |
| Value map and research execution | Not started |
| Evidence-backed business-case conclusions | Not started; depends on points 1 and 2 |
| Requirements and trade-offs | Not started; depends on point 3 |
| Single-case storyboard and presentation edits | Not started |
| Commit or push this plan | Not requested |

**Next decision:** Agree this approach and authorise the initial value-mapping
and public comparable-case research. Do not begin by editing slides or searching
for a source that merely confirms the existing percentages.

## Existing inputs, not new public research

- [Presentation 1.2, the plan's original input](../field-and-file/old/Field%20%26%20File%20-%20Agentic%20CAP%20Verification%201.2.pptx)
- [Original fictional case brief](../../case/case-study-47.md)
- [Current investment, benefits and adoption case](../../case/casestudy/business-case.md)
- [Claim and payment calendar](../../docs/research/cap-claim-and-payment-calendar.md)
- [Solution design and pilot](../../case/casestudy/solution-design-answers.md)
- [Maintained architecture](../../docs/architecture/aks-centered-foundry-architecture.md)
- [Business process and authority boundaries](../../docs/architecture/business-process-flow.md)
