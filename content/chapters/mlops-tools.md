---
title: Kubeflow, MLflow and PyTorch
summary: The MLOps and training tools in the SUSE AI Library.
sources:
  - https://www.kubeflow.org/docs/
  - https://mlflow.org/docs/latest/
  - https://pytorch.org/docs/
---
## Who does what
| Tool | Job | From |
|---|---|---|
| **Kubeflow** | notebooks, pipelines, training operators on Kubernetes | SUSE Registry |
| **MLflow** | experiment tracking, model registry | Application Collection |
| **PyTorch** | training / inference framework image | Application Collection |

:::side
```diagram
grid 160 46 26 40
node nb 0,0 "Notebook" "Kubeflow" b
node tr 1,0 "Training job" "PyTorch on GPUs" g
node ml 2,0 "MLflow" "metrics, models" y
node sv 1,1 "Serving" "vLLM OpenAI / KServe / NIM" o
edge nb -> tr
edge tr -> ml "log"
edge ml -> sv "register → deploy"
```
:::

## Typical flow
1. Explore data in a **Kubeflow notebook** with a GPU.
2. Run training as a **PyTorch** job or a Kubeflow pipeline step.
3. Log runs, metrics and the model to **MLflow**.
4. Promote the registered model and serve it.

:::side
:::box green All SUSE-built
These come from SUSE registries with SUSE images, part of the vendor-neutral SUSE AI Library. Install the Python your notebooks and training code need (`torch` helpers, `accelerate`, `mlflow` client…) from the [AppCo Python libraries](../appco-python-libraries/) to keep the same provenance.
:::
:::

:::short
Kubeflow gives notebooks and pipelines, PyTorch does the training, MLflow tracks experiments and models. All three are in SAIF's SUSE AI Library.
:::
