---
title: LiteLLM
summary: The AI gateway in SAIF: one OpenAI-compatible endpoint, keys and budgets in front of many models.
sources:
  - https://docs.litellm.ai/
---
## What it does
- A **proxy** that speaks the OpenAI API and forwards to many back ends: vLLM OpenAI, vLLM Production Stack, Ollama, NIM, and external providers.
- **Virtual keys** per team or app, **rate limits**, **budgets**, usage tracking, fallbacks between models.
- In SAIF: chart from **SUSE Registry**, part of the **SUSE Inference Endpoint** blueprint.

:::side
```diagram
grid 150 46 22 40
node a 0,0 "App A" "key A" b
node b 0,1 "App B" "key B" b
node l 1,0.5 "LiteLLM" "keys, limits, logs" o
node v 2,0 "vLLM OpenAI" "on-prem" g
node n 2,1 "NIM" "on-prem" n
edge a -> l
edge b -> l
edge l -> v
edge l -> n
```
:::

## SUSE Inference Endpoint
- "Turnkey production inference LLM gateway… OpenAI-compatible API… all components run on SUSE images."
- **vLLM OpenAI** (the AppCo replacement for the deprecated vLLM app) serves the model; **LiteLLM** gives the endpoint, keys and routing.
- Needs Secrets `litellm-credentials` and `huggingface-token`.

:::side
```bash
curl https://llm.example.internal/v1/chat/completions \
  -H "Authorization: Bearer sk-team-a-..." \
  -d '{"model":"my-model","messages":[{"role":"user","content":"hello"}]}'
```
:::

## Good practice
- One gateway in front of all model servers, so apps never hard-code a back end.
- Pin chart and image versions, and watch the project's security advisories.

:::short
LiteLLM is the gateway: one OpenAI-compatible URL with per-team keys, limits and usage, in front of vLLM, Ollama or NIM. SAIF ships it in the SUSE Inference Endpoint blueprint.
:::
