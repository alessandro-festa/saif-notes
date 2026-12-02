---
title: AppCo: the Trusted Supply Chain
summary: SUSE Application Collection, where most of SAIF's charts, images and now Python libraries come from, and why that matters.
sources:
  - https://apps.rancher.io/
  - https://docs.apps.rancher.io/
  - https://www.suse.com/products/rancher/application-collection/
---
## What AppCo is
- **SUSE Application Collection** (AppCo) is SUSE's curated catalog of open source software, **built by SUSE from verified source** on SUSE base images.
- Three kinds of artifact, all from one place, `dp.apps.rancher.io`:
    - **Helm charts**: `oci://dp.apps.rancher.io/charts/<app>`
    - **Container images**: `dp.apps.rancher.io/containers/<app>`
    - **Libraries**: a PyPI-compatible index at `https://dp.apps.rancher.io/libraries/python/simple/`
- One **subscription** and one **credential** (service account, or user + access token) open all three.

:::side
| Artifact | Example | Used by |
|---|---|---|
| Helm chart | `charts/open-webui` | SAIF apps and blueprints |
| Image | `containers/vllm-openai` | pods on GPU clusters |
| Python library | `libraries/python/vllm` | your own AI apps and images |
| Stack | *SUSE AI* | the curated set behind SAIF |
:::

## Why it matters for SAIF
An AI factory runs a lot of fast-moving open source (model servers, UIs, vector DBs, Python ML libraries). AppCo turns "pulled from the internet" into a **supply chain you can trust**:

- **Provenance**: built from verified source with **SLSA Level 3** provenance, so you know what went into every artifact.
- **Signed artifacts**: charts and images are signed and can be verified before deploy.
- **SBOMs**: every artifact ships a Software Bill of Materials. Browse one in the **SBOM viewer** on apps.rancher.io.
- **CVE care**: SUSE rebuilds and patches quickly, and keeps images minimal on SUSE bases.
- **Lifecycle**: versions are maintained, superseded apps are announced, and nothing silently disappears.
- **One credential, air-gap friendly**: a single registry host to mirror and to allow-list.

:::side
:::box green AppCo vs "just pull it"
| | Docker Hub / PyPI | AppCo |
|---|---|---|
| Who built it | anyone | SUSE, from source |
| SBOM | rarely | always |
| Provenance | no | SLSA L3 |
| Signature | sometimes | yes |
| CVE patching | upstream pace | SUSE-maintained |
| Support | community | SUSE subscription |
:::
:::

## AppCo inside SAIF
- SAIF registers AppCo as the `application-collection` **ClusterRepo** (`oci://dp.apps.rancher.io/charts`).
- Credentials: the operator reads the **`appco`** Secret (or the Settings page), creates the chart auth, and adds `dp.apps.rancher.io` to the combined pull secret `suse-ai-pull-combined`. See [Registries and Credentials](../registries-and-credentials/).
- Most of the **SUSE AI Library** comes from AppCo: Ollama, **vLLM OpenAI**, **vLLM Production Stack**, Open WebUI, mcpo, Milvus, PyTorch, MLflow, Slurm, the AI Observability Extension.
- **New**: the same credential gives you the **AppCo Python libraries**, so the code *inside* your AI apps can come from the same trusted source. See [AppCo Python Libraries](../appco-python-libraries/).

:::side
```diagram
grid 165 48 28 40
node ac 1,0 "AppCo" "dp.apps.rancher.io" g
node ch 0,1 "Charts" "ClusterRepo" plain
node im 1,1 "Images" "pull secret" plain
node py 2,1 "Python libs" "pip / uv" y
node op 0,2 "SAIF + Fleet" "AIWorkload" y
node gc 1,2 "GPU clusters" "pods" g
node app 2,2 "Your app image" "RAG, agents" b
edge ac -> ch
edge ac -> im
edge ac -> py
edge ch -> op
edge im -> gc
edge py -> app
edge op -> gc
edge app -> gc dash
```
:::

## Lifecycle and deprecations
AppCo apps evolve: when a better packaging arrives, the old app is **deprecated**. It stays pullable for a while but stops getting updates, so plan the move.

| Deprecated | Use instead | Why |
|---|---|---|
| **vLLM** | **vLLM OpenAI** | the upstream OpenAI-compatible server image, tracked closely |
| **vLLM** | **vLLM Production Stack** | router + several engines + KV-cache sharing, for scale |
| **Open WebUI Pipelines** | Open WebUI **Functions / Tools**, **mcpo** | logic now lives inside Open WebUI or behind MCP |

:::side
:::box red Check before you upgrade
Existing SAIF workloads keep running on a deprecated chart, but get **no new CVE fixes**. Redeploy the blueprint or app on the replacement. Look at the **Workloads** page for the chart name of each workload.
:::
:::

## Stacks and the SBOM viewer
- **Stacks** group the apps that belong together. The **SUSE AI** stack is the AppCo view of what SAIF ships.
- The **SBOM viewer** (apps.rancher.io → Resources) shows the packages, licenses and versions inside any artifact. Use it to answer "are we affected by CVE-X?" without pulling the image.
- **Renovate** can watch AppCo charts, images and libraries for new versions.

:::side
:::box blue Good habits
- Pin chart and image **versions**, not `latest`.
- Use a **service account** (higher rate limits) for clusters and CI, and a personal token only for yourself.
- Mirror AppCo into your own registry for air-gap. See [Air-gapped SAIF](../air-gap/).
:::
:::

:::short
AppCo is SUSE's trusted source for charts, images and Python libraries: built from source, signed, with SBOMs, SLSA L3 provenance and SUSE CVE care. SAIF pulls most of its SUSE AI Library from it, and deprecated apps (vLLM, Open WebUI Pipelines) are replaced by newer AppCo apps.
:::
