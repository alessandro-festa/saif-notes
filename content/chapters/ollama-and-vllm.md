---
title: Ollama and vLLM
summary: The model servers in the SUSE AI Library: Ollama for simplicity, vLLM OpenAI and vLLM Production Stack for throughput.
sources:
  - https://docs.vllm.ai/
  - https://github.com/ollama/ollama
  - https://apps.rancher.io/applications/vllm-openai
  - https://docs.apps.rancher.io/
---
## Side by side
| | Ollama | vLLM OpenAI | vLLM Production Stack |
|---|---|---|---|
| Strength | simple, pull-and-run | high throughput, one server | scale-out, many users |
| Models | Ollama library (GGUF) | Hugging Face models | Hugging Face models |
| API | Ollama API + OpenAI-compatible | OpenAI-compatible | OpenAI-compatible, via router |
| Batching | basic | continuous batching, PagedAttention | same, plus KV-cache sharing |
| Best for | demos, dev, edge, small GPUs | one model in production | several engines / models, routing |

:::side
:::box green All from AppCo
Charts and images come from **SUSE Application Collection**, built and maintained by SUSE. See [AppCo](../appco/).
:::
:::box red vLLM app deprecated
The original **vLLM** app is **deprecated** in AppCo. It gets no new updates. Use **vLLM OpenAI** for a single server, or **vLLM Production Stack** for scale-out.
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

## vLLM OpenAI
- The AppCo **vLLM OpenAI** app packages vLLM's **OpenAI-compatible server** (container `containers/vllm-openai`, currently {{v.vllm_openai}}): Completions, Chat Completions, Embeddings.
- The replacement for the old vLLM app in **…with vLLM and Milvus** and the **SUSE Inference Endpoint** (with LiteLLM in front).
- Gated Hugging Face models need a token (the Inference Endpoint blueprint expects a `huggingface-token` Secret).
- Any OpenAI SDK, Open WebUI or LiteLLM can talk to it unchanged.

:::side
```diagram
grid 160 46 26 40
node c 0,0 "Clients" "OpenAI SDK" b
node l 1,0 "LiteLLM" "keys, routing" o
node v 2,0 "vLLM OpenAI" "GPU" g
node hf 2,1 "Hugging Face" "weights" plain
edge c -> l
edge l -> v
edge hf -> v "download" dash
```
:::

## vLLM Production Stack
- New in 2.4 (AppCo chart `vllm-stack`, currently {{v.vllm_stack}}): a **router** in front of **several vLLM engines**, with **KV-cache sharing** and prefix-aware routing.
- Pick it when one server is not enough: many users, several models, or long shared prompts (RAG, agents).
- Same OpenAI-compatible API at the router, so clients don't change when you move up from vLLM OpenAI.

:::side
```diagram
grid 150 46 24 40
node c 0,0.5 "Clients" "OpenAI API" b
node r 1,0.5 "Router" "prefix-aware" o
node e1 2,0 "vLLM engine" "model A" g
node e2 2,1 "vLLM engine" "model A / B" g
edge c -> r
edge r -> e1
edge r -> e2
```
:::

## Migrating off the old vLLM app
1. Note the model, GPU and values of each workload using the `vllm` chart (**Workloads** page).
2. Deploy **vLLM OpenAI** (or **Production Stack**) with the same model and the same Service name, or update the URL in Open WebUI / LiteLLM.
3. Check `/v1/models`, then delete the old workload.

:::short
Ollama is the easy model server for demos and small GPUs. For production, use AppCo's **vLLM OpenAI** (one server) or **vLLM Production Stack** (router + many engines). The old vLLM app is deprecated. All of them speak an OpenAI-style API.
:::
