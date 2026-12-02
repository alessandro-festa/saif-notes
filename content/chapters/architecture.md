---
title: Architecture
summary: How the extension, the operator, Rancher and Fleet fit together, and where each piece runs.
sources:
  - https://github.com/SUSE/aif
---
## Where things run
- **Management cluster** (Rancher's `local` cluster): Rancher, Fleet controller, **aif-operator**, the **aif-ui** asset server.
- **Downstream clusters**: only your AI workloads, delivered by Fleet. No SAIF agent.
- The operator manager runs **three controllers**: `InstallAIExtension`, `Settings`, `AIWorkload`, plus an embedded **REST API** used by the UI.

:::side
```diagram
grid 175 52 46 44
group 0,0,3,2 "management cluster (local)"
node r 0,0 "Rancher" "Dashboard + API" b
node ui 1,0 "aif-ui" "extension assets" b
node op 2,0 "aif-operator" "3 controllers + API" y
node fl 0,1 "Fleet" "HelmOp → Bundle" plain
node cr 1,1 "ClusterRepos" "chart sources" plain
node k 2,1 "Secrets" "credentials" plain
node d 0.5,2.6,2 "downstream GPU clusters" "workloads" g
edge r -> ui "loads"
edge op -> cr "manages"
edge op -> k "writes"
edge fl -> d "deploys"
```
:::

## How the UI talks to the operator
- **{{v.notes_saif}}**: the UI calls the operator Service through the Kubernetes **service proxy** of the `local` cluster.
- **2.5 (in development)**: through a Rancher **APIService** at `/v1/aif-operator`, with a *SubjectAccessReview* on every request (401 / 403), CSRF header, no wildcard CORS.
- Either way the browser never talks to a cluster directly: Rancher is the front door.

:::side
:::box yellow Why it matters
The 2.5 change means each API call is checked against **your** Rancher permissions, not the operator's. The release notes advise rotating credentials after upgrading.
:::
:::

## Charts come from ClusterRepos
The operator creates **Rancher ClusterRepos** with stable names and keeps them in sync with Settings.

| ClusterRepo | Default URL |
|---|---|
| `application-collection` | `oci://dp.apps.rancher.io/charts` |
| `suse-ai-registry` | `oci://registry.suse.com/ai/charts` |
| `nvidia` | `https://helm.ngc.nvidia.com/nvidia` |
| `nvidia-blueprints` | `…/nvidia/blueprint` |
| NGC team repos | e.g. `nvidia-runai`, `nim-nvidia` |

:::side
- Every managed repo carries the label `ai-factory.suse.com/managed-repo: "true"`.
- The UI finds repos **only by these labels**, so upgrade the operator before the UI.
- Admins can add **custom repos** (Helm, OCI or Git).
:::

## Three ways to deploy
| Strategy | How | Use when |
|---|---|---|
| `Helm` (default) | operator runs Helm directly | management cluster only, charts < 1 MiB |
| `FleetBundle` | Fleet `HelmOp` → `Bundle` | any cluster, multi-cluster |
| `GitOps` | operator commits a HelmOp to *your* Git repo, a Fleet `GitRepo` applies it | change review in Git |

:::side
```diagram
grid 150 50 26 40
node w 1,0 "AIWorkload" "deployStrategy" y
node h 0,1 "Helm" "local only" plain
node f 1,1 "Fleet HelmOp" "→ Bundle" b
node g 2,1 "Git commit" "workloads/" p
node c 1,2 "clusters" "" g
edge w -> h
edge w -> f
edge w -> g
edge f -> c
edge g -> c "GitRepo" dash
```
:::

## Credentials follow the workload
- The operator builds **pull secrets** from Settings and ships them with the workload as a **Fleet Bundle**.
- A small Job merges them into every ServiceAccount of the target namespace.
- Two profiles: **suse** (one combined secret for Application Collection, SUSE Registry, `nvcr.io`) and **nvidia** (`ngc-secret` + `ngc-api` with `NGC_API_KEY`). Details in [Registries and Credentials](../registries-and-credentials/).

:::short
Everything SAIF does happens on the management cluster: the operator manages ClusterRepos, secrets and Fleet objects, and Fleet carries the workloads and their pull secrets to the GPU clusters.
:::
