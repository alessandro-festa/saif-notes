---
title: Storage
summary: SUSE Storage (Longhorn) for real clusters, local-path for demos, and why models need fast volumes.
sources:
  - https://longhorn.io/docs/
  - https://github.com/SUSE/aif/tree/main/uc-release-manifest
---
## Two options in the release manifest
| | SUSE Storage (Longhorn) | local-path-provisioner |
|---|---|---|
| Volumes | replicated block storage | a folder on the node |
| Survives node loss | yes (replicas) | no |
| Needs | `open-iscsi`, 3+ nodes with disks | nothing |
| Use for | production, HA | **single-node demos only** |

:::side
:::box red Never both
The manifest is explicit: do **not** use SUSE Storage together with local-path-provisioner.
:::
:::

## What AI apps store
- **Model weights**: Ollama models, Hugging Face caches for vLLM, NIM caches. Tens of GB each.
- **Vector databases**: Milvus, Qdrant data.
- **Chat history and settings**: Open WebUI.
- **Experiments**: MLflow artifacts, notebooks.

:::side
```diagram
grid 165 44 26 38
node m 0,0 "Model cache" "PVC, RWX if shared" y
node v 1,0 "Vector DB" "PVC" p
node w 2,0 "App data" "PVC" b
node s 1,1 "StorageClass" "Longhorn or other CSI" g
edge m -> s
edge v -> s
edge w -> s
```
:::

## Tips
- Put model caches on volumes that **survive pod restarts**, or every restart re-downloads.
- Shared caches across replicas need **ReadWriteMany**.
- Any CSI storage your cluster already has (NFS, enterprise arrays) works too.

:::short
Use SUSE Storage (Longhorn) for real clusters and local-path only on a single demo node. Give model caches and vector databases persistent volumes.
:::
