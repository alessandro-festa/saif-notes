---
title: Custom Resources
summary: The five SAIF resource kinds in ai-factory.suse.com/v1alpha1, at a glance.
sources:
  - https://github.com/SUSE/aif/tree/main/charts/aif-operator/crds
---
## The five kinds
| Kind | Scope | Short | Purpose |
|---|---|---|---|
| `Settings` | namespaced (singleton) | `aiplmset` | registries, mirrors, GitOps, catalogs |
| `AIWorkload` | namespaced | `aiwl` | one installed app or blueprint |
| `Blueprint` | cluster | `bp` | one version of a set of charts |
| `BlueprintCatalog` | cluster | `bpcatalog` | branding + membership for the UI |
| `InstallAIExtension` | cluster | `aifext` | installs the aif-ui extension |

:::side
```diagram
grid 165 46 26 40
node s 0,0 "Settings" "connections" y
node cat 2,0 "BlueprintCatalog" "groups" p
node bp 1,1 "Blueprint" "components" p
node wl 1,2 "AIWorkload" "install" g
node ext 0,2 "InstallAIExtension" "UI" b
edge cat -> bp "lists" dash
edge bp -> wl "source"
edge s -> wl "credentials" dash
```
:::

## Who reconciles what
- **AIWorkload controller**: renders charts, writes HelmOps or Git commits, delivers pull secrets, tracks status.
- **Settings controller**: ClusterRepos, auth secrets, catalog Git repos.
- **InstallAIExtension controller**: Helm-installs aif-ui and registers the extension.
- **Blueprint / BlueprintCatalog**: data only, read by the UI and the AIWorkload controller.

:::side
```bash
kubectl get aiwl -A
kubectl get bp
kubectl get bpcatalog
kubectl -n aif-operator get aiplmset settings -o yaml
```
:::

## Labels worth knowing
- `ai-factory.suse.com/managed-repo: "true"`: a ClusterRepo owned by SAIF.
- `ai-factory.suse.com/nvidia-team-repo`, `…/custom-repo`: what kind of repo.
- `ai-factory.suse.com/blueprint-name`, `…/blueprint-version`: on each Blueprint.
- `ai-factory.suse.com/source: bundled`: shipped with the operator.

:::short
Settings configures, Blueprints describe, AIWorkloads deploy, BlueprintCatalogs group, InstallAIExtension brings the UI. All live in ai-factory.suse.com/v1alpha1.
:::
