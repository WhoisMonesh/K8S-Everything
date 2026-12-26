# `kuberc` & Modern `kubectl` Preferences Cheat Sheet

> **Category:** Cheat Sheets / CLI (`kubectl.config.k8s.io/v1`, GA in Kubernetes v1.38)

## What It Is

**`kuberc`** (`~/.kube/kuberc`, `apiVersion: kubectl.config.k8s.io/v1`, **GA in Kubernetes v1.38**) separates personal `kubectl` preferences — **default flags**, **custom aliases**, and **credential plugin policies** — from cluster authentication credentials in `kubeconfig`.

## Why It Exists

Previously, developers had to maintain fragile shell aliases (`alias kgp=...`) or risk breaking automation scripts by changing global defaults. `kuberc` provides a typed, versioned, declarative config file that works across shells, enforces `exec` credential-plugin allowlists, and never pollutes `kubeconfig` (which is often shared or generated dynamically).

## Architecture

```mermaid
graph LR
    User["kubectl Command"] --> RC["~/.kube/kuberc<br/>(aliases, defaults, plugin policy)"]
    User --> KC["~/.kube/config<br/>(clusters, users, contexts)"]
    RC -->|"expands alias &amp; checks allowlist"| CLI["kubectl Engine"]
    KC -->|"provides auth &amp; endpoint"| CLI
    CLI -->|"WebSockets (GA v1.38) / SPDY fallback"| API["kube-apiserver"]
```

## Complete `kuberc` Example (`kubectl.config.k8s.io/v1`)

Place at `~/.kube/kuberc` (Linux/macOS) or `%USERPROFILE%\.kube\kuberc` (Windows), or override with `--kuberc` / `KUBERC`.

```yaml
apiVersion: kubectl.config.k8s.io/v1
kind: Preference

# 1. Override default option values for built-in commands
#    (explicit CLI flags always take precedence)
defaults:
  - command: apply
    options:
      - name: server-side
        default: "true"
  - command: delete
    options:
      - name: interactive
        default: "true"
  - command: create configmap
    options:
      - name: output
        default: yaml

# 2. Define portable kubectl aliases (replaces legacy 'name' field)
aliases:
  - name: getn
    command: get
    prependArgs:
      - node
    options:
      - name: output
        default: wide

  - name: previewcm
    command: create configmap
    options:
      - name: dry-run
        default: client
      - name: output
        default: yaml

  - name: events-recent
    command: get
    prependArgs:
      - events
    options:
      - name: sort-by
        default: .lastTimestamp

# 3. Restrict client-go exec credential plugins (supply-chain safety)
#    Options: "" | "AllowAll" | "DenyAll" | "Allowlist"
credentialPluginPolicy: Allowlist
credentialPluginAllowlist:
  - command: gke-gcloud-auth-plugin
  - command: aws
  - command: kubelogin
```

## v1.38 `kubectl` Changes & Migration Notes

| Change | Before (v1.36 / v1.37) | Kubernetes v1.38 (GA) |
|--------|------------------------|-----------------------|
| `kuberc` API version | `v1alpha1` / `v1beta1` (deprecated) | **`kubectl.config.k8s.io/v1`** |
| Credential allowlist field | Legacy `name` field accepted as alias in beta | **`command:`** required (`name` alias dropped) |
| Streaming protocol (`exec`, `attach`, `cp`, `port-forward`) | WebSockets toggleable via env vars | **WebSockets GA & unconditional default** (auto-falls back to SPDY) |
| Legacy env vars | `KUBECTL_REMOTE_COMMAND_WEBSOCKETS`, `KUBECTL_PORT_FORWARD_WEBSOCKETS` | **Removed** |

## Handy Commands

```bash
# Run kubectl with an explicit kuberc file (e.g., team-shared baseline)
kubectl --kuberc=/path/to/team-kuberc getn

# Bypass kuberc temporarily for debugging or CI parity
KUBERC=off kubectl apply -f manifest.yaml

# Verify your client and server version skew (±1 minor supported)
kubectl version
```

## Best Practices

- **Keep `kubeconfig` strictly for clusters/auth** and commit safe team `kuberc` baselines separately.
- Set **`credentialPluginPolicy: Allowlist`** on developer workstations and CI runners so untrusted downloaded `kubeconfig` files cannot execute arbitrary local binaries!
- Avoid enabling interactive defaults (`delete --interactive`) in non-interactive CI pipelines — set `KUBERC=off` or pass explicit flags in scripts.
- Use `defaults: apply --server-side=true` cautiously when migrating existing client-side-applied workloads (conflicts on `last-applied-configuration` require `--force-conflicts` once).

## Related Concepts

- [kubectl Cheat Sheet](kubectl.md)
- [YAML Shortcuts & Aliases](yaml-shortcuts-aliases.md)
- [Kubernetes Versions & Lifecycle](../kubernetes-versions.md)
- [API Groups Reference](../api-groups-reference.md)
