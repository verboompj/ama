# Pilot AI infrastructure (Foundry + Azure ML)

Resource-group-scope Bicep for the AMA pilot. Synthetic data only. Pilot/POC advisory validation mode applies (AGENTS.md pilot exception, FND-24); this is not a released production design.

## Layout

- `main.bicep` - orchestration (AVMs + two native modules).
- `modules/foundry-project.bicep` - native `Microsoft.CognitiveServices/accounts/projects@2025-06-01`.
- `modules/access.bicep` - optional role assignments for `principalId`.
- `environments/pilot.bicepparam` - pilot parameters.

## Resources and AVM pins

| Resource | Source |
| --- | --- |
| Log Analytics | `br/public:avm/res/operational-insights/workspace:0.16.2` |
| Application Insights (local auth disabled) | `br/public:avm/res/insights/component:0.8.0` |
| Storage (TLS1_2, no shared key, no public blob) | `br/public:avm/res/storage/storage-account:0.33.4` |
| Key Vault (RBAC, purge protection) | `br/public:avm/res/key-vault/vault:0.15.0` |
| Foundry AIServices account (`allowProjectManagement`, `disableLocalAuth`), deployments `gpt-4.1-mini` 2025-04-14 and `text-embedding-3-large` v1, Standard SKU (regional) | `br/public:avm/res/cognitive-services/account:0.19.3` |
| Azure ML workspace + AmlCompute `cpu-cluster` (min 0 nodes) | `br/public:avm/res/machine-learning-services/workspace:0.15.0` |
| Foundry project | native (no AVM) |
| Role assignments | native (small, avoids extra module surface) |

All versions were checked against `mcr.microsoft.com/v2/bicep/avm/res/<path>/tags/list`.

## Parameters

`location` (swedencentral), `namePrefix` (amaai), `environment`/`workload`/`owner`/`costCenter` tags (pilot/ama/paul.verboom/pilot), `principalId` (empty = skip), `principalType` (User), `publicNetworkAccess` (Enabled), `chatCapacity`/`embeddingCapacity` (10), `computeVmSize` (Standard_DS3_v2), `computeMaxNodes` (2, max 4).

When `principalId` is set it receives Azure AI User and Cognitive Services User on the Foundry account and AzureML Data Scientist on the workspace.

## Outputs (non-secret only)

`foundryAccountName`, `foundryAccountResourceId`, `foundryEndpoint`, `foundryProjectName`, `foundryProjectResourceId`, `foundryProjectEndpoint`, `modelDeploymentNames`, `foundryPrincipalId`, `amlWorkspaceName`, `amlWorkspaceResourceId`, `amlComputeName`, `amlPrincipalId`, `storageAccountName`, `keyVaultName`, `appInsightsName`, `logAnalyticsName`, `grantedPrincipalId`. No keys or connection strings.

## Assumptions

- Public network access is enabled by decision for the pilot; no private endpoints, no network ACL restrictions beyond Azure-services bypass.
- Auth is Entra/managed identity only (`disableLocalAuth` on Foundry, App Insights and the compute; storage shared-key off; AML system datastores use identity).
- Model deployments use `Standard` (regional) SKU in Sweden Central; quota and model availability in the subscription are not verified.
- Name `<prefix>-foundry-<hash>` doubles as the custom subdomain; Key Vault and storage names are truncated to 24 chars.
- The compute cluster uses a public node IP and `remoteLoginPortPublicAccess: Disabled`.

## Results (local checks, bicep 0.49.2)

| Command | Exit code | Bicep version |
| --- | --- | --- |
| `bicep build infra/ai/main.bicep` | 0 (no diagnostics) | 0.49.2 |
| `bicep lint infra/ai/main.bicep` | 0 (no diagnostics) | 0.49.2 |
| `bicep build-params infra/ai/environments/pilot.bicepparam` | 0 | 0.49.2 |

Not run: `az deployment ... validate/what-if`, deployment, any authenticated command.

## Advisory findings

- No architect release, non-author review or work-package plan exists for this package (pilot advisory mode; not blockers).
- No compliance validation (excluded). Public access and non-private networking would not meet a production baseline.
- Locally compiled only; no ARM-side validation, so quota, region/model availability and RP behaviour are untested.

## Known gaps

- The AML AVM 0.15.0 targets a preview API version; behaviour may change on upgrade.
- Foundry project connections, AML-to-Foundry links, RBAC for the AML/compute identities on storage and Key Vault beyond RP defaults, and diagnostic settings are not configured.
- AML with storage shared-key disabled and identity datastores is unverified against a live deployment; revert `allowSharedKeyAccess` if workspace creation fails.
- Container registry is not provisioned (AML creates one on demand).
