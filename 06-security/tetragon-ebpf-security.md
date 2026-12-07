# eBPF Runtime Security & Flow Visibility (Tetragon & Hubble)

> **Category:** Security / Runtime & Kernel Observability

## What It Is

**Cilium Tetragon** is an eBPF-based security observability and **runtime enforcement** agent that hooks directly into Linux kernel functions (syscalls, LSM hooks, sockets, file descriptors). Paired with **Cilium Hubble** for L3/L4/L7 network flow visibility, eBPF gives platform teams synchronous, low-overhead visibility and inline blocking without sidecars or kernel modules.

## Why It Exists

Traditional userspace security tools observe events asynchronously after a container has already executed a malicious binary or exfiltrated credentials.

| Capability | Userspace Audit (Traditional) | eBPF In-Kernel (Tetragon / Hubble) |
|------------|-------------------------------|------------------------------------|
| **Execution overhead** | Context-switch heavy event ring buffers | Runs directly inside verified kernel hooks |
| **Enforcement timing** | Post-mortem alert or asynchronous Pod kill | Synchronous **SIGKILL** or syscall override *before* completion |
| **Identity enrichment** | Often raw PID / IP only | Attaches Pod, Namespace, ServiceAccount, binary & parent process tree |
| **Network flow visibility** | `tcpdump` / conntrack parsing | Hubble streams L3/L4/L7 (HTTP, gRPC, DNS, Kafka) flows with K8s identity |

## Architecture

```mermaid
flowchart TD
    Pod["Workload Container<br/>execve / openat / connect"] --> Kernel["Linux Kernel Hooks<br/>kprobes / tracepoints / LSM"]
    Kernel --> Tet["Tetragon eBPF Programs"]
    Kernel --> Hub["Cilium eBPF Datapath + Hubble"]
    Tet -->|"Post / Override / Sigkill"| Block["Block Escape / Kill Malicious Process"]
    Tet -->|Enriched JSON Events| SIEM["OTel / SIEM / Prometheus"]
    Hub -->|"L4/L7 Identity Flows"| UI["Hubble CLI / UI / Grafana"]
```

## Cilium Tetragon `TracingPolicy`

A `TracingPolicy` (cluster-wide) or `TracingPolicyNamespaced` tells Tetragon which kernel kprobes, tracepoints, or LSM hooks to trace—and optionally enforce synchronously with `Sigkill`.

### Example 1: Block Non-Approved Shells or Sensitive Host Writes

```yaml
apiVersion: cilium.io/v1alpha1
kind: TracingPolicyNamespaced
metadata:
  name: block-sensitive-file-writes
  namespace: payments
spec:
  kprobes:
    - call: "security_file_open"
      syscall: false
      args:
        - index: 0
          type: "file"
      selectors:
        - matchArgs:
            - index: 0
              operator: "Prefix"
              values:
                - "/etc/shadow"
                - "/etc/sudoers"
                - "/var/run/secrets/kubernetes.io/serviceaccount"
          matchActions:
            - action: Sigkill
```

### Example 2: Monitor Unexpected Network Connections from Containers

```yaml
apiVersion: cilium.io/v1alpha1
kind: TracingPolicy
metadata:
  name: monitor-tcp-connect
spec:
  kprobes:
    - call: "tcp_connect"
      syscall: false
      args:
        - index: 0
          type: "sock"
      selectors:
        - matchNamespaces:
            - namespace: Prod
              operator: In
              values:
                - payments
                - auth
```

## Hubble Network & L7 Flow Visibility

When Cilium runs with Hubble enabled, every packet and supported L7 protocol request can be queried by Pod identity without attaching `tcpdump` containers:

```bash
# Watch dropped packets in a namespace in real time
hubble observe --namespace payments --verdict DROPPED -f

# Inspect DNS failures and L7 HTTP errors for a workload
hubble observe --pod payments/checkout-api --protocol dns,http

# Generate a live service dependency map in the browser
cilium hubble ui
```

## Tetragon vs Falco

| Dimension | Cilium Tetragon | Falco |
|-----------|-----------------|-------|
| **Primary Engine** | Custom eBPF kprobes, LSM hooks & filters | Kernel eBPF driver + rich CNCF rule ecosystem |
| **Inline Enforcement** | Native **in-kernel** `Sigkill` / `Override` | Detection + external response engine (`Falcosidekick` / `Talon`) |
| **Policy Model** | `TracingPolicy` / `TracingPolicyNamespaced` CRDs | YAML behavioral rules (`falco_rules.yaml`) |
| **Best Used Together** | Prevent critical kernel escapes & trace deep syscalls | Broad threat detection across container, audit, and cloud logs |

## Debugging & CLI

```bash
# Stream real-time Tetragon process & syscall events from a Pod
kubectl exec -n kube-system ds/tetragon -c tetragon -- tetra getevents -o compact --pods checkout

# List active TracingPolicies
kubectl get tracingpolicy,tracingpolicynamespaced -A

# Check Hubble status
cilium status | grep Hubble
```

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| False-positive `Sigkill` breaks legitimate init scripts | Policy applied broadly without binary/namespace filters | Test in **observe-only mode** (`action: Post`) first before adding `Sigkill`; scope with `matchBinaries` |
| High telemetry log volume | Tracing noisy syscalls like every `openat` or `read` | Narrow selectors with `Prefix`, `Equal`, or `podSelector` directly inside eBPF |
| L7 HTTP visibility missing in Hubble | Cluster-wide L7 proxy not triggered | Attach a `CiliumNetworkPolicy` with an HTTP/DNS rule or enable Envoy L7 annotations |

## Best Practices

1. **Observe before enforcing** — roll out new `TracingPolicy` objects without `Sigkill` first and tune binary exceptions.
2. **Use kernel LSM hooks where supported** — LSM hooks are less vulnerable to TOCTOU races than syscall parameter inspection.
3. **Combine Tetragon + Hubble telemetry** — correlate suspicious process execution (`execve`) directly with outbound L4/L7 flows.
4. **Scope policies with `TracingPolicyNamespaced`** — avoid applying noisy system-wide hooks to low-risk namespaces.

## Interview Questions

**Q: How does Tetragon prevent an attack instead of only alerting on it?**
A: Tetragon filters syscall/LSM arguments directly inside the kernel eBPF hook and can execute `Sigkill` or syscall return `Override` synchronously before the kernel finishes the operation.

**Q: Why use Hubble instead of running `tcpdump` on worker nodes?**
A: `tcpdump` only sees raw IPs and ports, often misses short-lived Pods, and requires node privilege. Hubble reads Cilium's eBPF datapath directly and enriches every L3/L4/L7 flow with Kubernetes namespace, Pod labels, and policy verdicts.

## Related Resources

- [Falco Runtime Security](falco.md)
- [Cilium CNI](../04-networking/cilium.md)
- [Network Policies](../04-networking/network-policies.md)
- [Sandbox Runtimes (gVisor & Kata)](../15-advanced-patterns/sandbox-runtimes.md)
- [Security Hardening Guide](../docs/security-hardening-guide.md)