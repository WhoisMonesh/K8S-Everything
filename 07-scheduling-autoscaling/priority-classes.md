# Priority Classes (Scheduling Reference)

> **Category:** Scheduling
> See also: [Priority Classes in Workloads](../03-workloads/priority-classes.md)

This is the same concept covered in detail in [../03-workloads/priority-classes.md](../03-workloads/priority-classes.md).

A **PriorityClass** assigns a **priority** to a Pod. Higher-priority Pods can be scheduled first and can **evict (preempt)** lower-priority Pods if the cluster is full.

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: high-priority
value: 1000000
globalDefault: false
description: "Critical workloads"
preemptionPolicy: PreemptLowerPriority   # or Never
```

## Quick Reference

| Topic | Detail |
|-------|--------|
| `value` | Higher = scheduled first + can preempt |
| `preemptionPolicy` | `PreemptLowerPriority` (default) \| `Never` |
| Built-in | `system-cluster-critical` (`2000000000`), `system-node-critical` (`2000001000`) |
| Preemption | High-priority Pod evicts the lowest-priority Pod on the best-fit Node |
| Used by | HPA / VPA / Cluster Autoscaler / **`PodGroup` (`v1.37+`)** to ensure critical workloads get capacity |

## Non-Preempting PriorityClass (Queue Ordering)

Use `preemptionPolicy: Never` for batch/AI jobs so high-priority jobs **skip to the front of the scheduling queue** without evicting already-running work:

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: batch-high-no-preempt
value: 500000
globalDefault: false
preemptionPolicy: Never
description: "High queue priority without interrupting running jobs"
```

## Troubleshooting & Interview Q&A

| Issue | Cause | Fix |
|-------|-------|-----|
| Pod rejected with `no PriorityClass with name ... was found` | Referenced `priorityClassName` missing | Create the `PriorityClass` before deploying Pods |
| Low-priority Pods repeatedly evicted | High-priority workload lacks `PodDisruptionBudget` protection awareness or cluster capacity is saturated | Check `kubectl get events --field-selector reason=Preempted` and scale node pools |

**Q: Does `preemptionPolicy: Never` still prioritize scheduling?**
A: Yes — the scheduler still pops higher-`value` Pods first from the queue, it simply will not evict running lower-priority Pods to make room.

## Related Concepts

- [Priority Classes (Full Guide)](../03-workloads/priority-classes.md)
- [Workload-Aware Scheduling (`Workload` / `PodGroup`)](workload-aware-scheduling.md)
- [Scheduling Overview](scheduling.md)
- [Kueue](../15-advanced-patterns/kueue.md)