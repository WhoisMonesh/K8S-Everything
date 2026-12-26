# Karpenter

> **Category:** Scheduling & Autoscaling / Node Provisioning

## What It Is

**Karpenter** is an open-source, high-performance **Kubernetes node autoscaler** that watches unschedulable pods and directly provisions right-sized compute instances (on AWS, Azure, etc.) in seconds without relying on fixed Auto Scaling Groups or node groups.

## Why It Exists

Traditional `Cluster Autoscaler` scales pre-defined cloud node groups (ASGs/VMSS), which forces teams to maintain dozens of rigid instance-type groups and wait for ASG scaling + cloud provisioning hooks. Karpenter evaluates pending pods' exact CPU, memory, GPU, topology, and affinity constraints and launches the optimal mix of Spot and On-Demand instances directly via cloud APIs — then **consolidates** underutilized nodes automatically.

## Architecture

```mermaid
graph TD
    Pod["Unschedulable Pod"] -->|"Pending"| Sched["kube-scheduler"]
    Karp["Karpenter Controller"] -->|"watches Pending Pods &amp; NodePool CRs"| API["kube-apiserver"]
    Karp -->|"selects optimal instance types"| Cloud["Cloud Compute API (EC2 / Azure)"]
    Cloud -->|"launches node directly"| Node["New Worker Node"]
    Karp -->|"binds or lets scheduler bind"| Pod
    Karp -->|"drains &amp; terminates idle/underutilized nodes"| Node
```

## Key Features

- **Group-less Just-in-Time Provisioning**: Chooses from hundreds of instance types (`c6i`, `m6i`, `r7g`, GPU families) based on real pod specs.
- **Automatic Consolidation**: Replaces expensive/fragmented nodes with cheaper or smaller instances (`WhenEmptyOrUnderutilized`) and respects `PodDisruptionBudget`s.
- **Spot + On-Demand Fallback**: Prefers Spot capacity when allowed and seamlessly falls back to On-Demand during Spot capacity shortages.
- **Drift & Expiration (`expireAfter`)**: Automatically rotates nodes when AMIs, security patches, or `NodeClass` configs change.

## Code Example

```yaml
apiVersion: karpenter.sh/v1
kind: NodePool
metadata:
  name: general-compute
spec:
  template:
    spec:
      requirements:
        - key: kubernetes.io/arch
          operator: In
          values: ["amd64", "arm64"]
        - key: karpenter.sh/capacity-type
          operator: In
          values: ["spot", "on-demand"]
        - key: karpenter.k8s.aws/instance-category
          operator: In
          values: ["c", "m", "r"]
      nodeClassRef:
        group: karpenter.k8s.aws
        kind: EC2NodeClass
        name: default
      expireAfter: 720h
  limits:
    cpu: 1000
    memory: 2000Gi
  disruption:
    consolidationPolicy: WhenEmptyOrUnderutilized
    consolidateAfter: 30s
```

## Best Practices

- Keep a small **managed node group** (2–3 nodes) for critical cluster add-ons (`coredns`, Karpenter itself, metrics) using `CriticalAddonsOnly` taints, and let Karpenter manage application workloads.
- Set **`limits`** on every `NodePool` to cap unexpected autoscaling spend.
- Define **`PodDisruptionBudget`s** and `karpenter.sh/do-not-disrupt: "true"` annotations on sensitive stateful or long-running batch pods before enabling aggressive consolidation.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Pods stay `Pending` | `NodePool` requirements exclude all matching instance types or `limits` hit | Inspect Karpenter controller logs and `kubectl describe nodepool` |
| Frequent node churn | Aggressive `consolidateAfter` without `PDB`s | Increase `consolidateAfter` (e.g., `2m`–`5m`) and add `PodDisruptionBudget`s |
| Spot interruptions cause downtime | Stateful single-replica pods scheduled on Spot | Restrict stateful workloads to `on-demand` via `nodeAffinity` |

## Interview Questions

**Q: How does Karpenter differ from Cluster Autoscaler?**
A: `Cluster Autoscaler` scales **pre-configured node groups** (ASGs/VMSS) up and down, forcing you to maintain many instance-type groups. **Karpenter** inspects pending Pods directly and calls cloud APIs to provision the **exact right-sized instance type** (Spot or On-Demand) in seconds — then **consolidates** underutilized nodes automatically.

**Q: How do you protect stateful or batch jobs during Karpenter consolidation?**
A: Add **`PodDisruptionBudget`s**, set `karpenter.sh/do-not-disrupt: "true"` on non-interruptible Pods, tune `consolidateAfter`, and restrict critical/stateful workloads to `on-demand` capacity via `nodeAffinity`.

## Related Concepts

- [Cluster Autoscaler](../03-workloads/cluster-autoscaler.md)
- [FinOps & Cost Optimization](../08-cluster-operations/finops.md)
- [HPA & VPA](hpa-vpa.md)
- [In-Place Pod Resize & Pod-Level Resources](in-place-pod-resize.md)
- [Topology Spread Constraints](topology-spread.md)
