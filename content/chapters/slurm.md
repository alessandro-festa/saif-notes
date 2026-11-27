---
title: Slurm on Kubernetes
summary: The Slurm Operator and Slurm Bridge bring HPC-style batch scheduling to SAIF clusters.
sources:
  - https://slurm.schedmd.com/
  - https://github.com/SlinkyProject
---
## Why Slurm here
- Many AI and HPC teams already submit jobs with **Slurm** (`sbatch`, `srun`).
- The SUSE AI Library has two charts so those habits work on Kubernetes GPU clusters.

:::side
| Chart | Idea |
|---|---|
| **Slurm Operator** | runs a Slurm cluster (controller, workers) **as pods** |
| **Slurm Bridge** | lets Slurm **schedule Kubernetes pods** as jobs |
:::

## Two models
- **Slurm in Kubernetes** (Operator): users keep `sbatch`; Slurm worker pods own the GPUs.
- **Slurm drives Kubernetes** (Bridge): Slurm decides, Kubernetes runs; batch and services share one cluster.

:::side
```diagram
grid 165 46 26 40
node u 0,0 "Researcher" "sbatch" b
node s 1,0 "Slurm controller" "pod" y
node w 2,0 "Slurm workers" "GPU pods" g
node k 1,1 "Kubernetes" "RKE2" plain
edge u -> s
edge s -> w
edge k -> w "hosts" dash
```
:::

:::short
Slurm Operator runs Slurm as pods and Slurm Bridge lets Slurm schedule Kubernetes work, so HPC-style teams can use SAIF GPU clusters with familiar tools.
:::
