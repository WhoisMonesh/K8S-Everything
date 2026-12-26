# Dynamic Resource Allocation (DRA)

> **Category:** Scheduling & Autoscaling / Hardware Acceleration (`resource.k8s.io/v1`, GA v1.34; expanded in v1.36–v1.38)

## What It Is

**Dynamic Resource Allocation (DRA)** (`resource.k8s.io/v1`) is the modern Kubernetes API for requesting, configuring, and sharing specialized hardware devices (such as GPUs, FPGAs, DPUs, and custom NICs) across Pods using structured parameters.

## Why It Exists

Legacy Kubernetes **Device Plugins** only expose simple integer counters (`nvidia.com/gpu: 1`). They cannot express device attributes (VRAM size, NVLink topology, MIG slice profiles), share a single device cleanly across containers with custom driver parameters, or let the scheduler evaluate rich hardware capabilities natively. DRA replaces opaque extended resources with declarative `DeviceClass`, `ResourceClaim`, and `ResourceSlice` objects.

## Architecture

```mermaid
graph TD
    Driver["DRA Node Driver (DaemonSet)"] -->|"publishes available hardware"| RS["ResourceSlice"]
    Admin["Platform Admin"] -->|"defines"| DC["DeviceClass"]
    Dev["App Team"] -->|"requests via Pod"| RCT["ResourceClaim / ResourceClaimTemplate"]
    Sched["kube-scheduler"] -->|"matches ResourceSlice + CEL filter"| Pod["Scheduled Pod"]
    Kubelet["kubelet + CDI"] -->|"prepares &amp; mounts device"| Pod
```

## Key Features

- **Structured Parameters (`resource.k8s.io/v1`)**: The scheduler directly evaluates device attributes using CEL expressions without out-of-tree webhook round-trips.
- **ResourceClaim & ResourceClaimTemplate**: Share a single allocated GPU across multiple Pods (`ResourceClaim`) or auto-provision a dedicated device per Pod (`ResourceClaimTemplate`).
- **Container Device Interface (CDI)**: Standardized runtime mechanism (`containerd` / `CRI-O`) to inject device nodes, libraries, and environment variables.
- **Device Sharing & Partitioning**: Supports GPU slicing, MIG profiles, and driver-specific opaque config blocks.

## Recent DRA Milestones (v1.36 → v1.38)

| Release | DRA Feature | Status |
|---------|-------------|--------|
| **v1.36** | Node allocatable resources & hardware **device taints/tolerations** (drain faulty GPUs without draining the whole node) | Expanded / Beta–GA |
| **v1.37** | **`ResourceClaim` device status** (e.g., secondary NIC IP/metadata) & standardized `numaNode` attributes | **GA** |
| **v1.38** | **Partitionable devices**, **consumable capacity**, and **device binding conditions** | **GA** |
| **v1.38** | **DRA-aware preemption** (`DRAPreemption`) — higher-priority Pods preempt lower-priority device claims | Alpha |

## Code Example

```yaml
apiVersion: resource.k8s.io/v1
kind: DeviceClass
metadata:
  name: gpu.example.com
spec:
  selectors:
    - cel:
        expression: device.driver == "gpu.example.com" && device.attributes["gpu.example.com"].memory >= quantity("16Gi")
---
apiVersion: resource.k8s.io/v1
kind: ResourceClaimTemplate
metadata:
  name: large-gpu-claim
spec:
  spec:
    devices:
      requests:
        - name: gpu
          exactly:
            deviceClassName: gpu.example.com
---
apiVersion: v1
kind: Pod
metadata:
  name: ml-training-job
spec:
  resourceClaims:
    - name: my-gpu
      resourceClaimTemplateName: large-gpu-claim
  containers:
    - name: trainer
      image: pytorch/pytorch:2.4.0-cuda12.4-cudnn9-runtime
      resources:
        claims:
          - name: my-gpu
```

## Best Practices

- Use **`ResourceClaimTemplate`** inside Deployments/Jobs so every replica gets its own lifecycle-managed claim rather than sharing one claim accidentally.
- Verify container runtime (**containerd 1.7+/2.0** or **CRI-O**) has **CDI enabled** before deploying DRA drivers.
- Combine DRA with **Kueue** or node taints so expensive GPU nodes remain dedicated to accelerator workloads.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Pod stuck `Pending` with claim error | No `ResourceSlice` matches the `DeviceClass` CEL selector | Check `kubectl get resourceslices -o yaml` and verify node DRA driver health |
| Container starts without `/dev/nvidia*` | CDI disabled in `containerd` config | Enable `enable_cdi = true` in `/etc/containerd/config.toml` |
| Legacy `nvidia.com/gpu` conflict | Both old device plugin and DRA driver claiming same physical GPUs | Migrate node pool cleanly to DRA driver or separate node pools |

## Related Concepts

- [Scheduling Overview](scheduling.md)
- [Resource Management](resource-management.md)
- [Kueue](../15-advanced-patterns/kueue.md)
- [API Groups Reference](../api-groups-reference.md)
