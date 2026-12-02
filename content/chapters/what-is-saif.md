---
title: What is SUSE AI Factory
summary: A Rancher extension plus a Kubernetes operator that install, manage and watch AI applications across Rancher-managed clusters.
sources:
  - https://github.com/SUSE/aif
  - https://documentation.suse.com/suse-ai-factory/latest/
---
## The idea
- **SUSE AI Factory (SAIF)** turns a Rancher-managed Kubernetes estate into a place to run AI: chatbots, RAG, inference endpoints, notebooks, training.
- It is **not a new Kubernetes**. It sits on top of what you already run: SUSE Linux, RKE2 or K3s, Rancher Prime and Fleet.
- SUSE frames it as **SUSE AI = infrastructure platform (Rancher Prime) + application platform (SAIF)**: Rancher is the factory floor, SAIF the assembly line.
- It gives you **one screen** inside Rancher to pick an app or a blueprint, choose clusters, and deploy. The rest (charts, credentials, pull secrets, Fleet bundles) is done for you.

:::side
```diagram
grid 190 54 30 36
node you 0,0 "You" "Rancher UI" b
node ui 1,0 "SAIF extension" "aif-ui" b
node op 1,1 "aif-operator" "management cluster" y
node fleet 1,2 "Fleet" "HelmOps, Bundles" plain
node d1 0,3 "GPU cluster A" "your AI apps" g
node d2 2,3 "GPU cluster B" "your AI apps" g
edge you -> ui "clicks"
edge ui -> op "API"
edge op -> fleet "writes"
edge fleet -> d1
edge fleet -> d2
```
:::

## Two pieces
| Piece | What it is | Where it runs |
|---|---|---|
| **aif-ui** | Rancher Dashboard extension (Vue) | Rancher UI, `cattle-ui-plugin-system` |
| **aif-operator** | Go controller + REST API | management (`local`) cluster, ns `aif-operator` |

- No agent on downstream clusters: the operator reaches them **through Fleet**.
- Everything is described by **custom resources** in `ai-factory.suse.com/v1alpha1` (see [Custom Resources](../custom-resources/)).

:::side
:::box green What you get in the UI
**Overview** · **Apps** · **Blueprints** · **Workloads** · **Settings** · **About**, as a top-level *SUSE AI Factory* entry in Rancher.
:::
:::

## What it installs
- **Apps**: single Helm charts from two libraries.
    - **SUSE AI Library**: Ollama, vLLM OpenAI, vLLM Production Stack, Open WebUI, Milvus, Qdrant, LiteLLM, Kubeflow, MLflow, PyTorch, Slurm… mostly from [AppCo](../appco/).
    - **NVIDIA AI Library**: NIM microservices, NIM Operator, GPU and Network Operators, Run:ai, NeMo, blueprints… from NGC.
- **Blueprints**: a tested *set* of charts that work together, e.g. *Simple Chatbot with RAG* (Ollama + Open WebUI).
- **Workloads**: each install becomes an `AIWorkload` you can upgrade, roll back or retry.

:::side
| Library | Entries ({{v.notes_saif}}) | Charts from |
|---|---|---|
| SUSE AI | 16 | Application Collection, SUSE Registry |
| NVIDIA AI | 121 | NVIDIA NGC |
:::

## SAIF and SAIF with NVIDIA
- **SUSE AI Factory**: the vendor-neutral product. The SUSE library and SUSE blueprints use only SUSE registries.
- **SUSE AI Factory with NVIDIA**: an add-on with the same user experience, plus **NVIDIA AI Enterprise** (NIM, NeMo, Run:ai, NVIDIA blueprints) delivered and supported through SUSE.
- In the code there is **one build**. The NVIDIA side turns on when you add an **NGC API key** in Settings.

:::side
:::box nvidia With NVIDIA
Charts with NVIDIA's *NVIDIA AI Enterprise supported* mark show a **Supported** chip in the NVIDIA library. See [SAIF with NVIDIA](../saif-with-nvidia/).
:::
:::

## The stack underneath
1. **OS**: a prescribed configuration of **SLES 16**, ideally deployed with SUSE Elemental.
2. **Kubernetes**: RKE2 (or K3s at the edge).
3. **Management**: Rancher Prime + Fleet (GitOps), cert-manager.
4. **Storage**: SUSE Storage (Longhorn) or local-path for demos.
5. **Accelerators**: NVIDIA GPU Operator (precompiled drivers from `registry.suse.com`).
6. **SAIF**: aif-operator + aif-ui, then your apps.

:::side
```diagram
grid 360 40 0 10
node l6 0,0 "SUSE AI Factory" "operator + extension + apps" y
node l5 0,1 "GPU Operator" "drivers, toolkit, device plugin" n
node l3 0,2 "Rancher Prime + Fleet" "multi-cluster, GitOps" b
node l2 0,3 "RKE2 / K3s" "Kubernetes" g
node l1 0,4 "SLES 16" "operating system" plain
```
:::

:::short
SAIF is a Rancher extension and an operator. You pick apps or blueprints in Rancher; the operator turns them into Helm or Fleet deployments on your GPU clusters, with the right registry credentials.
:::
