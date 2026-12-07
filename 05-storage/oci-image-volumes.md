# OCI Image Volumes

> **Category:** Storage / Workload Artifacts

## What It Is

**OCI Image Volumes** (`volumes[].image`, stable in **Kubernetes v1.36**) allow a Pod to mount an **OCI container image or OCI artifact directly as a read-only Pod volume**—without running that image as a container or copying its layers via an init container.

## Why It Exists

Historically, distributing external binaries, ML model weights, static web assets, or compliance policy bundles meant choosing between bad trade-offs:
- **Baking into the app image** — rebuilds multi-gigabyte images on every small dependency or model update.
- **`initContainers` copying to `emptyDir`** — duplicates disk usage, slows Pod startup, and triggers extra runtime permissions.
- **Maintaining a shared RWX NFS/EFS volume** — adds operational storage overhead just for immutable read-only artifacts.

With OCI Image Volumes, kubelet uses the node's container runtime (`containerd` / `CRI-O`) to pull, verify, cache, and mount image layers read-only directly into one or more containers.

## Architecture

```mermaid
flowchart LR
    Reg["OCI Registry<br/>Model / Assets / Tools"] -->|"kubelet pulls &amp; caches layers"| Runtime["CRI Runtime<br/>containerd / CRI-O"]
    Runtime -->|read-only overlay mount| Pod["Pod"]
    Pod --> App1["Container: inference-server<br/>mounts /models (read-only)"]
    Pod --> App2["Container: helper<br/>mounts /tools (read-only)"]
```

## Pod Spec Example

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: llm-inference-pod
  namespace: ai-workloads
spec:
  containers:
    - name: vllm
      image: vllm/vllm-openai:v0.8.0
      volumeMounts:
        - name: model-weights
          mountPath: /models/llama3
          readOnly: true
      args:
        - "--model=/models/llama3"
  volumes:
    - name: model-weights
      image:
        reference: registry.example.com/models/llama3-8b:v1.2
        pullPolicy: IfNotPresent    # Always | IfNotPresent | Never
```

### Multi-Container Artifact Sharing

Multiple containers in the same Pod can mount the same OCI image volume (e.g., an nginx sidecar serving static UI files published as a tiny scratch OCI artifact, or security agents reading signature bundles).

## Pull Policies & Security Semantics

| Setting / Aspect | Behavior |
|------------------|----------|
| **`pullPolicy`** | `IfNotPresent` (default unless `:latest`), `Always`, or `Never` |
| **Private Registries** | Uses the Pod's `imagePullSecrets` (just like container images) |
| **Immutability** | Always mounted **read-only**—runtime rejects writable mounts on `image` volumes |
| **No Execution By Default** | Kubelet mounts data only; nothing in the OCI `ENTRYPOINT`/`CMD` executes automatically |
| **Garbage Collection** | Cached layers share kubelet image GC thresholds (`imageGCHighThresholdPercent`) |
| **Supply Chain Verification** | Image digest (`@sha256:...`) + Cosign/Kyverno policies can validate artifact volumes like container images |

## OCI Image Volumes vs Alternatives

| Approach | Disk Overhead | Startup Speed | Access Scope | Best For |
|----------|---------------|---------------|--------------|----------|
| **OCI `image` Volume** | Shared CRI layer cache (deduplicated) | Fast after first node pull | Read-only within Pod | ML model weights, static configs, shared read-only binaries |
| **`initContainer` + `emptyDir`** | 2x (image cache + copy into `emptyDir`) | Slower (copy latency) | Read-write within Pod | Dynamically generated/patched files at startup |
| **`ConfigMap` / `Secret`** | Stored in etcd (1 MiB limit) | Instant | Read-only within Pod | Small configs & credentials (< 1 MiB) |
| **CSI Volume (`ROX`/`RWX`)** | External PV storage | Fast | Across many Pods | Multi-terabyte datasets exceeding node local cache |

## Commands & Verification

```bash
# Inspect image volume mount inside a running Pod
kubectl get pod llm-inference-pod -o jsonpath='{.spec.volumes}'

# Package static artifacts as an OCI image for mounting
docker build --platform linux/amd64 -t registry.example.com/bundles/app-config:1.0.0 -f- . <<'EOF'
FROM scratch
COPY config/ /
EOF
docker push registry.example.com/bundles/app-config:1.0.0
```

## Common Issues

| Symptom | Cause | Fix |
|---------|-------|-----|
| Pod stuck in `ContainerCreating` | `imagePullSecrets` missing or registry unreachable | Verify `kubectl describe pod` events and add `imagePullSecrets` |
| Validation error creating Pod | `readOnly: false` or omitted in older runtime, or `subPath` unsupported/restricted | Ensure `readOnly: true` on `volumeMounts` and check Kubernetes version (>= v1.31 alpha / v1.33 beta / v1.36 GA) |
| Node disk pressure | Large 20+ GiB OCI model artifacts exhausting `/var/lib/containerd` | Size node ephemeral disks appropriately and configure kubelet image GC |

## Best Practices

1. **Pin artifact images by digest (`@sha256:...`)** in production so replicas never see mismatched artifact versions.
2. **Pair with Kyverno / Cosign policies** to verify OCI volume references just like container images.
3. **Keep artifacts decoupled from runtime images** to speed up CI/CD and shrink CVE blast radius.

## Interview Questions

**Q: How are OCI Image Volumes different from running an init container that copies files into an `emptyDir`?**
A: OCI Image Volumes mount the container runtime's deduplicated read-only layers directly into the target container—avoiding the disk duplication, copy delay, and shell utility requirements of an init container.

**Q: When should you still use a PVC instead of an OCI Image Volume?**
A: When data must be writable, exceeds node local disk capacity (e.g., multi-terabyte datasets), or changes dynamically outside CI/CD releases.

## Related Resources

- [Volumes Overview](../01-core-concepts/volumes.md)
- [Inline Volumes](inline-volumes.md)
- [OCI Artifacts](../10-package-management/oci.md)
- [AI/ML & GPU Workloads](../15-advanced-patterns/ai-ml-workloads.md)
- [Kubernetes Versions](../kubernetes-versions.md)