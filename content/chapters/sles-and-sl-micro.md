---
title: SLES, SL Micro and Elemental
summary: The operating systems under SAIF, and the image-based way to build GPU nodes.
sources:
  - https://www.suse.com/products/server/
  - https://documentation.suse.com/suse-ai-factory/latest/
  - https://www.suse.com/products/micro/
  - https://elemental.docs.rancher.com/
---
## The OS under SAIF
| | SUSE Linux Enterprise Server | SUSE Linux Micro |
|---|---|---|
| Style | general-purpose | minimal, **immutable** |
| Updates | packages (zypper) | transactional, roll back on failure |
| Typical use | classic data center nodes | edge, appliances, image-built fleets |

- The SAIF docs prescribe **SLES {{v.sles}}**. SL Micro is SUSE's immutable OS for edge and appliances (the older SUSE AI 1.0 docs listed SL Micro 6.1).

:::side
:::box green Why it matters for GPUs
The NVIDIA driver is a kernel module. SUSE ships **precompiled NVIDIA drivers** for its kernels (`registry.suse.com/third-party/nvidia`), which the GPU Operator loads, with no compiling on the node.
:::
:::

## Elemental: nodes as images
- **Elemental 3** (`elemental3 customize`) builds one **RAW, ISO or qcow2 image** that already contains SLES, RKE2 and the cluster configuration. It is SUSE's preferred provisioning path for SAIF.
- The image has a **read-only root**; `/var` persists. An embedded MetalLB provides the API VIP.
- SAIF publishes a **release manifest** that Elemental uses to add Rancher, storage, the GPU Operator and the aif-operator.
- Node boots → joins the cluster → SAIF ready. Rebuild the image to upgrade.

:::side
```diagram
grid 175 46 26 40
node m 0,0 "release manifest" "SAIF {{v.saif|minor}}" y
node e 1,0 "elemental customize" "build" plain
node i 2,0 "OS image" "raw / qcow2 / AMI" b
node n 1,1 "GPU node" "boots ready" g
edge m -> e
edge e -> i
edge i -> n
```
:::

## systemd sysexts
- Immutable images add extra bits as **system extensions** (sysext): for example `open-iscsi` for SUSE Storage.
- The release manifest lists them next to the Helm charts.

:::short
SAIF runs on SLES or SL Micro. SUSE ships precompiled NVIDIA drivers for its kernels, and Elemental can bake the whole SAIF stack into a bootable node image.
:::
