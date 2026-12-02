---
title: Quick Revision
summary: The whole of SAIF on one page.
---
## The product
- **SAIF** = **aif-ui** (Rancher extension) + **aif-operator** (Go controller + API), both on the **management cluster**.
- **SAIF with NVIDIA** = same software + **NVIDIA AI Enterprise**; NVIDIA side unlocked by an **NGC key**.
- Workloads reach downstream clusters through **Fleet**. No SAIF agent downstream.

:::side
| Remember | Value |
|---|---|
| API group | `ai-factory.suse.com/v1alpha1` |
| Operator namespace | `aif-operator` |
| Chart | `oci://ghcr.io/suse/chart/aif-operator` |
| Rancher Prime | {{v.rancher_required}} per requirements (chart ≥ {{v.rancher_min_chart}}) |
| Libraries | SUSE AI (16), NVIDIA AI (121) |
:::

## The resources
| Kind | One-liner |
|---|---|
| Settings | registries, mirrors, Git, catalogs |
| AIWorkload | one install; matrix status; upgrade / rollback / retry |
| Blueprint | versioned set of charts |
| BlueprintCatalog | groups blueprints for the UI |
| InstallAIExtension | installs the UI |

:::side
**Deploy strategies**: `Helm` (local, < 1 MiB) · `FleetBundle` (any cluster) · `GitOps` (commit to your repo).
:::

## Credentials
- **Application Collection** (`dp.apps.rancher.io`: charts, images and the Python index `/libraries/python/simple/`), **SUSE Registry** (`registry.suse.com`), **NGC** (`$oauthtoken` + API key).
- Pull secrets: `suse-ai-pull-combined` (suse profile), `ngc-secret` + `ngc-api` (nvidia profile), delivered by a Fleet Bundle.

:::side
**Blueprints ({{v.notes_saif}})**: Simple Chatbot with RAG · …with vLLM and Milvus · SUSE Inference Endpoint · NVIDIA RAG (minimal) · NVIDIA AI-Q with RAG.

**Versions**: all tracked on the [Product Versions](../versions/) page.

**AppCo deprecations**: vLLM → vLLM OpenAI / vLLM Production Stack · Open WebUI Pipelines → Open WebUI Functions, mcpo.
:::

## The stack
SLES 16 → RKE2 → Rancher Prime + Fleet + cert-manager → SUSE Storage → NVIDIA GPU Operator on GPU clusters (SUSE precompiled drivers) → SAIF → apps. Build it all as one image with `elemental3 customize`.

:::side
**Air-gap**: `registryEndpoints` for charts, containerd mirrors for images (no rewriting), private Git over HTTPS.
:::

:::short
Pick an app or blueprint in Rancher, SAIF turns it into an AIWorkload, Fleet ships it with its pull secrets, and the GPU Operator makes the GPUs usable.
:::
