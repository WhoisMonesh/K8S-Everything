# 10. Package Management & Tooling

> **Category:** Package Management / GitOps

This category covers tools for **packaging, distributing, and managing** Kubernetes manifests.

## Contents

| File | Topic |
|------|-------|
| [helm.md](helm.md) | Helm package manager (charts, releases, repos) |
| [helm-v4.md](helm-v4.md) | Helm 4 (SSA, `kstatus`, WASM plugins, breaking changes & Helm 3 EOL) |
| [helm-charts.md](helm-charts.md) | Authoring Helm charts |
| [kustomize.md](kustomize.md) | Kustomize (overlay-based customization, `kubectl` native) |
| [oci.md](oci.md) | OCI Artifacts (images, charts, signatures, SBOMs, Wasm) |
| [oci-registries-zot-spinkube-firecracker.md](oci-registries-zot-spinkube-firecracker.md) | `Zot` OCI registry, `SpinKube` (Wasm) & `Firecracker` microVMs |
| [kapp-ytt.md](kapp-ytt.md) | Carvel (`kapp` & `ytt`) |
| [comparison-helm-kustomize-carvel.md](comparison-helm-kustomize-carvel.md) | Helm vs Kustomize vs Carvel |
| [migration-helm-v2-to-v3.md](migration-helm-v2-to-v3.md) | Legacy migration: Helm v2 to v3 |

## Package Managers

| Tool | Approach | Strengths |
|------|----------|-----------|
| **Helm** | Package (chart) + release lifecycle | Most popular, huge ecosystem |
| **Kustomize** | Native overlays (no templating) | GitOps friendly, `kubectl` built-in |
| **Kapp** | App CR + gitops | Simple, diffing |
| **Jsonnet / YTT** | Programmatic generation | Type-safe, reusable |

## Learning Path

```mermaid
graph TD
    A[Manifests YAML] --> B[Kustomize<br/>overlays]
    A --> C[Helm Charts<br/>templates + release state]
    B --> D[GitOps<br/>Argo CD / Flux]
    C --> D
```

## Key Questions

- **How do I package an app?** Helm chart (`Chart.yaml` + templates + values)
- **How do I environment-ize manifests?** Kustomize overlays (dev/staging/prod)
- **How do I see drift?** Helm `diff`, Kustomize + git diff
- **How do I upgrade?** `helm upgrade`, `kubectl apply`

## Related Resources

- [Workloads](../03-workloads/README.md)
- [CI/CD & GitOps](../11-ci-cd-gitops/README.md)
