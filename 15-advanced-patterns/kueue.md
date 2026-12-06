# Kueue (Kubernetes-Native Job Queueing)

> **Category:** Advanced Patterns / Batch & AI-ML Scheduling

## What It Is

**Kueue** is a Kubernetes-native **job queueing and resource quota controller** that decides *when* batch, HPC, and AI/ML workloads (Jobs, RayJobs, PyTorchJobs, JobSets) should be admitted to run based on cluster capacity, priorities, and fair-sharing across teams.

## Why It Exists

The default `kube-scheduler` operates pod-by-pod, which causes serious problems for batch and distributed AI training:
- Partial pod admission can **deadlock** gang-scheduled jobs (e.g., 3 out of 4 GPU workers start while the 4th waits forever, wasting 3 expensive GPUs).
- Standard `ResourceQuota` rejects jobs immediately instead of **queueing** them until capacity frees up.

Kueue holds jobs `suspended` until full quota and capacity are available, supporting fair sharing, borrowing, and preemption.

## Architecture

```mermaid
graph TD
    Sub["Team submits Job / RayJob"] -->|"starts suspended"| LQ["LocalQueue (Namespace)"]
    LQ -->|"routes to"| CQ["ClusterQueue (Shared Quota &amp; Flavors)"]
    CQ -->|"checks Cohort / Fair Sharing &amp; capacity"| Admit{"Quota Available?"}
    Admit -->|"Yes"| Run["Unsuspends Job -> kube-scheduler places Pods"]
    Admit -->|"No"| Wait["Stays queued (or borrows / preempts lower priority)"]
```

## Key Features

- **All-or-Nothing Admission**: Prevents partial-job GPU deadlocks by admitting workloads only when all required resources fit.
- **Multi-Tenancy & Borrowing (`Cohort`)**: Teams can share unused GPU/CPU quota across cohorts and reclaim capacity via preemption when high-priority work arrives.
- **Multi-Framework Support**: Integrates natively with `batch/v1 Job`, `JobSet`, `Kubeflow` (`PyTorchJob`, `TFJob`), `KubeRay` (`RayJob`, `RayCluster`), and plain Pods.
- **Resource Flavors**: Maps logical quotas to distinct hardware tiers (e.g., `a100-on-demand` vs `l4-spot`).

## Code Example

```yaml
apiVersion: kueue.x-k8s.io/v1beta1
kind: ClusterQueue
metadata:
  name: ml-cluster-queue
spec:
  namespaceSelector: {}
  cohort: ml-cohort
  resourceGroups:
    - coveredResources: ["cpu", "memory", "nvidia.com/gpu"]
      flavors:
        - name: default-gpu
          resources:
            - name: "cpu"
              nominalQuota: "64"
            - name: "memory"
              nominalQuota: "256Gi"
            - name: "nvidia.com/gpu"
              nominalQuota: "8"
---
apiVersion: kueue.x-k8s.io/v1beta1
kind: LocalQueue
metadata:
  name: team-a-queue
  namespace: team-a
spec:
  clusterQueue: ml-cluster-queue
```

```bash
# Install Kueue
kubectl apply --server-side -f https://github.com/kubernetes-sigs/kueue/releases/latest/download/manifests.yaml

# Inspect queued vs admitted workloads
kubectl get clusterqueues
kubectl get workloads -A
```

## Best Practices

- Enable **`manageJobsWithoutQueueName: false`** initially so existing system/CI jobs are not unexpectedly suspended without a `kueue.x-k8s.io/queue-name` label.
- Pair Kueue with **Karpenter** or Cluster Autoscaler (`ProvisioningRequest`) so queued jobs trigger scale-up before unsuspending.
- Use **`WorkloadPriorityClass`** + `preemption.withinClusterQueue` so urgent inference or training runs can preempt low-priority backfill jobs cleanly.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Job remains `Suspended` indefinitely | No matching `LocalQueue` or `ClusterQueue` quota too small | Inspect `kubectl describe workload -n <ns>` `Status.Conditions` |
| Pods admit without GPU availability | `ClusterQueue` `nominalQuota` exceeds actual cluster capacity | Align `ClusterQueue` quotas with real node pools or integrate `ProvisioningRequest` |
| Partial Ray/PyTorch workers start | Kueue integration disabled for that CRD | Verify `integrations.frameworks` in Kueue controller config |

## Related Concepts

- [Dynamic Resource Allocation (DRA)](../07-scheduling-autoscaling/dynamic-resource-allocation.md)
- [Resource Quotas](../07-scheduling-autoscaling/resource-quotas.md)
- [Priority Classes](../07-scheduling-autoscaling/priority-classes.md)
- [Jobs](../03-workloads/jobs.md)
