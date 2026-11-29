targetScope = 'resourceGroup'

param location string = 'germanywestcentral'
param appName string = 'riskpilot-app'
param identityName string = 'id-riskpilot-github'

param githubSubject string = 'repo:Maxlaroof@216442858/RiskPilot@1452748948:ref:refs/heads/main'

@description('GUID existant lors de la reprise ; vide pour une nouvelle attribution.')
param existingRoleAssignmentName string = ''

var roleDefinitionId = subscriptionResourceId(
  'Microsoft.Authorization/roleDefinitions',
  '358470bc-b998-42bd-ab17-a7e34c199c0f'
)

resource app 'Microsoft.App/containerApps@2025-07-01' existing = {
  name: appName
}

resource githubIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2024-11-30' = {
  name: identityName
  location: location
  properties: {
    isolationScope: 'None'
  }
}

resource githubCredential 'Microsoft.ManagedIdentity/userAssignedIdentities/federatedIdentityCredentials@2024-11-30' = {
  parent: githubIdentity
  name: 'github-riskpilot-main'
  properties: {
    issuer: 'https://token.actions.githubusercontent.com'
    subject: githubSubject
    audiences: [
      'api://AzureADTokenExchange'
    ]
  }
}

resource deploymentRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: app
  name: empty(existingRoleAssignmentName)
    ? guid(app.id, githubIdentity.id, roleDefinitionId)
    : existingRoleAssignmentName
  properties: {
    roleDefinitionId: roleDefinitionId
    principalId: githubIdentity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

output azureClientId string = githubIdentity.properties.clientId
output azureTenantId string = subscription().tenantId
output azureSubscriptionId string = subscription().subscriptionId