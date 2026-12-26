# Multi-Cluster Fleet Management (`Karmada`, `OCM`, `Liqo`, `Submariner`, `ClusterClass`)

> **Category:** Service Mesh & Multi-Cluster / Fleet Operations

## What It Is

Beyond single-mesh federation ([Multi-Cluster Service Mesh](multicluster.md)), production fleets rely on control-plane orchestration tools — **`Karmada`**, **Open Cluster Management (`OCM`)**, **`Liqo`**, **`Submariner`**, and **Cluster API `ClusterClass`** — to provision clusters consistently, schedule workloads across regions, and interconnect Pod networks.

## Why It Exists

Managing 10–500 clusters individually causes configuration drift, manual disaster-recovery failover, and brittle VPN peering. Each tool solves a distinct layer:
- **Cluster lifecycle templating** → Cluster API `ClusterClass`
- **Multi-cluster workload scheduling & failover** → `Karmada` or `OCM`
- **Cross-cluster Pod/Service networking** → `Submariner` or `Cilium ClusterMesh`
- **Seamless capacity offloading (virtual nodes)** → `Liqo`

## Architecture

```mermaid
graph TD
    Admin["Platform Team"] --> Hub["Management / Hub Cluster"]
    Hub --> CAPI["Cluster API + ClusterClass<br/>(Provisions clusters)"]
    Hub --> Fleet["Karmada / OCM<br/>(Propagates workloads &amp; policies)"]
    CAPI --> C1["Cluster A (us-east)"]
    CAPI --> C2["Cluster B (eu-west)"]
    Fleet --> C1
    Fleet --> C2
    C1 <-->|"Submariner / Cilium ClusterMesh<br/>(L3/L4 tunnel)"| C2
```

## Tool Comparison

| Tool | Primary Problem | Model | Best For |
|------|-----------------|-------|----------|
| **`Karmada`** | Multi-cluster scheduling & DR failover | Standard K8s API + `PropagationPolicy` | App teams wanting unchanged YAML placed across clusters with weights/failover |
| **`OCM` (Open Cluster Management)** | Hub-spoke fleet governance & add-ons | `ManagedCluster` + `Placement` + `ManifestWork` | Large enterprise fleets needing RBAC-scoped add-ons & compliance policy propagation |
| **`Submariner`** | Cross-cluster Pod & Service connectivity | Encrypted WireGuard/IPsec L3 gateways + Lighthouse DNS | Connecting heterogeneous CNIs across clouds/on-prem without a full service mesh |
| **`Liqo`** | Dynamic resource peering & offloading | Creates virtual nodes representing remote clusters | Bursting batch/stateless workloads into peer clusters with minimal rewiring |
| **`ClusterClass` (CAPI)** | Reusable cluster blueprints | Single declarative template CRD | Operating many identical EKS/Bare-metal/vSphere clusters from Git |

## Code Example: `Karmada` `PropagationPolicy`

```yaml
apiVersion: policy.karmada.io/v1alpha1
kind: PropagationPolicy
metadata:
  name: web-weighted-spread
  namespace: production
spec:
  resourceSelectors:
    - apiVersion: apps/v1
      kind: Deployment
      name: web-frontend
  placement:
    clusterAffinity:
      clusterNames:
        - us-east-1
        - eu-west-1
    replicaScheduling:
      replicaDivisionPreference: Weighted
      replicaSchedulingType: Divided
      weightPreference:
        staticWeightList:
          - targetCluster:
              clusterNames: [us-east-1]
            weight: 2
          - targetCluster:
              clusterNames: [eu-west-1]
            weight: 1
```

## Best Practices

- **Keep management/hub clusters strictly isolated** from application workloads and back them up aggressively.
- **Avoid overlapping Pod/Service CIDRs** before installing `Submariner` or `Cilium ClusterMesh` (use Globalnet only as a fallback when CIDRs already collide).
- Pair **`ClusterClass`** with GitOps ([Argo CD](../11-ci-cd-gitops/argo-cd.md) / [Flux Operator](../11-ci-cd-gitops/kargo-flux-operator-keptn.md)) so every new cluster boots with identical CNI, security policies, and observability agents.
- Test regional failover **regularly** — DNS TTLs and stateful database replication determine real RTO, not just `PropagationPolicy`.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Cross-cluster routing fails immediately | Overlapping Pod/Service CIDRs | Re-allocate non-overlapping CIDRs or enable Submariner Globalnet |
| Workloads stuck unscheduled in Karmada | No member cluster matches `clusterAffinity` or taints | Check `kubectl get clusters` on Karmada control plane and taint tolerations |
| `ClusterClass` edit rolls every cluster at once | Unbounded topology template update | Stage changes with cluster labels/topology versions and canary clusters |

## Related Concepts

- [Multi-Cluster Federation](multicluster.md)
- [Cluster API](../08-cluster-operations/cluster-api.md)
- [Cilium](../04-networking/cilium.md)
- [Backup & Disaster Recovery](../08-cluster-operations/backup-disaster-recovery.md)
