---
title: Open WebUI
summary: The chat front end in SAIF's chatbot blueprints, with RAG, tools and pipelines.
sources:
  - https://docs.openwebui.com/
---
## What it is
- A self-hosted, ChatGPT-like **web UI** for any model server: Ollama, vLLM, LiteLLM, NIM, or OpenAI-compatible APIs.
- Users, roles, chat history, model selection, **document upload for RAG**.

:::side
| SAIF chart | Adds |
|---|---|
| **Open WebUI** | the chat UI |
| **Open WebUI mcpo** | exposes **MCP** tool servers as OpenAPI tools |
| **Open WebUI Pipelines** | custom Python filters / flows in the request path |
:::

## In SAIF blueprints
- **Simple Chatbot with RAG**: Open WebUI → Ollama, with mcpo.
- **…with vLLM and Milvus**: Open WebUI → vLLM, Milvus as the vector store.

:::side
```diagram
grid 155 46 22 40
node u 1,0 "Users" "browser" b
node w 1,1 "Open WebUI" "chat + RAG" y
node m 0,2 "Model server" "Ollama / vLLM" g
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

:::short
Open WebUI is the chat interface in SAIF's chatbot blueprints. It talks to Ollama or vLLM, does RAG over uploaded documents, and reaches tools through mcpo and Pipelines.
:::
