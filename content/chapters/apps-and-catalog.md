---
title: Apps and the Catalog
summary: The two app libraries, what "Supported" means, and how an app install works.
sources:
  - https://github.com/SUSE/aif/blob/main/operator/internal/catalog/default-catalog.json
---
## Two libraries
- The catalog is **embedded in the operator** and served to the UI.
- **SUSE AI Library** (16 apps in {{v.notes_saif}}): all marked **Supported**, from Application Collection and SUSE Registry. Since then **vLLM** and **Open WebUI Pipelines** are deprecated in favour of newer AppCo apps. See [AppCo](../appco/).
- **NVIDIA AI Library** (121 charts): generated from NGC, refreshed **weekly** by CI. About 80 carry the **Supported** chip, meaning NVIDIA AI Enterprise supported.

:::side
| SUSE AI Library | From |
|---|---|
| Ollama, vLLM OpenAI, vLLM Production Stack | Application Collection |
| vLLM — **deprecated** | Application Collection |
| Open WebUI, mcpo | Application Collection |
| Open WebUI Pipelines — **deprecated** | Application Collection |
| Milvus | Application Collection |
| PyTorch, MLflow | Application Collection |
| Slurm Operator, Slurm Bridge | Application Collection |
| SUSE AI Deployer, AI Observability Extension | Application Collection |
| Qdrant, LiteLLM, Kubeflow | SUSE Registry |
:::

## What is in the NVIDIA library
- **NIM**: NIM for LLMs, VLM, ~30 embedding / rerank / OCR / detection NIMs, Riva, safety NIMs.
- **Operators**: NIM Operator, GPU Operator, Network Operator, DRA driver, device plugin.
- **Run:ai** self-hosted control plane and cluster (gated).
- **NVIDIA Dynamo** platform (enterprise), **NeMo** microservices.
- **NVIDIA blueprint charts**: RAG, AI-Q, Video Search & Summarization, Data Flywheel.
- DOCA / DPF, Omniverse, cuOpt, Riva.

:::side
:::box nvidia The Supported chip
It mirrors NGC's *NVIDIA AI Enterprise supported* flag. The UI can sort **Supported first**. Charts without the chip are listed but not covered.
:::
:::

## Installing an app
1. **Apps** → pick a tile (tile or list view, library tabs, detail side panel).
2. Wizard: **Basic info** → **Target cluster** → **Configuration** (Helm values) → **Review**.
3. The namespace gets a random suffix by default, to avoid clashes.
4. The result is an **AIWorkload** with `sourceType: App`.

:::side
```diagram
grid 165 48 26 36
node a 0,0 "App tile" "library" b
node w 1,0 "Wizard" "4 steps" plain
node wl 2,0 "AIWorkload" "sourceType: App" y
node h 1,1 "HelmOp" "Fleet" plain
node c 2,1 "cluster" "pods" g
edge a -> w
edge w -> wl
edge wl -> h
edge h -> c
```
- The target-cluster step shows **CPU, memory and GPU** gauges per cluster (GPU count from `nvidia.com/gpu`).
:::

## Bring your own catalog
- `appCatalog.remoteUrl`: serve your own catalog JSON; SAIF falls back to the bundled one on error.
- `useStaticCatalog=false`: discover apps live from the repos instead.
- **Custom repos** in Settings add any Helm / OCI / Git chart source.

:::short
Apps are single charts from the SUSE library (vendor-neutral, all supported) or the NVIDIA library (NGC, weekly refreshed, Supported chip = NVIDIA AI Enterprise). Each install becomes an AIWorkload.
:::
