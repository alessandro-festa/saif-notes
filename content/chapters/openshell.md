---
title: NVIDIA OpenShell
summary: A sandboxed, policy-controlled runtime for autonomous AI agents.
sources:
  - https://github.com/NVIDIA/OpenShell
  - https://docs.nvidia.com/openshell/about/overview
  - https://www.suse.com/blog/suse-ai-factory-with-nvidia-is-now-generally-available/
---
## Why agents need a shell
- Coding and ops agents **run commands, read files, call APIs**. Giving them your machine or cluster is risky.
- **OpenShell** (open source, Apache 2.0) runs each agent in a **sandbox** and checks every outbound action against a **policy**.

:::side
```diagram
grid 160 46 26 40
node g 1,0 "Gateway" "lifecycle + policies" n
node s1 0,1 "Sandbox" "agent A" g
node s2 2,1 "Sandbox" "agent B" g
node sv 1,2 "Supervisor" "checks each request" y
node api 1,3 "APIs / models" "allowed only" plain
edge g -> s1
edge g -> s2
edge s1 -> sv
edge sv -> api
```
:::

## Three parts
| Part | Job |
|---|---|
| **Gateway** | creates sandboxes, holds policies and credentials |
| **Supervisor** | per sandbox: inspects HTTP, GraphQL, MCP calls against policy |
| **Sandbox** | the agent's isolated environment (seccomp, Landlock, network namespaces) |

- Runs on Docker, Podman or **Kubernetes** (Helm), with GPU passthrough.
- Network rules change live; filesystem rules need the sandbox recreated.

:::side
:::box green Policy, not trust
Policies are YAML. They can allow *reads* and block *writes* on the same API. **Credentials are injected at the gateway**, so the agent never sees real keys. Decisions are logged for audit.
:::
:::

## In SAIF with NVIDIA
- Named in the launch of **SUSE AI Factory with NVIDIA** as its secure agent runtime. How it is packaged inside SAIF is not publicly documented yet.
- **NemoClaw** (also named at launch) builds on OpenShell with K3s; NVIDIA calls it an early preview.
- Pairs with local models: a sandbox can reach a model served inside the cluster (vLLM, NIM) instead of a public API, keeping data on-prem.

:::short
OpenShell runs AI agents in sandboxes behind a gateway and a supervisor that enforce YAML policies and hide credentials. SAIF with NVIDIA includes it for running agents safely on your own infrastructure.
:::
