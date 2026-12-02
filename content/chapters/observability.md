---
title: Observability
summary: Watching GPUs, models and AI apps with SUSE Observability and the AI Observability Extension.
sources:
  - https://documentation.suse.com/cloudnative/suse-observability/
  - https://documentation.suse.com/suse-ai-factory/latest/
  - https://docs.nvidia.com/datacenter/dcgm/latest/
---
## Signals that matter for AI
| Signal | Source |
|---|---|
| GPU utilisation, memory, power, temperature | **DCGM exporter** (GPU Operator) |
| Requests, tokens, latency, errors | model servers (vLLM, Ollama, NIM), LiteLLM |
| App traces | **OpenTelemetry** from Open WebUI, RAG apps |
| Kubernetes health | nodes, pods, events |

:::side
```diagram
grid 165 46 26 40
node g 0,0 "DCGM exporter" "GPU metrics" n
node m 1,0 "Model servers" "tokens, latency" g
node a 2,0 "AI apps" "OTel traces" b
node o 1,1 "SUSE Observability" "+ AI extension" y
edge g -> o
edge m -> o
edge a -> o
```
:::

## In SAIF
- The documented pipeline: **OpenTelemetry Collector → SUSE Observability**, with the **SUSE AI Observability Extension** (a GenAI StackPack, chart `oci://dp.apps.rancher.io/charts/suse-ai-observability-extension`) adding AI views.
- GPU metrics: the Collector scrapes the **DCGM exporter** in `gpu-operator`.
- Apps: **Open WebUI** (OpenTelemetry filter; it used to run on **Pipelines**, now deprecated, so move it to an Open WebUI Filter function), **vLLM OpenAI** / **Production Stack** and **Milvus** (metrics; Milvus traces too), your own apps with the **OpenLIT** SDK (installable from the [AppCo Python libraries](../appco-python-libraries/)).
- The SAIF UI itself shows **workload health** (phase, per-pod issues) and **CPU / memory / GPU gauges** per cluster when you pick targets.
- The operator exposes its own controller metrics on `:8443`.

:::side
:::box blue Start with the GPU
If something is slow, look at **GPU utilisation and memory** first: idle GPUs with queued requests mean a serving bottleneck; full memory means the model or batch is too big.
:::
:::

:::short
GPU metrics come from DCGM, model metrics from the model servers, traces from OpenTelemetry. SUSE Observability with the AI extension puts them in one place.
:::
