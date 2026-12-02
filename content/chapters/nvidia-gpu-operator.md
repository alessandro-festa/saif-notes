---
title: NVIDIA GPU Operator
summary: The operator that turns a node with an NVIDIA GPU into a schedulable Kubernetes GPU node, with drivers from SUSE.
sources:
  - https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/
  - https://github.com/SUSE/aif/tree/main/uc-release-manifest
  - https://documentation.suse.com/cloudnative/rke2/latest/en/add-ons/gpu_operators.html
---
## Why an operator
- A GPU node needs a **kernel driver**, the **container toolkit**, a **device plugin**, monitoring, and sometimes MIG setup.
- The GPU Operator installs and upgrades all of them **as containers**, one DaemonSet each, on every GPU node.
- Without it: `nvidia.com/gpu` never shows up in node capacity, and GPU pods stay **Pending**.

:::side
```diagram
grid 150 46 20 34
node op 1,0 "GPU Operator" "ClusterPolicy" n
node nfd 0,1 "NFD" "finds GPU nodes" plain
node drv 1,1 "Driver" "kernel module" n
node tk 2,1 "Toolkit" "CDI / runtime" n
node dp 0,2 "Device plugin" "nvidia.com/gpu" g
node dc 1,2 "DCGM exporter" "metrics" b
node gfd 2,2 "GFD / MIG mgr" "labels, MIG" plain
edge op -> nfd
edge op -> drv
edge op -> tk
edge drv -> dc
```
:::

## The pieces
| Component | Job |
|---|---|
| **Node Feature Discovery** | labels nodes that have NVIDIA PCI devices |
| **Driver** | loads the NVIDIA kernel module |
| **Container Toolkit** | lets containerd hand GPUs to containers (CDI) |
| **Device plugin** | advertises `nvidia.com/gpu` to the kubelet |
| **GPU Feature Discovery** | labels GPU model, memory, MIG capability |
| **DCGM exporter** | GPU metrics for Prometheus / SUSE Observability |
| **MIG manager** | partitions A100/H100-class GPUs |
| **Validator** | checks the stack end to end |

:::side
:::box nvidia On SUSE
The SAIF release manifest installs it with **precompiled drivers from `registry.suse.com/third-party/nvidia`** (`usePrecompiled: true`), built for the SUSE kernel, so nodes need no compiler or kernel headers. CDI is on, through the containerd NRI plugin.
:::
:::

## Values SAIF uses ({{v.saif|minor}})
```yaml
driver:
  repository: registry.suse.com/third-party/nvidia
  usePrecompiled: true
  version: "{{v.gpu_driver}}"
cdi:
  nriPluginEnabled: true
```
- Chart from NGC (`helm.ngc.nvidia.com/nvidia`), namespace `gpu-operator`, version pinned per SAIF release.
- On RKE2, point the toolkit at RKE2's containerd: `CONTAINERD_SOCKET=/run/k3s/containerd/containerd.sock`. Recent operator versions need containerd 2.0+; CDI is the default.
- Install it on the **downstream GPU clusters**, not on the Rancher management cluster.
- All GPU workers should run the same OS version, and HA setups the same GPU configuration.

:::side
```bash
kubectl get nodes -o custom-columns=NAME:.metadata.name,GPU:.status.capacity.nvidia\.com/gpu
kubectl -n gpu-operator get pods
```
:::

## Sharing a GPU
- **Whole GPU**: `resources.limits: nvidia.com/gpu: 1` (the default).
- **Time-slicing**: one GPU advertised as N (set in a ConfigMap); no memory or fault isolation.
- **MPS**: CUDA Multi-Process Service sharing.
- **MIG**: hardware partitions with isolated memory (Ampere and newer data-center GPUs). Don't mix MIG and time-slicing on one node.
- **DRA**: the NVIDIA DRA driver is in the NVIDIA library for clusters that use Dynamic Resource Allocation.

:::short
The GPU Operator installs driver, toolkit, device plugin, discovery, metrics and MIG support on every GPU node. In SAIF it uses SUSE-built precompiled drivers, so GPU nodes need nothing extra.
:::
