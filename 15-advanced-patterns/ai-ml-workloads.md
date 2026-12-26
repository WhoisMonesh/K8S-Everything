# AI/ML & GPU Workloads on Kubernetes (GPU Operator, KubeRay, Kubeflow)

> **Category:** Advanced Patterns / AI & ML Infrastructure

## What It Is

Running production **AI/ML training and LLM inference** on Kubernetes combines hardware lifecycle management (**NVIDIA GPU Operator** / **MIG**), distributed compute frameworks (**KubeRay**, **Kubeflow**), hardware scheduling (**DRA**), and batch queueing (**Kueue**).

## Why It Exists

AI/ML workloads differ sharply from stateless web services: container images are gigabytes large, single training runs span dozens of GPUs with NVLink/RDMA interconnects, and idle GPUs cost thousands of dollars per month. Kubernetes provides a shared multi-tenant substrate for data prep, distributed training, and autoscaled inference — once paired with GPU operators and distributed orchestrators.

## Architecture

```mermaid
graph TD
    ML["ML Engineer"] -->|"submits RayJob / PyTorchJob"| Queue["Kueue (Quota &amp; Gang Admission)"]
    Queue -->|"unsuspends workload"| Sched["kube-scheduler + DRA"]
    Sched -->|"places on GPU Nodes"| Nodes["GPU Worker Nodes (NVIDIA GPU Operator + MIG)"]
    Nodes -->|"serves models"| Inf["vLLM / KServe Inference"]
```

## Key Components

- **NVIDIA GPU Operator**: Automates GPU drivers, NVIDIA Container Toolkit, DCGM exporter metrics, and Time-Slicing / **MIG (Multi-Instance GPU)** partitioning on nodes.
- **KubeRay (`RayCluster`, `RayJob`, `RayService`)**: Runs distributed Python/Ray workloads, LLM serving (`vLLM` on Ray), and autoscaling actor pools on Kubernetes.
- **Kubeflow (`Training Operator`, `Pipelines`, `KServe`)**: Provides `PyTorchJob` / `TrainJob` CRDs, ML workflow pipelines, and scale-to-zero model serving (`KServe`).
- **DRA & Kueue**: Covered in dedicated guides — [Dynamic Resource Allocation](../07-scheduling-autoscaling/dynamic-resource-allocation.md) and [Kueue](kueue.md).

## Code Example

```yaml
# KubeRay RayJob running distributed GPU workload
apiVersion: ray.io/v1
kind: RayJob
metadata:
  name: llm-eval-job
  labels:
    kueue.x-k8s.io/queue-name: team-a-queue
spec:
  shutdownAfterJobFinishes: true
  entrypoint: python train.py
  rayClusterSpec:
    rayVersion: "2.35.0"
    headGroupSpec:
      template:
        spec:
          containers:
            - name: ray-head
              image: rayproject/ray-ml:2.35.0-gpu
              resources:
                requests: { cpu: "2", memory: "8Gi" }
    workerGroupSpecs:
      - replicas: 2
        groupName: gpu-workers
        template:
          spec:
            containers:
              - name: ray-worker
                image: rayproject/ray-ml:2.35.0-gpu
                resources:
                  limits:
                    nvidia.com/gpu: "1"
```

## Best Practices

- Use **MIG** (hardware-isolated slices on A100/H100) for predictable production inference SLA, and **GPU Time-Slicing** only for dev/notebooks where memory isolation is not required.
- Pre-cache multi-GB model weights and container images (via **OCI Volume Sources**, node image pre-pulling, or shared high-throughput NFS/FSx) to cut cold-start latency.
- Expose **DCGM GPU utilization & memory metrics** to Prometheus so teams detect idle GPUs allocating 100% VRAM with 0% SM utilization.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `ImagePullBackOff` / slow pod startup | 10GB+ CUDA images hitting registry timeouts | Increase kubelet image pull progress deadline, use regional registry mirrors, or pre-pull |
| Distributed PyTorch job hangs on `NCCL` | Insufficient `/dev/shm` shared memory | Mount an `emptyDir` with `medium: Memory` at `/dev/shm` |
| GPU pods `Pending` despite free GPUs | Wrong `RuntimeClass` (`nvidia`) or taint missing toleration | Add `nvidia.com/gpu` toleration and verify GPU Operator DaemonSets are `Ready` |

## Related Concepts

- [Distributed AI/ML Orchestration (`JobSet`, `LeaderWorkerSet`, `KAITO`, `Dragonfly`)](ai-distributed-orchestration.md)
- [Dynamic Resource Allocation (DRA)](../07-scheduling-autoscaling/dynamic-resource-allocation.md)
- [Workload-Aware Scheduling (`Workload` / `PodGroup`)](../07-scheduling-autoscaling/workload-aware-scheduling.md)
- [Kueue (Job Queueing)](kueue.md)
- [Karpenter](../07-scheduling-autoscaling/karpenter.md)
- [OCI Image Volumes](../05-storage/oci-image-volumes.md)
- [In-Place Pod Resource Resizing](../07-scheduling-autoscaling/in-place-pod-resize.md)
