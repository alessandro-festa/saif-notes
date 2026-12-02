---
title: Air-gapped SAIF
summary: Run SAIF with no internet, using chart mirrors, image mirrors and private Git.
sources:
  - https://github.com/SUSE/aif/tree/main/docs/air-gap
  - https://documentation.suse.com/suse-ai-factory/latest/
---
## What to mirror
1. **Charts**: point the stable ClusterRepo names at your mirrors with `Settings.registryEndpoints`.
2. **Images**: mirror them and configure **RKE2 private registries** (containerd mirrors) on every node. SAIF does **not** rewrite image references.
3. **Git**: the GitOps repo and any blueprint catalogs on your own Git server, over HTTPS with a private CA.
4. **Python packages** (for your own apps): download wheels from the AppCo Python index and serve them from an internal index. See [AppCo Python Libraries](../appco-python-libraries/).

:::side
```diagram
grid 170 48 30 40
node rp 0,0 "registryEndpoints" "chart mirrors" y
node cm 1,0 "containerd mirrors" "hosts.toml" b
node git 2,0 "private Git" "HTTPS + CA" p
node h 1,1 "Harbor / registry" "inside the fence" g
edge rp -> h
edge cm -> h
```
:::

## The documented steps
1. Download the charts, images and models outside.
2. Move them into the air-gapped site.
3. Set up OCI registries there and upload charts and images.
4. Create a **model-cache PVC**, load the models into it, and point the charts at it.
5. Configure **RKE2 private registries** (`registries.yaml`) on every node.

:::side
:::box blue Models too
Ollama, vLLM OpenAI and NIM normally download weights at start-up. Air-gapped, pre-load them into a PVC; the SUSE guide has a worked Ollama example.
:::
:::

## Charts
```yaml
spec:
  registryEndpoints:
    applicationCollection: oci://harbor.internal/charts/application-collection
    suseRegistry: oci://harbor.internal/charts/suse-ai
    nvidia: oci://harbor.internal/charts/nvidia
```
- The **NVIDIA mirror** is one aggregate repo behind all the NVIDIA aliases.

:::side
:::box yellow Images still say nvcr.io
NVIDIA images keep their `nvcr.io/...` names. Your **containerd mirror** config must redirect them, as for `registry.suse.com` and `dp.apps.rancher.io`.
:::
:::

## SAIF's own images
- `ghcr.io/suse/aif-operator`, `ghcr.io/suse/aif-ui`, `registry.suse.com/suse/kubectl` (pull-secret Job).
- Set `global.imageRegistry` and `manager.allowedRegistryHosts` in the operator chart.
- Logos are bundled, so the UI makes **no external requests**.

:::side
- **Partner catalog**: disable it (`partnerBlueprints.enabled=false`) or mirror its Git repo.
- **Private Git**: HTTPS + CA only; SSH is not part of the air-gap contract.
:::

:::short
For air-gap, mirror charts (set registryEndpoints), mirror images (containerd mirrors, no rewriting), host Git internally, and turn off or mirror the partner catalog.
:::
