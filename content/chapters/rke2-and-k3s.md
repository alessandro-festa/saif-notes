---
title: RKE2 and K3s
summary: SUSE's Kubernetes distributions: RKE2 for data centers and GPU clusters, K3s for the edge.
sources:
  - https://docs.rke2.io/
  - https://docs.k3s.io/
---
## RKE2
- **Security-focused** Kubernetes: CIS-hardening profiles, FIPS options, SELinux support.
- Uses **containerd**; control-plane components run as static pods.
- The default Kubernetes for SAIF GPU clusters; the {{v.saif|minor}} release manifest pins **RKE2 {{v.rke2|minor}}**.

:::side
| | RKE2 | K3s |
|---|---|---|
| Target | data center, regulated | edge, small, ARM |
| Footprint | standard | single small binary |
| Hardening | CIS / FIPS focus | lightweight defaults |
| Datastore | etcd | SQLite / etcd / external |
:::

## K3s
- A **lightweight** certified Kubernetes in one binary. Great for edge AI and small appliances.
- Rancher manages K3s and RKE2 clusters the same way. The SAIF docs cover **RKE2**; K3s appears in SUSE's launch material and under NVIDIA NemoClaw.

:::side
:::box blue GPU path on RKE2
containerd → **NVIDIA Container Toolkit** (via the GPU Operator) → CDI device injection → pods with `nvidia.com/gpu`.
:::
:::

## Cluster shapes for SAIF
- **Single node**: control plane + GPU on one box (demo, edge, workstation).
- **HA**: 3 control-plane nodes + GPU worker pool.
- **Management + downstream**: Rancher on a management cluster, GPU clusters separate. Recommended for production.

:::short
RKE2 is the hardened Kubernetes under SAIF's GPU clusters; K3s covers the edge. Rancher manages both, so SAIF can deploy to either.
:::
