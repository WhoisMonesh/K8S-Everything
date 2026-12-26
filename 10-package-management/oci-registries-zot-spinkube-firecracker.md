# OCI-Native Registries (`Zot`) & Modern Runtimes (`SpinKube`, `Firecracker`)

> **Category:** Package Management & Supply Chain / OCI Ecosystem

## What It Is

A quick guide to **`Zot`** (CNCF lightweight OCI-native container & artifact registry), alongside **`SpinKube`** (Kubernetes-native WebAssembly orchestration) and **`Firecracker`** (lightweight microVMs powering serverless/sandboxed K8s nodes).

## Why It Exists

With Kubernetes storing **container images, Helm charts, Cosign signatures, SBOMs, [OCI Image Volumes](../05-storage/oci-image-volumes.md), `SecurityProfileOCI` (v1.38 Alpha), and WebAssembly modules** in registries, teams often need a fast, standards-only, minimal-footprint OCI registry (**Zot**) rather than a heavy multi-database enterprise suite — and ultra-fast isolated runtimes (**SpinKube**, **Firecracker**) beyond traditional Linux containers.

## Architecture

```mermaid
graph LR
    CI["CI / BuildKit / Helm 4 / Cosign"] -->|"OCI 1.1 push"| Zot["Zot Registry<br/>(Images, Charts, SBOMs, Models, Wasm)"]
    Zot -->|"OCI Image Volumes &amp; Pulls"| K8s["Kubernetes Cluster"]
    K8s --> R1["containerd / CRI-O (Standard Containers)"]
    K8s --> R2["SpinKube (Wasm / Spin RuntimeClass)"]
    K8s --> R3["Firecracker / Kata microVMs (Hardware Isolation)"]
```

## Tool Snapshot

| Project | Role | Key Strength |
|---------|------|--------------|
| **`Zot`** (CNCF) | Spec-only OCI 1.1 registry | Single Go binary, built-in Trivy scanning, search UI, deduplication, no Docker v2 legacy baggage, native support for Cosign/Helm/ORAS/OCI artifacts |
| **`SpinKube`** | Wasm app operator for Kubernetes | Cold starts in milliseconds, tiny OCI artifacts, `SpinApp` CRD + `containerd-shim-spin` `RuntimeClass` |
| **`Firecracker`** | MicroVM VMM (used by AWS Lambda & Kata) | Hardware-virtualized isolation with sub-second boot — ideal for untrusted multi-tenant code & AI agent sandboxes |

## Code Example: Minimal `Zot` Registry Config

```json
{
  "distSpecVersion": "1.1.0",
  "storage": {
    "rootDirectory": "/var/lib/zot",
    "dedupe": true,
    "gc": true
  },
  "http": {
    "address": "0.0.0.0",
    "port": "5000"
  },
  "extensions": {
    "search": { "enable": true },
    "ui": { "enable": true }
  }
}
```

## Best Practices

- Enable **content deduplication & GC** in `Zot` when storing large OCI model weights or multi-arch image indexes.
- Choose **isolation tier by threat model**: standard containers (`hostUsers: false`) → **gVisor** → **Kata/Firecracker** microVMs for untrusted/multi-tenant execution.
- Pair **SpinKube** with scale-to-zero ([KEDA](../03-workloads/keda.md) or v1.37+ [HPA Scale-to-Zero](../03-workloads/hpa.md)) for bursty HTTP/event handlers.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Disk usage grows rapidly on registry | Unreferenced layers / old tags never collected | Enable `storage.gc` and `gcInterval` in `Zot` config |
| `SpinApp` Pod stays `ContainerCreating` | Node lacks `containerd-shim-spin` or matching `RuntimeClass` | Install the shim via `runtime-class-manager` and verify `kubectl get runtimeclass` |

## Related Concepts

- [OCI Artifacts](oci.md)
- [OCI Image Volumes](../05-storage/oci-image-volumes.md)
- [WebAssembly Workloads](../15-advanced-patterns/wasm.md)
- [Sandbox Runtimes (gVisor & Kata)](../15-advanced-patterns/sandbox-runtimes.md)
- [Cosign Supply Chain Security](../11-supply-chain/cosign.md)
