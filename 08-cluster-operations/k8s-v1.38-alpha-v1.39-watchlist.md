# Kubernetes v1.38 Alpha & v1.39 Readiness Watchlist

> **Category:** Cluster Operations / Forward-Looking Roadmap (as of Dec 2026)

## What It Is

A concise operator guide tracking **high-impact Alpha features introduced in Kubernetes v1.38** (opt-in behind feature gates) and **upcoming breaking changes scheduled for Kubernetes v1.39+** so platform teams can test early and avoid upgrade surprises.

## Why It Exists

Waiting until features hit GA or break in a release cycle leaves platform teams scrambling. Tracking experimental APIs (`Dynamic Pods`, `EvictionRequest`, `SecurityProfileOCI`, `DRAPreemption`) and deferred removals (kubelet `cgroupDriver` fallback) lets you validate runtime compatibility, security policies, and automation months in advance.

## Roadmap Snapshot

```mermaid
flowchart LR
    A["v1.38 Alpha (Dec 2026)<br/>Opt-in testing"] --> B["v1.39 (Est. Apr 2027)<br/>Beta graduations &amp; removals"]
    A --> C["Dynamic Pods &amp; EvictionRequest"]
    A --> D["SecurityProfileOCI &amp; Webhook Auth"]
    A --> E["Per-Pod PID &amp; Per-Container ulimits"]
    B --> F["cgroupDriver fallback removal"]
    B --> G["Further nftables &amp; DRA maturity"]
```

## v1.38 Notable Alpha Features

| Feature / API | Problem Solved | Operational Impact |
|---------------|----------------|--------------------|
| **Dynamic Pods** | Relaxes strict Pod immutability for highly dynamic runtime topologies (e.g., AI agent sandboxes, dynamic helpers) | Watch closely — changes assumptions in policy engines & controllers that assume immutable Pod specs |
| **`EvictionRequest` API** | Splits Pod eviction into explicit *request* and *execution* phases | Allows custom drain controllers & operators to checkpoint/flush state before termination |
| **Per-Pod PID Limits** | Lets individual Pods declare a PID budget (beyond node-wide `podPidsLimit`) | Protects shared nodes from runaway forks without over-constraining normal workloads |
| **Per-Container `ulimits`** | Native Pod spec control over OS `ulimit` values (`nofile`, `core`, `nproc`) | Removes need for privileged init scripts or custom runtime wrappers |
| **`SecurityProfileOCI`** | Distributes seccomp/security profiles as digest-pinned **OCI artifacts** | Eliminates baking profile JSON files into every worker node OS image |
| **API Server Auth to Admission Webhooks** | Lets `kube-apiserver` authenticate itself directly when calling mutating/validating webhooks | Strengthens webhook trust boundaries and prevents unauthorized callers from spoofing API server requests |
| **Network-Isolated Pods** | Experimental stronger Pod-level network isolation primitives | Complements `NetworkPolicy` for sensitive/multi-tenant workloads |
| **`DRAPreemption`** | Enables higher-priority Pods to preempt lower-priority `ResourceClaim` device allocations | Critical for fair GPU scheduling on saturated AI clusters |

## v1.39+ Breaking Change Watchlist

### 1. Kubelet `cgroupDriver` Fallback Removal (Deferred from v1.38 → v1.39)
In v1.38, removing kubelet's fallback for `cgroupDriver` was deferred to **v1.39**. Before upgrading past v1.38, verify every node's container runtime reports `cgroupDriver` via CRI `RuntimeConfig`:

```bash
# Check kubelet cgroup driver and containerd SystemdCgroup setting on a Linux node
kubectl get --raw /api/v1/nodes/<node-name>/proxy/configz | jq '.kubeletconfig.cgroupDriver'
sudo crictl info | jq '.config.systemdCgroup // .runtimeHandlers'
```

### 2. Deprecated Features Heading Toward Removal
- **`kube-proxy` `ipvs` mode** (deprecated in v1.35) — plan migration to **`nftables`** (GA v1.33+; localhost NodePorts userspace proxy Beta in v1.38) or eBPF kube-proxy replacement (Cilium).
- **`service.spec.externalIPs`** (deprecated in v1.36) — replace with `LoadBalancer` Services or Gateway API.
- **`kuberc` `v1alpha1` / `v1beta1`** (deprecated in v1.38) — upgrade all files to `kubectl.config.k8s.io/v1` and use `command:` instead of `name:`.
- **Legacy `metrics.k8s.io/v1beta1` consumers** — switch monitoring scripts and tools to `metrics.k8s.io/v1` (GA v1.37).

### 3. Removed Feature Gate Hygiene
v1.38 purged ~30 long-GA feature gates. Never leave graduated gates pinned in `kubeadm`, `kubelet`, or static pod manifests after they hit GA — audit your cluster configs before every minor upgrade:

```bash
grep -rn "feature-gates" /etc/kubernetes/ /var/lib/kubelet/config.yaml 2>/dev/null
```

## Best Practices

- **Never enable Alpha features on production clusters** — they have no backward-compatibility or upgrade guarantees and can change schema between minors.
- Test Alpha gates in ephemeral **`kind`** clusters matching the target minor version.
- Track active KEPs in the [Kubernetes Enhancements repo](https://github.com/kubernetes/enhancements) before committing platform designs.

## Related Concepts

- [Kubernetes Versions & Lifecycle](../kubernetes-versions.md)
- [Cluster Upgrade Playbook](cluster-upgrade-playbook.md)
- [StorageVersionMigration](storage-version-migration.md)
- [OCI Image Volumes](../05-storage/oci-image-volumes.md)
- [In-Place Pod Resize & Pod-Level Resources](../07-scheduling-autoscaling/in-place-pod-resize.md)
