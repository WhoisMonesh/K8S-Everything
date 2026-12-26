# Next-Gen GitOps & Delivery (`Kargo`, `Flux Operator` & `Keptn`)

> **Category:** CI/CD & GitOps / Multi-Stage Promotion & SLO Gates

## What It Is

Modern GitOps extends beyond simple repo-to-cluster syncing ([Argo CD](argo-cd.md) / [Flux](flux.md)) with **`Kargo`** (multi-stage artifact promotion), **`Flux Operator`** (declarative lifecycle & UI for Flux), and **`Keptn`** (cloud-native release lifecycle & SLO verification gates).

## Why It Exists

Plain GitOps syncs *one cluster* to *one branch*. Teams quickly hit three operational gaps:
1. **Multi-environment promotion** — moving an exact container image digest + config safely across `dev → staging → prod` without hand-editing YAML across branches.
2. **Managing Flux itself at scale** — installing, configuring, and upgrading Flux consistently across dozens of clusters.
3. **Automated post-deploy verification** — validating SLOs/error budgets before and after rollouts regardless of whether Argo CD, Flux, or Helm deployed the app.

## Architecture

```mermaid
flowchart LR
    Reg["OCI Registry<br/>(Images / Charts)"] -->|"discovers Freight"| Kargo["Kargo"]
    Kargo -->|"promotes &amp; verifies PR"| Git["GitOps Repo<br/>(dev / staging / prod)"]
    Git -->|"syncs"| CD["Argo CD / Flux Operator"]
    CD -->|"deploys"| App["Workloads"]
    Keptn["Keptn Lifecycle &amp; SLO Gates"] -->|"evaluates Prometheus / OTel metrics"| App
    Keptn -->|"pass / fail verdict"| Kargo
```

## Components Overview

| Tool | Primary Role | Works With | Key Concept |
|------|--------------|------------|-------------|
| **`Kargo`** | Multi-stage **promotion** orchestrator | Argo CD, Git, Helm/Kustomize | **`Freight`** (immutable bundle of image + chart + Git commit) promoted across **`Stage`**s |
| **`Flux Operator`** | Declarative **Flux** lifecycle, `ResourceSet`s & web UI | Flux v2 | **`FluxInstance`** CRD for zero-drift upgrades, multi-tenancy & built-in dashboard |
| **`Keptn`** | Cloud-native **lifecycle orchestration** & SLO evaluation | Argo CD, Flux, Helm, plain manifests | Pre/post-deployment `KeptnTask` & `KeptnEvaluation` gates |

## Code Example: `Kargo` Warehouse & Promotion Stages

```yaml
apiVersion: kargo.akuity.io/v1alpha1
kind: Warehouse
metadata:
  name: payments-api
  namespace: kargo-payments
spec:
  subscriptions:
    - image:
        repoURL: ghcr.io/example/payments-api
        semverConstraint: ^1.0.0
---
apiVersion: kargo.akuity.io/v1alpha1
kind: Stage
metadata:
  name: staging
  namespace: kargo-payments
spec:
  requestedFreight:
    - origin:
        kind: Warehouse
        name: payments-api
      sources:
        direct: true
  promotionTemplate:
    spec:
      steps:
        - uses: git-clone
          config:
            repoURL: https://github.com/example/gitops.git
            checkout:
              - branch: main
                path: ./src
        - uses: kustomize-set-image
          config:
            path: ./src/overlays/staging
            images:
              - image: ghcr.io/example/payments-api
```

## Code Example: `Flux Operator` `FluxInstance`

```yaml
apiVersion: fluxcd.controlplane.io/v1
kind: FluxInstance
metadata:
  name: flux
  namespace: flux-system
spec:
  distribution:
    version: "2.x"
    registry: "ghcr.io/fluxcd"
  components:
    - source-controller
    - kustomize-controller
    - helm-controller
    - notification-controller
  sync:
    kind: GitRepository
    url: https://github.com/example/cluster-fleet.git
    ref: refs/heads/main
    path: clusters/prod
```

## Best Practices

- **Promote immutable digests (`@sha256:...`)** as Kargo `Freight` rather than mutable `:latest` tags.
- **Keep one GitOps tool as source of truth** per cluster — pair **Kargo** with Argo CD (or Flux) for *promotion*, never double-reconcile the same manifest.
- **Use `Keptn` SLO evaluations** (p99 latency, error rate, saturation) as automated post-deploy gates before advancing `staging → prod`.
- Use **Flux Operator `FluxInstance`** to standardize Flux upgrades across fleets instead of ad-hoc `flux bootstrap` flags.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Kargo promotion fails on Git push | Expired deploy key or branch protection rule blocking direct commits | Open PRs via `git-open-pr` step or configure GitHub App token with bypass rules |
| `KeptnEvaluation` stuck pending | Metrics provider unreachable or Prometheus query returns empty vector | Test PromQL directly and inspect `KeptnEvaluation` status conditions |
| Flux upgrade drifts across clusters | Manually patched `flux-system` manifests | Adopt `FluxInstance` via **Flux Operator** so version upgrades are declarative |

## Related Concepts

- [Argo CD](argo-cd.md)
- [Flux](flux.md)
- [Progressive Delivery (Rollouts & Flagger)](progressive-delivery.md)
- [Argo Workflows](argo-workflows.md)
- [CI/CD Overview](ci-cd.md)
