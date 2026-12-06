# MutatingAdmissionPolicy (CEL)

> **Category:** Security / Admission Control (GA in Kubernetes v1.36)

## What It Is

**MutatingAdmissionPolicy** (`admissionregistration.k8s.io`) is a built-in Kubernetes admission controller that mutates incoming API objects **in-process inside `kube-apiserver`** using **Common Expression Language (CEL)** — no external webhook server required.

## Why It Exists

Just as `ValidatingAdmissionPolicy` replaced many external validating webhooks, teams previously had to operate custom `MutatingWebhookConfiguration` services (plus TLS certificates, HA deployments, and failure policies) just to inject standard labels, set default `securityContext` fields, or normalize annotations. `MutatingAdmissionPolicy` executes deterministic patches directly in the API server with minimal latency and zero webhook operational overhead.

## Architecture

```mermaid
graph LR
    Req["API Request"] --> Auth["AuthN &amp; AuthZ"]
    Auth --> MAP["MutatingAdmissionPolicy (In-Process CEL)"]
    MAP --> MW["MutatingWebhookConfiguration (External)"]
    MW --> Schema["Schema Validation"]
    Schema --> VAP["ValidatingAdmissionPolicy / Webhooks"]
    VAP --> etcd["etcd"]
```

## Key Features

- **In-Process Execution**: Runs natively inside `kube-apiserver`, avoiding network round-trips and certificate rotation issues.
- **CEL-Powered Patches**: Supports `JSONPatch` and `ApplyConfiguration` (Server-Side Apply style) mutations using CEL expressions.
- **Policy + Binding Separation**: `MutatingAdmissionPolicy` defines the mutation logic; `MutatingAdmissionPolicyBinding` scopes it to namespaces/labels and optional parameter CRs (`paramKind`).
- **Fail-Safe Controls**: `failurePolicy: Fail | Ignore` and `reinvocationPolicy: Never | IfNeeded`.

## Code Example

```yaml
apiVersion: admissionregistration.k8s.io/v1
kind: MutatingAdmissionPolicy
metadata:
  name: enforce-nonroot-defaults
spec:
  failurePolicy: Fail
  reinvocationPolicy: IfNeeded
  matchConstraints:
    resourceRules:
      - apiGroups: [""]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["pods"]
  mutations:
    - patchType: ApplyConfiguration
      applyConfiguration:
        expression: |
          Object{
            spec: Object.spec{
              securityContext: Object.spec.securityContext{
                runAsNonRoot: true,
                seccompProfile: Object.spec.securityContext.seccompProfile{
                  type: "RuntimeDefault"
                }
              }
            }
          }
---
apiVersion: admissionregistration.k8s.io/v1
kind: MutatingAdmissionPolicyBinding
metadata:
  name: enforce-nonroot-defaults-binding
spec:
  policyName: enforce-nonroot-defaults
  matchResources:
    namespaceSelector:
      matchLabels:
        enforce-security-defaults: "true"
```

## Best Practices

- Use `MutatingAdmissionPolicy` for **self-contained, deterministic defaults** (labels, `securityContext`, `imagePullPolicy`) and reserve external webhooks for mutations needing external database/vault lookups.
- Pair with **`ValidatingAdmissionPolicy`** so non-compliant objects are rejected even if another mutator modifies fields afterward.
- Scope bindings with `namespaceSelector` (excluding `kube-system`) and test in staging before enabling `failurePolicy: Fail`.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Policy CRD/API not found | Cluster older than v1.32 (Alpha) / v1.34 (Beta) / v1.36 (GA) | Upgrade control plane or enable `MutatingAdmissionPolicy` feature gate on Beta |
| ApplyConfiguration conflicts | Mutating fields managed by another controller | Check `managedFields` or use `JSONPatch` for targeted field additions |
| Mutation skipped on some pods | `matchResources` selector mismatch | Verify namespace labels and `resourceRules` |

## Related Concepts

- [Validating Admission Policy](validating-admission-policy.md)
- [Admission Controllers](admission-controllers.md)
- [Pod Security Context](pod-security-context.md)
- [Kyverno](kyverno.md)
