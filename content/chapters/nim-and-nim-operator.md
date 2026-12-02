---
title: NIM and the NIM Operator
summary: NVIDIA's packaged model servers, and the operator that caches and runs them on Kubernetes.
sources:
  - https://docs.nvidia.com/nim/
  - https://docs.nvidia.com/nim-operator/latest/
---
## What a NIM is
- A **NIM** (NVIDIA Inference Microservice) is a container with a **model + an optimized engine + an API**.
- It picks the best engine profile for the GPU it lands on.
- LLM NIMs speak the **OpenAI-compatible API** (`/v1/chat/completions`), so apps switch to them easily.
- Families: LLM, vision-language, **embedding**, **reranking**, OCR, speech (Riva), safety.

:::side
```diagram
grid 170 48 26 40
node app 0,0 "Your app" "OpenAI client" b
node nim 1,0 "NIM" "model + engine + API" n
node gpu 2,0 "GPU" "best profile" g
node ngc 1,1 "nvcr.io" "image + weights" plain
edge app -> nim "/v1/chat"
edge nim -> gpu
edge ngc -> nim "pull" dash
```
:::

## Credentials a NIM needs
- The image from `nvcr.io`: the **`ngc-secret`** pull secret.
- The model weights at start-up: the **`NGC_API_KEY`** env var, from the **`ngc-api`** secret.
- SAIF creates both automatically for components with `vendor: nvidia`.

:::side
:::box nvidia Big downloads
Weights are tens of GB. Use a **cache** (NIMCache) on shared storage so restarts and scale-outs don't download again.
:::
:::

## The NIM Operator
| Resource | Job |
|---|---|
| **NIMCache** | pre-downloads model weights to a PVC |
| **NIMService** | runs one NIM: replicas, GPU, autoscaling, service |
| **NIMPipeline** | several NIMServices as one unit |
| **NeMo** resources | customizer, evaluator, guardrails, datastore |

- In SAIF's NVIDIA library: `k8s-nim-operator`, **Supported**.
- The **NVIDIA blueprints** in SAIF require it.

:::side
```yaml
apiVersion: apps.nvidia.com/v1alpha1
kind: NIMService
metadata: { name: llm }
spec:
  image:
    repository: nvcr.io/nim/meta/llama-3.1-8b-instruct
    tag: latest
    pullSecrets: [ngc-secret]
  authSecret: ngc-api
  replicas: 1
  resources:
    limits: { nvidia.com/gpu: 1 }
  expose:
    service: { type: ClusterIP, port: 8000 }
```
<span class="soft">Illustrative; check fields against your NIM Operator version.</span>
:::

## NIM or vLLM?
- **NIM**: NVIDIA-tuned, NVIDIA AI Enterprise supported, NGC key needed. Part of SAIF with NVIDIA.
- **vLLM OpenAI / vLLM Production Stack** (SUSE library, AppCo): open source, SUSE images, any open model from Hugging Face.
- Both expose an OpenAI-style API, so **LiteLLM** or Open WebUI can sit in front of either.

:::short
A NIM is a ready-to-run model server with an OpenAI-style API. The NIM Operator caches weights (NIMCache) and runs them (NIMService); SAIF supplies the NGC pull secret and API key.
:::
