# Argo Workflows

> **Category:** CI/CD & GitOps / Workflow & DAG Orchestration

## What It Is

**Argo Workflows** is a CNCF-graduated, Kubernetes-native workflow engine where **every step in a workflow runs as a container inside a Pod**. Using the `Workflow`, `WorkflowTemplate`, and `CronWorkflow` CRDs, teams orchestrate multi-step **DAGs (Directed Acyclic Graphs)**, parallel fan-out jobs, CI/CD pipelines, ETL jobs, and ML training workflows cleanly on Kubernetes.

## Why It Exists

Native Kubernetes `Job` and `CronJob` objects only run isolated single-template Pods—they have no built-in support for:
- Step dependencies (`build` -> parallel `test-a` & `test-b` -> `deploy`)
- Passing artifacts (files, models, datasets) cleanly via S3/GCS between steps
- Parameterized reusable pipelines (`WorkflowTemplate` / `ClusterWorkflowTemplate`)

## Architecture

```mermaid
flowchart LR
    Sub["User / Event / CronWorkflow"] --> WF["Workflow CR"]
    WF --> Ctrl["Argo Workflow Controller"]
    Ctrl -->|Step A| PodA["Pod: Prepare Dataset"]
    PodA -->|writes artifact| S3["Object Storage (S3 / MinIO)"]
    Ctrl -->|"Step B &amp; C parallel DAG"| PodB["Pod: Shard 0 Train"]
    Ctrl -->|parallel DAG| PodC["Pod: Shard 1 Train"]
    S3 --> PodB
    S3 --> PodC
    PodB --> PodD["Pod: Evaluate &amp; Register"]
    PodC --> PodD
```

## DAG Workflow Example

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  generateName: data-pipeline-
  namespace: workflows
spec:
  entrypoint: ml-dag
  arguments:
    parameters:
      - name: dataset-date
        value: "2026-12-07"
  templates:
    - name: ml-dag
      dag:
        tasks:
          - name: extract
            template: run-step
            arguments:
              parameters:
                - name: msg
                  value: "extracting {{workflow.parameters.dataset-date}}"
          - name: train-a
            depends: "extract"
            template: run-step
            arguments:
              parameters:
                - name: msg
                  value: "training model A"
          - name: train-b
            depends: "extract"
            template: run-step
            arguments:
              parameters:
                - name: msg
                  value: "training model B"
          - name: evaluate
            depends: "train-a && train-b"
            template: run-step
            arguments:
              parameters:
                - name: msg
                  value: "evaluating models"

    - name: run-step
      inputs:
        parameters:
          - name: msg
      container:
        image: alpine:3.20
        command: ["sh", "-c"]
        args: ["echo {{inputs.parameters.msg}}"]
```

## Argo Workflows vs Tekton

| Aspect | Argo Workflows | Tekton |
|--------|----------------|--------|
| **Design Focus** | General-purpose **DAGs**, ML pipelines, ETL, CI/CD | Dedicated **CI/CD pipeline** building blocks (`Task`, `Pipeline`) |
| **Parallelism & Fan-Out** | Built-in `withItems`, `withParam` dynamic fan-out + DAG `depends` expressions | Static `Pipeline` task graph + Matrix parameters |
| **Artifacts** | Native first-class S3/GCS/Artifactory/OCI artifact passing | `Workspaces` via PVCs across Tasks in a Pod/node |
| **Scheduling / Cron** | Native `CronWorkflow` + Argo Events | Requires Kubernetes CronJob or Tekton Triggers |

## Essential CLI Commands

```bash
# Submit and watch a workflow with logs
argo submit -n workflows my-workflow.yaml --watch

# List recent workflow runs and inspect failures
argo list -n workflows
argo logs -n workflows @latest

# Resubmit a failed workflow starting from failed nodes only
argo retry -n workflows <workflow-name>
```

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| `Workflow` Pod fails immediately with RBAC error | Workflow `serviceAccountName` lacks permissions for Pod/status `emissary` executor | Bind a least-privilege Role for `workflowtaskresults` (or `default` RBAC recommended by Argo chart) |
| Thousands of finished Pods cluttering `kube-apiserver` / `etcd` | Missing pod garbage collection or workflow TTL | Set `podGC.strategy: OnWorkflowCompletion` and `ttlStrategy.secondsAfterCompletion` |
| Artifact upload fails across steps | S3/MinIO endpoint credentials or bucket missing | Verify `artifactRepository` ConfigMap and secret keys in the `argo` namespace |

## Best Practices

1. **Always configure `podGC` and `ttlStrategy`** (plus database archiving if long history is needed) to protect `etcd`.
2. **Reuse `WorkflowTemplate`s** instead of copying huge YAML files across repositories.
3. **Use the `emissary` executor** (default in modern Argo) so workflows work seamlessly on `containerd`/`CRI-O` without Docker socket access.

## Interview Questions

**Q: When should you choose Argo Workflows over a Kubernetes `Job`?**
A: When a batch task requires sequential or DAG multi-step dependencies, dynamic fan-out across input lists, retries at individual step granularity, or built-in artifact passing between containers.

**Q: How do you keep large Argo Workflow clusters from overwhelming `etcd`?**
A: Enable `podGC` (`OnPodSuccess` or `OnWorkflowCompletion`), set `ttlStrategy` expiration, and offload completed workflow specs into Argo's PostgreSQL/MySQL persistence archive.

## Related Resources

- [Tekton Pipelines](tekton.md)
- [Argo CD](argo-cd.md)
- [Jobs](../03-workloads/jobs.md)
- [Kueue Job Queueing](../15-advanced-patterns/kueue.md)
- [AI/ML & GPU Workloads](../15-advanced-patterns/ai-ml-workloads.md)