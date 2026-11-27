---
title: SUSE Security
summary: Zero-trust container security (NeuVector) for AI workloads: scanning, runtime protection and network segmentation.
sources:
  - https://open-docs.neuvector.com/
---
## What it does
- **Vulnerability scanning** of images and running containers, with admission rules.
- **Runtime protection**: learns normal process and file behaviour, blocks the rest.
- **Network segmentation**: layer-7 firewall between pods, learned then enforced.
- **Compliance** reports (CIS and others).

:::side
```diagram
grid 165 46 26 40
node r 0,0 "Registry" "scan images" plain
node a 1,0 "Admission" "block risky" y
node p 2,0 "Running pods" "runtime rules" g
node n 1,1 "SUSE Security" "NeuVector" b
edge r -> a
edge a -> p
edge n -> a
edge n -> p
```
:::

## Why for AI
- Model servers and RAG apps often pull **large third-party images**: scan before they run.
- RAG data and model weights are sensitive: **segment** who can talk to the vector DB and the model server.
- Agents act on their own: runtime rules catch unexpected processes or connections.

:::side
:::box green With OpenShell
OpenShell controls what an **agent** may do inside its sandbox; SUSE Security controls what the **containers** may do on the network and host. Two layers.
:::
:::

:::short
SUSE Security (NeuVector) scans images, guards containers at runtime and segments pod traffic, which protects model servers, vector databases and agents.
:::
