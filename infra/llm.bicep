targetScope = 'resourceGroup'

param location string = 'germanywestcentral'
param environmentName string = 'riskpilot-env'
param llmAppName string = 'riskpilot-llm'

@description('Image Ollama linux/amd64 avec qwen2.5:3b déjà téléchargé, figée par digest ou SHA.')
@minLength(1)
param image string

resource environment 'Microsoft.App/managedEnvironments@2025-07-01' existing = {
  name: environmentName
}

resource llm 'Microsoft.App/containerApps@2025-07-01' = {
  name: llmAppName
  location: location
  properties: {
    environmentId: environment.id
    workloadProfileName: 'Consumption'
    configuration: {
      activeRevisionsMode: 'Single'
      ingress: {
        external: false
        targetPort: 11434
        transport: 'http'
        allowInsecure: false
      }
    }
    template: {
      containers: [
        {
          name: 'ollama'
          image: image
          resources: {
            cpu: 2
            memory: '4Gi'
          }
          env: [
            {
              name: 'OLLAMA_HOST'
              value: '0.0.0.0:11434'
            }
            {
              name: 'OLLAMA_NUM_PARALLEL'
              value: '1'
            }
            {
              name: 'OLLAMA_MAX_LOADED_MODELS'
              value: '1'
            }
            {
              name: 'OLLAMA_CONTEXT_LENGTH'
              value: '4096'
            }
            {
              name: 'OLLAMA_KEEP_ALIVE'
              value: '0'
            }
          ]
          probes: [
            {
              type: 'Startup'
              tcpSocket: {
                port: 11434
              }
              periodSeconds: 5
              failureThreshold: 120
            }
            {
              type: 'Readiness'
              httpGet: {
                path: '/api/tags'
                port: 11434
              }
              periodSeconds: 10
              failureThreshold: 3
            }
          ]
        }
      ]
      scale: {
        minReplicas: 0
        maxReplicas: 1
        cooldownPeriod: 60
        rules: [
          {
            name: 'http'
            http: {
              metadata: {
                concurrentRequests: '1'
              }
            }
          }
        ]
      }
    }
  }
}

output appId string = llm.id
output ollamaOrigin string = 'https://${llm.properties.configuration.ingress.fqdn}'
