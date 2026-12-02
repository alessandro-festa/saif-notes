---
title: The Release Manifest
summary: One versioned file that pins the whole SAIF stack, from RKE2 to the operator, for image-based installs.
sources:
  - https://github.com/SUSE/aif/tree/main/uc-release-manifest
---
## What it is
- `uc-release-manifest/release_manifest.yaml`, named `suse-ai-factory`, versioned with SAIF (`{{v.saif}}` on the {{v.saif|minor}} line).
- Built by CI into a tiny `FROM scratch` image, **`ghcr.io/suse/aif-uc-release-manifest`**, for amd64 and arm64.
- Consumed by SUSE's **Elemental** image tooling to build a bootable node with the full stack inside.

:::side
| Tag | Meaning |
|---|---|
| `{{v.saif}}` | exact release |
| `{{v.saif|minor}}` | latest {{v.saif|minor}}.x from the release branch |
| `latest` | main (development) |
| `sha-…` | one commit |
:::

## What {{v.saif|minor}} pins
| Layer | Pinned |
|---|---|
| Core platform | `elemental/rke2/rke2-manifest:{{v.rke2}}-…` (RKE2) |
| sysext | `elemental/longhorn` (for SUSE Storage) |
| NVIDIA GPU Operator | {{v.gpu_operator}}, precompiled driver {{v.gpu_driver}} |
| cert-manager | {{v.cert_manager}} |
| Rancher Prime | {{v.rancher_manifest}} |
| local-path-provisioner | {{v.local_path}} (demo only) |
| SUSE Storage (Longhorn) | {{v.suse_storage}} |
| aif-operator | {{v.saif}} |

:::side
```diagram
grid 300 36 0 10
node m 0,0 "release_manifest.yaml" "suse-ai-factory {{v.saif}}" y
node a 0,1 "aif-operator" "dependsOn rancher" g
node r 0,2 "Rancher Prime" "dependsOn cert-manager" b
node s 0,3 "storage + GPU Operator" "Longhorn or local-path" n
node k 0,4 "RKE2 core platform" "Elemental image" plain
```
:::

## Notable choices
- **GPU drivers from SUSE**: `driver.repository: registry.suse.com/third-party/nvidia`, `usePrecompiled: true`, driver `{{v.gpu_driver}}`, CDI with the NRI plugin.
- **Rancher** with `systemDefaultRegistry: registry.rancher.com` and one replica.
- **Storage**: SUSE Storage needs `open-iscsi`, delivered as a **systemd sysext**. Never combine it with local-path.

:::side
:::box blue Who uses it
The community Terraform project *suse-ai-factory-cloud-providers* builds its node images from this manifest (`aif_release ≥ 2.1`), on AWS, evroc, Exoscale, OCI and Vultr.
:::
:::

:::short
The release manifest is SAIF's bill of materials: RKE2, cert-manager, Rancher Prime, storage, GPU Operator and aif-operator, pinned per release and shipped as an OCI image for image-based installs.
:::
