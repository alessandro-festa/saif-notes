---
title: Open WebUI
summary: The chat front end in SAIF's chatbot blueprints, with RAG and tools (Pipelines is deprecated).
sources:
  - https://docs.openwebui.com/
  - https://apps.rancher.io/applications/open-webui
---
## What it is
- A self-hosted, ChatGPT-like **web UI** for any model server: Ollama, vLLM OpenAI, vLLM Production Stack, LiteLLM, NIM, or OpenAI-compatible APIs.
- Users, roles, chat history, model selection, **document upload for RAG**.

:::side
| AppCo chart | Adds | Status |
|---|---|---|
| **Open WebUI** | the chat UI ({{v.open_webui}}) | current |
| **Open WebUI mcpo** | exposes **MCP** tool servers as OpenAPI tools | current |
| **Open WebUI Pipelines** | custom Python filters / flows in the request path | **deprecated** |
:::

## In SAIF blueprints
- **Simple Chatbot with RAG**: Open WebUI → Ollama, with mcpo.
- **…with vLLM and Milvus**: Open WebUI → vLLM OpenAI, Milvus as the vector store.

:::side
```diagram
grid 155 46 22 40
node u 1,0 "Users" "browser" b
node w 1,1 "Open WebUI" "chat + RAG" y
node m 0,2 "Model server" "Ollama / vLLM OpenAI" g
node v 1,2 "Vector store" "Milvus / built-in" p
node t 2,2 "mcpo" "MCP tools" o
edge u -> w
edge w -> m
edge w -> v
edge w -> t
```
:::

## RAG in Open WebUI
1. Upload documents into a knowledge base.
2. Open WebUI chunks and embeds them into its vector store (built-in, or Milvus / Qdrant).
3. At question time, relevant chunks are added to the prompt.

:::side
:::box blue Custom Python in RAG
Code you add (Functions, MCP servers behind mcpo) is Python. Install its dependencies from the [AppCo Python libraries](../appco-python-libraries/) to keep them on the trusted supply chain.
:::
:::

## Pipelines is deprecated
- The **Open WebUI Pipelines** app in AppCo is **deprecated**: no new updates.
- Move custom logic to:
    - **Functions** (filters, actions, pipes) that run **inside Open WebUI**;
    - **Tools / MCP servers** exposed through **mcpo**.
- Observability filters that ran as a pipeline (e.g. the OpenTelemetry/OpenLIT filter) need the same move. See [Observability](../observability/).

:::side
| Pipelines used for | Now use |
|---|---|
| request/response filters | Open WebUI **Filter functions** |
| custom model "pipes" | Open WebUI **Pipe functions** or LiteLLM |
| calling external tools | **MCP server + mcpo** |
:::

:::short
Open WebUI is the chat interface in SAIF's chatbot blueprints. It talks to Ollama or vLLM OpenAI, does RAG over uploaded documents, and reaches tools through mcpo. Open WebUI Pipelines is deprecated, so move that logic to Functions or MCP tools.
:::
