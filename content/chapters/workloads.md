---
title: Workloads
summary: Every install is an AIWorkload, tracked per component and per cluster, with upgrade, rollback and retry.
sources:
  - https://github.com/SUSE/aif/tree/main/operator/api/v1alpha1
---
## The AIWorkload
- One **AIWorkload** per installed app or blueprint (short name `aiwl`).
- **Source**: an App (repo + chart + version) or a Blueprint (name + version).
- **Targets**: up to **100** Rancher cluster IDs.
- **deployStrategy**: `Helm`, `FleetBundle` or `GitOps`, and it is **immutable**.

:::side
```yaml
apiVersion: ai-factory.suse.com/v1alpha1
kind: AIWorkload
metadata: { name: chatbot, namespace: aif-operator }
spec:
  displayName: chatbot
  source:
    sourceType: Blueprint
    blueprint: { name: simple-chatbot-with-rag, version: 1.0.2 }
  targetNamespace: chatbot-k3x9q2a
  targetClusters: [c-m-xxxxx]
  deployStrategy: FleetBundle
  componentValues:
  - componentName: ollama
    enabled: true
```
<span class="soft">Example built from the CRD schema.</span>
:::

## Status you can read
- **phase**: Pending, Running, Degraded, Failed, Unknown.
- **componentStatuses**: a matrix of *component × cluster*, with revision and installed version.
- **pullSecretDeliveries**: did the secrets reach each cluster?
- **deployedSource**: the last version seen healthy, which is the **rollback target**.
- The UI polls every 10 s and shows **per-pod issues** (image pull, crash loop…).

:::side
```diagram
grid 120 40 14 30
node t 0,0,4 "AIWorkload: chatbot" "phase: Running" y
node c1 0,1 "ollama × A" "Ready" g
node c2 1,1 "webui × A" "Ready" g
node c3 2,1 "ollama × B" "Ready" g
node c4 3,1 "webui × B" "Degraded" r
```
:::

## Day-2 operations
| Action | What happens |
|---|---|
| **Upgrade** | new chart / blueprint version or values |
| **Rollback** | back to `deployedSource`, only after a full rollout to all target clusters |
| **Retry** | re-run a failed operation |

- A workload whose values you overrode is marked **Customized**.
- Progress is in `status.activeOperation`: InProgress, Succeeded, Failed or Superseded.
- The **Workloads** drawer has Config, General, Values and YAML tabs, plus links to the Fleet HelmOps.

:::side
:::box yellow Deleting
Deleting a workload removes its **HelmOp**, then the **Bundle** (FleetBundle), or just its **file in Git** (GitOps), so Fleet cleans up the clusters.
:::
:::

## Picking a strategy
- **Helm**: quick tests on the management cluster. Charts must be under 1 MiB.
- **FleetBundle**: the normal choice. Any cluster, many clusters, status flows back.
- **GitOps**: the operator commits the HelmOp under `workloads/` in your repo; changes go through review; a Fleet **GitRepo** deploys them.

:::short
An AIWorkload records what you installed, where, and how. Its status is a component-by-cluster matrix, and it remembers the last healthy version so you can roll back.
:::
