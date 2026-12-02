---
title: Blueprints
summary: Tested sets of charts deployed as one unit, versioned, customisable, and shareable through catalogs.
sources:
  - https://github.com/SUSE/aif/tree/main/charts/aif-operator/files/blueprints
---
## What a blueprint is
- A **Blueprint** resource lists **components**: chart repo, chart, version, vendor, values, namespace, release name.
- One resource **per version** (e.g. `simple-chatbot-with-rag-1-0-2`), cluster-scoped.
- `source` says who wrote it: SUSE, Nvidia, Partner, Community or Custom. This is declared by the author, *not verified*.

:::side
```yaml
apiVersion: ai-factory.suse.com/v1alpha1
kind: Blueprint
metadata: { name: simple-chatbot-with-rag-1-0-2 }
spec:
  displayName: Simple Chatbot with RAG
  version: 1.0.2
  source: SUSE
  components:
  - chartRepo: application-collection
    chartName: ollama
    chartVersion: 1.55.0
  - chartRepo: application-collection
    chartName: open-webui
    chartVersion: 8.19.1
  - chartRepo: application-collection
    chartName: open-webui-mcpo
    chartVersion: 1.0.2
```
:::

## Bundled blueprints ({{v.notes_saif}})
| Blueprint | Components |
|---|---|
| **Simple Chatbot with RAG** | Ollama, Open WebUI, mcpo |
| **…with vLLM and Milvus** | vLLM OpenAI (was vLLM), Open WebUI, Milvus, mcpo |
| **SUSE Inference Endpoint** | vLLM OpenAI (was vLLM) + LiteLLM, OpenAI-compatible API |
| **NVIDIA RAG (minimal)** <span class="tag nv">NVIDIA</span> | NVIDIA RAG blueprint, one ~24 GB GPU |
| **NVIDIA AI-Q with RAG** <span class="tag nv">NVIDIA</span> | RAG blueprint + AI-Q web, reference 8 GPUs |

:::side
:::box green SUSE blueprints
All components run on **SUSE images** from Application Collection and SUSE Registry. No NVIDIA account needed. The deprecated **vLLM** app is replaced by **vLLM OpenAI** (or Production Stack for scale); check the component versions of your SAIF release.
:::
:::box nvidia NVIDIA blueprints
Need an NGC key, the **NIM Operator** and the Elastic **ECK operator**, and are available to **SAIF with NVIDIA** customers. See [NVIDIA Blueprints](../nvidia-blueprints/).
:::
:::

## Catalogs
- A **BlueprintCatalog** brands a group of blueprints: name, icon, maintainer, categories, featured members. The UI reads it; the operator does nothing with it.
- **Default catalog**: *SUSE Blueprints* (categories rag, inference, agents), bundled or from Git.
- **SUSE Partner Catalog**: synced by default from `github.com/suse/partner-blueprints` as a Fleet GitRepo. In {{v.notes_saif}}: **Zentience Labs** (AlchemiStudio + vLLM), **Tensormesh** and **Traefik Labs**, supported by the partners.
- Blueprints point at repos **by identity, not URL**, so the same blueprint deploys against a mirror.
- **Your catalogs**: Git repos listed in `Settings.blueprintCatalogs`.

:::side
```diagram
grid 160 48 26 40
node c1 0,0 "SUSE Blueprints" "bundled" g
node c2 1,0 "Partner catalog" "Git, synced" o
node c3 2,0 "Your catalog" "Git" p
node bp 1,1 "Blueprint CRs" "one per version" y
node ui 1,2 "Blueprints page" "filter by catalog" b
edge c1 -> bp
edge c2 -> bp
edge c3 -> bp
edge bp -> ui
```
:::

## Customise and install
- Pick a blueprint and a **version**, then the wizard's **Customize** step: override values per component, or **exclude** a component.
- **Copy / edit as a new version** to make your own variant.
- Blueprint installs **need at least one target cluster**; the operator writes **one HelmOp per component**.

:::short
A blueprint is a versioned list of charts that work together. SUSE ships three vendor-neutral ones and two NVIDIA ones; partners and you can add more through Git catalogs.
:::
