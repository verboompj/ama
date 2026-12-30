// Pilot/POC advisory validation mode: AI Foundry + Azure ML workspace. Resource-group scope. Synthetic data only.
targetScope = 'resourceGroup'

@description('Azure region for all resources.')
param location string = 'swedencentral'

@description('Short lowercase prefix for resource names (3-10 chars).')
@minLength(3)
@maxLength(10)
param namePrefix string = 'amaai'

@description('Environment tag value.')
param environment string = 'pilot'

@description('Workload tag value.')
param workload string = 'ama'

@description('Owner tag value.')
param owner string = 'paul.verboom'

@description('Cost center tag value.')
param costCenter string = 'pilot'

@description('Optional Entra object ID granted Azure AI User, Cognitive Services User and AzureML Data Scientist. Empty skips the assignments.')
param principalId string = ''

@description('Principal type of principalId.')
@allowed(['User', 'Group', 'ServicePrincipal'])
param principalType string = 'User'

@description('Public network access for the pilot (GitHub runners must reach the endpoints).')
@allowed(['Enabled', 'Disabled'])
param publicNetworkAccess string = 'Enabled'

@description('Capacity (thousand tokens per minute) of the chat model deployment.')
@minValue(1)
param chatCapacity int = 10

@description('Capacity (thousand tokens per minute) of the embedding model deployment.')
@minValue(1)
param embeddingCapacity int = 10

@description('AML CPU cluster VM size.')
param computeVmSize string = 'Standard_DS3_v2'

@description('AML CPU cluster maximum node count (minimum is fixed at 0, scale to zero).')
@minValue(1)
@maxValue(4)
param computeMaxNodes int = 2

var tags = {
  environment: environment
  workload: workload
  owner: owner
  costCenter: costCenter
}
var suffix = uniqueString(subscription().subscriptionId, resourceGroup().id)
var foundryName = '${namePrefix}-foundry-${suffix}'
var projectName = '${namePrefix}-project'
var chatDeploymentName = 'gpt-4.1-mini'
var embeddingDeploymentName = 'text-embedding-3-large'
var amlName = '${namePrefix}-aml-${suffix}'
var computeName = 'cpu-cluster'

module logAnalytics 'br/public:avm/res/operational-insights/workspace:0.16.2' = {
  name: 'ai-law'
  params: {
    name: '${namePrefix}-law-${suffix}'
    location: location
    tags: tags
    skuName: 'PerGB2018'
    dataRetention: 30
    enableTelemetry: false
  }
}

module appInsights 'br/public:avm/res/insights/component:0.8.0' = {
  name: 'ai-appi'
  params: {
    name: '${namePrefix}-appi-${suffix}'
    location: location
    tags: tags
    workspaceResourceId: logAnalytics.outputs.resourceId
    disableLocalAuth: true
    enableTelemetry: false
  }
}

module storage 'br/public:avm/res/storage/storage-account:0.33.4' = {
  name: 'ai-st'
  params: {
    name: take('${namePrefix}st${suffix}', 24)
    location: location
    tags: tags
    kind: 'StorageV2'
    skuName: 'Standard_LRS'
    minimumTlsVersion: 'TLS1_2'
    supportsHttpsTrafficOnly: true
    allowBlobPublicAccess: false
    allowSharedKeyAccess: false
    defaultToOAuthAuthentication: true
    publicNetworkAccess: publicNetworkAccess
    networkAcls: {
      defaultAction: 'Allow'
      bypass: 'AzureServices'
    }
    enableTelemetry: false
  }
}

module keyVault 'br/public:avm/res/key-vault/vault:0.15.0' = {
  name: 'ai-kv'
  params: {
    name: take('${namePrefix}-kv-${suffix}', 24)
    location: location
    tags: tags
    sku: 'standard'
    enableRbacAuthorization: true
    enablePurgeProtection: true
    softDeleteRetentionInDays: 7
    publicNetworkAccess: publicNetworkAccess
    networkAcls: {
      defaultAction: 'Allow'
      bypass: 'AzureServices'
    }
    enableTelemetry: false
  }
}

module foundry 'br/public:avm/res/cognitive-services/account:0.19.3' = {
  name: 'ai-foundry'
  params: {
    name: foundryName
    location: location
    tags: tags
    kind: 'AIServices'
    sku: 'S0'
    customSubDomainName: foundryName
    allowProjectManagement: true
    disableLocalAuth: true
    publicNetworkAccess: publicNetworkAccess
    managedIdentities: {
      systemAssigned: true
    }
    deployments: [
      {
        name: chatDeploymentName
        model: {
          format: 'OpenAI'
          name: 'gpt-4.1-mini'
          version: '2025-04-14'
        }
        sku: {
          name: 'Standard'
          capacity: chatCapacity
        }
      }
      {
        name: embeddingDeploymentName
        model: {
          format: 'OpenAI'
          name: 'text-embedding-3-large'
          version: '1'
        }
        sku: {
          name: 'Standard'
          capacity: embeddingCapacity
        }
      }
    ]
    enableTelemetry: false
  }
}

// No AVM exists for Foundry native projects.
module foundryProject 'modules/foundry-project.bicep' = {
  name: 'ai-foundry-project'
  dependsOn: [
    foundry
  ]
  params: {
    accountName: foundryName
    projectName: projectName
    location: location
    tags: tags
  }
}

module aml 'br/public:avm/res/machine-learning-services/workspace:0.15.0' = {
  name: 'ai-aml'
  params: {
    name: amlName
    friendlyName: amlName
    location: location
    tags: tags
    sku: 'Basic'
    associatedStorageAccountResourceId: storage.outputs.resourceId
    associatedKeyVaultResourceId: keyVault.outputs.resourceId
    associatedApplicationInsightsResourceId: appInsights.outputs.resourceId
    publicNetworkAccess: publicNetworkAccess
    systemDatastoresAuthMode: 'Identity'
    managedIdentities: {
      systemAssigned: true
    }
    computes: [
      {
        name: computeName
        location: location
        computeType: 'AmlCompute'
        sku: 'Basic'
        disableLocalAuth: true
        managedIdentities: {
          systemAssigned: true
        }
        properties: {
          vmSize: computeVmSize
          vmPriority: 'Dedicated'
          scaleSettings: {
            minNodeCount: 0
            maxNodeCount: computeMaxNodes
            nodeIdleTimeBeforeScaleDown: 'PT2M'
          }
          remoteLoginPortPublicAccess: 'Disabled'
          enableNodePublicIp: true
        }
      }
    ]
    enableTelemetry: false
  }
}

module access 'modules/access.bicep' = if (!empty(principalId)) {
  name: 'ai-access'
  params: {
    principalId: principalId
    principalType: principalType
    foundryName: foundryName
    amlName: amlName
  }
  dependsOn: [
    foundry
    aml
  ]
}

output foundryAccountName string = foundry.outputs.name
output foundryAccountResourceId string = foundry.outputs.resourceId
output foundryEndpoint string = foundryProject.outputs.accountEndpoint
output foundryProjectName string = foundryProject.outputs.projectName
output foundryProjectResourceId string = foundryProject.outputs.projectResourceId
output foundryProjectEndpoint string = foundryProject.outputs.projectEndpoint
output modelDeploymentNames array = [
  chatDeploymentName
  embeddingDeploymentName
]
output foundryPrincipalId string = foundry.outputs.?systemAssignedMIPrincipalId ?? ''
output amlWorkspaceName string = aml.outputs.name
output amlWorkspaceResourceId string = aml.outputs.resourceId
output amlComputeName string = computeName
output amlPrincipalId string = aml.outputs.?systemAssignedMIPrincipalId ?? ''
output storageAccountName string = storage.outputs.name
output keyVaultName string = keyVault.outputs.name
output appInsightsName string = appInsights.outputs.name
output logAnalyticsName string = logAnalytics.outputs.name
output grantedPrincipalId string = principalId
