---
title: NVIDIA Blueprints
summary: NVIDIA's reference AI applications (RAG, AI-Q) packaged as SAIF blueprints.
sources:
  - https://github.com/SUSE/aif/tree/main/charts/aif-operator/files/blueprints
  - https://build.nvidia.com/blueprints
---
## Two bundled in SAIF
| Blueprint | Built from | Sizing |
|---|---|---|
| **NVIDIA RAG (minimal)** | `nvidia-blueprint-rag` v2.6.0 | one ~24 GB GPU (A10, L4) |
| **NVIDIA AI-Q with RAG** | RAG v2.6.0 + `aiq2-web` | reference 8 GPUs (H100-80GB, B200, RTX PRO 6000) |

- `source: Nvidia`, components with `vendor: nvidia`, charts from the `nvidia-blueprints` repo.

:::side
:::box yellow Prerequisites
- NGC API key in Settings
- **NIM Operator** installed
- Elastic **ECK operator** (for Elasticsearch)
- AI-Q: namespace `ns-aiq`, Secret `aiq-credentials`
:::
:::

## The RAG blueprint
```diagram
grid 150 46 22 38
node u 0,0 "User" "chat UI" b
node r 1,0 "RAG server" "orchestration" n
node llm 2,0 "LLM NIM" "answers" n
node e 1,1 "Embedding NIM" "vectors" n
node rr 2,1 "Rerank NIM" "best chunks" n
node v 0,1 "Vector DB" "Elasticsearch" plain
node i 0,2 "Ingestion" "documents → chunks" plain
edge u -> r
edge r -> llm
edge r -> e
edge e -> v
edge r -> rr
edge i -> v
```

:::side
1. Documents are extracted (NeMo Retriever), split into chunks and **embedded** (Embedding NIM).
2. Vectors go into the **vector store**: Elasticsearch by default, Milvus optional.
3. A question is embedded, similar chunks are fetched and **reranked**.
4. The **LLM NIM** answers using those chunks.
:::

## AI-Q
- An **agentic research assistant**: it plans, searches your RAG data (and optionally the web), reasons, and writes a report.
- Built on the RAG blueprint plus the **NeMo Agent Toolkit** and the AI-Q web front end.
- Larger: the reference setup uses 8 data-center GPUs.

:::side
**More NVIDIA blueprint charts** in the NVIDIA library (install as apps): Video Search and Summarization (VSS), Data Flywheel, AI-Q (`aiq-aira`).
:::

:::short
SAIF bundles two NVIDIA blueprints: a minimal RAG that fits one 24 GB GPU, and AI-Q, an agentic research assistant on top of RAG. Both need an NGC key, the NIM Operator and ECK.
:::
