---
title: Registries and Credentials
summary: Where SAIF's charts and images come from, which tokens it needs, and how pull secrets reach every cluster.
sources:
  - https://github.com/SUSE/aif
  - https://docs.apps.rancher.io/
---
## Three sources
| Source | Charts | Images | Needs |
|---|---|---|---|
| **SUSE Application Collection** | `oci://dp.apps.rancher.io/charts` | `dp.apps.rancher.io` | user + access token, or service account |
| **SUSE Registry (AI)** | `oci://registry.suse.com/ai/charts` | `registry.suse.com` | user `regcode` + SCC registration code |
| **NVIDIA NGC** | `https://helm.ngc.nvidia.com/...` | `nvcr.io` | user `$oauthtoken` + NGC API key |

:::side
- **Application Collection**: Ollama, Open WebUI, Milvus, vLLM OpenAI, vLLM Production Stack, PyTorch, MLflow, Slurm… The same credential also opens the **Python index** `dp.apps.rancher.io/libraries/python/simple/`. See [AppCo Python Libraries](../appco-python-libraries/).
- **SUSE Registry**: LiteLLM, Qdrant, Kubeflow.
- **NGC**: NIM, operators, Run:ai, NeMo, blueprints.
:::

## Where the tokens live
- The operator looks for well-known **Secrets in its own namespace**: `appco` (or `application-collection`), `suse-registry`, `nvidia` (or `nvidia-registry`).
- Or set them on the **Settings** page; they are stored as Secret references in the `Settings` resource.
- From them it creates chart-pull secrets for Rancher/Fleet in `cattle-system`: `application-collection-auth`, `suse-ai-registry-auth`, `ngc-helm-auth`.

:::side
```diagram
grid 170 50 30 40
node s 0,0 "Settings / Secrets" "aif-operator ns" y
node a 1,0 "chart auth" "cattle-system" plain
node p 1,1 "pull secrets" "per workload" b
node b 1,2 "Fleet Bundle" "+ SA-merge Job" plain
node n 0,2 "target namespace" "every ServiceAccount" g
edge s -> a "ClusterRepos"
edge s -> p
edge p -> b
edge b -> n
```
:::

## Two pull-secret profiles
- **`suse`** (default): one combined dockerconfig **`suse-ai-pull-combined`** for `dp.apps.rancher.io`, `registry.suse.com` and `nvcr.io`, set as `imagePullSecrets` and `global.imagePullSecrets`.
- **`nvidia`** (components with `vendor: nvidia`):
    - **`ngc-secret`**: dockerconfig for `nvcr.io`.
    - **`ngc-api`**: the same key as `NGC_API_KEY`, `NGC_CLI_API_KEY`, `NVIDIA_API_KEY`, which NIM containers read.

:::side
:::box green How they get there
Secrets are written once, then shipped to each target cluster as a **Fleet Bundle**. A Job (`registry.suse.com/suse/kubectl`) merges them into **every ServiceAccount** of the target namespace, so pods pull without extra config.
:::
:::

## NGC repos: public and gated
- **Public** (no key): `/nim`, `/nvidia/ai-dynamo`, `/nvidia/doca`.
- **Gated** (key needed): `/nim/nvidia`, `/nvidia/nemo-microservices`, `/nvidia/runai`, `/nvidia/riva`, `/nvidia/omniverse`…
- An NGC key may reach **some** repos and not others: entitlement is per key.
- Safety rule: the NGC token is only ever sent to `https://helm.ngc.nvidia.com`.

:::side
| Check on Settings → **Test** | What it proves |
|---|---|
| Registry connection | login works |
| Chart access | sample charts (`ollama`, `qdrant`, `aiq-aira`) resolve |
| Rancher repository | the ClusterRepo index is healthy |
:::

:::short
SAIF needs up to three credentials (Application Collection, SUSE Registry, NGC). The operator turns them into chart-auth secrets for Rancher and pull secrets that Fleet carries to every target namespace.
:::
