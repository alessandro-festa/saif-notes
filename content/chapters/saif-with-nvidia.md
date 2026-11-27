---
title: SAIF with NVIDIA
summary: The same SAIF, plus NVIDIA AI Enterprise software delivered, supported and wired in through SUSE.
sources:
  - https://www.suse.com/news/suse-launches-suse-ai-factory-with-nvidia/
  - https://www.suse.com/blog/suse-ai-factory-with-nvidia-is-now-generally-available/
  - https://github.com/SUSE/aif
  - https://documentation.suse.com/suse-ai-factory/latest/
---
## Two offerings, one product
| | SUSE AI Factory | SUSE AI Factory with NVIDIA |
|---|---|---|
| Platform (SLES, RKE2, Rancher, Fleet) | ✓ | ✓ |
| SAIF operator + extension | ✓ | ✓ |
| SUSE AI Library + SUSE blueprints | ✓ | ✓ |
| **NVIDIA AI Enterprise** software | — | ✓ |
| NIM, NeMo, Nemotron models, Run:ai | — | ✓ |
| NVIDIA blueprints (RAG, AI-Q) | — | ✓ |
| Accelerators | vendor-neutral design; docs cover NVIDIA | NVIDIA |

:::side
:::box nvidia In the software
There is **one build**. The NVIDIA side lights up when you add an **NGC API key** in Settings: gated NGC repos open, NIM pull secrets are created, and NVIDIA blueprints can install.
:::
:::

## What NVIDIA AI Enterprise brings
- **NIM microservices**: optimized, containerized model servers with an OpenAI-compatible API.
- **NeMo**: microservices to customize, evaluate and guard models.
- **Nemotron** and other NVIDIA models.
- **Run:ai**: GPU orchestration, quotas and fractional GPUs.
- **Operators**: GPU Operator, Network Operator, NIM Operator.
- **Blueprints**: reference AI apps such as RAG and AI-Q.

:::side
```diagram
grid 170 48 26 40
node s 1,0 "SAIF" "operator + extension" y
node k 0,1 "NGC key" "Settings → NVIDIA" n
node r 1,1 "NGC repos" "public + gated" n
node p 2,1 "ngc-secret / ngc-api" "pull + API key" n
node n 1,2 "NIM · NeMo · Run:ai" "on your GPU clusters" g
edge k -> r
edge r -> n
edge p -> n
edge s -> r "ClusterRepos"
```
:::

## The Supported chip
- In the **NVIDIA AI Library**, charts flagged by NGC as *NVIDIA AI Enterprise supported* show **Supported**.
- The list is **regenerated weekly** from NGC, so new NIMs appear without a SAIF release.
- Unflagged charts (demos, legacy) are still listed but not covered.

:::side
| Area | Examples in the library |
|---|---|
| Models | NIM for LLMs, VLM, embedding, rerank, OCR |
| Operators | NIM, GPU, Network, DRA driver |
| Platform | Run:ai, Dynamo, NeMo microservices |
| Apps | RAG, AI-Q, VSS, Data Flywheel |
:::

## Announced and validated
- Launched at **SUSECON (Apr 2026)**; **GA in Jul 2026**.
- Named components: NVIDIA AI Enterprise, NIM, Nemotron open models, NeMo, Run:ai, NVIDIA operators, **OpenShell**, and NemoClaw (built on K3s, an early preview).
- **Dell AI Factory with NVIDIA** lists SAIF as a validated solution (Oct 2026).
- SUSE publishes validation data at `ci.ai.suse.com`.

:::side
:::box amd What about AMD?
AMD and SUSE announced **initial testing** of AMD Inference Microservices and blueprints on SAIF with AMD Instinct (Jul 2026), and RKE2 documents the **AMD GPU Operator** with SUSE-built drivers. The SAIF docs themselves cover NVIDIA only.
:::
:::

## Who supports what
- You open cases with **SUSE**: SUSE handles first and second level for the whole stack, including the NVIDIA components.
- SUSE escalates to **NVIDIA** for third-level issues in NVIDIA software.
- One vendor relationship, one support entry point.

:::short
SAIF with NVIDIA is SAIF plus NVIDIA AI Enterprise (NIM, NeMo, Run:ai, operators, blueprints), unlocked by an NGC key and supported through SUSE.
:::
