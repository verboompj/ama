// Native role assignments to an existing principal (optional, pilot convenience).
targetScope = 'resourceGroup'

param principalId string
param principalType string
param foundryName string
param amlName string

var azureAiUserRoleId = '53ca6127-db72-4b80-b1b0-d745d6d5456d'
var cognitiveServicesUserRoleId = 'a97b65f3-24c7-4388-baec-2e87135dc908'
var azureMlDataScientistRoleId = 'f6c7c914-8db3-469c-8ca1-694a8f32e121'

resource foundry 'Microsoft.CognitiveServices/accounts@2025-06-01' existing = {
  name: foundryName
}

resource aml 'Microsoft.MachineLearningServices/workspaces@2024-10-01' existing = {
  name: amlName
}

resource azureAiUser 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: foundry
  name: guid(foundry.id, principalId, azureAiUserRoleId)
  properties: {
    principalId: principalId
    principalType: principalType
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', azureAiUserRoleId)
  }
}

resource cognitiveServicesUser 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: foundry
  name: guid(foundry.id, principalId, cognitiveServicesUserRoleId)
  properties: {
    principalId: principalId
    principalType: principalType
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', cognitiveServicesUserRoleId)
  }
}

resource dataScientist 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: aml
  name: guid(aml.id, principalId, azureMlDataScientistRoleId)
  properties: {
    principalId: principalId
    principalType: principalType
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', azureMlDataScientistRoleId)
  }
}
