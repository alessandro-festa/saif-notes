---
title: The Release Manifest
summary: One versioned file that pins the whole SAIF stack, from RKE2 to the operator, for image-based installs.
sources:
  - https://github.com/SUSE/aif/tree/main/uc-release-manifest
---
## What it is
- `uc-release-manifest/release_manifest.yaml`, named `suse-ai-factory`, versioned with SAIF (`2.4.0` on the 2.4 line).
- Built by CI into a tiny `FROM scratch` image, **`ghcr.io/suse/aif-uc-release-manifest`**, for amd64 and arm64.
- Consumed by SUSE's **Elemental** image tooling to build a bootable node with the full stack inside.

:::side
| Tag | Meaning |
|---|---|
| `2.4.0` | exact release |
| `2.4` | latest 2.4.x from the release branch |
| `latest` | main (development) |
| `sha-…` | one commit |
:::

## What 2.4 pins
| Layer | Pinned |
|---|---|
| Core platform | `elemental/rke2/rke2-manifest:1.36.4-…` (RKE2) |
| sysext | `elemental/longhorn` (for SUSE Storage) |
| NVIDIA GPU Operator | v26.3.1, precompiled driver 595 |
| cert-manager | v1.21.0 |
| Rancher Prime | 2.15.3 |
| local-path-provisioner | 0.0.36 (demo only) |
| SUSE Storage (Longhorn) | 1.11.3 |
| aif-operator | 2.4.0 |

:::side
```diagram
grid 300 36 0 10
node m 0,0 "release_manifest.yaml" "suse-ai-factory 2.4.0" y
node a 0,1 "aif-operator" "dependsOn rancher" g
node r 0,2 "Rancher Prime" "dependsOn cert-manager" b
node s 0,3 "storage + GPU Operator" "Longhorn or local-path" n
node k 0,4 "RKE2 core platform" "Elemental image" plain
```
:::

## Notable choices
- **GPU drivers from SUSE**: `driver.repository: registry.suse.com/third-party/nvidia`, `usePrecompiled: true`, driver `595`, CDI with the NRI plugin.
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
