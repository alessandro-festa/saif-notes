---
title: NVIDIA Run:ai
summary: GPU orchestration on top of Kubernetes, with quotas, fair share, and fractional GPUs for many teams.
sources:
  - https://docs.run.ai/
  - https://documentation.suse.com/suse-ai-factory/latest/
  - https://github.com/SUSE/aif/blob/main/operator/internal/catalog/default-catalog.json
---
## The problem it solves
- Many teams, few GPUs. Plain Kubernetes hands out **whole GPUs** first-come, first-served.
- **Run:ai** adds **projects and departments with quotas**, **fair-share** scheduling, **over-quota** borrowing, **gang scheduling**, and **GPU fractions**.

:::side
```diagram
grid 160 46 26 40
node cp 1,0 "Run:ai control plane" "self-hosted" n
node c1 0,1 "Cluster A" "Run:ai cluster" n
node c2 2,1 "Cluster B" "Run:ai cluster" n
node s 1,2 "Run:ai scheduler" "quotas, fractions" g
edge cp -> c1
edge cp -> c2
edge c1 -> s
```
:::

## In SAIF
| NVIDIA library chart | What |
|---|---|
| `control-plane` | Run:ai self-hosted control plane, **Supported** |
| `runai-cluster` | per-cluster component, **Supported** |
| `cluster-installer-helm` | installer chart |

- Charts live in the **gated** NGC repo `/nvidia/runai`: your NGC key must be entitled.
- SAIF creates the team ClusterRepo (`nvidia-runai`) for you.

:::side
:::box nvidia Entitlement
"An NGC key may have access to some repositories and lack access to others." If Run:ai charts don't appear, check the key's entitlements on NGC.
:::
:::

## What it needs
- **Control plane**: an FQDN with ingress, PostgreSQL (bundled or external), a default storage class.
- **Cluster**: the GPU Operator and Prometheus.
- The SUSE NVIDIA deployment guide has a section on installing the **Run:ai Control Plane** and **Run:ai Cluster** apps from SAIF.

## Key concepts
- **Project**: a team's quota of GPUs; **Department**: groups projects.
- **Over-quota**: use idle GPUs beyond your quota; they are reclaimed when the owner needs them.
- **Fractions**: share one GPU between several pods: memory is split, compute is time-sliced.
- **Workloads**: training, inference, interactive notebooks.

:::short
Run:ai adds team quotas, fair share and GPU fractions to Kubernetes. In SAIF with NVIDIA its control-plane and cluster charts come from the gated NGC Run:ai repo.
:::
