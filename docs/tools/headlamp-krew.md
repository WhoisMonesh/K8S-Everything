# Headlamp & kubectl Plugins (`krew`)

> **Category:** Developer & Operator Tooling

## What It Is

**Headlamp** is the CNCF-incubating, extensible Kubernetes web UI designed for both platform teams and developers, respecting RBAC directly via kubeconfig or OIDC logins. Alongside it, **`krew`** (the official `kubectl` plugin manager) unlocks specialized troubleshooting and security commands right inside your terminal.

## Why It Exists

| Need | How Headlamp + `krew` Help |
|------|----------------------------|
| Visual RBAC-safe cluster UI without granting cluster-admin | **Headlamp** renders live resource maps, logs, YAML diffs, and Flux/Argo/Cert-Manager plugins strictly using the user's RBAC permissions |
| Slow manual multi-command `kubectl` diagnostics | **`krew` plugins** (`ctx`, `ns`, `neat`, `tree`, `cnpg`, `who-can`) compress 5-step lookups into one command |
| Onboarding developers who aren't `kubectl` power users | Clean in-cluster or local desktop UI with zero extra agent privileges required |

## Architecture

```mermaid
flowchart LR
    User["Developer / SRE"] -->|"OIDC / kubeconfig"| Headlamp["Headlamp Web UI / Desktop"]
    User -->|CLI| Kubectl["kubectl + krew plugins"]
    Headlamp -->|Impersonated User Token| API["kube-apiserver (RBAC Enforced)"]
    Kubectl -->|User Credentials| API
```

## Installing & Running Headlamp

### Local Desktop or In-Cluster Helm Install

```bash
# Quick local test using your current kubeconfig
headlamp --in-cluster=false

# Deploy in-cluster via Helm (OIDC recommended)
helm repo add headlamp https://kubernetes-sigs.github.io/headlamp/
helm install headlamp headlamp/headlamp -n kube-system
```

### Extensible Plugin Ecosystem

Headlamp supports runtime plugins loaded without rebuilding the UI:
- **Flux / Argo CD plugins** — visualize GitOps reconciliation trees
- **cert-manager & External Secrets plugins** — inspect certificate expiry and sync health
- **Node/Pod Shell & Resource Map** — live visual graph connecting `Deployment -> ReplicaSet -> Pod -> Service -> Ingress/Gateway`

## Essential `kubectl` Plugins via `krew`

Install `krew`, then add the highest-leverage plugins for daily operations and exams:

```bash
# Switch contexts & namespaces rapidly
kubectl krew install ctx ns

# Strip noisy managedFields/status from exported YAML
kubectl krew install neat

# Inspect full ownerReference hierarchy (Deployment -> RS -> Pod -> PVC)
kubectl krew install tree

# Security: audit who has RBAC access to a verb/resource
kubectl krew install who-can

# Storage & Stateful Operators
kubectl krew install cnpg df-pv
```

### Daily Examples

```bash
# Find every Subject allowed to delete Secrets in production
kubectl who-can delete secrets -n production

# Clean export of a Deployment manifest ready for Git
kubectl get deploy api -o yaml | kubectl neat > deployment.yaml

# Print resource ownership tree
kubectl tree deployment web-app -n default
```

## Comparing Cluster UIs

| UI Tool | Hosting Model | RBAC Handling | Extensibility | Best For |
|---------|---------------|---------------|---------------|----------|
| **Headlamp** (CNCF) | In-cluster Pod or Desktop app | Native kubeconfig / OIDC per user | Rich frontend JS plugin system | Multi-tenant teams needing clean Kubernetes-native RBAC |
| **k9s** | Terminal UI (TUI) | Uses active `kubeconfig` context | Custom skins, views, hotkeys | Fast keyboard-driven terminal ops & debugging |
| **Rancher** | Control-plane platform | Centralized multi-cluster RBAC + SSO | Fleet + App Marketplace | Large multi-cluster fleet provisioning |

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| Headlamp shows empty namespaces after OIDC login | User lacks `list` RBAC on namespaces/events | Grant least-privilege read `Role`/`ClusterRole` to the OIDC group |
| `kubectl` doesn't find newly installed `krew` plugin | `${HOME}/.krew/bin` missing from shell `PATH` | Add `export PATH="${KREW_ROOT:-$HOME/.krew}/bin:$PATH"` to `~/.bashrc` or `~/.zshrc` |

## Best Practices

1. **Never expose Headlamp with a shared ServiceAccount token** — configure OIDC login or user-supplied bearer tokens so Kubernetes RBAC remains authoritative.
2. **Standardize team `krew` bundles** — include `ctx`, `ns`, `neat`, `tree`, and `who-can` in onboarding scripts.
3. **Never rely on `krew` inside CKA/CKAD/CKS exams** — practice core `kubectl` `-o jsonpath` / `-o custom-columns` alongside plugins.

## Related Resources

- [k9s Terminal UI](k9s.md)
- [stern Multi-Pod Log Tailing](stern.md)
- [kubectl Cheat Sheet](../../cheat-sheets/kubectl.md)
- [RBAC Security](../../06-security/rbac.md)