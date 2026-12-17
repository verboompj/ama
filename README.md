<p align="center">
  <img src="assets/ama-logo.png" alt="AMA — Azure Master Architect" width="160">
</p>

<h1 align="center">AMA — Azure Master Architect</h1>

<p align="center">
  A working case-study repository exploring agentic AI solution design on Azure,
  grounded in real-world public-sector regulatory and geospatial-data constraints.
</p>

---

## Repository Index

| Start here | What it contains |
|---|---|
| [Case overview](case/README.md) | Whole-case visual and scope boundaries |
| [Current example presentation: Field & File 1.2](presentations/field-and-file/Field%20%26%20File%20-%20Agentic%20CAP%20Verification%201.2.pptx) | 28-slide walkthrough, including two Azure-icon security diagrams, cloud and build costs, consolidated TCO/ROI, Microsoft funding options, adoption and Cloud Accelerate Factory |
| [Investment, benefits and adoption case](case/casestudy/business-case.md) | EUR 680k build, EUR 240k/year cloud and security, EUR 690k/year whole-service operation, ROI and adoption |
| [CAP, claims and controls glossary](docs/delivery/cap-claims-and-controls.md) | Domain terms and acronyms |
| [Claim and payment calendar](docs/research/cap-claim-and-payment-calendar.md) | Annual cycle, target timeline and payment measures |
| [Architecture index](docs/architecture/README.md) | Proposed architecture, decision flows and editable diagrams |
| [Farmer journey prototype](prototypes/farmer-journey/README.md) | Clickable journey using synthetic data |
| [Development approach](#development-approach) and [delivery team](docs/delivery/README.md) | Spec-driven process, agent roles, skills and prompts |
| [Implementation status](#current-implementation-status) and [work-package ledger](delivery/releases/WP-001/ledger.md) | Foundation evidence, blockers and remaining gates |

## Purpose

This repository is built around **Case Study 47**: a capstone case brief describing an
agentic AI system to verify EU Common Agricultural Policy (CAP) subsidy claims using
Copernicus (Sentinel) satellite imagery, for a fictional Hungarian paying agency.

The original case brief (`case/case-study-47.md` and its source scan
`case/case-study-47.jpg`) sets the scenario: the business challenge, the proposed
agentic architecture brief, expected outcomes, and the business case, as issued for the
capstone exercise.

The [whole-case visual](./case/README.md) connects business context, personas,
use cases, technology context, applications, machine learning and Azure in one
picture, with governance and human authority across the lifecycle.

Everything else in this repository — case understanding write-ups, solution design
questions, regulatory research, Copernicus reference material, and the proposed AI
architecture — is participant work produced *in response to* that case, not part of the
original material.

The repository also includes a detailed
[persona and use-case catalog](./docs/Persona/personas-and-use-cases.md) covering farmers,
government officials, auditors, compliance roles, and technical operators.
The original [Field & File theme and persona map](./docs/Persona/farm-theme-and-persona-map.md)
turns those roles into a seasonal farm narrative with its own logo, visual identity,
colour system, and presentation guidance.
The research section includes a background guide to the
[CAP claim process and its equality and inequality effects](./docs/research/cap-claim-process-and-equity.md)
within countries, between EU Member States, and between EU and non-EU producers.
The [CAP claim and payment calendar](./docs/research/cap-claim-and-payment-calendar.md)
explains how spring claims, seasonal monitoring, autumn advances, and final payments
relate to sowing, harvest, and evidence validation.
The [evidence-validation storyline](./docs/copernicus/crop-classification/evidence-validation-storyline.md)
connects normal farmer-photo capture, exception handling, and random validation to the
[independent ground/drone process](./docs/copernicus/crop-classification/drone-survey-validation-process.md).
The [business-process flow](./docs/architecture/business-process-flow.md) maps those
activities to their owners and carries the claim through advance, final calculation,
payment reconciliation, and appeal safeguards.
The [decision-agent contract](./docs/architecture/decision-agent-architecture.md)
connects registered evidence and Azure ML ratings to controlled assessment,
farmer/field follow-up and correlated case records. The
[Azure-icon deployment overview](./docs/architecture/azure-deployment-overview.png)
and [decision-agent flow](./docs/architecture/decision-agent-flow.png) show the current
proposed target: Foundry-hosted custom agents with AKS application and rules services.
Editable diagram sources and hosting-change context are in the
[architecture index](./docs/architecture/README.md).
The [prototype collection](./prototypes/README.md) holds interactive journey drafts.
The [farmer journey draft](./prototypes/farmer-journey/README.md) adds a self-contained
clickable UX walkthrough using the Field & File logo and synthetic case data.

The current 28-slide example,
[Field & File - Agentic CAP Verification 1.2](./presentations/field-and-file/Field%20%26%20File%20-%20Agentic%20CAP%20Verification%201.2.pptx),
covers the current process, proposed service journey, five runtime agent roles,
evidence and human authority, Azure architecture and staged-pilot proposal. Its
[expanded business case](case/casestudy/business-case.md) adds a EUR 680k/eight-month
build breakdown, complete security-inclusive operating budget, combined three-year TCO/ROI,
Microsoft funding options, adoption and Cloud Accelerate Factory. Two proposed Azure-icon security
diagrams cover workload/AI gateway/grounding controls and platform protection.
The selected fictional-case budget includes the security stack: EUR 240k/year
cloud/security within EUR 690k/year whole-service operation. The 95% corrections
reduction is the benefit target. Microsoft funding and Factory support target a
combined 20% build-cost offset (EUR 136k), pending approval. Gross TCO and ROI
remain before funding.
The delivery roadmap connects the eight-month build to CAP baselining, secure
parcel evidence, connected claims and service readiness, with a full claim-cycle
pilot before national expansion.
[Version 1.1](./presentations/field-and-file/Field%20%26%20File%20-%20Agentic%20CAP%20Verification%201.1.pptx)
is preserved unchanged. Earlier decks, including the
[28-slide Ministry presentation](./presentations/field-and-file/old/ministry-of-agriculture-v4.pptx),
are retained in the [presentation archive](./presentations/field-and-file/old/).
The [HTML companion](./presentations/field-and-file/index.html) is a separate,
unversioned presentation, not an export of the current PowerPoint.

The [Azure delivery team](./docs/delivery/README.md) defines nine development agents,
shared repository skills, a staged task backlog, and explicit architecture-to-Bicep
handover gates. The first foundation Bicep templates now exist; independent local
acceptance, Azure execution and GitHub Actions remain separate, later work.
The [`delivery/` workspace](./delivery/README.md) holds operating contracts, plans
and work-package evidence.
Its [work-package records](./delivery/releases/README.md) and
[templates](./delivery/templates/) support that workflow; a directory under
`releases/` is not evidence of release approval or deployment.
Native [agent profiles](./.github/agents/), [skills](./.github/skills/) and
[phase prompts](./.github/prompts/) live under `.github/`.
The [process screenshots](./docs/deployment/process/) are reference images, not
deployment records.
The [workload guidance](delivery/workload-guidance.md) and
[multi-agent framework and orchestration](delivery/multi-agent-framework.md)
separate Azure solution standards from development-agent collaboration.
The [workload validation catalogue](delivery/workload-checks.md) defines concrete
checks and evidence for design review, local acceptance and later Azure/live stages.
The [AI/ML checks](delivery/ai-ml-checks.md) cover runtime applications,
data/model quality and reproducibility. The
[first implementation slice](delivery/first-implementation-slice.md) defines
the proposed public-data crop-evidence target and decisions needed before execution.

## Development Approach

This repository uses a **custom spec-driven, agent-assisted engineering process**
built on GitHub Copilot custom agents, repository skills and phase prompts.
Requirements, reviewed designs and approved plans guide implementation, followed
by independent validation and human release decisions. Coordination and gates are
procedural, not automatically enforced.

It does not currently use GitHub Spec Kit or Microsoft Agent Framework. The
proposed customer runtime uses Foundry Agent Service, separately from the
development-agent tooling.

See [Multi-Agent Framework and Orchestration](delivery/multi-agent-framework.md)
for the coordinator-led specialist model, handoffs and evidence gates.

## Current Implementation Status

**WP-001 is an ARM-only, non-production technical-validation PoC, not a compliant
or production-ready deployment.** Its [design and implementation plan were
approved and released for local IaC authoring](delivery/releases/WP-001/design-release.md).
The [foundation templates](infra/README.md) contain a subscription root and nine
modules for private AKS, networking, certificate VPN, DNS, ACR, Key Vault,
identities and monitoring, using twenty pinned published AVMs and documented
native-resource exceptions.

All ten Bicep files compile, restore and lint complete with documented warnings,
and both parameter files compile with **synthetic bindings only**. The author
contract suite fails in its ARM-expression evaluator; its five-attempt budget is
exhausted. **The candidate is not locally validated or deployment-ready.**
Independent acceptance, architect conformance and matching operational
documentation remain pending. See the [implementation results](delivery/releases/WP-001/implementation.md)
and [current ledger](delivery/releases/WP-001/ledger.md) for the exact blocker,
evidence and remaining approvals.

The agreed delivery sequence is **infrastructure -> Azure ML -> application/runtime**,
with separate scopes and approvals. No Azure foundation deployment, ML job,
Foundry deployment or application release has occurred under WP-001.
Historical security/compliance requirements remain available as reference;
the technical PoC does not claim certification or waive applicable obligations.

## Repository Structure

```
.
├── AGENTS.md                # Shared engineering-agent instructions
├── .github/
│   ├── agents/              # Nine native Copilot agent profiles
│   ├── skills/              # Eight reusable repository-local procedures
│   └── prompts/             # Twelve explicit phase entry points
├── delivery/                # Operating contracts, checks & plans (see README.md)
│   ├── releases/            # Work-package records; directory presence is not approval
│   │   └── WP-001/          # Foundation design release, implementation & blocked checks
│   └── templates/           # Assignment, design, plan, review & handoff forms
├── infra/                   # Compiling foundation IaC; not locally accepted or deployed
│   ├── main.bicep           # Subscription root for the two project resource groups
│   ├── modules/             # Nine logical Bicep modules with pinned AVMs/native gaps
│   ├── environments/        # Local protected-context parameter bindings
│   └── tests/               # Synthetic fixture & currently failing author contracts
├── case/                    # Original sources alongside distinct participant work
│   ├── case-study-47.md     # Original case brief; .jpg is its source scan
│   ├── README.md            # Participant whole-case visual guide
│   ├── case-overview.excalidraw # Editable participant visual; .png/.svg viewing copies
│   ├── casestudy/           # Participant case understanding & design questions
│   └── rubrik/              # Original assessment rubric (Markdown & Word)
├── docs/
│   ├── architecture/        # Architecture index; Foundry agents, AKS services & Azure ML
│   ├── copernicus/          # Copernicus data/services/tools inventory
│   ├── delivery/            # Team usage, role catalogue, context & CAP glossary
│   │   └── cap-claims-and-controls.md # Domain terms and acronyms
│   ├── deployment/
│   │   └── process/         # Reference screenshots; not deployment evidence
│   ├── Persona/             # Role-based personas, requirements & journeys
│   ├── regulatory-compliance/ # Regulatory & legal framework summaries
│   └── research/            # Supporting research notes
│       └── cap-claim-and-payment-calendar.md # Annual and target payment timelines
├── prototypes/              # Interactive drafts, not production applications
│   ├── README.md            # Prototype catalogue
│   └── farmer-journey/
│       ├── README.md        # Prototype guide
│       └── index.html       # Self-contained interactive UX draft
├── presentations/           # Current example deck, HTML companion & archives
│   └── field-and-file/
│       ├── Field & File - Agentic CAP Verification 1.2.pptx # Current 28-slide example
│       ├── Field & File - Agentic CAP Verification 1.1.pptx # Preserved prior version
│       ├── old/             # Previous CAP deck and ministry-of-agriculture-v4.pptx
│       └── index.html       # Existing separate unversioned HTML companion
└── assets/                  # Repository media (logo, etc.)
```

## Who This Is For

Solution architects, AI engineers, and anyone studying how to design agentic AI systems
against real regulatory and data constraints — using Azure AI, Azure Kubernetes Service,
and Copernicus Earth observation data as the concrete example.

## License

Licensed under the [MIT License](./LICENSE).

---

<p align="center">
  <sub>
    ⚠️ <strong>Fictive case study.</strong> The case organisation, personas, figures, and scenario are illustrative and used for solution-design practice only.
    No real claimant or personal case data is used. Public institutions, legislation, and published campaign information are referenced as research, separately from the fictional scenario.<br>
    Maintained as part of the <strong>AMA (Azure Master Architect)</strong> initiative.
  </sub>
</p>
