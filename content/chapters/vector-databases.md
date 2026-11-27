---
title: Vector Databases
summary: Milvus and Qdrant, the vector stores in the SUSE AI Library, and where they sit in RAG.
sources:
  - https://milvus.io/docs
  - https://qdrant.tech/documentation/
---
## Why a vector database
- RAG turns text into **embeddings** (vectors). Answering a question means finding the **nearest vectors** fast.
- A vector DB stores millions of vectors with metadata and searches them by similarity (ANN indexes).

:::side
| | Milvus | Qdrant |
|---|---|---|
| From | Application Collection | SUSE Registry |
| Shape | distributed, many components | single binary, simple |
| Scale | very large collections | small to large |
| In blueprints | *…with vLLM and Milvus* | as an app |
:::

## Where it sits
```diagram
grid 150 44 22 38
node d 0,0 "Documents" "" plain
node e 1,0 "Embedding model" "text → vector" n
node v 2,0 "Vector DB" "Milvus / Qdrant" p
node q 0,1 "Question" "" b
node l 2,1 "LLM" "answer with context" g
edge d -> e
edge e -> v
edge q -> e
edge v -> l "top-k chunks"
```

:::side
:::box blue Sizing hint
Memory grows with **vectors × dimensions**. SUSE's Milvus minimum: 32 GB RAM, 8 cores, 100 GB SSD; the CPU needs SSE4.2 / AVX / AVX2 / AVX-512. Milvus also brings etcd and object storage in larger setups.
:::
:::

:::short
Milvus and Qdrant store embeddings and find the most similar chunks for RAG. Milvus comes from Application Collection, Qdrant from SUSE Registry.
:::
