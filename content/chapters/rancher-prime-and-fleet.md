---
title: Rancher Prime and Fleet
summary: Multi-cluster management and GitOps, which SAIF builds on for its UI, chart repos and deployments.
sources:
  - https://ranchermanager.docs.rancher.com/
  - https://fleet.rancher.io/
---
## Rancher Prime
- Manages **many Kubernetes clusters** from one place: provisioning, import, RBAC, SSO, apps.
- Runs on a **management cluster** (called `local`); your other clusters are **downstream**.
- Supports **UI extensions**: SAIF's UI is one.

:::side
```diagram
grid 165 46 26 40
node r 1,0 "Rancher Prime" "management cluster" b
node f 1,1 "Fleet" "GitOps engine" b
node a 0,2 "GPU cluster" "RKE2" g
node b 1,2 "edge cluster" "K3s" g
node c 2,2 "imported" "any CNCF k8s" g
edge r -> f
edge f -> a
edge f -> b
edge f -> c
```
:::

## What SAIF uses from Rancher
| Rancher feature | SAIF uses it for |
|---|---|
| **UIPlugin / Extensions** | the SAIF screens |
| **ClusterRepo** | Application Collection, SUSE Registry, NGC chart sources |
| **Clusters + RBAC** | target cluster list, permissions |
| **APIService** (2.5) | the operator's API behind Rancher auth |

:::side
:::box yellow Versions
The SAIF requirements call for Rancher Prime **{{v.rancher_required}}**. The {{v.notes_saif}} chart accepts **≥ {{v.rancher_min_chart}}**, 2.5 will need **≥ 2.13**, and the {{v.saif}} Elemental release manifest ships **{{v.rancher_manifest}}**.
:::
:::

## Fleet
- GitOps at scale, bundled with Rancher.
- **GitRepo**: watch a Git repo and deploy what is in it.
- **HelmOp**: deploy a Helm chart to selected clusters.
- **Bundle**: the unit Fleet ships to clusters; each target gets a BundleDeployment.

:::side
SAIF writes **HelmOps** (FleetBundle strategy) or commits them to Git for a **GitRepo** (GitOps strategy). Pull secrets travel as their own Bundle.
:::

## cert-manager
- Issues and renews TLS certificates in the cluster.
- Rancher uses it for its own certificate; the SAIF release manifest installs it before Rancher.

:::short
Rancher Prime gives SAIF its UI, chart repos, clusters and RBAC; Fleet carries every SAIF workload and its pull secrets to the target clusters.
:::
