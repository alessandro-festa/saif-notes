---
title: Dynamo and NeMo
summary: NVIDIA's distributed inference platform and its model-customization microservices, both in the NVIDIA library.
sources:
  - https://docs.nvidia.com/dynamo/
  - https://docs.nvidia.com/nemo/microservices/
---
## NVIDIA Dynamo
- A framework for **large-scale, distributed LLM inference**.
- Splits **prefill** and **decode** across GPUs, routes requests to where the KV cache already is, and plans GPU capacity.
- In SAIF's NVIDIA library: **`dynamo-platform-enterprise`**, **Supported** (public NGC repo `/nvidia/ai-dynamo`).

:::side
```diagram
grid 150 46 22 40
node rt 1,0 "Dynamo router" "KV-aware" n
node p 0,1 "Prefill workers" "GPU pool" n
node d 2,1 "Decode workers" "GPU pool" n
node kv 1,2 "KV cache transfer" "NIXL" plain
edge rt -> p
edge rt -> d
edge p -> kv
edge kv -> d
```
:::

## NeMo microservices
| Service | Job |
|---|---|
| **Customizer** | fine-tune models (e.g. LoRA) |
| **Evaluator** | benchmark and score models |
| **Guardrails** | keep answers safe and on topic |
| **Data Store / Entity Store** | datasets, models, projects |
| **Deployment Management, NIM Proxy** | serve customized models |

- Packaged as charts in the gated NGC repo `/nvidia/nemo-microservices`, plus an all-in-one chart.

:::side
:::box nvidia The loop
Collect data → **Customizer** fine-tunes → **Evaluator** scores → deploy as a NIM → **Guardrails** in front. NVIDIA's *Data Flywheel* blueprint automates this loop.
:::
:::

:::short
Dynamo is NVIDIA's platform for disaggregated, KV-aware LLM serving at scale; NeMo microservices customize, evaluate and guard models. Both install from SAIF's NVIDIA library.
:::
