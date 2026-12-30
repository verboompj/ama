// Native Foundry project: no AVM exists for Microsoft.CognitiveServices/accounts/projects.
targetScope = 'resourceGroup'

param accountName string
param projectName string
param location string
param tags object

resource account 'Microsoft.CognitiveServices/accounts@2025-06-01' existing = {
  name: accountName
}

resource project 'Microsoft.CognitiveServices/accounts/projects@2025-06-01' = {
  parent: account
  name: projectName
  location: location
  tags: tags
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    displayName: projectName
    description: 'AMA pilot Foundry project (synthetic data only).'
  }
}

output projectName string = project.name
output projectResourceId string = project.id
output accountEndpoint string = account.properties.endpoint
output projectEndpoint string = 'https://${account.properties.customSubDomainName}.services.ai.azure.com/api/projects/${project.name}'
