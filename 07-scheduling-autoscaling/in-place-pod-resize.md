# In-Place Pod Resource Resizing & Pod-Level Resources

> **Category:** Scheduling & Autoscaling / Resource Management (Container Resize GA v1.35; **Pod-Level Resources & In-Place Resize GA v1.38**)

## What It Is

**In-Place Pod Vertical Scaling** (`InPlacePodVerticalScaling`) allows changing a running Pod's CPU and memory `requests` and `limits` **without deleting or restarting the Pod**. As of **Kubernetes v1.38**, **Pod-Level Resources** (`spec.resources`) and Pod-level in-place resizing are also **Stable (GA)**, letting you set a single shared resource budget for an entire Pod.

## Why It Exists

Historically, Pod `.spec.containers[*].resources` was immutable. Tools like VPA (Vertical Pod Autoscaler) had to evict and recreate a Pod to apply new CPU/memory sizing — breaking stateful connections, long-running ML/batch jobs, or Java apps that take minutes to warm up. In-place resizing updates cgroups dynamically on the node while preserving Pod IP, volume state, and process uptime.

## Architecture

```mermaid
graph LR
    User["User / VPA"] -->|"kubectl patch subresource: resize"| API["kube-apiserver"]
    API -->|"updates spec.containers[*].resources"| Kubelet["kubelet on Node"]
    Kubelet -->|"checks node capacity &amp; resizePolicy"| CG["Linux cgroups (CPU / Memory)"]
    Kubelet -->|"reports status.resize / allocatedResources"| API
```

## Key Features

- **Dedicated `resize` Subresource**: Mutate container resources cleanly via `--subresource=resize` without recreating the Pod.
- **Per-Resource `resizePolicy`**: Choose `NotRequired` (live cgroup update without restart) or `RestartContainer` (e.g., for JVM `-Xmx` heap flags that only read limits on startup).
- **Scale Up & Scale Down**: Supports both increasing and decreasing CPU/memory (downward resize matured in v1.34+).
- **Capacity-Aware (`Infeasible` vs `Deferred`)**: If a node lacks free CPU/memory right now, the kubelet marks the resize `Deferred` (or `Infeasible` if it exceeds node total capacity) without killing the Pod.
- **Pod-Level Resources (`spec.resources`, GA v1.38)**: Define shared `cpu`, `memory`, and `hugepages` budgets across app + sidecar containers and resize the Pod sandbox live on Linux nodes with container runtime `UpdatePodSandboxResources` support (`containerd` / `CRI-O`).

## Pod-Level Resources Example (`spec.resources`, GA v1.38)

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: shared-budget-pod
spec:
  # Shared budget across all containers in the Pod (GA v1.38)
  resources:
    requests:
      cpu: "1"
      memory: "1Gi"
    limits:
      cpu: "2"
      memory: "2Gi"
  containers:
    - name: app
      image: nginx:1.27
    - name: sidecar-helper
      image: busybox:1.37
      command: ["sh", "-c", "sleep 3600"]
```

```bash
# Resize the entire Pod's shared resource budget in place (v1.38+)
kubectl patch pod shared-budget-pod --subresource resize --patch \
  '{"spec":{"resources":{"requests":{"cpu":"1500m","memory":"1536Mi"},"limits":{"cpu":"3","memory":"3Gi"}}}}'
```

> **v1.38 Alpha Note:** Kubernetes v1.38 also introduced experimental Alpha features for **per-pod PID limits**, **per-container `ulimits`**, and **Dynamic Pods** (opt-in behind feature gates).

## Code Example

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: resizable-app
spec:
  containers:
    - name: app
      image: nginx:1.27
      resizePolicy:
        - resourceName: cpu
          restartPolicy: NotRequired
        - resourceName: memory
          restartPolicy: RestartContainer
      resources:
        requests:
          cpu: "250m"
          memory: "256Mi"
        limits:
          cpu: "500m"
          memory: "512Mi"
```

```bash
# Live resize CPU without restarting the container
kubectl patch pod resizable-app --subresource resize --patch \
  '{"spec":{"containers":[{"name":"app","resources":{"requests":{"cpu":"500m"},"limits":{"cpu":"1"}}}]}}'

# Inspect resize status and actual allocated resources
kubectl get pod resizable-app -o jsonpath='{.status.conditions}{"\n"}{.status.containerStatuses[0].resources}{"\n"}'
```

## Best Practices

- Set `restartPolicy: NotRequired` for **CPU** (almost always safe to adjust live) and evaluate `RestartContainer` for **memory** when runtimes fix heap size at boot.
- Pair with **VPA in-place mode** (`InPlaceOrRecreate`) to eliminate eviction disruptions during right-sizing.
- Avoid shrinking memory limits below current active RSS usage (`working_set`), which can trigger an immediate OOMKill.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Resize status stays `Deferred` | Node temporarily lacks unallocated CPU/memory | Wait for capacity or migrate workload to a larger node |
| Resize status `Infeasible` | Requested resources exceed total node allocatable capacity | Lower request or recreate Pod on a bigger instance type |
| Pod QoS class rejection | Resizing changed QoS class (e.g., Guaranteed → Burstable) | Keep `requests == limits` for Guaranteed Pods when resizing |

## Related Concepts

- [HPA & VPA](hpa-vpa.md)
- [Resource Management](resource-management.md)
- [Vertical Pod Autoscaler](../03-workloads/vpa.md)
- [FinOps](../08-cluster-operations/finops.md)
