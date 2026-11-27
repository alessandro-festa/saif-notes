---
title: Settings
summary: One Settings resource holds every connection SAIF needs; the UI Settings page edits it.
sources:
  - https://github.com/SUSE/aif/tree/main/charts/aif-operator
---
## One singleton
- `Settings` (`ai-factory.suse.com/v1alpha1`), named **`settings`** in the operator namespace. Short name `aiplmset`.
- Kept on chart uninstall (`helm.sh/resource-policy: keep`).
- The **Settings** page in the SAIF UI (management cluster only) reads and writes it; **Apply** saves, **Test** checks, **Refresh** reloads.

:::side
| Spec section | Holds |
|---|---|
| `applicationCollection` | user / token / CA refs, categories |
| `suseRegistry` | user / token / CA refs |
| `nvidia` | NGC user + API key, CA |
| `registryEndpoints` | mirror URLs (air-gap) |
| `fleet` | your GitOps repo |
| `rancherCatalog` | Rancher API token for Git repos |
| `blueprintCatalogs[]` | extra blueprint Git catalogs |
| `customRepos[]` | your Helm / OCI / Git repos |
| `appCatalog.remoteUrl` | replace the bundled app catalog |
:::

## Example
```yaml
apiVersion: ai-factory.suse.com/v1alpha1
kind: Settings
metadata: { name: settings, namespace: aif-operator }
spec:
  registryEndpoints:
    applicationCollection: oci://harbor.internal/charts/application-collection
    suseRegistry: oci://harbor.internal/charts/suse-ai
  fleet:
    repoURL: https://gitea.internal/platform/aif.git
    branch: main
    username: platform
    credSecretRef: { name: git-credentials, key: token }
    caBundleSecretRef: { name: private-ca, key: ca.crt }
```

:::side
- Secrets are **referenced**, never inlined.
- `fleet.repoURL` reserves two paths: `blueprints/` and `workloads/`.
- `status` shows `lastApplied` and conditions.
:::

## The page, section by section
1. **SUSE Application Collection**, **SUSE Registry**, **NVIDIA AI Library**: endpoint, username / token Secrets, CA bundle.
2. **Fleet / GitOps**: repo, branch, credentials. Needed for the `GitOps` strategy.
3. **Blueprint Catalogs**: the default (bundled or Git), the **SUSE Partner Catalog**, your own. Catalogs declared in Helm values show a *Managed by Helm* badge.
4. **Rancher API Access**: **Authorize** creates a Rancher token, needed only for Git-backed chart repos.
5. **Custom repositories**: Helm, OCI or Git, with optional test chart.

:::side
:::box blue Tip
Set credentials once here instead of in each install: every workload's pull secrets are generated from Settings.
:::
:::

:::short
Settings is a single resource holding registries, mirrors, GitOps repo, catalogs and custom repos. Fill it once on the Settings page, press Test, and every install reuses it.
:::
