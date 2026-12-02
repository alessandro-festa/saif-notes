---
title: Security and RBAC
summary: What the operator is allowed to do, how API calls are checked, and how it is hardened.
sources:
  - https://github.com/SUSE/aif/tree/main/charts/aif-operator/templates/rbac
---
## The operator's own rights
A ClusterRole covering what it must manage:

- core: Secrets, ServiceAccounts, Pods, ConfigMaps, Namespaces, Events
- `catalog.cattle.io`: ClusterRepos, UIPlugins
- `fleet.cattle.io`: Bundles, BundleDeployments, Clusters, GitRepos, HelmOps
- `authorization.k8s.io`: SubjectAccessReviews
- everything in `ai-factory.suse.com`

:::side
:::box green Hardened pod
Runs as **non-root**, **read-only root filesystem**, **all capabilities dropped**. Metrics on `:8443` when `metrics.enable` is on.
:::
:::

## Your rights, checked per call (2.5)
| UI action | Needs |
|---|---|
| Save Settings | `update settings` in the operator namespace |
| Create a workload | `create aiworkloads` in the namespace |
| See workloads | `get/list aiworkloads` |

- From 2.5 every API call carries **your** identity and gets a SubjectAccessReview: **401** without identity, **403** without permission.
- Rancher **global admins** and **owners of the management cluster** hold all of these.
- Known issue in {{v.notes_saif}}: non-admin users need a **cluster-owner** binding; group-based owners may be refused.

:::side
:::box yellow Upgrade advice
Before 2.5, the operator API did not check the caller's permissions. The 2.5 notes ask you to **rotate registry credentials** after upgrading.
:::
:::

## Secrets hygiene
- Credentials are **Secret references** in Settings, never plain values.
- 2.5 drops the endpoint that returned passwords (`registry-status` returns none).
- The NGC token is sent **only** to `https://helm.ngc.nvidia.com`.
- Pull secrets are scoped to the **target namespace** of each workload.

:::short
The operator holds the rights to manage repos, secrets and Fleet objects; from 2.5 each UI request is also checked against the user's own Rancher permissions. Pods run non-root and read-only.
:::
