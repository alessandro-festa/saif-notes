---
title: AppCo Python Libraries
summary: A trusted, PyPI-compatible index from SUSE, so the Python inside your SAIF apps gets the same provenance as the images around it.
sources:
  - https://apps.rancher.io/libraries
  - https://docs.apps.rancher.io/get-started/authentication
  - https://docs.apps.rancher.io/developer-toolkit/integrate-with-renovate
---
## What it is
- A **PyPI-compatible index** (Simple Repository API) run by SUSE: `https://dp.apps.rancher.io/libraries/python/simple/`.
- About **1,600 libraries** in the catalog, built by SUSE from verified source. Roughly 1,000 already carry an **SBOM** and **SLSA L3 provenance**.
- AI/ML packages you will meet in SAIF projects are in it, e.g. **`vllm`**, **`accelerate`**, the **`anthropic`** SDK, plus everyday deps (`aiohttp`, `alembic`, `pip`…). Check the catalog for the exact list and versions.
- Same login as the rest of AppCo: **service account** username + secret (or user + access token).

:::side
:::box green One trust chain
Without it, a SUSE-built image can still run a `pip install` from public PyPI, and that is where most AI supply-chain attacks land (typosquats, hijacked packages). AppCo libraries close that gap.
:::
:::

## Why it matters in SAIF
SAIF deploys the **platform** pieces (model servers, UI, vector DB). The **value** is in what teams build on top, and that is almost always Python:

- **RAG apps and agents** talking to vLLM OpenAI, Milvus, LiteLLM.
- **Notebooks and pipelines** in Kubeflow, experiments logged to MLflow.
- **Training and fine-tuning** jobs on the PyTorch image.
- **Slurm** batch jobs on the same GPUs.

With AppCo libraries, every layer of that stack comes from SUSE, with SBOMs you can hand to security and the same CVE story.

:::side
```diagram
grid 230 40 30 18
node os 0,4 "SLES / SL Micro" "OS" plain
node k 0,3 "RKE2 + Rancher + SAIF" "platform" b
node im 0,2 "AppCo images" "vLLM OpenAI, Open WebUI…" g
node py 0,1 "AppCo Python libraries" "vllm, accelerate, sdk…" y
node app 0,0 "Your AI app" "RAG, agents, training" o
edge app -> py
edge py -> im
edge im -> k
edge k -> os
```
:::

## Using it: pip and uv
Keep credentials out of URLs and history. Put them in `~/.netrc` (or a CI secret):

```bash
# ~/.netrc  (chmod 600)
machine dp.apps.rancher.io login <SA_USERNAME> password <SA_SECRET>

# pip
pip install --index-url https://dp.apps.rancher.io/libraries/python/simple/ vllm=={{v.vllm_lib}}
# or once, for the environment
export PIP_INDEX_URL=https://dp.apps.rancher.io/libraries/python/simple/
```

:::side
```yaml
# pyproject.toml (uv)
[[tool.uv.index]]
name = "appco"
url = "https://dp.apps.rancher.io/libraries/python/simple/"
default = true
# optional fallback for packages not in AppCo
[[tool.uv.index]]
name = "pypi"
url = "https://pypi.org/simple/"
```
:::box yellow Not everything is there
AppCo doesn't mirror all of PyPI. If you add PyPI as a fallback, **pin versions and use a lock file** (`uv lock`, `pip-compile --generate-hashes`) so a public package can't shadow a trusted one.
:::
:::

## In a SAIF workload image
Build your app on an AppCo Python base image and install from the AppCo index. The secret is mounted only at build time:

```bash
# Dockerfile
FROM dp.apps.rancher.io/containers/python:3.12
COPY requirements.txt .
RUN --mount=type=secret,id=netrc,target=/root/.netrc \
    pip install --no-cache-dir \
      --index-url https://dp.apps.rancher.io/libraries/python/simple/ \
      -r requirements.txt
COPY app/ /app
CMD ["python", "/app/main.py"]

# build
docker build --secret id=netrc,src=$HOME/.netrc -t registry.internal/rag-app:1.0 .
```

:::side
- Reuse the **same service account** as the SAIF `appco` Secret, or a dedicated read-only one for CI.
- Point the app at **vLLM OpenAI** or **LiteLLM** (OpenAI-compatible) and **Milvus**, all deployed by SAIF.
- Ship it as a custom chart through a **Custom repo** in Settings, so it becomes an AIWorkload like everything else.
:::

## Keeping it current
- **Renovate** understands the AppCo index: add it to `registryUrls`, with a `hostRules` entry for `dp.apps.rancher.io` holding the service account credentials.
- Pin exact versions and let Renovate open the upgrade PRs, the same way you track AppCo charts and images.
- Use the **SBOM viewer** to check what a library version contains before you approve.

:::side
```json
{
  "packageRules": [{
    "matchDatasources": ["pypi"],
    "registryUrls": ["https://dp.apps.rancher.io/libraries/python/simple/"]
  }],
  "hostRules": [{
    "matchHost": "dp.apps.rancher.io",
    "username": "{{ secrets.APPCO_USER }}",
    "password": "{{ secrets.APPCO_SECRET }}"
  }]
}
```
:::

## Air-gapped
- Outside the fence: `pip download -r requirements.txt --index-url https://dp.apps.rancher.io/libraries/python/simple/ -d wheels/`.
- Inside: serve the wheels from your internal index (Harbor doesn't do PyPI, so use e.g. **Artifactory**, **Nexus**, **devpi**) and set `PIP_INDEX_URL` to it.
- Mirror them next to the charts and images. See [Air-gapped SAIF](../air-gap/).

:::short
The AppCo Python index (`dp.apps.rancher.io/libraries/python/simple/`) gives your SAIF apps SUSE-built Python packages with SBOMs and SLSA L3 provenance, using the same AppCo credential. Use it with pip or uv, in image builds, with Renovate, and mirror it for air-gap.
:::
