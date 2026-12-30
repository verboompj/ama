# FDPO pilot automation (not executed)

**Public/synthetic-data pilot only.** Paul Verboom authorised pipeline authorship
for Sweden Central, subscription `3b482d28-dd69-4075-8065-719a41948ee2`,
tenant `16b3c013-d300-468d-ac64-7eda0820b6d3`. Creating these files did **not**
execute bootstrap, deploy, train, create GitHub settings, commit or push.
Dispatching a non-preview workflow incurs charges and changes Azure/Kubernetes.
Paul is the requesting owner/operator; confirm operational ownership before use.

## Files and execution order

| File | Purpose |
|---|---|
| `.github/workflows/deploy-pilot.yml` | Manual orchestration; `stage=all\|foundation\|ai\|ml\|app`, `what-if-only=true` by default |
| `.github/workflows/_pilot-stage.yml` | Reusable OIDC-authenticated stage, environment `pilot`, artifacts and summaries |
| `.github/workflows/ci-validate.yml` | PR, main push and reusable advisory build/lint/pytest; **no Azure login** |
| `bootstrap-azure-oidc.ps1` | Human-run Windows bootstrap; **mutating, not automatically invoked** |
| `pipeline.py` | Invocation, polling, packaging, diagnostics and output-contract plumbing |
| `test_pipeline.py` | Offline author unit checks; all Azure/Docker calls mocked |

1. Review the uncommitted candidate and current infra/AI/ML/application contracts.
   The existing foundation has unresolved author-contract findings and no live
   acceptance. This pilot uses the repository's advisory exception, not a claim
   that those findings passed. Non-author review and tester snapshot remain pending.
2. With a separately authorised human account, sign in to Azure CLI and GitHub
   CLI. Select the FDPO subscription. The bootstrap caller needs Entra app/SP
   creation/ownership, subscription RBAC administration and repository variable
   administration. Bootstrap uses existing interactive sessions, never a password.
3. Use **PowerShell 7.3+ on Windows**, Azure CLI, GitHub CLI and OpenSSH installed:

   ```powershell
   # Supply actual approved USER/GROUP object IDs, not this pipeline's SP ID.
   # First inspect the plan; -WhatIf performs only read-only context checks.
   .\deploy\bootstrap\bootstrap-azure-oidc.ps1 `
     -OperatorPrincipalId '<operator-object-guid>' -OperatorPrincipalType User `
     -ObserverPrincipalId '<observer-object-guid>' -ObserverPrincipalType Group `
     -AlertEmail '<approved-operations-contact>' -WhatIf
   # Re-run without -WhatIf only after reviewing the requested changes.
   ```

   The script asks for confirmation before mutations. No client secret, password,
   ACR admin key, kubeconfig or storage key is generated. It creates/reconciles
   one Entra app/SP and two exact OIDC federations:
   `repo:verboompj/ama:environment:pilot` and
   `repo:verboompj/ama:ref:refs/heads/main`.
   Azure login uses only `azure/login@v2` with repository/environment variables
   `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`.
4. Manually create/configure GitHub environment **pilot**, required human reviewers,
   and main-only deployment branches; protect main and changes to workflows.
   Bootstrap deliberately does not create GitHub environments or runners.
   **The requested additional main-branch federation also permits a main-branch
   workflow without the environment subject to authenticate.** Environment
   reviewers alone cannot constrain that credential; protect workflow authorship.
   All supplied deployment jobs use `pilot` and reject other repositories/refs.
5. Provide the private Linux app runner described below. Keep it dedicated,
   preferably ephemeral, and never run untrusted PR jobs on it.
6. Human-review and publish the files through the normal repository process.
   Dispatch `foundation` with preview enabled, inspect evidence, then dispatch
   with preview disabled when authorised. Repeat for `ai`, then `ml`, then `app`,
   or choose `all`. A single stage does **not** redeploy its prerequisites.
   `all` sequences foundation → AI → ML → app; actual upstream deployment errors
   stop its dependent stages. Validation never gates a pilot stage.

Concurrency group `ama-fdpo-pilot` serializes dispatches across refs without
cancelling an active deployment. ARM deployments use stable names
`ama-pilot-foundation` and `ama-pilot-ai` so individual stages can resolve the
latest successful upstream output contract. Do not delete those deployment
records until consumers are finished. A failed redeployment can leave partial
resources; inspect actual state before retrying.

## Bootstrap inputs, keys and permissions

The script assigns **Owner at subscription scope**, as explicitly offered in
the assignment. Contributor alone cannot create the foundation's role
assignments. Owner is simpler for this bounded pilot than Contributor plus User
Access Administrator but is broad administrative authority, **not least
privilege for production**. No Entra directory role/API permission is granted to
the pipeline SP. Reduce/remove its Azure authority and both federations after
the pilot. Azure RBAC/Entra federation propagation can take several minutes.

Bootstrap parameters include fixed-target subscription/tenant guards, repository,
environment/branch, app display name (or existing application client ID), approved
operator/observer IDs and their `User|Group` types, alert email and local state
directory. Changing repo/environment/branch also requires changing the workflows'
guards; it is not an implicit authorisation to target another subscription.
Duplicate app names are rejected rather than guessed. Existing federation
subjects/audiences and direct Owner assignment are reconciled on rerun.

Generated material is stored **outside the repository**, by default
`%LOCALAPPDATA%\AMA\pilot-bootstrap`, with Windows ACLs restricted to the current
user, SYSTEM and local Administrators:

- RSA-4096 SSH keypair; only its `ssh-rsa` public line goes to GitHub.
- Two-year self-signed VPN root CA; its **non-exportable private key remains in
  `Cert:\CurrentUser\My`**. Only the public DER `.cer` and continuous Base64
  certificate go into `AMA_VPN_ROOTS_JSON=[{"name":"ama-pilot-root","publicCertData":"…"}]`.
- Public ID/thumbprint state file; no PFX or exported certificate private key.

Run bootstrap again **from the same Windows account/machine/state directory**.
Near-expiry/missing certificate keys and incomplete SSH pairs require explicit
recovery; no automatic rotation is attempted. A VPN root alone is not a usable
client certificate or configured VPN connection. Client issuance, revocation,
network routing and DNS setup are separate human operations.
An existing GitHub SSH public key/VPN root that differs from this machine's
material is rejected rather than silently rotated.

Bootstrap sets the three Azure OIDC variables plus all foundation bindings:
`AMA_TENANT_ID`, `AMA_OPERATOR_PRINCIPAL_ID`, `AMA_OBSERVER_PRINCIPAL_ID`,
`AMA_OPERATOR_PRINCIPAL_TYPE`, `AMA_OBSERVER_PRINCIPAL_TYPE`,
`AMA_SSH_PUBLIC_KEY`, `AMA_ALERT_EMAIL`, `AMA_VPN_ROOTS_JSON`,
`AMA_VPN_REVOKED_CLIENTS_JSON`, `AMA_USER_NODE_COUNT`.
An empty revocation inventory `[]` and user pool count `1` are **initial values
only**; existing variables for these two values are preserved on rerun. Before
every foundation replay reconcile them with approved current live state.
The fixed system pool has two nodes.

Everything generated for GitHub variables is public key/certificate or nonsecret
configuration. The supplied operations contact is still potentially personal
information: use an approved service alias. To conceal it from variable readers,
manually set environment/repository secret `AMA_ALERT_EMAIL`; it takes precedence
over the repository variable. Never put private keys, credentials or connection
strings in these variables, repository files, manifests or artifacts.

## Stage behavior and interface contracts

### Foundation

- Invokes `infra/main.bicep` at **subscription** scope in `swedencentral` using
  unchanged `infra/environments/poc.bicepparam`.
- Bicep is installed at `v0.43.8`. A nonblocking `az deployment sub what-if`
  precedes `az deployment sub create`; a failed preview is reported, not hidden.
- Reads `properties.outputs.foundation.value`. Uses `platformRgId`, `aksRgId`,
  `clusterId`, `registryId`, `loginServer` from this typed output, **not** a
  hardcoded guess at the AKS/ACR names. Resource IDs must be in FDPO.
- Existing foundation RGs are `rg-ama-poc-sec-platform`,
  `rg-ama-poc-sec-aks`; AKS owns its separate node RG. See `infra/README.md`.
  The pipeline changes no module versions, linter configuration or foundation
  network/RBAC settings.

### AI

- Invokes unchanged `infra/ai/main.bicep` with
  `infra/ai/environments/pilot.bicepparam` at **resource-group** scope.
- Uses `AMA_AI_RESOURCE_GROUP` (default `rg-ama-pilot-ai`) and creates that group
  in Sweden Central **only when deploying and absent**, with required tags.
  Existing groups are not retagged. `AMA_AI_DEPLOYMENT` defaults `ama-pilot-ai`.
- What-if runs before create. On a fresh target an AI preview is **BLOCKED**:
  Azure requires the group to exist; preview-only never creates it. A real deploy
  creates the group, reruns advisory what-if and then deploys the root.
- Consumes current AI outputs `amlWorkspaceName`, `amlComputeName`,
  `foundryEndpoint`, `foundryProjectEndpoint`, `foundryProjectName`, plus
  allowlisted public identifiers. It does not publish arbitrary root outputs.
  Current AI parameters enable pilot public endpoints, independently of the
  private foundation. This pipeline does not silently change that AI decision.

### ML

- Reads AML workspace name from AI deployment outputs. Adds/updates the Azure
  CLI `ml` extension; submits `ml/jobs/generate-and-train.yml` using
  `az ml job create`, explicitly selecting `azureml:cpu-cluster`.
- Polls job state every 30 seconds for up to 100 minutes. `Completed` succeeds;
  failed/cancelled jobs fail the deployment stage, not an advisory validation.
  Outputs/logs are downloaded with `az ml job download --all` and published
  even after a training failure where possible. Download failure is advisory.
- Does **not** register/promote a model, deploy an online endpoint, run public
  dataset acquisition, or call a managed model. Those require their own contracts.
- A timeout/cancelled Actions run does not necessarily cancel AML compute/job
  activity. Inspect AML jobs and stop unwanted runs manually.
- Hosted Ubuntu is the default ML runner. For private AML/storage endpoints,
  set `AMA_ML_RUNNER_LABELS` to a JSON label array for an existing networked runner.

### App: private ACR and AKS

The foundation ACR sets `publicNetworkAccess=Disabled`,
`networkRuleBypassOptions=None`, admin credentials disabled. **A hosted-runner
`az acr build` without an approved private Tasks pool will not work.** This
pipeline never enables public registry access, trusted-service bypass or admin
credentials and never creates an agent pool/VM.

Default `AMA_ACR_BUILD_MODE=docker` uses an existing Linux x64 runner with labels
`self-hosted,linux,x64,ama-pilot-private`. Override `AMA_APP_RUNNER_LABELS` with
a JSON array only for another appropriately connected runner. It needs Python,
Azure CLI, Docker/daemon access, outbound GitHub/PyPI/base-image access and:

- Routing to the foundation ACR private endpoint, registry **and regional data**
  endpoint DNS resolution through the approved private DNS/resolver path.
- OIDC identity access to push to the legacy-permissions ACR (Owner includes
  registry push operations); foundation kubelet AcrPull is already in Bicep.
- ARM connectivity for AKS Run Command. Direct AKS API connectivity is unnecessary.

Each `src/<service>/Dockerfile` builds/pushes
`<foundation-login-server>/ama/<service>:sha-<full-git-sha>`.
`AMA_APP_BUILD_CONTEXT=repository` defaults to the repository root, matching
the current Dockerfiles' `COPY src/...` and shared `src/common` paths. Use
`service` only if a later approved packaging contract is self-contained.
No `latest` tag is used.
`az acr login` uses the OIDC-authenticated principal; no ACR admin password or
client secret. Per-run Azure/Docker credential directories live in runner temp
and are removed in an always-run step; ephemeral runners are still preferred.

Optional **ACR Tasks path**: set `AMA_ACR_BUILD_MODE=tasks` and
`AMA_ACR_AGENT_POOL=<existing-private-pool>` only after an operator provisions
and validates a dedicated private-network pool, its DNS/egress and task identity
permissions in the target region. Then each Dockerfile uses `az acr build
--agent-pool …`. Availability, task service dependencies and billing need separate
review. If that path is unavailable/fails, use the default networked Docker
build/push path; **do not weaken the registry firewall to make it work**.

Application manifests are read recursively from `deploy/apps/**/*.yml|yaml`;
the pipeline does not author or mutate them. This is a raw-manifest contract,
not a Helm/Kustomize renderer: do not mix base/overlay sets. It renders public
`${ACR_LOGIN_SERVER}`, `${IMAGE_TAG}`/`${APP_TAG}`, `${AZURE_SUBSCRIPTION_ID}`,
`${AZURE_TENANT_ID}`, `${AZURE_RESOURCE_GROUP}`, `${AML_WORKSPACE_NAME}`,
`${FOUNDRY_ENDPOINT}`, `${FOUNDRY_PROJECT_ENDPOINT}`, `${FOUNDRY_PROJECT_NAME}`,
`${FOUNDRY_MODEL_DEPLOYMENT}`, `${CASE_CLIENT_ID}`, `${EVIDENCE_CLIENT_ID}`,
`${SCORING_CLIENT_ID}`, `${BFF_CLIENT_ID}`
tokens in a temporary bundle. It updates containers with an image basename
matching the service directory. Built images without matching manifests are
recorded as NOT RUN for deployment coverage (for example the agent definition
export image is not an AKS-hosted agent runtime). At least one app image must match.
Unknown uppercase `${…}` placeholders and inline `kind: Secret` are rejected
as deployment-contract errors, not ignored.

The model deployment defaults to the first AI `modelDeploymentNames` output
(the current chat deployment) or explicit `AMA_FOUNDRY_MODEL_DEPLOYMENT`.
Set repository/environment variables `CASE_CLIENT_ID`, `EVIDENCE_CLIENT_ID`,
`SCORING_CLIENT_ID`, `BFF_CLIENT_ID` to the app owner's preprovisioned **workload**
identity client IDs; these are public identifiers, not credentials. The pipeline
does not reuse its deployment Owner identity for pods. Missing bindings are
reported before any image build. Namespace resources are ordered first on a
fresh apply. The current single Kustomization lists the same raw YAML files;
no overlays/patches are applied by this runner.

The app owner must supply the Namespace (default `ama-pilot`, configurable with
`AMA_APP_NAMESPACE`), workload identity/ServiceAccount and external secret
references, ingress, runtime endpoint/model routing, and any required runtime
RBAC/federations. OIDC deployment login is **not** pod workload identity.
No kubeconfig, `az aks get-credentials` or cluster admin key is used.
`az aks command invoke --file <temporary-bundle>` applies manifests and waits
for each Deployment rollout; **remote `exitCode` is checked**, not just Azure CLI
success. Public rendered manifests are not retained as artifacts.
Run Command requires the feature enabled, RBAC `runcommand/action` and
`commandResults/read`, schedulable capacity, image pulls and cluster egress.
Microsoft documents it as an interactive/operator facility, not general-purpose
programmatic access; this is the explicitly requested pilot mechanism. For a
durable release pipeline use an approved private API path/GitOps design instead.
Jobs/StatefulSets and application behavior need their own acceptance checks.

## Advisory validation and evidence

CI builds **and lints every `infra/**/*.bicep`**, including AI and modules; outputs
go to temporary directories, not tracked `.json` files. No rules are suppressed.
CI installs scoped requirements and runs pytest separately across `ml/` and
`src/`, with JUnit diagnostics. Missing directories or no collected tests are
findings, never fabricated passes. These are new pilot checks, not a reset or a
claim of success for WP-001's previously exhausted author-contract suite.
No compliance-standard scan or compliance agent is included.

All CI validation steps, what-if, output downloads and artifact publication are
nonblocking (`continue-on-error` or explicit equivalent). Auth/tool failures in a
preview-only run are advisory. Actual deployment/build/push/training/apply errors
and required deploy-time auth/tool/contract failures fail the relevant stage.
An advisory preview failure never becomes an approval. Preview-only dispatches
**never** create a group, run ARM create, build/push, submit ML, or apply Kubernetes.
Selecting `ml` or `app` with preview enabled intentionally runs neither stage.

In the Actions run, see the **job summaries**, step logs, and 7-day artifacts:

- `pilot-validation-<run>-<attempt>`: Bicep build/lint logs, pytest logs/JUnit,
  tool/package versions, per-check status and CI step outcomes.
- `pilot-<stage>-<run>-<attempt>`: `<stage>-what-if.log` (raw JSON + stderr/exit
  status), deployment diagnostics, allowlisted resource interfaces, image map,
  remote AKS response, AML job name and downloaded outputs as applicable.

Missing artifacts/upload failures remain visible in Actions step outcomes and
must be reported as missing evidence, not PASS. Preserve approved evidence
elsewhere before expiry if needed. Artifacts contain infrastructure metadata
and synthetic training outputs, never intentional credentials; review the roots
and ML logging before changing inputs to anything sensitive. Operations-contact
values are redacted by the helper. Full create responses and arbitrary AI outputs
are not published. Do not introduce key/connection-string outputs to the roots.

Third-party action refs checked read-only through GitHub API on 2026-12-30:
`actions/checkout@v4` → `11d5960a326750d5838078e36cf38b85af677262`,
`actions/setup-python@v5` → `a26af69be951a213d495a4c3e4e4022e16d87065`,
`actions/upload-artifact@v4` → `ea165f8d65b6e75b540449e92b4886f43607fa02`.
These three use full verified SHAs. **`azure/login@v2` uses its major tag**:
its API lookup returned HTTP 403 (organisation SAML enforcement). No SHA was
invented. Reverify and pin it during review when the read-only API is accessible.

## Duration, cost, recovery and cleanup

Indicative timings, **not an SLA or price quote**: foundation often 30–90+ minutes
(VPN gateway/Firewall and AKS dominate); AI 10–30+ minutes subject to model/SKU
availability/quota; first AML run 10–45+ minutes for environment build/scale-out;
app builds/deploy 5–20+ minutes plus private-runner queue time. Foundation/AI
stages time out after 180 minutes; partial Azure operations may still finish.

Firewall, VPN gateway, NAT/public IPs, private DNS/resolver/endpoints, ACR Premium
and **three initial AKS nodes** incur standing charges even when idle. AI model
capacity/inference, logs/storage, AML VMs and optional Tasks pools add costs.
Zero-min AML nodes do not make the entire pilot free. Check FDPO quotas, policy,
model availability in Sweden Central and budget before dispatch. No automatic
cost guard, scaling-down or destructive cleanup workflow is installed.

Rollback is not transactional:

- App: inspect remote results, then redeploy a reviewed previous revision/image
  or have an operator use Kubernetes rollout undo through the approved path.
  ARM/apply may already have changed some resources before failure.
- ML: retain the previous serving model; training does not automatically promote.
  Cancel unwanted AML jobs explicitly; a stopped workflow is insufficient.
- Infra: review changes and redeploy a known approved template/parameter revision.
  Reconcile live node count and VPN roots/revocations first. Deleting an ARM
  deployment record does **not** delete its resources.
- Final teardown is a **separately confirmed destructive operator action**.
  Delete the AI RG (`rg-ama-pilot-ai` unless overridden), then the AKS RG from
  `foundation.aksRgId`, then the platform RG from `foundation.platformRgId`.
  Deleting AKS normally deletes its managed node RG; inspect for residual
  disks/IPs/RGs/locks and costs. Do not blindly delete a shared/external group.
  Purge-protected Key Vaults can remain soft-deleted for the retention period
  and block immediate same-name recreation. Inspect retained data before cleanup.
- Remove the subscription Owner assignment, both app federations and the dedicated
  app/SP only after checking no other approved use. Remove pilot runner registration,
  GitHub public variables and obsolete local keys/certificates deliberately.
  Bootstrap itself does not install a cleanup trap that could destroy resources.

## Author checks / handoff limitations

Base revision at start: `5e812c3af411f4488b5e6936eb04590bd9f6d4d4`.
Candidate is **uncommitted working-tree files** in the two assigned write areas;
tester/coordinator must preserve the exact bytes/revision before independent review.
Other writers' work and previously modified repository files were not edited.
No infrastructure module was added/changed (module inventory: not applicable).

Local authoring loop `build-pipelines-local`, attempt 1: YAML parse of all three
workflows, Python AST parse and PowerShell AST parse **PASS**; `actionlint`
**NOT RUN** (not installed). Attempt 2: 11 offline helper unit tests **PASS**.
Attempt 3: repeated all 11 offline tests, YAML/Python/PowerShell parses and
`git diff --check` **PASS**. No live validation was included in these attempts.
Attempt 4: expanded 14 offline tests (including actual-context guard, workload-ID
preflight and namespace/tag rendering), YAML structure/action refs, Python AST,
PowerShell AST and all authored-file whitespace **PASS**. No Azure operations ran.
Attempt 5 (final executable candidate): all 14 offline tests, YAML structure/action
refs, Python/PowerShell AST, authored-file whitespace and `git diff --check`
**PASS**. Author loop consumed 5 attempts; remaining 0. No failing local check was
relabelled as passed. Only this evidence paragraph changed after the final check.
No package/tool installation was performed locally; YAML parsing used the
already-installed Azure CLI Python's PyYAML 6.0.4. Subsequent final checks and
any remaining findings are reported in the assignment handoff.
These checks do not substitute for GitHub's workflow engine or Azure validation.
Role routing: consequential engineering assignment; actual runtime model identity
is not independently exposed by this execution environment; no model availability
claim or independent specialist approval is made.

Pending integrations for the coordinator, tester and owning writers:

- Downstream AI/ML/app files are being authored concurrently. Freeze and inspect
  actual output keys, Docker build context, manifest tokens and job output
  contents before dispatch; no downstream writer's files are frozen by this task.
  At final integration the AML command spec and four AKS service manifests were
  present and read; the renderer was aligned to their `APP_TAG`, `ama-pilot`
  namespace and four workload client-ID tokens. Agent Dockerfile is build-only.
- AI storage has shared-key access disabled. AML job source/output access needs
  scoped **Storage Blob Data Contributor** (or narrower data-role design) for
  submitting/job/compute identities as appropriate; **Owner alone does not grant
  Blob data actions**. The AI owner must author/confirm these RBAC dependencies
  in Bicep. This runner does not silently create RBAC outside the resource graph.
- App workload identity/runtime role assignments, model/scoring artifact delivery,
  and model promotion remain the application/ML/infra writers' contracts. The
  workflow downloads AML outputs for evidence but does not assume how a container
  consumes the trained model.
- Current manifests require four workload client-ID variables/federations that
  the foundation/AI outputs do not provide. Their declared namespace is
  `ama-pilot`; changing only the runner's default namespace does not rewrite it.
  The scoring Dockerfile currently expects the reviewed ML bundle mounted at
  `/opt/ama-ml`; the pipeline does not manufacture that volume or a new scorer.
- Live network paths, AKS version/quota, regional model availability, private ACR
  runner/pool, AML identity access and live release success are **NOT RUN**.
- Required scoped non-author/security review is pending; no compliance scan was
  requested or run. No Azure/Entra/GitHub resource or setting was created here.
- No session SQL tool/database was provided to this author; coordinator must mark
  assignment `build-pipelines` done (or blocked if accepting a different disposition).

Public technical references consulted 2026-12-30:
[private ACR/Tasks limitations](https://learn.microsoft.com/azure/container-registry/container-registry-private-link),
[AKS Run Command](https://learn.microsoft.com/azure/aks/access-private-cluster),
[federated credentials](https://learn.microsoft.com/entra/workload-id/workload-identity-federation-create-trust),
[AML output download](https://learn.microsoft.com/azure/machine-learning/how-to-manage-inputs-outputs-pipeline#download-outputs).
