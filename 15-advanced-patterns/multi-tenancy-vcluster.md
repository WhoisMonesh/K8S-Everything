# Multi-Tenancy & Virtual Clusters (vCluster, HNC, Capsule)

> **Category:** Advanced Patterns / Platform Architecture

## What It Is

**Kubernetes Multi-Tenancy** isolates teams, customers, or environments sharing cluster infrastructure — ranging from **soft multi-tenancy** (Namespaces + RBAC + **Capsule** / **HNC**) to **hard multi-tenancy** using **virtual control planes** like **vCluster** that run isolated Kubernetes API servers inside host namespaces.

## Why It Exists

Spinning up a separate EKS/GKE/bare-metal cluster per developer or PR preview is slow and expensive. Yet standard Kubernetes `Namespace`s share a single cluster-wide CRD registry, `PriorityClass` space, and `kube-apiserver` — meaning one team cannot safely install conflicting CRDs or hold cluster-admin permissions inside a shared namespace. Virtual clusters give each tenant their own control plane while sharing worker nodes underneath.

## Architecture

```mermaid
graph TD
    TenantA["Tenant A (kubectl -> vCluster A)"] -->|"own API server + CRDs"| VCA["vCluster A Pod (Host NS: team-a)"]
    TenantB["Tenant B (kubectl -> vCluster B)"] -->|"own API server + CRDs"| VCB["vCluster B Pod (Host NS: team-b)"]
    VCA -->|"syncer schedules Pods"| Host["Shared Host Cluster Nodes &amp; CNI"]
    VCB -->|"syncer schedules Pods"| Host
```

## Multi-Tenancy Models

| Approach | Isolation Level | Own CRDs / K8s Version? | Overhead |
|----------|----------------|--------------------------|----------|
| **Namespaces + RBAC + NetPol** | Soft | No (shared control plane) | Minimal |
| **Capsule / HNC** | Soft–Medium (tenant-grouped namespaces & quotas) | No | Low |
| **vCluster (Virtual Cluster)** | Strong control-plane isolation | Yes (independent API server & CRDs) | Low–Medium (1 pod per tenant control plane) |
| **Dedicated Physical Clusters** | Hard (separate nodes + control plane + network) | Yes | High |

## Code Example

```yaml
# vCluster Helm values enabling isolated control plane + Pod Security
controlPlane:
  distro:
    k8s:
      enabled: true
policies:
  podSecurityStandard: restricted
  resourceQuota:
    enabled: true
    quota:
      requests.cpu: "16"
      requests.memory: 32Gi
  networkPolicy:
    enabled: true
```

```bash
# Create an isolated virtual cluster inside namespace team-a
vcluster create dev-team-a -n team-a -f vcluster-values.yaml

# Connect kubectl directly to the virtual cluster
vcluster connect dev-team-a -n team-a
kubectl get nodes
```

## Best Practices

- Enforce **`NetworkPolicy`**, **`ResourceQuota`**, and **`LimitRange`** on every tenant namespace (both in host and synced virtual clusters) to prevent noisy-neighbor exhaustion.
- Combine **vCluster** with **User Namespaces (`hostUsers: false`)** or **gVisor / Kata (`RuntimeClass`)** when running untrusted external tenant code.
- Keep **observability and ingress controllers** shared at the host level where possible to reduce per-tenant infrastructure overhead.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Tenant installs CRD that breaks another team | Shared host control plane without vCluster | Move tenants needing custom CRDs into `vCluster` instances |
| Virtual cluster Ingress does not get external IP | Ingress syncing disabled between vCluster and host | Enable `sync.toHost.ingresses.enabled: true` in vCluster config |
| Tenant Pods can reach host cluster metadata/services | Missing default-deny egress `NetworkPolicy` | Apply tenant isolation `NetworkPolicy` blocking host control-plane and cloud IMDS (`169.254.169.254`) |

## Interview Questions

**Q: When should you choose `vCluster` over plain Kubernetes Namespaces?**
A: When tenants need **independent CRDs, different Kubernetes minor versions, or namespace-scoped cluster-admin semantics** without paying the cost and operational overhead of dedicated physical clusters and control planes.

**Q: Does `vCluster` replace `NetworkPolicy` or sandboxed runtimes for untrusted code?**
A: No — tenant Pods still execute on the **shared host cluster nodes and kernel**. Always pair `vCluster` with tenant `NetworkPolicy`, `ResourceQuota`, **User Namespaces (`hostUsers: false`, GA v1.36)**, or **gVisor / Kata / Firecracker** (`RuntimeClass`) for hostile/untrusted workloads.

## Related Concepts

- [Namespaces](../01-core-concepts/namespaces.md)
- [RBAC](../06-security/rbac.md)
- [Sandboxed Runtimes](sandbox-runtimes.md)
- [User Namespaces & Structured Auth](../06-security/structured-auth-user-namespaces.md)
- [Network Policies](../04-networking/network-policies.md)
