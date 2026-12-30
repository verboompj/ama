#Requires -Version 7.3
<#
.SYNOPSIS
Operator-run, idempotent FDPO pilot OIDC bootstrap. THIS SCRIPT MUTATES ENTRA,
AZURE RBAC AND GITHUB VARIABLES. It has not been executed by the pipeline author.
.DESCRIPTION
Run on Windows after interactive az/gh login. No client secret is created.
Owner is assigned at subscription scope because the subscription foundation
creates resource groups, identities and role assignments. This is intentionally
broad pilot authority: protect the pilot environment/main branch and remove it
when finished. No paid infrastructure, GitHub environment or runner is created.
#>
[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'High')]
param(
    [guid] $SubscriptionId = '3b482d28-dd69-4075-8065-719a41948ee2',
    [guid] $TenantId = '16b3c013-d300-468d-ac64-7eda0820b6d3',
    [ValidatePattern('^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$')]
    [string] $Repository = 'verboompj/ama',
    [ValidatePattern('^[A-Za-z0-9_.-]+$')]
    [string] $Environment = 'pilot',
    [ValidatePattern('^[A-Za-z0-9_./-]+$')]
    [string] $Branch = 'main',
    [ValidatePattern('^[A-Za-z0-9_.-]+$')]
    [string] $DisplayName = 'ama-fdpo-pilot-github',
    [guid] $ExistingApplicationClientId = [guid]::Empty,
    [Parameter(Mandatory)] [guid] $OperatorPrincipalId,
    [Parameter(Mandatory)] [guid] $ObserverPrincipalId,
    [Parameter(Mandatory)] [ValidateSet('User', 'Group')]
    [string] $OperatorPrincipalType,
    [Parameter(Mandatory)] [ValidateSet('User', 'Group')]
    [string] $ObserverPrincipalType,
    [Parameter(Mandatory)] [ValidatePattern('^[^@\s]+@[^@\s]+\.[^@\s]+$')]
    [string] $AlertEmail,
    [string] $LocalStateDirectory = (Join-Path $env:LOCALAPPDATA 'AMA\pilot-bootstrap')
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandArgumentPassing = 'Standard'

function Invoke-Checked {
    param([string] $FilePath, [string[]] $Arguments)
    $result = & $FilePath @Arguments
    if ($LASTEXITCODE -ne 0) {
        # Do not echo arguments: the public operations contact need not appear in logs.
        throw "$FilePath failed (exit $LASTEXITCODE). Inspect its diagnostic above."
    }
    return ($result -join "`n")
}

foreach ($tool in @('az', 'gh', 'ssh-keygen', 'icacls')) {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) {
        throw "Required tool missing: $tool"
    }
}
if (-not $IsWindows) { throw 'Run this bootstrap on Windows (certificate store required).' }
if ($OperatorPrincipalId -eq $ObserverPrincipalId -and
    $OperatorPrincipalType -ne $ObserverPrincipalType) {
    throw 'The same principal ID must have the same principal type.'
}
if ($SubscriptionId -ne [guid]'3b482d28-dd69-4075-8065-719a41948ee2' -or
    $TenantId -ne [guid]'16b3c013-d300-468d-ac64-7eda0820b6d3') {
    throw 'Only the authorised FDPO target is supported by this assignment.'
}

# Read-only context check. No implicit interactive login or subscription switching.
$account = Invoke-Checked az @('account', 'show', '-o', 'json') | ConvertFrom-Json
if ([guid]$account.id -ne $SubscriptionId -or [guid]$account.tenantId -ne $TenantId) {
    throw 'Select the FDPO subscription in your Azure CLI before invoking this script.'
}
$null = Invoke-Checked gh @('auth', 'status')
$repoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')).TrimEnd('\') + '\'
$local = [IO.Path]::GetFullPath($LocalStateDirectory).TrimEnd('\')
if (($local + '\').StartsWith($repoRoot, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Local state/private SSH key MUST be outside the repository.'
}
if (-not $PSCmdlet.ShouldProcess(
    "$Repository / $TenantId / $SubscriptionId",
    'Create/reconcile OIDC app+SP+two federated credentials, assign Owner, create local public-key material, set repository variables'
)) { return }

$null = New-Item -ItemType Directory -Path $local -Force
$identity = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$null = Invoke-Checked icacls @(
    $local, '/inheritance:r', '/grant:r',
    "${identity}:(OI)(CI)F", '*S-1-5-18:(OI)(CI)F', '*S-1-5-32-544:(OI)(CI)F'
)

if ($ExistingApplicationClientId -ne [guid]::Empty) {
    $app = Invoke-Checked az @(
        'ad', 'app', 'show', '--id', "$ExistingApplicationClientId", '-o', 'json'
    ) | ConvertFrom-Json
} else {
    $apps = @(Invoke-Checked az @(
        'ad', 'app', 'list', '--display-name', $DisplayName, '-o', 'json'
    ) | ConvertFrom-Json | Where-Object displayName -eq $DisplayName)
    if ($apps.Count -gt 1) {
        throw 'Multiple matching applications. Specify -ExistingApplicationClientId; no duplicate is created.'
    }
    if ($apps.Count -eq 1) {
        $app = $apps[0]
    } else {
        $app = Invoke-Checked az @(
            'ad', 'app', 'create', '--display-name', $DisplayName,
            '--sign-in-audience', 'AzureADMyOrg', '-o', 'json'
        ) | ConvertFrom-Json
    }
}
$servicePrincipals = @(Invoke-Checked az @(
    'ad', 'sp', 'list', '--filter', "appId eq '$($app.appId)'", '-o', 'json'
) | ConvertFrom-Json)
if ($servicePrincipals.Count -gt 1) { throw 'Ambiguous service principal result.' }
if ($servicePrincipals.Count -eq 0) {
    $sp = Invoke-Checked az @('ad', 'sp', 'create', '--id', $app.appId, '-o', 'json') |
        ConvertFrom-Json
} else {
    $sp = $servicePrincipals[0]
}

$credentials = @(Invoke-Checked az @(
    'ad', 'app', 'federated-credential', 'list', '--id', $app.id, '-o', 'json'
) | ConvertFrom-Json)
$subjects = [ordered]@{
    "github-$Environment" = "repo:${Repository}:environment:${Environment}"
    'github-main-branch' = "repo:${Repository}:ref:refs/heads/${Branch}"
}
foreach ($entry in $subjects.GetEnumerator()) {
    $desired = @{
        name = $entry.Key
        issuer = 'https://token.actions.githubusercontent.com'
        subject = $entry.Value
        audiences = @('api://AzureADTokenExchange')
        description = 'AMA synthetic/public-data pilot; no client secrets'
    }
    $existing = @($credentials | Where-Object name -eq $entry.Key)
    if ($existing.Count -gt 1) { throw "Duplicate federated credential: $($entry.Key)" }
    if ($existing.Count -eq 1 -and $existing[0].issuer -eq $desired.issuer -and
        $existing[0].subject -eq $desired.subject -and
        (@($existing[0].audiences) -join ',') -eq 'api://AzureADTokenExchange') {
        continue
    }
    $file = Join-Path $local "federation-$($entry.Key).json"
    try {
        [IO.File]::WriteAllText($file, ($desired | ConvertTo-Json -Depth 5))
        if ($existing.Count -eq 1) {
            $null = Invoke-Checked az @(
                'ad', 'app', 'federated-credential', 'update', '--id', $app.id,
                '--federated-credential-id', $existing[0].id, '--parameters', $file, '-o', 'none'
            )
        } else {
            $null = Invoke-Checked az @(
                'ad', 'app', 'federated-credential', 'create', '--id', $app.id,
                '--parameters', $file, '-o', 'none'
            )
        }
    } finally {
        Remove-Item -LiteralPath $file -Force -ErrorAction SilentlyContinue
    }
}

$scope = "/subscriptions/$SubscriptionId"
$ownerRoleId = '8e3af657-a8ff-443c-a75c-2fe8c4bcb635'
$assignments = @(Invoke-Checked az @(
    'role', 'assignment', 'list', '--assignee', $sp.id, '--scope', $scope, '-o', 'json'
) | ConvertFrom-Json | Where-Object {
    $_.scope -ieq $scope -and $_.roleDefinitionId.EndsWith("/$ownerRoleId")
})
if ($assignments.Count -eq 0) {
    $null = Invoke-Checked az @(
        'role', 'assignment', 'create', '--assignee-object-id', $sp.id,
        '--assignee-principal-type', 'ServicePrincipal', '--role', $ownerRoleId,
        '--scope', $scope, '-o', 'none'
    )
}

# AKS requires an RSA-format public SSH key. The private key never leaves this folder.
$sshPath = Join-Path $local 'aks-pilot-rsa'
if ((Test-Path $sshPath) -xor (Test-Path "$sshPath.pub")) {
    throw 'Incomplete local SSH key pair. Recover it; do not silently replace a live key.'
}
if (-not (Test-Path "$sshPath.pub")) {
    $null = Invoke-Checked ssh-keygen @(
        '-t', 'rsa', '-b', '4096', '-f', $sshPath, '-N', '', '-C', 'ama-pilot-aks'
    )
}
$publicSsh = (Get-Content -LiteralPath "$sshPath.pub" -Raw).Trim()
if (-not $publicSsh.StartsWith('ssh-rsa ')) { throw 'Expected RSA public key.' }

# The non-exportable VPN CA private key stays in CurrentUser\My on this machine.
$friendlyName = "AMA pilot VPN root $SubscriptionId"
$roots = @(Get-ChildItem Cert:\CurrentUser\My | Where-Object FriendlyName -eq $friendlyName)
if ($roots.Count -gt 1) { throw 'Multiple local VPN roots; reconcile deliberately before replay.' }
if ($roots.Count -eq 1) {
    $cert = $roots[0]
    if (-not $cert.HasPrivateKey -or $cert.NotAfter -le (Get-Date).AddDays(30)) {
        throw 'Existing VPN root is missing its key or near expiry. Plan explicit certificate rotation.'
    }
} else {
    $cert = New-SelfSignedCertificate -Type Custom -Subject 'CN=AMA-Pilot-VPN-Root' `
        -FriendlyName $friendlyName -KeySpec Signature -KeyExportPolicy NonExportable `
        -KeyUsage CertSign, CRLSign, DigitalSignature -KeyLength 2048 -HashAlgorithm SHA256 `
        -NotAfter (Get-Date).AddYears(2) -CertStoreLocation 'Cert:\CurrentUser\My' `
        -TextExtension @('2.5.29.19={critical}{text}ca=1&pathlength=1')
}
$null = Export-Certificate -Cert $cert -FilePath (Join-Path $local 'vpn-root-public.cer') -Force
$vpnJson = ConvertTo-Json -InputObject @(@{
    name = 'ama-pilot-root'
    publicCertData = [Convert]::ToBase64String($cert.RawData)
}) -Compress

$variables = [ordered]@{
    AZURE_CLIENT_ID = $app.appId
    AZURE_TENANT_ID = "$TenantId"
    AZURE_SUBSCRIPTION_ID = "$SubscriptionId"
    AMA_TENANT_ID = "$TenantId"
    AMA_OPERATOR_PRINCIPAL_ID = "$OperatorPrincipalId"
    AMA_OBSERVER_PRINCIPAL_ID = "$ObserverPrincipalId"
    AMA_OPERATOR_PRINCIPAL_TYPE = $OperatorPrincipalType
    AMA_OBSERVER_PRINCIPAL_TYPE = $ObserverPrincipalType
    AMA_SSH_PUBLIC_KEY = $publicSsh
    AMA_ALERT_EMAIL = $AlertEmail
    AMA_VPN_ROOTS_JSON = $vpnJson
    AMA_VPN_REVOKED_CLIENTS_JSON = '[]'
    AMA_USER_NODE_COUNT = '1'
    AMA_FOUNDATION_DEPLOYMENT = 'ama-pilot-foundation'
    AMA_AI_RESOURCE_GROUP = 'rg-ama-pilot-ai'
    AMA_AI_DEPLOYMENT = 'ama-pilot-ai'
}
# Avoid overwriting live revocations or an operator-reconciled node count on rerun.
$existingVariables = @(Invoke-Checked gh @(
    'variable', 'list', '--repo', $Repository, '--json', 'name,value'
) | ConvertFrom-Json)
$existingVariableNames = @($existingVariables | ForEach-Object { $_.name })
foreach ($keyName in @('AMA_SSH_PUBLIC_KEY', 'AMA_VPN_ROOTS_JSON')) {
    $prior = @($existingVariables | Where-Object name -eq $keyName)
    if ($prior.Count -eq 0) { continue }
    if ($keyName -eq 'AMA_SSH_PUBLIC_KEY') {
        $same = $prior[0].value.Trim() -ceq $publicSsh
    } else {
        $oldRoots = @($prior[0].value | ConvertFrom-Json)
        $same = $oldRoots.Count -eq 1 -and $oldRoots[0].name -eq 'ama-pilot-root' -and
            $oldRoots[0].publicCertData -ceq [Convert]::ToBase64String($cert.RawData)
    }
    if (-not $same) {
        throw "Existing $keyName differs from this machine's material. Recover original state or plan explicit rotation; no variable was overwritten."
    }
}
foreach ($entry in $variables.GetEnumerator()) {
    if ($entry.Key -in @('AMA_VPN_REVOKED_CLIENTS_JSON', 'AMA_USER_NODE_COUNT') -and
        $entry.Key -in $existingVariableNames) {
        Write-Host "Preserving existing $($entry.Key); reconcile live state manually."
        continue
    }
    $null = Invoke-Checked gh @(
        'variable', 'set', $entry.Key, '--repo', $Repository, '--body', [string]$entry.Value
    )
}
[IO.File]::WriteAllText((Join-Path $local 'bootstrap-state.json'), (@{
    applicationClientId = $app.appId
    applicationObjectId = $app.id
    servicePrincipalObjectId = $sp.id
    subscriptionId = "$SubscriptionId"
    certificateThumbprint = $cert.Thumbprint
    repository = $Repository
} | ConvertTo-Json))
Write-Host 'Bootstrap complete. No infrastructure was deployed.'
Write-Host "Protect/create the '$Environment' GitHub environment and main branch before dispatch."
Write-Host "Local private material: $local (never copy it into the repository or artifacts)."
Write-Host 'Owner/federation propagation may take several minutes. Read README.md before deployment.'
