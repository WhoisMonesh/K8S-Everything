# Workload-Aware & Gang Scheduling (`Workload` / `PodGroup`)

> **Category:** Scheduling & Autoscaling / Batch & AI/ML (`scheduling.k8s.io/v1beta1`, Beta in Kubernetes v1.37)

## What It Is

**Workload-Aware Scheduling** introduces native **gang scheduling** into `kube-scheduler` via the **`Workload`** (policy template) and **`PodGroup`** (runtime group) APIs in `scheduling.k8s.io/v1beta1`, enabling groups of tightly coupled Pods (such as distributed AI/ML training jobs) to be scheduled **all-or-nothing**.

## Why It Exists

Standard `kube-scheduler` schedules one Pod at a time. For distributed training (PyTorch DDP, Ray, MPI) or multi-shard batch jobs, partial placement causes **resource deadlocks**: Job A holds 4 GPUs waiting for 4 more while Job B holds the other 4 GPUs waiting for Job A's GPUs. Historically, teams relied on external schedulers (Volcano, YuniKorn) or queueing layers ([Kueue](../15-advanced-patterns/kueue.md)). Native `Workload` and `PodGroup` resources bring atomic scheduling, workload-aware preemption, and queueing directly into core Kubernetes.

## Architecture

```mermaid
graph TD
    Ctrl["Workload Controller (JobSet / LeaderWorkerSet / Operator)"] -->|"defines template"| WL["Workload (scheduling.k8s.io/v1beta1)"]
    Ctrl -->|"creates runtime instance"| PG["PodGroup (minCount: 4)"]
    PG -->|"referenced by"| P1["Pod 1"]
    PG -->|"referenced by"| P2["Pod 2"]
    PG -->|"referenced by"| P3["Pod 3"]
    PG -->|"referenced by"| P4["Pod 4"]
    Sched["kube-scheduler (GenericWorkload)"] -->|"evaluates collective fit &amp; preemption"| PG
    Sched -->|"binds all when at least minCount fit"| Nodes["GPU / Compute Nodes"]
```

## Key Features

- **`Workload` Template Policy (`scheduling.k8s.io/v1beta1`)**: Static reusable template describing `podGroupTemplates`, `schedulingPolicy`, and `disruptionMode`.
- **`PodGroup` Runtime Unit (`scheduling.k8s.io/v1beta1`)**: Instantiated per job/run; enforces `gang.minCount` so Pods only bind when the cluster can satisfy the minimum group size.
- **Workload-Aware Preemption & Queueing (Beta v1.37)**: Prevents deadlocks and livelocks between competing multi-Pod workloads of different priorities.
- **`CompositePodGroup` (Alpha v1.37, KEP-6012)**: Extends flat `PodGroup` semantics to **hierarchical trees** (e.g., superslices containing multiple worker/parameter-server sub-groups).
- **Topology-Aware Enhancements (Beta v1.38)**: Further improves coordinated placement across rack/NVLink/zone topology domains.

## Code Example

> Requires Kubernetes **v1.37+** with the `GenericWorkload` feature gate and `--runtime-config=scheduling.k8s.io/v1beta1=true`. (In v1.36, experimental `v1alpha2` manifests were used — purge them before upgrading to v1.37.)

```yaml
apiVersion: scheduling.k8s.io/v1beta1
kind: Workload
metadata:
  name: ml-training-workload
  namespace: ai-jobs
spec:
  podGroupTemplates:
    - name: worker-group-template
      schedulingPolicy:
        gang:
          minCount: 4
      disruptionMode:
        single: {}
---
apiVersion: scheduling.k8s.io/v1beta1
kind: PodGroup
metadata:
  name: ml-training-run-001
  namespace: ai-jobs
  labels:
    app.kubernetes.io/name: ml-training
spec:
  workloadRef:
    workloadName: ml-training-workload
    templateName: worker-group-template
  schedulingPolicy:
    gang:
      minCount: 4
  disruptionMode:
    single: {}
  priorityClassName: high-priority-batch
```

```bash
# Inspect active PodGroups and Workloads
kubectl get workloads,podgroups -n ai-jobs

# Check scheduling events on a waiting PodGroup
kubectl describe podgroup ml-training-run-001 -n ai-jobs
```

## Native `PodGroup` vs Kueue vs Volcano

| Capability | Native `Workload` / `PodGroup` (v1.37+) | Kueue | Volcano |
|------------|-----------------------------------------|-------|---------|
| Runs inside `kube-scheduler` | ✅ Native core API | Uses admission gating over scheduler | Alternative scheduler plugin |
| Multi-tenant fair-share quotas | Basic priority/queueing | ✅ Full ClusterQueue / Cohort / borrowing | ✅ Queues & DRF |
| Gang scheduling (`minCount`) | ✅ Built-in | ✅ Via workload admission | ✅ Built-in |
| Hierarchical topologies | Alpha (`CompositePodGroup`) | Supported via TopologyAwareScheduling | Limited |
| Recommended pattern | Core atomic scheduling primitive | Combine with Kueue for quotas & borrowing | Legacy/HPC clusters |

## Best Practices

- **Purge legacy `v1alpha2` objects** before upgrading from v1.36 to v1.37+ to avoid schema validation errors.
- Set `minCount` to the **minimum quorum required to make progress** (not always 100% if your framework tolerates elastic workers).
- Pair with **[Dynamic Resource Allocation (DRA)](dynamic-resource-allocation.md)** for GPU topology and partitionable accelerators.
- Layer **[Kueue](../15-advanced-patterns/kueue.md)** on top when you need multi-tenant quota borrowing, cohorts, and budget preemption across teams.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `no matches for kind "PodGroup"` | `scheduling.k8s.io/v1beta1` runtime config or `GenericWorkload` gate disabled | Enable `--runtime-config=scheduling.k8s.io/v1beta1=true` and `GenericWorkload` on v1.37+ |
| All Pods in group stay `Pending` | Cluster free capacity < `minCount` Pods simultaneously | Verify node pool capacity/autoscaler scale-up or reduce `minCount` |
| Validation error after v1.37 upgrade | Stale `scheduling.k8s.io/v1alpha2` manifests | Delete old `v1alpha2` resources and re-apply as `v1beta1` |

## Related Concepts

- [Scheduling Overview](scheduling.md)
- [Priority Classes](priority-classes.md)
- [Dynamic Resource Allocation (DRA)](dynamic-resource-allocation.md)
- [Kueue](../15-advanced-patterns/kueue.md)
- [AI/ML Workloads](../15-advanced-patterns/ai-ml-workloads.md)
