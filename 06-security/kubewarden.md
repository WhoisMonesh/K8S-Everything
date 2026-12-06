# Kubewarden

> **Category:** Security / Policy Engine

## What It Is

**Kubewarden** is a CNCF Kubernetes policy engine that runs policies compiled to **WebAssembly (Wasm)** inside admission webhooks, allowing teams to write policies in Rust, Go, Rego, TypeScript, or YAML.

## Why It Exists

Traditional policy engines tie policy authors to a single DSL (such as Rego in OPA Gatekeeper) or YAML templates (Kyverno). Kubewarden lets teams write unit-tested policies in general-purpose programming languages, distribute them securely as **OCI artifacts** (signed with Cosign), and execute them in lightweight sandboxed Wasm runtimes.

## Architecture

```mermaid
graph TD
    User["kubectl apply"] --> API["kube-apiserver"]
    API -->|"AdmissionReview"| PS["Kubewarden Policy Server"]
    PS -->|"executes sandboxed"| Wasm["Wasm Policy Modules (OCI Registry)"]
    Ctrl["kubewarden-controller"] -->|"reconciles ClusterAdmissionPolicy"| PS
    Ctrl -->|"configures webhook"| API
```

## Key Features

- **Polyglot Wasm Policies**: Author policies in Go, Rust, Rego (OPA), C#, Swift, or CEL/YAML.
- **OCI Distribution & Supply Chain**: Store policies in container registries and verify signatures via Sigstore/Cosign before loading.
- **Validation & Mutation**: Supports both validating and mutating admission decisions, plus context-aware cluster lookups.
- **Audit Scanner**: Continuously scans existing resources in the cluster against active policies without blocking workloads.

## Code Example

```yaml
# ClusterAdmissionPolicy blocking privileged containers
apiVersion: policies.kubewarden.io/v1
kind: ClusterAdmissionPolicy
metadata:
  name: no-privileged-containers
spec:
  module: registry://ghcr.io/kubewarden/policies/pod-privileged:v0.2.8
  rules:
    - apiGroups: [""]
      apiVersions: ["v1"]
      resources: ["pods"]
      operations: ["CREATE", "UPDATE"]
  mutating: false
  mode: protect
```

```bash
# Install Kubewarden via Helm
helm repo add kubewarden https://charts.kubewarden.io
helm install --wait -n kubewarden --create-namespace kubewarden-crds kubewarden/kubewarden-crds
helm install --wait -n kubewarden kubewarden-controller kubewarden/kubewarden-controller
helm install --wait -n kubewarden kubewarden-defaults kubewarden/kubewarden-defaults

# Test a policy locally without a cluster using kwctl
kwctl run registry://ghcr.io/kubewarden/policies/pod-privileged:v0.2.8 --request-path pod-request.json
```

## Best Practices

- Roll out new policies with `mode: monitor` first to surface violations before switching to `mode: protect`.
- Sign custom Wasm policy artifacts with **Cosign** and enable policy verification on the Policy Server.
- Exclude `kube-system` and Kubewarden's own namespace in `PolicyServer` / `namespaceSelector` to avoid admission deadlocks.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Webhook blocks cluster startup | Policy applied to `kube-system` without exemptions | Add `namespaceSelector` excluding `kube-system` |
| Policy fails to pull from registry | Private registry missing `imagePullSecret` or TLS trust | Configure `sourceAuthorities` and pull secret on `PolicyServer` |
| High webhook latency | Context-aware policy querying large object sets | Cache watched resources in `PolicyServer` or narrow `rules` scope |

## Related Concepts

- [OPA vs Kyverno vs Kubewarden](comparison-opa-kyverno-kubewarden.md)
- [OPA Gatekeeper](opa-gatekeeper.md)
- [Kyverno](kyverno.md)
- [Validating Admission Policy](validating-admission-policy.md)
