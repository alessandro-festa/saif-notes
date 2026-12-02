---
title: Installing SAIF
summary: Install the operator chart on the Rancher management cluster; it installs the UI extension for you.
sources:
  - https://github.com/SUSE/aif/tree/main/charts/aif-operator
  - https://documentation.suse.com/suse-ai-factory/latest/
---
## Before you start
- **SLES {{v.sles}}** nodes running **RKE2**, with **Rancher Prime** on the management cluster. The SAIF requirements call for **Rancher Prime {{v.rancher_required}}** (the {{v.notes_saif}} chart itself accepts `>= {{v.rancher_min_chart}}`; 2.5 will need `>= 2.13`).
- Rancher's CRDs present: `uiplugins.catalog.cattle.io`, `clusterrepos.catalog.cattle.io`.
- Kubernetes 1.24+ and Helm 3 or 4.
- A **SUSE AI Factory subscription**: it gives access to the Application Collection and SUSE Registry charts.
- Optional: an **NVIDIA NGC API key** for the NVIDIA library.
- SUSE recommends **separate clusters** for Rancher, SUSE Observability and AI workloads.

:::side
:::box yellow Preparation order (SUSE docs)
1. Install SLES 16
2. Install RKE2
3. Install Rancher Prime
4. GPU Operator on **downstream GPU clusters only**, not on the management cluster
5. Register the downstream cluster
6. Assign GPUs (`nvidia.com/gpu`)
7. SUSE Security, 8. SUSE Observability
:::

| Node | Minimum |
|---|---|
| Basic / control plane | 32 GB RAM, 4+ cores, 50 GB SSD |
| HA node | 64 GB+, 8–16 cores, 100 GB+ |
| Rancher HA | 3 nodes, 32 GB, 8 cores, 200 GB SSD |

Multi-node clusters need distributed storage (Longhorn or NFS).
:::

## Install the operator
```bash
helm install aif-operator oci://ghcr.io/suse/chart/aif-operator:{{v.saif}} \
  --namespace aif-operator --create-namespace \
  -f aif-values.yaml          # credentials: applicationCollection, suseRegistry, nvidia
```
- Two pods appear: **`aif-operator`** and **`aif-ui-server`**.
- From the UI instead: `local` › Apps › Repositories › add OCI repo `oci://ghcr.io/suse/chart/aif-operator`, then install it.
- Keep secrets out of plain values files: SUSE suggests helm-secrets / SOPS or the External Secrets Operator.
- Images: `ghcr.io/suse/aif-operator`, `ghcr.io/suse/aif-ui`.
- The chart can create the credential Secrets from `credentials.*` values, or you add them later on the **Settings** page.

:::side
```diagram
grid 175 50 30 40
node h 0,0 "helm install" "aif-operator chart" plain
node op 1,0 "aif-operator" "starts" y
node ext 1,1 "InstallAIExtension" "CR, enabled by default" p
node ui 0,2 "aif-ui chart" "Helm install" b
node cr 1,2 "ClusterRepo" "→ UI service" plain
node pl 2,2 "UIPlugin" "extension loaded" g
edge h -> op
edge op -> ext
edge ext -> ui
edge ext -> cr
edge ext -> pl
```
:::

## The extension installs itself
- The chart creates an **`InstallAIExtension`** resource (`aiExtension.enabled=true`).
- Its controller Helm-installs the **aif-ui** chart, creates a URL-based **ClusterRepo** pointing at the UI Service, and installs the extension, which creates the Rancher **UIPlugin**.
- Reload Rancher: a **SUSE AI Factory** entry appears in the top-level menu.

:::side
**Other ways to get the UI**

- `standalone=true`: install the extension yourself from Rancher's **Extensions** page.
- Extension catalog image `ghcr.io/suse/aif-ui:<version>`.
:::

## The full-stack way: the release manifest
- SAIF also publishes a **release manifest** image, `oci://ghcr.io/suse/aif-uc-release-manifest:{{v.saif}}`. **`elemental3 customize`** turns it into one RAW, ISO or qcow2 image with SLES, RKE2, cert-manager, Rancher Prime, storage, GPU Operator and aif-operator.
- The image has a read-only root (`/var` persists) and an embedded MetalLB for the API VIP.
- See [Release Manifest](../release-manifest/) for what {{v.saif|minor}} pins.

:::side
:::box blue Two paths
**Existing Rancher** → `helm install aif-operator`.
**Fresh node / cluster** → boot an Elemental image built from the release manifest.
:::
:::

## Upgrading
- Upgrade the **operator before the UI**: the UI discovers repos by labels the operator sets.
- Going to 2.5: Rancher ≥ 2.13, `helm upgrade --reset-then-reuse-values`, upgrade operator and UI together, then **rotate credentials**.
- With an HTTPS proxy, `NO_PROXY` must include the Service CIDR (2.5).

:::short
`helm install` the aif-operator on Rancher's management cluster; it installs and registers the aif-ui extension through an InstallAIExtension resource. Add registry credentials, and SAIF appears in Rancher's menu.
:::
