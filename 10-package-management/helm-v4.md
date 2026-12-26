# Helm 4 (Features, Breaking Changes & Migration from Helm 3)

> **Category:** Package Management / Helm 4 (Released Nov 12, 2025)

## What It Is

**Helm 4** is the first major version of Helm in six years, bringing **Server-Side Apply (SSA)** by default for new installs, **`kstatus`-based rollout watching**, a **WebAssembly (WASM/Extism) plugin runtime**, and reproducible OCI chart builds.

## Why It Exists

Helm 3 relied on legacy client-side three-way strategic merge patches (causing drift conflicts with GitOps controllers and operators), basic resource-polling wait logic, and OS-specific shell/binary plugins. Helm 4 aligns directly with modern Kubernetes API server semantics and multi-platform plugin portability.

## Architecture

```mermaid
flowchart LR
    CLI["Helm 4 CLI / SDK (slog)"] --> OCI["OCI Registry / Content Cache"]
    CLI --> WASM["WASM / Extism Plugin Runtime<br/>(including post-renderers)"]
    CLI -->|"Server-Side Apply (new installs)"| API["kube-apiserver"]
    CLI -->|"kstatus watcher (--wait)"| API
```

## Key Features & Changes in Helm 4

| Feature | Helm 3 | Helm 4 |
|---------|--------|--------|
| **Apply strategy** | Client-side 3-way merge patch | **Server-Side Apply (SSA)** by default on *new* installs; upgrades *latch* onto existing release strategy unless `--server-side` is passed |
| **Wait logic (`--wait`)** | Basic polling checks | **`kstatus`** (SIG-Deployment standard used by Flux/kpt) for accurate readiness/failure detection |
| **Plugin runtime** | Shell scripts / OS-specific binaries | Adds portable **WASM (Extism)** plugins alongside legacy plugins |
| **Post-renderers** | Arbitrary local binary (`--post-renderer /path/bin`) | **Must be packaged as a Helm plugin** |
| **OCI & caching** | Basic OCI support | Content-based local caching, OCI digest support, reproducible archives |
| **Logging** | Ad-hoc text logging | Structured logging via Go **`slog`** |
| **Registry login** | Accepted full URLs | `helm registry login` expects **domain name only** (breaking change) |

## Migration Checklist (Helm 3 → Helm 4)

> **Deadline note:** Helm 3 security fixes continue until **February 10, 2027**. Plan CI/CD and cluster upgrades before then.

1. **Update `helm registry login` calls** to pass the registry host/domain only (no `https://` scheme or path).
2. **Convert `--post-renderer` scripts/binaries** (e.g., Kustomize wrappers) into formal Helm plugins.
3. **Test `--server-side` upgrades intentionally**: existing Helm 3 releases latch onto client-side apply during `helm upgrade` to prevent sudden field-ownership conflicts. Switch per release in staging with `--server-side` (and resolve conflicts intentionally).
4. **Audit `--wait` timeouts**: `kstatus` detects failed rollouts/CrashLoops faster and more strictly than Helm 3.
5. **Check custom Helm SDK Go callers** for refactored package layouts and `slog` integration.

```bash
# Login using host/domain only in Helm 4
helm registry login ghcr.io

# Fresh install uses Server-Side Apply by default
helm install myapp oci://ghcr.io/example/charts/myapp --version 1.2.0 --wait

# Opt an existing Helm 3 release into Server-Side Apply during upgrade
helm upgrade myapp oci://ghcr.io/example/charts/myapp --version 1.2.1 --server-side
```

## Best Practices

- **Pin chart references by digest or exact SemVer** in production pipelines.
- Test chart upgrades with **`helm diff`** / `--dry-run=server` before switching legacy releases to `--server-side`.
- Avoid mutating Helm-managed fields out-of-band (or assign dedicated field managers if sharing with HPA/VPA/operators).

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `conflict with "kubectl-client-side-apply"` | Field previously owned by client-side apply | Review field ownership via `kubectl get -o yaml --show-managed-fields` and migrate cleanly |
| Post-renderer flag rejected | Passing raw binary path instead of plugin name | Wrap the post-renderer as a Helm plugin |
| `helm registry login` rejects URL | Passing `https://registry.example.com/project` | Pass hostname only: `helm registry login registry.example.com` |

## Related Concepts

- [Helm](helm.md)
- [Helm Charts](helm-charts.md)
- [OCI Artifacts](oci.md)
- [Migration: Helm v2 to v3](migration-helm-v2-to-v3.md)
- [Comparison: Helm vs Kustomize vs Carvel](comparison-helm-kustomize-carvel.md)
