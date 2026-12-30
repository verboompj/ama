# Field & File: investment, benefits and adoption case

**Fictional investment case | 17 December 2026 | EUR, excluding VAT.**
The figures below are the selected design budget and benefit assumptions for the
case, not a statistical cost-confidence interval. The
[original brief](../case-study-47.md) and
[preserved presentation 1.1](../../presentations/field-and-file/old/Field%20%26%20File%20-%20Agentic%20CAP%20Verification%201.1.pptx)
remain unchanged. [Presentation 1.2](../../presentations/field-and-file/old/Field%20%26%20File%20-%20Agentic%20CAP%20Verification%201.2.pptx)
used this security-inclusive budget instead of the earlier low/base/high range.

**Later presentation scenario:** [version 1.5](../../presentations/field-and-file/Field%20%26%20File%20-%20Agentic%20CAP%20Verification%201.5.pptx)
replaces the adoption allowance with an illustrative national training and
support programme. Its EUR 13.64m adoption budget, EUR 16.13m three-year TCO
and 136% ROI scenario supersede the figures below for that presentation only;
assumptions and exclusions are recorded in its speaker notes.

## Executive decision

**Invest EUR 680k to build and EUR 690k/year to operate a secure service addressing
EUR 20m/year in financial corrections.** At the case target of 95% correction
avoidance, the annual benefit reaches **EUR 19m** at full realisation.

| Investment measure | Case figure |
|---|---:|
| Build, including implementation reserve | **EUR 680,000 once** |
| Cloud and Microsoft security, within the annual operating budget | **EUR 240,000/year** |
| Complete service operation, including 20% operating reserve | **EUR 690,000/year** |
| Annual cloud/security cost per farmer | **EUR 1.50** |
| Annual whole-service cost per farmer | **EUR 4.31** |
| Three-year cost from kickoff | **EUR 2.75m** |
| Three-year phased benefit at the 95% target | **EUR 38m** |
| Three-year net benefit / undiscounted ROI | **EUR 35.25m / 1,282%** |

Security is included: Foundry guardrails and grounding evaluation, APIM AI gateway,
Application Gateway WAF, Azure Firewall, Defender, Sentinel, Entra ID P2,
private access and recovery. **Target a 20% build-cost offset through Microsoft
funding and Factory support, pending approval:** EUR 136k against the EUR 680k
build, leaving EUR 544k agency-funded build at target. Gross TCO and ROI remain
before funding.

## 0. Cost to build and operate

### Input and design basis

- User inputs: EUR 680k build budget, EUR 120/hour, eight-month build and a
  95% reduction target against EUR 20m annual corrections.
- Case capacity: 160,000 farmers, 1 million parcels and 12 observation windows
  per year; 250 agency staff with Entra ID P2.
- AI demand: 1 million assisted conversations/year, four model calls per
  conversation, averaging 4,000 input and 800 output tokens per call.
  Use compact models for 80% of calls and larger models for 20%.
- Processing: CPU-first Azure ML batch classification; two model refreshes/year.
  Copernicus handles raster-heavy processing; an LLM is not called per parcel
  per observation.
- Hosting: Sweden Central application platform, approved EU model deployments,
  production plus development/test and recovery capacity.
- Security telemetry: 300 GB/month into Sentinel, separate from operational
  application telemetry and the authoritative case/evidence journal.

The farmer count and historical corrections come from the fictional brief.
Parcel count, staff count, demand and infrastructure sizes above are explicit
case-design choices. The budget uses rounded capacity allocations, supported by
the public price anchors in the source section; it is not represented as a
complete meter-by-meter retail calculation or a P95 forecast.

### Eight-month build: EUR 680,000

| Workstream | Hours | Cost at EUR 120/hour |
|---|---:|---:|
| Discovery, process and benefits baseline | 400 | EUR 48,000 |
| Architecture, landing zone and platform foundation | 650 | EUR 78,000 |
| Copernicus, data engineering and Azure ML | 1,000 | EUR 120,000 |
| Applications, agents and agency integrations | 1,600 | EUR 192,000 |
| Security, privacy, testing and assurance | 650 | EUR 78,000 |
| Adoption, training and operational handover | 350 | EUR 42,000 |
| Programme and supplier management | 350 | EUR 42,000 |
| **Delivery effort** | **5,000** | **EUR 600,000** |
| Implementation reserve | Not billable hours | EUR 80,000 |
| **Total build** | | **EUR 680,000** |

This is 625 eight-hour person-days, or 3.9 FTE averaged over eight months at
160 hours/FTE-month. Security configuration and integration are within these
workstreams: foundation/identity in architecture, APIM and WAF in application
integration, and policy, detection, guardrails and assurance in security/testing.
The security stack is not an unfunded extra work package.

| Window | Allocation | Labour cost | Delivery result |
|---|---:|---:|---|
| Months 1-2 | 850 hours | EUR 102,000 | Discovery, baseline, architecture and procurement |
| Months 2-4 | 1,250 hours | EUR 150,000 | Foundation, identity, security and data pipeline |
| Months 3-6 | 1,950 hours | EUR 234,000 | Models, agents, applications and integration |
| Months 6-8 | 950 hours | EUR 114,000 | Assurance, training, shadow use and handover |
| **Total** | **5,000 hours** | **EUR 600,000** | Plus EUR 80k reserve |

These overlapping windows allocate the same effort, not additional costs.
The [seasonal pilot](solution-design-answers.md#16-pilot-design) and its human
approval gates remain part of staged rollout. The financial model starts phased
benefits in month nine; it does not assume instant national operation.

### Cloud and security: EUR 240,000/year

The [machine-readable cost model](cloud-cost-model.csv) contains the annual and
monthly allocations and the capacity covered by each line.

| Component | Monthly budget | Annual budget |
|---|---:|---:|
| Platform/private networking, including Azure Firewall and Key Vault | EUR 3,000 | EUR 36,000 |
| Data, evidence, SQL, Search and operational telemetry | EUR 3,000 | EUR 36,000 |
| Foundry agent runtime, models and embeddings | EUR 3,000 | EUR 36,000 |
| Azure ML training and batch scoring | EUR 1,000 | EUR 12,000 |
| Application Gateway WAF_v2 | EUR 1,000 | EUR 12,000 |
| APIM Standard v2 AI gateway | EUR 1,000 | EUR 12,000 |
| Microsoft Sentinel | EUR 1,500 | EUR 18,000 |
| Microsoft Defender for Cloud | EUR 1,000 | EUR 12,000 |
| Entra ID P2: 250 staff | EUR 2,175 | EUR 26,100 |
| Additional AI safety and grounding evaluation | EUR 300 | EUR 3,600 |
| Development/test and recovery capacity | EUR 3,025 | EUR 36,300 |
| **Cloud and security total** | **EUR 20,000** | **EUR 240,000** |

Azure Firewall has EUR 12k within the platform line, not another EUR 12k on top.
Sentinel owns security-log ingestion; the data line owns operational telemetry.
Model filtering is in the Foundry allocation; the AI safety line funds additional
checks and evaluation. Recovery and nonproduction are included once. Entra P2
covers agency staff; farmers continue to use national eID.

### Whole-service operation: EUR 690,000/year

| Operating component | Annual budget |
|---|---:|
| Cloud and security, all components above | EUR 240,000 |
| Application/platform maintenance and operations: 1,250 hours | EUR 150,000 |
| ML/data quality and independent-validation coordination: 750 hours | EUR 90,000 |
| Continuing adoption, accessible help and training: 500 hours | EUR 60,000 |
| External geospatial processing/data services | EUR 20,000 |
| Incremental Microsoft/partner support services | EUR 15,000 |
| **Operating subtotal** | **EUR 575,000** |
| **Operating reserve: 20%** | **EUR 115,000** |
| **Complete annual operating budget** | **EUR 690,000** |

The summary is **EUR 240k cloud/security + EUR 335k service operations +
EUR 115k reserve**. EUR 15k is the case allocation for incremental support,
not the list price of an enterprise-wide Microsoft Unified agreement.
Build and run hours cover distinct work; existing warranties and support are
reconciled before purchasing duplicate services.

The model charges EUR 57,500/month from kickoff. That gives **EUR 1.14m for the
first eight months**, including build, and **EUR 1.37m total first-year cost**.
The reserve covers operating variation; it is not a statistical confidence bound.
Figures exclude VAT, financing, the subsidy payments and unchanged agency/
inspection expenditure. Entra staff licences, security and recovery are included.

## 1. ROI and benefit realisation

### Financial logic

`EUR 20m annual corrections x 95% avoidance target = EUR 19m/year gross benefit`

**Budget perspective:** farmer payments still happen. A financial correction
reduces EU funding, leaving the national budget to cover the shortfall. Avoiding
corrections protects national funds; it is not a reduction in farmer payments.
Presentation slide 21 makes this funding responsibility explicit.

The 95% figure is the fictional case's benefit target, not a confidence level.
Finance tracks corrections by cause and claim/audit cohort to establish the
share prevented by the solution. Do not book the EUR 2bn subsidy flow as revenue,
or count the historical EUR 60m again as annual benefit.

The separate ambitions of 40% lower inspection cost and earlier farmer payments
remain in the case, but are not monetised in this ROI. Released staff capacity is
not counted again as a cash saving. Earlier payments improve farmer liquidity,
not agency revenue.

### Three-year model from kickoff

The eight-month build has no benefits. Benefit realisation is 60% in months 9-12,
80% in months 13-24 and 100% in months 25-36. These factors represent coverage,
adoption and effectiveness, not farmer-login rates.

| At the 95% case target | Year 1 | Year 2 | Year 3 | Total |
|---|---:|---:|---:|---:|
| Avoided corrections | EUR 3.80m | EUR 15.20m | EUR 19.00m | **EUR 38.00m** |
| Build including reserve | EUR 0.68m | EUR 0 | EUR 0 | **EUR 0.68m** |
| Complete service operation | EUR 0.69m | EUR 0.69m | EUR 0.69m | **EUR 2.07m** |
| Net benefit | EUR 2.43m | EUR 14.51m | EUR 18.31m | **EUR 35.25m** |

`ROI = (38m - 2.75m) / 2.75m = 1,281.8%, rounded to 1,282%`

Steady-state annual net benefit is **EUR 18.31m**. Smoothed economic break-even
is **month 9.3 from kickoff**. This is economic-accrual timing; actual cash effects
follow correction and budget decisions. ROI is undiscounted; no NPV is asserted.

### Value at different correction-avoidance levels

Each row uses the same phased rollout and EUR 2.75m cost.

| Avoidance | Full-year gross benefit | Three-year gross benefit | Three-year ROI | Economic break-even |
|---|---:|---:|---:|---|
| 0% | EUR 0 | EUR 0 | -100% | Not reached |
| 25% | EUR 5m | EUR 10m | 264% | Month 13.3 |
| 50% | EUR 10m | EUR 20m | 627% | Month 10.6 |
| **95% case target** | **EUR 19m** | **EUR 38m** | **1,282%** | **Month 9.3** |

**3.45% annual correction avoidance covers service operation alone.**
Including build and the rollout ramp, **6.875% avoidance breaks even over three
years**. A six-month shift of the benefit ramp gives EUR 28.5m benefits and
936% three-year ROI. Finance owns the baseline, attribution and benefit register;
the steering committee reviews progress quarterly.

## 2. Microsoft services and delivery responsibilities

| Contribution | Delivery role | Budget treatment |
|---|---|---|
| Azure platform and Microsoft security | AKS, Foundry, Azure ML, data, identity, gateways and detection | EUR 240k/year cloud/security budget |
| Microsoft account and technical specialists | Architecture alignment, regional/service feasibility and investment scoping | Named engagement scope; no assumed delivery hours |
| Industry Solutions Delivery / qualified partner | Architecture, integration, AI delivery, security and knowledge transfer | Within the 5,000 build hours and implementation reserve |
| Microsoft Unified / scoped support | Contracted support, resilience and skilling | EUR 15k/year incremental support allocation; reconcile existing agreement |
| Agency owners | Scheme interpretation, data, adoption, benefits and administrative authority | Named business/control/service owners retain decisions |

The user-supplied EUR 120/hour is the case's blended delivery rate, not a
Microsoft rate card. The [Unified overview][unified] describes the support and
proactive-service model; [Microsoft Learn][training] supports the skills plan.
The agency, not the vendor or an LLM, retains entitlement and payment authority.

## 3. Microsoft funding options

**Target a combined 20% build-cost offset, pending approval.** This is the
user-selected planning assumption for the fictional case, combining Microsoft
funding options with Cloud Accelerate Factory implementation assistance.

| Build funding view | Amount |
|---|---:|
| Gross build budget | EUR 680,000 |
| Combined support target: 20% | EUR 136,000 |
| Agency-funded build at target | EUR 544,000 |

Count Factory's in-kind assistance only where accepted work replaces delivery
already priced into the build. Do not count free advice, duplicated work or
support for scope outside this budget as a cash-cost reduction. Do not fund the
same work twice. The split between funding and Factory assistance is established
with the account team; no automatic programme combination or award is asserted.

Confirm eligibility, scope, agreements and written approval before relying on
support. Report approved contributions separately from gross project economics.
The EUR 680k gross build, EUR 2.75m three-year TCO and 1,282% project ROI remain
before funding. Slide 24 shows the combined target and pending-approval status,
without programme-specific funding slides.

Microsoft project support is distinct from the CAP/EU reimbursement responsibility
explained on slide 21 and is not additional operating benefit.

## 4. Adoption of the solution

The claims-operations executive owns adoption and benefit realisation.
**EUR 42k build and EUR 60k/year continuation are already funded.**

| Audience | Adoption action | Success evidence / owner |
|---|---|---|
| Caseworkers and legal staff | Co-design queues, rehearse uncertain/adverse cases, train champions | All in-scope staff assessed before live access / operations and legal |
| Inspectors/control owners | Practise task approval, independent capture and reassessment | Observed end-to-end exercise; independent sample retained / control owner |
| Farmers and advisers | Hungarian plain language, accessible web/mobile, assisted/offline routes | Completion, abandonment, burden and complaints by cohort / farmer services |
| Platform, ML and support | Runbooks, incident/recovery and model rollback drills | Accepted exercises and named ownership / service and model owners |
| Sponsor and finance | Baseline, monthly indicators and quarterly benefit reviews | Signed benefit register and investment decisions / finance |

Targets: 80% weekly use by trained in-scope staff at cohort week eight, and 90%
timely completion of actionable evidence requests. Measure staff use against
eligible work and report assisted/digital channels separately. These service
targets create no new farmer obligations or automatic grounds for adverse action.

Engage and baseline in months 1-2; co-design/champions in months 3-5; role training
and shadow use in months 6-8; then expand by cohort with assisted support.
Use the [pilot comparison and stop criteria](solution-design-answers.md#16-pilot-design).
Keep manual/assisted access, independent validation and appeal rights intact.

## 5. CAF: Cloud Accelerate Factory

[Cloud Accelerate Factory (CAF)][factory] is Microsoft's funded delivery engine
for supported Azure applications, data, infrastructure, security, analytics and
AI-powered agent development. Use it to accelerate selected implementation tasks,
not as a replacement for end-to-end agency/partner ownership.

| Factory scope to nominate | Case application | Agency/partner retain |
|---|---|---|
| Platform foundation | Accepted landing-zone, infrastructure/IaC and deployment tasks | Architecture approval, EU controls, access and environment readiness |
| Data and AI enablement | Supported data/application/AI implementation scenarios, including agent workloads | Bespoke CAP rules/models, national integrations and evidence acceptance |
| Validation and handover | Completed-task validation, configuration documentation and knowledge transfer | End-to-end programme, adoption, operations and human administrative decisions |

Confirm supported scope against Microsoft's [service descriptions][factory-services].
Hands-on delivery requires an active Unified agreement or signed Factory
agreement. Factory uses remote resources, including possible onshore/offshore
delivery; confirm EU data/access arrangements before permitting environment or
claimant-data access. No engagement or technical access is authorised by this case.

Factory assistance contributes to the combined 20% build-cost-offset target in
section 3 only when it replaces priced work. The target is pending eligibility,
scope acceptance and approval; no entire-workload delivery or fixed discount is
promised. Azure consumption and licensing remain in the operating budget.

Deployment, real-data access, model jobs and production changes retain their
engineering and human approval gates. The current WP-001 Bicep candidate is still
unaccepted and undeployed; no infrastructure tests or deployments are rerun.

## 6. Security design and budget coverage

The two Azure-icon presentation views show the target security design. They
retain the maintained AKS/Foundry/Azure ML split and existing administrative
authority. Every security component has a budget allocation above.

### Workload and AI security

- **Application and tools:** authenticate users, authorise each case/parcel,
  minimise prompts, validate typed arguments and reauthorise every tool execution.
  Agents cannot write entitlement, sanction or payment state.
- **Foundry guardrails:** configure prompt/document attack checks and supported
  input/output filters. Test malicious and legitimate Hungarian content.
- **Grounding:** retrieve authorised, versioned CAP rules and registered evidence
  through AI Search and governed storage. Enforce retrieval ACLs, citations,
  as-of references, abstention and human escalation.
- **AI gateway:** APIM Standard v2 provides Entra token checks, managed-identity
  backends, quotas, request/schema limits and approved EU routes. Prevent direct
  bypass; do not share case-response caches between users.
- **Evaluation:** fund additional Content Safety and customer-owned grounding/
  regression checks. Guardrails complement, not replace, tool authorisation.
  Agent/tool safety features include preview controls; do not rely on the
  model-side Groundedness detection preview retiring on 30 April 2027.

Hosted-agent routing through APIM, private reachability, selected controls and
regional support remain design-release checks. The budget funds those controls;
it does not assert that a diagram proves network enforcement.

### Platform security

- **Entra ID P2:** 250 staff, Conditional Access/MFA, PIM, workload identities,
  narrow RBAC and access reviews. Farmer national eID remains authoritative.
- **Application Gateway WAF_v2:** protected TLS ingress to the private AKS
  application tier, retaining Gateway API/app-routing behind the edge.
- **Azure Firewall Standard:** explicit routed outbound rules and diagnostics,
  including approved Copernicus destinations. Private endpoint paths are distinct;
  Standard does not imply Premium TLS inspection/IDPS.
- **Private access and Key Vault:** private endpoints/DNS, managed identities,
  encryption, recovery copies and restore exercises.
- **Defender for Cloud:** posture and selected container, storage, database and
  AI protections, within the EUR 12k/year allocation.
- **Microsoft Sentinel / SOC:** identity, WAF, Firewall, AKS, Defender and app/AI
  signals feed detection, triage and approved response. Sentinel is not in the
  request path, not Copernicus imagery, and not the authoritative case journal.
  Minimise/redact diagnostics; exclude raw claimant prompts/evidence by default.

Solid arrows are request/data paths. Dashed connectors show identity/control or
security signals. Security design changes retain separate release approval;
no infrastructure or tenant configuration is changed by this presentation.

### Icons

Official [Azure icons][azure-icons] v25 and the [Entra icon set][entra-icons] are
embedded as original SVGs with local PNG fallbacks, with unchanged colour,
orientation and proportions. Microsoft diagram/documentation usage terms apply,
not the repository's MIT licence. Azure archive SHA-256:
`f293d99252b3638557dd08ccbff9f2529083473d39b373fb2af29a7200351339`.

## Sources and budget evidence

- [Original fictional case](../case-study-47.md): EUR 60m corrections over three
  years, EUR 2bn payments, 160,000 farmers and outcome ambitions.
- [Cloud/security cost allocations](cloud-cost-model.csv): current EUR 240k/year
  capacity budget. This replaces the earlier Azure scenario range.
- [Solution design and pilot](solution-design-answers.md): governance, safeguards,
  seasonal evaluation and source boundaries.
- Public retail checks, 17 December 2026, EUR/Sweden Central: APIM Standard v2
  unit EUR 1.139419/hour (`6ff2b197-6727-5c48-b623-727e5df3d57e`);
  Firewall Standard deployment EUR 1.139419/hour
  (`e90604a4-719b-454b-879d-b85523882c92`), plus data;
  Application Gateway WAF_v2 fixed EUR 0.4266/hour
  (`9c5304ab-4b6d-5704-bfff-8ca249a4f9d6`) and capacity EUR 0.0131/CU-hour
  (`99da7b31-5db9-52fd-ab54-4b54890fa78e`). Source:
  [Azure Retail Prices API](https://prices.azure.com/api/retail/prices).
  At 8,760 hours/year, one APIM unit is about EUR 9,981; WAF fixed plus 40
  capacity units is about EUR 8,327, within their EUR 12k allocations.
- [Entra public pricing][entra-pricing]: EUR 8.70/user/month annual-subscription
  reference for P2; the case funds 250 staff, EUR 26,100/year.
- Other rows are explicit rounded case-capacity allocations, not newly verified
  service tariffs. Technical references: [AI gateway][ai-gateway],
  [guardrails][guardrails], [Prompt Shields][prompt-shields], [WAF][waf],
  [Firewall][firewall], [Defender][defender], [Sentinel][sentinel] and [Entra][entra].

[factory]: https://partner.microsoft.com/fr-ca/asset/collection/cloud-accelerate-factory
[factory-services]: https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/bade/documents/products-and-services/en-us/azure/Cloud%20Accelerate%20Factory%20-%20Service%20Descriptions%20(2).pdf
[unified]: https://www.microsoft.com/en-us/microsoft-unified
[training]: https://learn.microsoft.com/en-us/training/azure/
[ai-gateway]: https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities
[guardrails]: https://learn.microsoft.com/en-us/azure/foundry/guardrails/guardrails-overview
[prompt-shields]: https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/content-filter-prompt-shields
[waf]: https://learn.microsoft.com/en-us/azure/web-application-firewall/ag/ag-overview
[firewall]: https://learn.microsoft.com/en-us/azure/firewall/overview
[defender]: https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction
[sentinel]: https://learn.microsoft.com/en-us/azure/sentinel/overview
[entra]: https://learn.microsoft.com/en-us/entra/fundamentals/what-is-entra
[entra-pricing]: https://www.microsoft.com/en-ie/security/business/identity-access/microsoft-entra-id
[azure-icons]: https://learn.microsoft.com/en-us/azure/architecture/icons/
[entra-icons]: https://learn.microsoft.com/en-us/entra/architecture/architecture-icons
