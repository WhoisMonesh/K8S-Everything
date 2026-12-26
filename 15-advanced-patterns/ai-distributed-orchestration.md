# Distributed AI/ML Orchestration (`JobSet`, `LeaderWorkerSet`, `KubeRay`, `KAITO`, `Dragonfly`)

> **Category:** Advanced Patterns / AI & HPC Infrastructure

## What It Is

The modern Kubernetes AI/ML orchestration layer builds on top of core Pods, [DRA](../07-scheduling-autoscaling/dynamic-resource-allocation.md), and [Workload-Aware Scheduling](../07-scheduling-autoscaling/workload-aware-scheduling.md) using specialized controllers: **`JobSet`**, **`LeaderWorkerSet` (LWS)**, **`KubeRay`**, **`KAITO`**, and **`Dragonfly`** for fast P2P model distribution.

## Why It Exists

Standard `Deployment` and `Job` controllers cannot express multi-role distributed training (head + workers + parameter servers), multi-host LLM serving (leader + tensor-parallel workers restarted together as a unit), or distributing 40–140 GiB model weights to hundreds of GPU nodes without saturating your container registry.

## Architecture

```mermaid
graph TD
    Q["Kueue (Fair-Share Quotas &amp; Admission)"] --> JS["JobSet / LeaderWorkerSet / KubeRay"]
    JS --> PG["PodGroup / CompositePodGroup (v1.37+)"]
    PG --> DRA["DRA ResourceClaim (GPUs / RDMA NICs)"]
    DF["Dragonfly P2P (Model Weights &amp; OCI Layers)"] -->|"peer-to-peer pull"| Nodes["Multi-Host GPU Nodes"]
    DRA --> Nodes
```

## Component Comparison

| Project | Primary Use Case | Core API / Unit | Key Strength |
|---------|------------------|-----------------|--------------|
| **`JobSet`** | Multi-role distributed **training** (PyTorch, JAX, MPI) | `jobset.x-k8s.io/v1alpha2` `JobSet` | Coordinated replicated Jobs with unified failure/restart policies |
| **`LeaderWorkerSet` (LWS)** | Multi-host LLM **inference** (vLLM, SGLang) | `leaderworkerset.x-k8s.io/v1` `LeaderWorkerSet` | Treats leader + worker group as one atomic rolling-update & restart unit |
| **`KubeRay`** | Ray clusters, RayJobs, RayServe | `ray.io/v1` `RayCluster` / `RayService` | Python-native distributed compute, autoscaling & serving |
| **`KAITO`** | Turnkey LLM deployment & fine-tuning | `kaito.sh/v1beta1` `Workspace` | Auto-provisions GPU nodes (AKS/Karpenter-style) with preset model images |
| **`Dragonfly`** | P2P container image & **OCI model weight** distribution | Scheduler + Peer DaemonSet | Cuts cold-start pull times & registry egress at scale (great with OCI Image Volumes) |

## Code Example: Multi-Host LLM Serving with `LeaderWorkerSet`

```yaml
apiVersion: leaderworkerset.x-k8s.io/v1
kind: LeaderWorkerSet
metadata:
  name: vllm-multi-host
  namespace: ai-inference
spec:
  replicas: 2
  leaderWorkerTemplate:
    size: 2                       # 1 leader + 1 worker per model replica
    restartPolicy: RecreateGroupOnPodRestart
    leaderTemplate:
      spec:
        containers:
          - name: vllm-leader
            image: vllm/vllm-openai:latest
            resources:
              limits:
                nvidia.com/gpu: "8"
    workerTemplate:
      spec:
        containers:
          - name: vllm-worker
            image: vllm/vllm-openai:latest
            resources:
              limits:
                nvidia.com/gpu: "8"
```

## Code Example: `JobSet` for Distributed Training

```yaml
apiVersion: jobset.x-k8s.io/v1alpha2
kind: JobSet
metadata:
  name: pytorch-ddp-run
  namespace: ai-training
spec:
  failurePolicy:
    maxRestarts: 3
  replicatedJobs:
    - name: workers
      replicas: 1
      template:
        spec:
          parallelism: 4
          completions: 4
          template:
            spec:
              restartPolicy: OnFailure
              containers:
                - name: trainer
                  image: pytorch/pytorch:latest
```

## Best Practices

- **Pair with [Kueue](kueue.md)** for multi-team quota borrowing and fair-share admission before creating GPU Pods.
- **Pair with [OCI Image Volumes](../05-storage/oci-image-volumes.md) + Dragonfly** (or node-local NVMe cache) so 100+ GPU nodes don't DDoS your OCI registry on scale-out.
- Use **`RecreateGroupOnPodRestart`** in `LeaderWorkerSet` so a crashed worker never leaves a hung tensor-parallel leader.
- Route LLM inference traffic using **[Gateway API Inference Extension](../04-networking/gateway-api-inference.md)** for KV-cache and LoRA-aware load balancing.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Partial GPU allocation deadlocks | No gang scheduling / quota admission | Layer **Kueue** + native **`PodGroup`** / **`CompositePodGroup`** (`v1.37+`) |
| Slow GPU cold starts (>10 min) | Sequential registry pulls of multi-GB images/weights | Enable **Dragonfly** P2P, image streaming (`soci`/`stargz`), or OCI Image Volume caching |
| Rolling update breaks tensor parallelism | Individual worker Pods updated out of sync | Use **`LeaderWorkerSet`** instead of a plain `Deployment` |

## Related Concepts

- [AI/ML Workloads](ai-ml-workloads.md)
- [Kueue](kueue.md)
- [Workload-Aware Scheduling](../07-scheduling-autoscaling/workload-aware-scheduling.md)
- [Dynamic Resource Allocation (DRA)](../07-scheduling-autoscaling/dynamic-resource-allocation.md)
- [Gateway API Inference Extension](../04-networking/gateway-api-inference.md)
