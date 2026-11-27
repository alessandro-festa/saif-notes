---
title: Ollama and vLLM
summary: The two model servers in the SUSE AI Library: Ollama for simplicity, vLLM for throughput.
sources:
  - https://docs.vllm.ai/
  - https://github.com/ollama/ollama
  - https://docs.apps.rancher.io/
---
## Side by side
| | Ollama | vLLM |
|---|---|---|
| Strength | simple, pull-and-run | high throughput, many users |
| Models | Ollama library (GGUF) | Hugging Face models |
| API | Ollama API + OpenAI-compatible | OpenAI-compatible |
| Batching | basic | continuous batching, PagedAttention |
| Best for | demos, dev, edge, small GPUs | production serving |

:::side
:::box green Both from SUSE
Charts and images from **SUSE Application Collection**, built and maintained by SUSE. Both are in the SUSE AI Library and in SUSE blueprints.
:::
:::

## Ollama in SAIF
- Used by **Simple Chatbot with RAG** with model `qwen2.5:3b` by default.
- Pulls models on start; keep them on a persistent volume.
- GPU values assume NVIDIA (`gpu.type: nvidia`).

:::side
```bash
# inside the cluster
curl http://ollama:11434/api/tags
curl http://ollama:11434/v1/chat/completions \
  -d '{"model":"qwen2.5:3b","messages":[{"role":"user","content":"hi"}]}'
```
:::

## vLLM in SAIF
- Used by **…with vLLM and Milvus** and **SUSE Inference Endpoint** (vLLM + LiteLLM).
- **vLLM Production Stack** (new in 2.4) adds a router, multiple engines and KV-cache sharing. The 2.4 release notes say it **replaces vLLM**; the old vLLM app is due for deprecation.
- Gated Hugging Face models need a token (the Inference Endpoint blueprint expects a `huggingface-token` Secret).

:::side
```diagram
grid 160 46 26 40
node c 0,0 "Clients" "OpenAI SDK" b
node l 1,0 "LiteLLM" "keys, routing" o
node v 2,0 "vLLM" "GPU" g
node hf 2,1 "Hugging Face" "weights" plain
edge c -> l
edge l -> v
edge hf -> v "download" dash
```
:::

:::short
Ollama is the easy model server for demos and small GPUs; vLLM is the high-throughput server for production. Both come from SUSE Application Collection and speak an OpenAI-style API.
:::
