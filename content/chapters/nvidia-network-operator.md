---
title: NVIDIA Network Operator
summary: RDMA and fast networking for multi-node GPU workloads, managed like the GPU Operator.
sources:
  - https://docs.nvidia.com/networking/display/kubernetes/
---
## When you need it
- One node, one GPU box: you do not.
- **Many GPU nodes** that must exchange data fast (distributed training, multi-node inference, GPUDirect RDMA / storage): you do.
- It manages **NVIDIA networking** (ConnectX NICs, BlueField DPUs) the way the GPU Operator manages GPUs.

:::side
```diagram
grid 160 46 26 40
node a 0,0 "GPU node A" "ConnectX" n
node b 2,0 "GPU node B" "ConnectX" n
node f 1,1 "RDMA fabric" "InfiniBand / RoCE" b
node no 1,2 "Network Operator" "NicClusterPolicy" n
edge a -> f both
edge b -> f both
```
:::

## What it installs
| Component | Job |
|---|---|
| **DOCA / OFED driver** | NIC driver in a container |
| **RDMA shared device plugin / SR-IOV** | exposes RDMA devices to pods |
| **Multus + secondary CNI** | a second, fast pod network |
| **IPAM** | addresses on that network |
| **NV-IPAM, NIC config** | fabric settings |

:::side
- Configured through a **`NicClusterPolicy`** resource (`mellanox.com/v1alpha1`).
- **Optional** in SAIF; the NIM Operator is the required one for NIM apps.
- In SAIF's NVIDIA library: `network-operator`, marked **Supported**.
:::

## With the GPU Operator
- GPU Operator = GPUs usable in pods. Network Operator = GPUs can talk across nodes at fabric speed.
- Together they enable **GPUDirect RDMA**: GPU memory to the NIC with no CPU copy.

:::short
The Network Operator brings NVIDIA NIC drivers, RDMA device plugins and a secondary pod network, so multi-node GPU jobs get fabric-speed networking.
:::
