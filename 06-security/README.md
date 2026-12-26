# 06. Security

> **Category:** Security & Compliance

This category covers Kubernetes' built-in security primitives: **authentication, authorization (RBAC), admission control, secrets, and policy enforcement**.

## Core Security Concepts

| File | Topic |
|------|-------|
| [rbac.md](rbac.md) | RBAC: roles, bindings, service accounts |
| [service-accounts.md](service-accounts.md) | ServiceAccounts, tokens, IAM integration |
| [spiffe-spire.md](spiffe-spire.md) | SPIFFE & SPIRE cryptographic workload identity (SVIDs) |
| [pod-certificates.md](pod-certificates.md) | Native Pod Certificates & `ClusterTrustBundle` (GA v1.37) |
| [structured-auth-user-namespaces.md](structured-auth-user-namespaces.md) | Structured AuthN/AuthZ (CEL) & Pod User Namespaces (`hostUsers: false`) |
| [secrets.md](secrets.md) | Secret management (etcd encryption, external secrets) |
| [cert-manager-trust-manager-openbao.md](cert-manager-trust-manager-openbao.md) | Modern PKI & secrets: `cert-manager`, `trust-manager` & `OpenBao` |
| [pod-security-admission.md](pod-security-admission.md) | PSA (replaced PodSecurityPolicy) |
| [admission-controllers.md](admission-controllers.md) | Admission controllers (PodSecurity, NamespaceLifecycle, etc.) |

## Advanced Policy & Enforcement

| File | Topic |
|------|-------|
| [opa-gatekeeper.md](opa-gatekeeper.md) | OPA / Gatekeeper (rego policy-as-code) |
| [kyverno.md](kyverno.md) | Kyverno (Kubernetes-native policy engine) |
| [kubewarden.md](kubewarden.md) | Kubewarden (WebAssembly/OCI policy engine) |
| [validating-admission-policy.md](validating-admission-policy.md) | In-process CEL validation (GA v1.30+) |
| [mutating-admission-policy.md](mutating-admission-policy.md) | In-process CEL mutation (GA v1.36) |
| [comparison-opa-kyverno-kubewarden.md](comparison-opa-kyverno-kubewarden.md) | Policy engine comparison |
| [tetragon-ebpf-security.md](tetragon-ebpf-security.md) | eBPF Runtime Security (`TracingPolicy` & Hubble L4/L7 flow visibility) |
| [kubescape-trivy-operator.md](kubescape-trivy-operator.md) | Continuous in-cluster compliance & scanning (`Kubescape` & `Trivy Operator`) |

## Security Architecture

```mermaid
graph TD
    A[User/Admin] --> B[Authenticate<br/>Who are you?]
    B --> C[Authorize<br/>RBAC / ABAC]
    C --> D[Admission Control<br/>Validate / Mutate]
    D --> E[Pod runs<br/>with ServiceAccount]
    E --> F[Runtime<br/>Falco / Seccomp]
```

## The Four Layers of Kubernetes Security

| Layer | Control | Component |
|-------|---------|-----------|
| **1. Identity** | Who is the user? | Certificate, token (Authenticate) |
| **2. Access** | What can they do? | RBAC (Role, RoleBinding, ServiceAccount) |
| **3. Admission** | Is this allowed to run? | Admission Controllers (PodSecurity, OPA) |
| **4. Runtime** | What happens at runtime? | SELinux, Seccomp, PSP/PSA, Falco |

## Key Questions

- **How is access controlled?** RBAC (Roles + Bindings) on authenticated users/service accounts
- **How are pods constrained?** Pod Security Admission (PSA) — replaced removed PodSecurityPolicy (v1.25)
- **How are secrets stored?** etcd (encrypted at rest), optionally externalized
- **How are requests validated?** Admission controllers (mutating + validating)
- **How are secrets injected into pods?** As env vars or mounted volumes

## Related Resources

- [Networking](../04-networking/README.md)
- [Cluster Operations](../08-cluster-operations/README.md)
- [Observability](../13-observability/README.md)