# Node Graceful Shutdown & Pod Termination Lifecycle

> **Category:** Cluster Operations / Node Maintenance & Zero-Downtime

## What It Is

**Node Graceful Shutdown** (`gracefulNodeShutdown` in `kubelet`) ensures that when a Linux worker node shuts down or scales down (e.g., Spot/Preemptible reclamation or VM reboot), `kubelet` detects the `systemd` inhibitor lock and **terminates regular Pods gracefully before critical daemon/system Pods**—giving workloads clean `SIGTERM` signals instead of abrupt hard power-off.

Paired with Pod **Sleep `PreStop` Actions** (`PodLifecycleSleepAction`, beta/GA v1.30–v1.34) and **PodDisruptionBudgets**, this eliminates 502 errors during node cycling.

## Why It Exists

Without `gracefulNodeShutdown`, an OS reboot or cloud VM preemption kills systemd, `containerd`, networking (`kube-proxy`/CNI), and application containers all simultaneously:
- In-flight HTTP requests fail mid-flight with connection resets (`502 Bad Gateway`).
- Stateful databases suffer ungraceful crash recovery delays.
- Logging/metrics agents die *before* application containers can flush final logs/spans.

## Architecture

```mermaid
sequenceDiagram
    participant OS as "Linux systemd (Inhibitor Lock)"
    participant Kubelet as "kubelet (gracefulNodeShutdown)"
    participant Regular as "Regular App Pods (Priority below 2B)"
    participant Critical as "System/Critical Pods (Priority 2B+)"

    OS->>Kubelet: Shutdown signal (Delay Shutdown Lock held)
    Kubelet->>Regular: Send SIGTERM + run PreStop (Phase 1 window)
    Regular-->>Kubelet: Flush requests and exit cleanly
    Kubelet->>Critical: Send SIGTERM to CNI, kube-proxy, log shippers (Phase 2 window)
    Kubelet->>OS: Release inhibitor lock -> VM powers off
```

## Configuring Kubelet Graceful Shutdown

In `/var/lib/kubelet/config.yaml` (`KubeletConfiguration`):

```yaml
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration
shutdownGracePeriod: 90s                 # Total grace window before node forces shutdown
shutdownGracePeriodCriticalPods: 30s     # Reserved last 30s for system-node/cluster-critical Pods
# Optional priority-granular mode (alternative to fixed 2-phase):
# shutdownGracePeriodByPodPriority:
#   - priority: 2000000000
#     shutdownGracePeriodSeconds: 30
#   - priority: 0
#     shutdownGracePeriodSeconds: 60
```

> **Note:** Cloud instance termination windows must exceed `shutdownGracePeriod` (for example, AWS Spot gives a 120s notice; Azure Spot gives 30s).

## Pod-Level Zero-Downtime Termination (`preStop` Sleep Action)

Endpoint removal across `EndpointSlice`, `kube-proxy`, and Ingress/Gateway controllers happens **asynchronously** in parallel with container `SIGTERM`. Adding a short `preStop` delay keeps the app accepting remaining routed packets until load balancers finish draining it:

```yaml
spec:
  terminationGracePeriodSeconds: 60
  containers:
    - name: web-api
      image: ghcr.io/company/web-api:1.4.0
      lifecycle:
        preStop:
          sleep:
            seconds: 15    # Native sleep action (no /bin/sh or sleep binary needed in distroless images!)
```

**Why `preStop.sleep` matters:** Distroless and scratch images lack `/bin/sh` and `sleep`, so `exec: ["sh", "-c", "sleep 15"]` fails on hardened containers. `preStop.sleep` is executed directly by the runtime.

## Drain vs Spot Termination vs Planned Reboot

| Event | Mechanism | Recommended Controls |
|-------|-----------|----------------------|
| **`kubectl drain <node>`** | API Eviction respecting PDBs | Set `PodDisruptionBudget` (`minAvailable` / `maxUnavailable`) + `terminationGracePeriodSeconds` |
| **Cloud Spot Interruption** | Metadata event + AWS Node Termination Handler / Karpenter | `node-termination-handler` triggers taint + drain immediately on 2-min notice |
| **OS Reboot / Scale-Down** | `systemd-logind` shutdown hook | Enable `shutdownGracePeriod` + `shutdownGracePeriodCriticalPods` in `KubeletConfiguration` |

## Commands & Verification

```bash
# Inspect active kubelet config on a node via API proxy
kubectl get --raw "/api/v1/nodes/<node-name>/proxy/configz" | jq '.kubeletconfig | {shutdownGracePeriod, shutdownGracePeriodCriticalPods}'

# Check systemd inhibitor locks on a Linux node
systemd-inhibit --list

# Safely drain a node respecting PodDisruptionBudgets
kubectl drain <node-name> --ignore-daemonsets --delete-emptydir-data --timeout=5m
```

## Common Issues

| Symptom | Cause | Fix |
|---------|-------|-----|
| Pods killed instantly with exit `137` on node shutdown | `shutdownGracePeriod` left at default `0s` or `systemd-logind` DBus unavailable | Configure `shutdownGracePeriod` in `KubeletConfiguration` and ensure `dbus` + `systemd` inhibitor support |
| Brief 502 spike during rolling deploy or drain | App exits immediately on `SIGTERM` before Ingress/Service mesh stops sending traffic | Add a 10–15s `lifecycle.preStop.sleep` and set `terminationGracePeriodSeconds` > sleep + max request time |
| Critical CNI killed before app drains | `shutdownGracePeriodCriticalPods` unset (`0s`) | Reserve `shutdownGracePeriodCriticalPods: 20s`–`30s` and assign `system-node-critical` PriorityClass to CNI/logging |

## Best Practices

1. **Pair `preStop.sleep` + `terminationGracePeriodSeconds`** on every HTTP/gRPC server—especially distroless images.
2. **Always set `shutdownGracePeriodCriticalPods` < `shutdownGracePeriod`** so normal apps drain **before** CNI/CNI plugins terminate.
3. **Avoid absurdly long `terminationGracePeriodSeconds`** if your cloud Spot window is short (e.g., 30s on Azure Spot).

## Interview Questions

**Q: Why do Pods still receive traffic for a few seconds after `kubectl delete pod` starts?**
A: Pod termination and `EndpointSlice`/load-balancer deregistration run **asynchronously**. If the container stops listening immediately on `SIGTERM`, requests already in flight or routed before endpoints propagate hit a closed socket (`502`). A `preStop.sleep` delay lets endpoints drain cleanly first.

**Q: Why does Kubernetes need `shutdownGracePeriodCriticalPods` separately from `shutdownGracePeriod`?**
A: If CNI, DNS, and log shippers shut down simultaneously with app Pods, app Pods cannot flush network requests or ship final logs cleanly. Phase-based graceful shutdown drains normal Pods first, then critical node daemons last.

## Related Resources

- [Pod Lifecycle](../01-core-concepts/pod-lifecycle.md)
- [kubelet Operations](kubelet.md)
- [Priority Classes](../03-workloads/priority-classes.md)
- [Pod Disruption Budgets](../03-workloads/pdb.md)
- [Discord Node Drain Storm Case Study](../14-troubleshooting/incidents/discord-node-drain-storm.md)