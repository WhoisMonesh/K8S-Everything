# Istio Ambient Mesh (Sidecarless Architecture)

> **Category:** Service Mesh / Zero-Trust & Traffic Management

## What It Is

**Istio Ambient Mesh** (GA in Istio 1.24+) is Istio's **sidecarless data-plane mode**. Instead of injecting an Envoy container into every application Pod, Ambient splits mesh processing into two shared layers:
1. **`ztunnel`** — a lightweight Rust node-level DaemonSet handling L4 identity, HBONE tunnels, and strict mTLS encryption.
2. **Waypoint Proxies** — optional namespace/ServiceAccount-scoped Envoy Pods (managed via Kubernetes Gateway API) deployed **only when L7 features** (retries, header routing, HTTP metrics, L7 `AuthorizationPolicy`) are needed.

## Why It Exists

Sidecar service meshes inject an Envoy proxy into every single Pod—multiplying CPU/memory overhead, complicating Pod startup/teardown (init iptables + shutdown races with Jobs), and forcing full workload restarts during proxy CVEs.

| Dimension | Classic Sidecar Istio | Istio Ambient Mesh |
|-----------|-----------------------|--------------------|
| **Per-Pod Proxy Container** | Required (`istio-proxy`) | **None** — workload Pods stay untouched |
| **Memory & CPU Overhead** | Proportional to total Pods (O(N)) | Node-shared `ztunnel` + optional per-namespace Waypoint |
| **mTLS Onboarding** | Requires Pod restart + webhook injection | Zero-downtime label on Namespace (`istio.io/dataplane-mode=ambient`) |
| **Proxy CVE Upgrades** | Restart every application Deployment | Rolling upgrade `ztunnel` DaemonSet / Waypoint independently |
| **CronJobs / Native Sidecars** | Proxy termination races | No proxy inside job containers |

## Architecture

```mermaid
flowchart LR
    PodA["Pod A (No Sidecar)"] -->|Traffic intercepted in Pod netns| ZT1["ztunnel DaemonSet (Node 1)<br/>L4 mTLS + SPIFFE ID"]
    ZT1 -->|"HBONE (HTTP/2 CONNECT mTLS tunnel :15008)"| WP["Waypoint Proxy (Envoy)<br/>L7 Routing, Retries, Telemetry"]
    WP -->|"HBONE mTLS"| ZT2["ztunnel DaemonSet (Node 2)"]
    ZT2 --> PodB["Pod B (No Sidecar)"]
```

## Enabling Ambient Mesh

### 1. Install Istio with Ambient Profile

```bash
istioctl install --set profile=ambient --skip-confirmation
kubectl get pods -n istio-system
# Shows istiod, ztunnel DaemonSet, and istio-cni-node DaemonSet
```

### 2. Enroll a Namespace Zero-Downtime (L4 mTLS Immediately Active)

```bash
# Enroll all Pods in payments with zero Pod restarts
kubectl label namespace payments istio.io/dataplane-mode=ambient

# Verify ztunnel enrollment
istioctl ztunnel-config workloads -n istio-system | grep payments
```

### 3. Add a Waypoint Proxy for L7 Traffic & Policy

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: waypoint
  namespace: payments
  labels:
    istio.io/waypoint-for: service
spec:
  gatewayClassName: istio-waypoint
  listeners:
    - name: mesh
      port: 15008
      protocol: HBONE
---
apiVersion: v1
kind: Namespace
metadata:
  name: payments
  labels:
    istio.io/dataplane-mode: ambient
    istio.io/use-waypoint: waypoint
```

```bash
# Or create and attach via istioctl CLI
istioctl waypoint apply -n payments --enroll-namespace
```

## L4 vs L7 Policy Enforcement

| Policy Capability | Enforced By | Waypoint Required? |
|-------------------|-------------|--------------------|
| Mutual TLS (`STRICT` / `PERMISSIVE`) | `ztunnel` | ❌ No (included at L4) |
| Namespace / ServiceAccount allow/deny (`AuthorizationPolicy`) | `ztunnel` | ❌ No |
| HTTP path/method rules, JWT validation | Waypoint Proxy | ✅ Yes |
| Traffic splitting (`HTTPRoute` canary), retries, fault injection | Waypoint Proxy | ✅ Yes |
| L7 Prometheus HTTP metrics & distributed tracing | Waypoint Proxy | ✅ Yes |

## Commands & Troubleshooting

```bash
# Inspect active mTLS tunnels and workload certificates in ztunnel
istioctl ztunnel-config certificates
istioctl ztunnel-config services

# Check Waypoint Gateway status
kubectl get gateways -n payments

# Exclude a specific Pod from ambient capture if needed
kubectl annotate pod debug-pod ambient.istio.io/redirection=disabled
```

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| L7 `HTTPRoute` or HTTP `AuthorizationPolicy` ignored | Only `ztunnel` L4 mode enabled without a Waypoint proxy | Deploy `istio-waypoint` `Gateway` and label namespace/service with `istio.io/use-waypoint` |
| Pods fail startup with DNS/CNI errors | Conflicting CNI chaining or missing `istio-cni` node permissions | Check `kubectl logs -n istio-system ds/istio-cni-node` and verify CNI bin/conf paths (k3s/GKE/Talos specifics) |
| L4 policy drops traffic after migrating from sidecar | L7-only fields attached to workload without Waypoint, causing fail-closed drop in `ztunnel` | Keep `ztunnel` policies strictly L4 (principal/IP/port) or route via Waypoint |

## Best Practices

1. **Adopt in two stages** — roll out `istio.io/dataplane-mode=ambient` cluster-wide first for instant zero-trust L4 mTLS, then add Waypoints only where L7 features are required.
2. **Use Gateway API `HTTPRoute`** with Waypoint proxies rather than legacy `VirtualService` when starting greenfield.
3. **Never mix sidecar injection and ambient mode** on the same Pod without explicit exclusion annotations.

## Interview Questions

**Q: How does `ztunnel` capture Pod traffic if there is no sidecar container inside the Pod?**
A: `istio-cni` configures redirection inside the Pod's network namespace at creation time so traffic flows through the host node's `ztunnel` socket proxy wrapped in HBONE (`HTTP/2 CONNECT` over mTLS).

**Q: When do you need a Waypoint proxy in Istio Ambient Mesh?**
A: `ztunnel` deliberately handles only L4 (TCP + mTLS + SPIFFE L4 RBAC). Any L7 logic—HTTP path/header routing, retries, rate limiting, L7 metrics, or HTTP method authorization—requires attaching an Envoy Waypoint proxy.

## Related Resources

- [Istio Overview (Sidecar Model)](istio.md)
- [Service Mesh Comparison (Istio vs Linkerd vs Cilium)](comparison-istio-linkerd-cilium.md)
- [Gateway API](../04-networking/gateway-api.md)
- [SPIFFE & SPIRE Workload Identity](../06-security/spiffe-spire.md)