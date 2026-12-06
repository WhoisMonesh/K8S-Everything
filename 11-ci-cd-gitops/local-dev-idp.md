# Local Dev Inner Loop & Internal Developer Portals

> **Category:** CI/CD & GitOps / Developer Experience

## What It Is

Kubernetes developer experience tooling spans two layers: **inner-loop dev tools** (**Tilt**, **Skaffold**, **DevSpace**) that automate live rebuild-and-sync into local/dev clusters, and **Internal Developer Portals (IDPs)** like **Backstage** that give teams self-service templates, service catalogs, and Kubernetes visibility.

## Why It Exists

Running `docker build && docker push && kubectl apply` on every code edit takes minutes and kills developer productivity. Meanwhile, once dozens of microservices run across clusters, developers struggle to discover service owners, view Pod health without `kubectl` access, or scaffold compliant Helm/Argo CD repos. Inner-loop tools speed up coding; IDPs standardize production onboarding.

## Architecture

```mermaid
graph LR
    Dev["Developer IDE"] -->|"file save (live sync)"| Loop["Tilt / Skaffold / DevSpace"]
    Loop -->|"fast rebuild / hot-reload"| DevK8s["Dev Cluster (kind / k3d / remote)"]
    Dev -->|"self-service template"| IDP["Backstage IDP"]
    IDP -->|"scaffolds repo + Argo CD App"| Git["Git Repository"]
    IDP -->|"queries read-only status"| Prod["Kubernetes Clusters"]
```

## Tooling Overview

| Tool | Role | Key Strength |
|------|------|--------------|
| **Tilt** | Local/dev inner-loop | Python-like `Tiltfile`, rich web UI, live file sync + multi-service dependency graph |
| **Skaffold** | CLI build/deploy pipeline | Works in both local dev (`skaffold dev`) and CI/CD (`skaffold run`) via `skaffold.yaml` |
| **DevSpace** | In-cluster dev containers | Fast file sync + terminal/port-forwarding inside remote shared clusters |
| **Backstage** | Internal Developer Portal | Software catalog, Golden Path Scaffolder templates, Kubernetes plugin dashboard |

## Code Example

```yaml
# skaffold.yaml: live-reload dev loop + Kustomize deploy
apiVersion: skaffold/v4beta11
kind: Config
metadata:
  name: my-api
build:
  artifacts:
    - image: my-api
      docker:
        dockerfile: Dockerfile
      sync:
        manual:
          - src: "src/**/*.py"
            dest: /app/src
manifests:
  kustomize:
    paths:
      - k8s/overlays/dev
```

```bash
# Start continuous build + file sync + log tailing
skaffold dev --port-forward

# Or with Tilt
tilt up
```

## Best Practices

- Use **file sync (`sync` / `live_update`)** for interpreted languages (Node, Python, Go air) to hot-reload changes in <1 second without full container rebuilds.
- Pair **Backstage Software Templates** with **Argo CD / Crossplane** so developers scaffold standardized Helm/Kustomize repos instead of copy-pasting outdated YAML.
- Expose **read-only Kubernetes plugin views** in Backstage via scoped `ServiceAccount` tokens so engineers inspect Pod logs/events without needing cluster-wide `kubectl` access.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `skaffold dev` pushes slow images | Missing local registry or Docker daemon mismatch | Use `kind` / `k3d` local registry or Skaffold's direct `kind load` |
| Live file sync ignored | Container runs as read-only or non-matching `dest` path | Match `dest` to container `WORKDIR` and allow writable path in dev overlay |
| Backstage K8s plugin shows empty pods | Missing `backstage.io/kubernetes-id` annotation on workloads | Add standard `backstage.io/kubernetes-id` label/annotation in Scaffolder templates |

## Related Concepts

- [CI/CD Overview](ci-cd.md)
- [Argo CD](argo-cd.md)
- [Lightweight K8s (k3s/k0s/kind/minikube)](../09-cloud-integrations/k3s.md)
- [Crossplane](../15-advanced-patterns/crossplane.md)
