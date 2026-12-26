# Kubernetes Versions & Release Lifecycle

> **Category:** Reference / Version Management (Current through **v1.38**, Dec 2026)

## What It Is

Kubernetes follows a strict release cycle with a well-defined **component version skew policy**, three minor releases per year, and predictable support windows. This reference covers version history, v1.35–v1.38 highlights and breaking changes, compatibility matrices, upgrade paths, and API deprecation rules.

## Release Cycle

```mermaid
graph LR
    subgraph Active["Active release window (3-4 minors overlap)"]
        A["v1.35<br/>Dec 2025"] --> B["v1.36<br/>Apr 2026"] --> C["v1.37<br/>Aug 2026"] --> D["v1.38<br/>Dec 2026"]
    end
    O["v1.0<br/>Jul 2015"] -->|"~14-week minor releases"| A
    style A fill:#e8f0fe
    style B fill:#e8f0fe
    style C fill:#e8f0fe
    style D fill:#c8e6c9
```

A new minor release lands roughly every 14–16 weeks (**three minor releases per year**). Each minor receives roughly **14 months of total support** (12 months of active patch support plus 2 months of maintenance mode) before reaching End of Life (EOL).

### Release Cadence

| Milestone | Frequency | Description |
|-----------|-----------|-------------|
| Minor Release (`x.y.0`) | Every ~14–16 weeks (3/year) | New features, API graduations, deprecations |
| Patch Release (`x.y.z`) | Monthly / as needed | Bug fixes, security patches |
| Enhancements Freeze | ~8 weeks before release | KEPs must be opted in and approved |
| Code Freeze | ~3–4 weeks before release | Only critical bug fixes allowed |
| Release | Cycle end (Apr / Aug / Dec) | GA version published |
| Maintenance Mode | Months 12–14 | Critical fixes & CVEs only |
| EOL (End of Life) | ~14 months after release | No more patches |

## Version History (v1.0 → v1.38)

> The initial production release, **v1.0**, shipped **21 July 2015**. Dates below follow the project's official release history.

### Major Milestones

| Version | Released | Release Theme / Notable Highlights |
|---------|----------|------------------------------------|
| v1.0 | Jul 2015 | Initial production **GA** release — Pods, Services, ReplicationController, Deployments, `kubectl` |
| v1.1 | Nov 2015 | `PetSet` (→ StatefulSet), Namespaces GA, network isolation |
| v1.2 | Mar 2016 | Scalability — cluster size raised to **5,000 nodes** |
| v1.3 | Jul 2016 | **Container Runtime Interface (CRI)**; rkt integration |
| v1.4 | Sep 2016 | `kubectl apply` (strategic merge); `Deployment` rollout GA; Helm 1.0 |
| v1.5 | Jan 2017 | **kubeadm** beta; Secrets encryption (alpha); RuntimeClassName (alpha) |
| v1.6 | Apr 2017 | **RBAC** GA; NetworkPolicy GA |
| v1.7 | Jun 2017 | **apps/v1 GA** — Deployment, ReplicaSet, StatefulSet, DaemonSet |
| v1.8 | Sep 2017 | TLS Bootstrap; cloud-provider out-of-tree (alpha); `kubectl --dry-run=server` |
| v1.9 | Dec 2017 | PriorityClass; PVC/PV lifecycle features |
| v1.10 | Mar 2018 | **kubeadm HA** (alpha); TLS **certificate rotation** (alpha); NodeLease API |
| v1.11 | Jun 2018 | IPv4/IPv6 dual-stack (alpha); CoreDNS promoted as default DNS addon |
| v1.12 | Jul 2018 | Windows containers GA (Windows Server); kubelet credential providers |
| v1.13 | Jan 2019 | **Local PersistentVolumes** GA; `kubectl` kustomize built-in |
| v1.14 | Mar 2019 | Windows Server containers **GA** as worker nodes; scheduler extensibility |
| v1.15 | Jul 2019 | **CustomResourceDefinitions** GA; `kubectl` plugin manager (`krew`) |
| v1.16 | Sep 2019 | **Server-side apply** (alpha); CRDs `apiextensions.k8s.io/v1` GA |
| v1.17 | Dec 2019 | Default container image (`k8s.gcr.io` namespace); CSI Windows |
| v1.18 | Mar 2020 | Server-side apply **beta**; `kubectl debug` (ephemeral containers) beta |
| v1.19 | Aug 2020 | **Ingress** GA (`networking.k8s.io/v1`); Windows CSI |
| v1.20 | Dec 2020 | Node **cgroup v2** support; dockershim deprecation announced |
| v1.21 | Apr 2021 | `CronJob` beta; PodSecurityPolicy deprecation announced |
| v1.22 | Aug 2021 | **Server-side apply** GA; `extensions/v1beta1` & `networking.k8s.io/v1beta1` Ingress removed |
| v1.23 | Dec 2021 | Dual-stack IPv4/IPv6 GA; HPA v2beta2 |
| v1.24 | May 2022 | **Dockershim removed** — containerd/CRI-O only (`cri-dockerd` external shim) |
| v1.25 | Aug 2022 | **PodSecurityPolicy removed**; **Pod Security Admission** GA; `batch/v1beta1` CronJob removed |
| v1.26 | Dec 2022 | `autoscaling/v2` GA; `registry.k8s.io` transition begins |
| v1.27 | Apr 2023 | `registry.k8s.io` default; SeccompDefault GA; Windows cgroup v2 GA |
| v1.28 | Aug 2023 | Supported kubelet skew widened to **n-3**; native sidecars (alpha); Non-graceful node shutdown GA |
| v1.29 | Dec 2023 | Native sidecars (beta); `ReadWriteOncePod` PVC mode GA |
| v1.30 | Apr 2024 | **ValidatingAdmissionPolicy** (CEL) GA; Structured AuthN/AuthZ beta; `registry.k8s.io` default |
| v1.31 | Aug 2024 | `nftables` kube-proxy (beta); OCI Image Volumes (alpha); `kubectl` `kuberc` alpha beginnings |
| v1.32 | Dec 2024 | `PodLifecycleSleepAction` GA; **MutatingAdmissionPolicy** (alpha); DRA structured params beta |
| v1.33 | Apr 2025 | **Octarine** — **Native Sidecar Containers** GA; `kube-proxy` **`nftables`** mode GA; In-place Pod Resize beta |
| v1.34 | Aug 2025 | **Of Wind & Will** — **Dynamic Resource Allocation (DRA)** `resource.k8s.io/v1` GA; **`VolumeAttributesClass`** GA; downward in-place Pod resize |
| v1.35 | Dec 2025 | **Timbernetes** — **In-Place Pod Resource Resizing** GA; native gang scheduling (alpha); **cgroup v1 removed**; `kube-proxy` **IPVS deprecated** |
| v1.36 | Apr 2026 | **Haru** — **User Namespaces** (`hostUsers: false`) GA; **MutatingAdmissionPolicy** (CEL) GA; **OCI Image Volumes** GA; `service.spec.externalIPs` deprecated; `gitRepo` volume removed |
| v1.37 | Aug 2026 | **Garhwal** (67 enhancements: 16 GA, 23 Beta, 27 Alpha, 1 removal) — **`metrics.k8s.io/v1`** GA; **Pod Certificates & ClusterTrustBundle** (`certificates.k8s.io/v1`) GA; **`StorageVersionMigration`** (`storagemigration.k8s.io/v1`) GA; **HPA Scale to Zero** (Beta, default enabled); `Workload` & `PodGroup` (`scheduling.k8s.io/v1beta1`) Beta; `CompositePodGroup` (Alpha); Pod-level Checkpoint/Restore (Alpha); `KubeletInUserNamespace` Beta |
| v1.38 | Dec 2026 | **The Lotus of the Heart** (69 enhancements: 12 GA, 28 Beta, 29 Alpha) — **Pod-Level Resources (`spec.resources`) & In-Place Resize** GA; **`kuberc`** (`kubectl.config.k8s.io/v1`) GA; **WebSockets for `kubectl` streaming** GA; **DRA** partitionable devices, consumable capacity & binding conditions GA; Workload-Aware Scheduling core (Beta); `AtomicWriteVolumeUserFields` (Beta); Dynamic Pods, `EvictionRequest` API, `SecurityProfileOCI`, per-pod PID limits & per-container `ulimits` (Alpha); ~30 old GA feature gates purged |

> ℹ️ See the official [Kubernetes release history](https://github.com/kubernetes/sig-release/tree/master/releases) and [release notes](https://kubernetes.io/docs/setup/release/notes/) for exact patch dates and KEP details.

---

## Recent Releases Deep Dive (v1.36 → v1.38)

### Kubernetes v1.38 — *"The Lotus of the Heart"* (December 16, 2026)

- **69 enhancements**: 12 Stable (GA), 28 Beta, 29 Alpha.
- **Stable (GA)**:
  - **Pod-Level Resources (`spec.resources`) & In-Place Resize**: Define a shared CPU, memory, and hugepages budget for an entire Pod (shared by app + sidecars) and resize in place without restarting on Linux nodes supporting `UpdatePodSandboxResources`. See [In-Place Pod Resource Resizing](07-scheduling-autoscaling/in-place-pod-resize.md).
  - **`kuberc` (`kubectl.config.k8s.io/v1`)**: Dedicated user preferences file (`~/.kube/kuberc`) for `defaults`, `aliases`, and `credentialPluginPolicy` separate from `kubeconfig`. See [kuberc Cheat Sheet](cheat-sheets/kuberc.md).
  - **WebSockets for `kubectl` Streaming**: Standardized WebSockets are now the stable default for `exec`, `attach`, `cp`, and `port-forward` (with automatic SPDY fallback).
  - **DRA Graduations**: Partitionable devices (e.g., GPU slicing), consumable capacity, and device binding conditions reach GA. See [Dynamic Resource Allocation](07-scheduling-autoscaling/dynamic-resource-allocation.md).
  - **Stricter IP and CIDR Validation**: Tightened control-plane validation to prevent ambiguous or malformed IP/CIDR configurations.
- **Notable Beta**:
  - **Workload-Aware Scheduling core** improvements (topology-aware placement and coordinated scheduling).
  - **`AtomicWriteVolumeUserFields`**: File owner (UID) configuration fields for ConfigMap, Secret, DownwardAPI, and projected volumes enabled by default.
  - **`kube-proxy` `nftables` localhost NodePorts userspace proxy** (KEP-6032) closes a major parity gap with `iptables`.
  - **Control-plane scalability**: Streaming informer lists and etcd/API server memory optimizations.
- **Notable Alpha**:
  - **Dynamic Pods**, **`EvictionRequest` API**, **per-pod PID limits**, **per-container `ulimits`**, **`SecurityProfileOCI`** (seccomp/security profiles fetched from digest-pinned OCI registries), **API server authentication to admission webhooks**, **Network-Isolated Pods**, and **`DRAPreemption`**.
- **Removals & Breaking Changes**:
  - `KUBECTL_REMOTE_COMMAND_WEBSOCKETS` and `KUBECTL_PORT_FORWARD_WEBSOCKETS` opt-out environment variables removed.
  - `kuberc` `v1alpha1` / `v1beta1` deprecated; legacy alias field `name` dropped in favor of `command` under `kubectl.config.k8s.io/v1`.
  - **~30 long-GA feature gates removed** from kubelet/kubeadm/control-plane binaries — leaving them in `--feature-gates` causes an `unrecognized feature gate` startup crash.
  - *Deferred:* Removal of kubelet `cgroupDriver` fallback was deferred to **v1.39**, though confirming your CRI reports `RuntimeConfig` is strongly recommended now.

### Kubernetes v1.37 — *"Garhwal"* (August 26, 2026)

- **67 enhancements**: 16 Stable (GA), 23 Beta, 27 Alpha, 1 deprecation/removal.
- **Stable (GA)**:
  - **`metrics.k8s.io/v1`**: Core resource metrics API powering `kubectl top` and HPA graduates from `v1beta1` after ~9 years.
  - **Pod Certificates & `ClusterTrustBundle`** (`certificates.k8s.io/v1`): Short-lived X.509 workload identity certificates mounted via `podCertificate` projected volumes without manual CSR approval. See [Pod Certificates](06-security/pod-certificates.md).
  - **`StorageVersionMigration`** (`storagemigration.k8s.io/v1`): Built-in control-plane migration for CRD schema versions and KMS encryption-at-rest key rotation. See [StorageVersionMigration](08-cluster-operations/storage-version-migration.md).
  - **DRA Device Status**: Stable `ResourceClaim` device status handling (e.g., secondary network interface metadata) and standardized attributes.
- **Notable Beta**:
  - **HPA Scale to Zero (`HPAScaleToZero`)**: Enabled by default; allows `minReplicas: 0` with Object/External metrics and adds the `ScaledToZero` status condition. See [HPA](03-workloads/hpa.md).
  - **`Workload` & `PodGroup` (`scheduling.k8s.io/v1beta1`)**: Native gang scheduling, workload-aware preemption, and PodGroup queueing (`GenericWorkload`). See [Workload-Aware Scheduling](07-scheduling-autoscaling/workload-aware-scheduling.md).
  - **`KubeletInUserNamespace`** (rootless kubelet) moves to Beta.
  - **`etcd` RangeStream** optimization reduces memory spikes during large list reads.
- **Notable Alpha**:
  - **`CompositePodGroup`** (KEP-6012) for hierarchical multi-level gang scheduling topologies (e.g., JobSet, LeaderWorkerSet).
  - **Pod-Level Checkpoint/Restore** for snapshotting memory/process state.
- **Deprecations & Security Hardening**:
  - Static pods can no longer improperly reference Secrets or ConfigMaps.
  - Legacy `scheduling.k8s.io/v1alpha2` manifests must be removed before moving to `v1beta1`.

### Kubernetes v1.36 — *"Haru"* (April 2026)

- **Stable (GA)**: **OCI Image Volumes** (`volumes[].image`), **MutatingAdmissionPolicy** (CEL), **User Namespaces in Pods** (`hostUsers: false`), **DRA** node allocatable resources & hardware taints.
- **Deprecations & Removals**: **`service.spec.externalIPs` deprecated** (security/MITM risk); legacy **`gitRepo` volume driver removed**. *(Ecosystem note: `ingress-nginx` stewardship transition/retirement also took effect in 2026 — migrate to [Gateway API](04-networking/gateway-api.md) or actively maintained controllers.)*

### Kubernetes v1.35 — *"Timbernetes"* (December 2025)

- **Stable (GA)**: **In-Place Pod Resource Resizing** (`InPlacePodVerticalScaling`), native Pod Certificates scaffolding.
- **Deprecations & Removals**: **cgroup v1 support completely removed** (nodes must run cgroup v2 or kubelet fails to start); **`kube-proxy` `ipvs` mode formally deprecated** in favor of `nftables` or eBPF.

---

## Official Version Skew Policy

Kubernetes strictly enforces **which component versions may coexist** during upgrades and steady-state operation. Always upgrade the control plane (`kube-apiserver`) **first**, never nodes before the API server.

### Component Compatibility Matrix

| Component | Allowed Skew Relative to `kube-apiserver` | Example when `kube-apiserver` is `v1.38` |
|-----------|-------------------------------------------|------------------------------------------|
| `kube-apiserver` (HA) | Within **1 minor version** of oldest/newest instance | `v1.38` and `v1.37` |
| `kube-controller-manager` | Must **not be newer**; up to **1 minor older** | `v1.38` or `v1.37` |
| `kube-scheduler` | Must **not be newer**; up to **1 minor older** | `v1.38` or `v1.37` |
| `cloud-controller-manager` | Must **not be newer**; up to **1 minor older** | `v1.38` or `v1.37` |
| `kubelet` | Must **not be newer**; up to **3 minors older** | `v1.38`, `v1.37`, `v1.36`, or `v1.35` |
| `kube-proxy` | Must **not be newer**; up to **3 minors older** (and within ±3 of `kubelet`) | `v1.38`, `v1.37`, `v1.36`, or `v1.35` |
| `kubectl` | **±1 minor version** (client may be 1 newer or 1 older) | `v1.39`, `v1.38`, or `v1.37` |

| Component A | Component B | Supported? |
|-------------|-------------|------------|
| `kube-apiserver` v1.38 | `kubelet` v1.35 | ✅ Yes (within 3 minors older) |
| `kube-apiserver` v1.38 | `kubelet` v1.34 | ❌ No (4 minors older) |
| `kube-apiserver` v1.37 | `kubelet` v1.38 | ❌ No (kubelet newer than apiserver) |
| `kube-controller-manager` v1.37 | `kube-apiserver` v1.38 | ✅ Yes (1 minor older) |
| `kube-controller-manager` v1.38 | `kube-apiserver` v1.37 | ❌ No (controller-manager newer than apiserver) |
| `kubectl` v1.38 | `kube-apiserver` v1.37 | ✅ Yes (±1 minor version) |

> ⚠️ In HA clusters with mixed `kube-apiserver` versions during a rolling upgrade (e.g., `v1.38` + `v1.37`), `kubelet`, `kube-proxy`, and controllers must still respect the **oldest** active API server (so `v1.38` kubelet is not supported until every API server is at `v1.38`).

## Official Support Windows

| Release | Codename | Release Date | Maintenance Mode | End of Life (EOL) | Status (as of Dec 2026) |
|---------|----------|--------------|------------------|-------------------|-------------------------|
| **v1.38** | The Lotus of the Heart | Dec 2026 | Dec 2027 | **Feb 2028** | Active |
| **v1.37** | Garhwal | Aug 2026 | Aug 2027 | **Oct 2027** | Active |
| **v1.36** | Haru | Apr 2026 | Apr 2027 | **Jun 2027** | Active |
| **v1.35** | Timbernetes | Dec 2025 | Dec 2026 | **Feb 2027** | Maintenance |
| v1.34 | Of Wind & Will | Aug 2025 | Aug 2026 | Oct 2026 | EOL |
| v1.33 | Octarine | Apr 2025 | Apr 2026 | Jun 2026 | EOL |
| v1.32 | Penelope | Dec 2024 | Dec 2025 | Feb 2026 | EOL |
| v1.31 | Elli | Aug 2024 | Aug 2025 | Oct 2025 | EOL |

## Upgrade Paths

### In-Place Upgrades (`kubeadm`: v1.37 → v1.38)

```bash
# 1. Control plane node: upgrade kubeadm, plan, and apply
sudo apt-get update && sudo apt-get install -y kubeadm='1.38.0-*'
sudo kubeadm upgrade plan
sudo kubeadm upgrade apply v1.38.0

# 2. Drain and upgrade kubelet/kubectl on control plane, then uncordon
kubectl drain <control-plane-node> --ignore-daemonsets
sudo apt-get install -y kubelet='1.38.0-*' kubectl='1.38.0-*'
sudo systemctl daemon-reload && sudo systemctl restart kubelet
kubectl uncordon <control-plane-node>

# 3. Worker nodes (one minor at a time; never skip minors)
sudo apt-get update && sudo apt-get install -y kubeadm='1.38.0-*'
sudo kubeadm upgrade node
kubectl drain <worker-node> --ignore-daemonsets --delete-emptydir-data
sudo apt-get install -y kubelet='1.38.0-*' kubectl='1.38.0-*'
sudo systemctl daemon-reload && sudo systemctl restart kubelet
kubectl uncordon <worker-node>
```

### Multi-Minor Upgrade Path Example

| From Version | To Version | Steps Required | Notes |
|--------------|------------|----------------|-------|
| v1.37 → v1.38 | One step | Single minor upgrade | Audit removed GA feature gates & `kuberc` `v1` |
| v1.36 → v1.38 | Two steps | `v1.36 → v1.37 → v1.38` | Remove `v1alpha2` Workload/PodGroup manifests before `v1.37` |
| v1.35 → v1.38 | Three steps | `v1.35 → v1.36 → v1.37 → v1.38` | Replace `gitRepo` volumes & `service.spec.externalIPs` |
| v1.34 → v1.38 | Four steps | `v1.34 → v1.35 → v1.36 → v1.37 → v1.38` | Verify **cgroup v2** before `v1.35`! |

## Managed Service Version Lag

| Platform | Typical Delay from Upstream | SLA | Notes |
|----------|-----------------------------|-----|-------|
| **EKS** | ~6–8 weeks | 99.95% | Standard (14 mo) + Extended Support (paid, up to +12 mo) |
| **GKE (Regular)** | ~4–6 weeks | 99.95% | Rapid channel tracks upstream closely; Stable lags further |
| **GKE Autopilot** | ~8–10 weeks | 99.95% | Managed node pools & kernel upgrades included |
| **AKS** | ~4–8 weeks | 99.95% | Long Term Support (LTS) available on selected minors |
| **k3s** | ~1–2 weeks | No SLA | Lightweight CNCF-certified distribution |

> Always verify the exact currently offered minor versions in your cloud provider's release calendar, as regional rollouts vary.

## API Deprecation & Graduation Tracking

Kubernetes deprecates APIs over a multi-release cycle:

1. **Announced** — Deprecation notice in release notes
2. **Deprecated** — API warning headers & metrics (`apiserver_requested_deprecated_apis`)
3. **Removed** — API endpoint returns `404`

### Key API Migrations & Graduations

| Old / Pre-GA API | Current API | Status / Milestone |
|------------------|-------------|--------------------|
| `extensions/v1beta1` Ingress | `networking.k8s.io/v1` | Removed in v1.22 ✅ |
| `apps/v1beta1` Deployment | `apps/v1` | Removed in v1.16 ✅ |
| `batch/v1beta1` CronJob | `batch/v1` | Removed in v1.25 ✅ |
| `policy/v1beta1` PodSecurityPolicy | Pod Security Admission (PSA) | Removed in v1.25 ✅ |
| `apiextensions.k8s.io/v1beta1` CRD | `apiextensions.k8s.io/v1` | Removed in v1.22 ✅ |
| `metrics.k8s.io/v1beta1` Pod/NodeMetrics | `metrics.k8s.io/v1` | **GA in v1.37** ✅ |
| `storagemigration.k8s.io/v1alpha1` | `storagemigration.k8s.io/v1` | **GA in v1.37** ✅ |
| `certificates.k8s.io/v1beta1` PodCert / TrustBundle | `certificates.k8s.io/v1` | **GA in v1.37** ✅ |
| `scheduling.k8s.io/v1alpha2` Workload/PodGroup | `scheduling.k8s.io/v1beta1` | **Beta in v1.37** (purge `v1alpha2`) |
| `kubectl.config.k8s.io/v1alpha1` / `v1beta1` | `kubectl.config.k8s.io/v1` (`kuberc`) | **GA in v1.38** (legacy deprecated) |
| `service.spec.externalIPs` | LoadBalancer / Gateway API | **Deprecated in v1.36** |
| `gitRepo` volume source | Init container / OCI Image Volume | **Removed in v1.36** |

### Checking API Versions & Deprecations

```bash
# List available API versions and resources
kubectl api-versions
kubectl api-resources

# Check API server metrics for deprecated API calls
kubectl get --raw /metrics | grep apiserver_requested_deprecated_apis

# Scan manifests/charts before upgrading with pluto or kubent
pluto detect-files -d ./manifests/ --target-versions k8s=v1.38.0
kubent --target-version v1.38.0
```

## Container Runtime Compatibility

| Kubernetes Version | containerd | Docker (dockershim) | CRI-O | cgroup Requirement |
|--------------------|------------|---------------------|-------|--------------------|
| **v1.38** | containerd 2.0+ (1.7 legacy) | ❌ Removed | 1.33+ | **cgroup v2 only** |
| **v1.37** | containerd 2.0+ (1.7 legacy) | ❌ Removed | 1.32+ | **cgroup v2 only** |
| **v1.36** | containerd 2.0+ | ❌ Removed | 1.32+ | **cgroup v2 only** |
| **v1.35** | containerd 1.7, 2.0 | ❌ Removed | 1.31+ | **cgroup v2 only** (v1 removed) |
| v1.34 | containerd 1.7, 2.0 | ❌ Removed | 1.30+ | cgroup v2 recommended |
| v1.33 | containerd 1.7, 2.0 | ❌ Removed | 1.29+ | cgroup v2 recommended |
| v1.32 | containerd 1.7, 2.0 | ❌ Removed | 1.29+ | cgroup v2 recommended |
| v1.31 | containerd 1.6, 1.7 | ❌ Removed | 1.27+ | cgroup v1/v2 |
| v1.24 | containerd 1.6 | ❌ Removed | 1.24 | cgroup v1/v2 |

> Both `containerd` and `CRI-O` follow independent release/EOL calendars; verify your OS kernel (e.g., Linux 5.13+ for `kube-proxy` `nftables` mode) and CRI `UpdatePodSandboxResources` support for pod-level in-place resizing.

## `kubectl` Version Compatibility

`kubectl` is officially supported within **±1 minor version** of `kube-apiserver`. Note that the `--short` flag was removed in `kubectl` v1.28+.

```bash
# Check client and server versions
kubectl version

# Example compatible output:
# Client Version: v1.38.0
# Server Version: v1.37.2  ← ✅ Compatible (±1 minor)
#
# Client Version: v1.38.0
# Server Version: v1.35.4  ← ❌ Outside official skew window
```

---

## Related Resources

- [Kubernetes Release History](https://github.com/kubernetes/sig-release/tree/master/releases)
- [Version Skew Policy](https://kubernetes.io/releases/version-skew-policy/)
- [API Deprecation Guide](https://kubernetes.io/docs/reference/using-api/deprecation-guide/)
- [Cluster Upgrade Playbook](08-cluster-operations/cluster-upgrade-playbook.md)
- [StorageVersionMigration](08-cluster-operations/storage-version-migration.md)
- [kuberc Cheat Sheet](cheat-sheets/kuberc.md)
