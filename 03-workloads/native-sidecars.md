# Native Sidecar Containers

> **Category:** Workloads / Pod Patterns (GA in Kubernetes v1.33)

## What It Is

**Native Sidecar Containers** are `initContainers` configured with `restartPolicy: Always`, telling the kubelet to start them in order before main containers, keep them running alongside the main containers, and shut them down gracefully after main containers exit.

## Why It Exists

Historically, sidecars (Envoy proxies, Vault agents, log shippers) were placed in `.spec.containers` alongside the app container, causing two major pain points:
1. **Startup races**: Main containers could start before the network proxy or secret agent was ready.
2. **Jobs never completing**: In `Job`/`CronJob` pods, the main container would finish while the sidecar stayed running forever, keeping the Pod stuck in `Running` instead of `Completed`.

Native sidecars solve both cleanly inside the Pod spec.

## Architecture

```mermaid
sequenceDiagram
    participant K as kubelet
    participant S as "Init Sidecar (restartPolicy: Always)"
    participant I as Regular Init Container
    participant A as App Container
    K->>S: Start sidecar
    S-->>K: startupProbe / readiness passes
    K->>I: Run sequential init container
    I-->>K: Exits 0
    K->>A: Start main app container
    Note over S,A: Both run concurrently
    A-->>K: App exits (Job finishes or Pod terminates)
    K->>S: Send SIGTERM after app exits
```

## Key Features

- **Ordered Startup**: The kubelet waits until the sidecar's `startupProbe` succeeds (or it starts) before launching subsequent init or app containers.
- **Independent Restarts**: If a native sidecar crashes, the kubelet restarts it without restarting the whole Pod.
- **Clean Job Termination**: When main containers in a `Job` complete, the kubelet terminates native sidecars automatically.
- **Reverse Shutdown Order**: During Pod termination, main containers receive `SIGTERM` before native sidecars, so proxies/loggers stay available until the app finishes draining.

## Code Example

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: batch-worker-with-proxy
spec:
  template:
    spec:
      restartPolicy: Never
      initContainers:
        - name: envoy-sidecar
          image: envoyproxy/envoy:v1.31-latest
          restartPolicy: Always
          ports:
            - containerPort: 15001
          startupProbe:
            httpGet:
              path: /ready
              port: 15000
            periodSeconds: 2
            failureThreshold: 15
      containers:
        - name: worker
          image: busybox:1.36
          command: ["sh", "-c", "echo processing job && sleep 10"]
```

## Best Practices

- Always configure a **`startupProbe` or `readinessProbe`** on native sidecars so main containers do not start until the sidecar is actually ready to serve traffic.
- Prefer native sidecars over shell-based `kill` traps in `Job` containers for Istio/Envoy or Cloud SQL Auth Proxy integrations.
- Account for sidecar CPU/memory in Pod scheduling — Kubernetes includes restartable init containers in the effective Pod resource request calculation alongside main containers.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Pod rejected with invalid `restartPolicy` | Cluster version < v1.28 or feature gate disabled on older cluster | Ensure cluster is v1.29+ (Beta default) or v1.33+ (GA) |
| App starts before sidecar is listening | Missing `startupProbe` on the sidecar | Add `startupProbe` (`httpGet` / `tcpSocket`) to the native sidecar |
| Job Pod stuck `NotReady` | Sidecar lacks `readinessProbe` or probe fails | Fix sidecar health endpoint or probe port |

## Related Concepts

- [Pod Lifecycle](../01-core-concepts/pod-lifecycle.md)
- [Pods](pods.md)
- [Pod Patterns](../15-advanced-patterns/pod-patterns.md)
- [Jobs](jobs.md)
