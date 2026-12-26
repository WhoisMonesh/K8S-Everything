# Modern PKI & Secrets Stack (`cert-manager`, `trust-manager` & `OpenBao`)

> **Category:** Security / PKI & Secrets Management

## What It Is

A practical reference for combining **`cert-manager`** (automated X.509 issuance), **`trust-manager`** (cluster-wide CA bundle distribution), and **`OpenBao`** (the Linux Foundation open-source fork of HashiCorp Vault) with Kubernetes v1.37+ **[`ClusterTrustBundle`](../06-security/pod-certificates.md)** and [External Secrets Operator](external-secrets.md).

## Why It Exists

Operating TLS and secrets at scale requires two distinct lifecycles:
1. **Certificates & trust anchors** — issuing short-lived TLS certs and safely rotating root/intermediate CAs across every namespace without stale ConfigMaps.
2. **Dynamic secrets & KMS** — storing/generating database credentials, API keys, and encryption tokens outside `etcd` using a permissive open-source (MPL-2.0) secrets engine (**OpenBao**).

## Architecture

```mermaid
graph LR
    OB["OpenBao (MPL-2.0 Vault Fork)"] -->|"PKI Engine / KV / Dynamic Creds"| CM["cert-manager"]
    OB -->|"syncs secrets"| ESO["External Secrets Operator"]
    CM -->|"issues TLS certs"| Sec["TLS Secrets / Gateway Listeners"]
    TM["trust-manager"] -->|"publishes Bundle"| CTB["ConfigMap / ClusterTrustBundle (v1.37 GA)"]
    CTB -->|"mounted trust anchors"| Pods["Workloads"]
    ESO -->|"creates Secrets"| Pods
```

## Components Overview

| Tool | Role | Key Strength |
|------|------|--------------|
| **`cert-manager`** | Automates X.509 cert issuance & renewal (ACME, Vault/OpenBao, CA, Venafi) | Supports Ingress, **Gateway API**, CSI driver, and short-lived rotations |
| **`trust-manager`** | Distributes CA trust bundles (`Bundle` CRD) across namespaces | Eliminates manual CA ConfigMap copying; supports default OS bundles + custom roots |
| **`OpenBao`** | Community-governed **MPL-2.0** secrets & PKI engine (drop-in Vault fork) | Avoids BSL licensing changes; supports Kubernetes Auth, KV v2, PKI, Transit encryption |

## Code Examples

### `trust-manager` `Bundle` (Distribute Custom CA Safely)

```yaml
apiVersion: trust.cert-manager.io/v1alpha1
kind: Bundle
metadata:
  name: internal-ca-bundle
spec:
  sources:
    - useDefaultCAs: true
    - secret:
        name: internal-root-ca
        key: tls.crt
  target:
    configMap:
      key: root-certs.pem
    namespaceSelector:
      matchLabels:
        inject-internal-ca: "true"
```

### `cert-manager` `Issuer` Backed by OpenBao PKI

```yaml
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: openbao-pki
spec:
  vault:                              # OpenBao preserves Vault-compatible HTTP API
    server: https://openbao.security.svc:8200
    path: pki/sign/k8s-workloads
    auth:
      kubernetes:
        role: cert-manager
        mountPath: /v1/auth/kubernetes
        serviceAccountRef:
          name: cert-manager
```

```bash
# Check Certificate, Bundle, and ExternalSecret readiness
kubectl get certificates,bundles,externalsecrets -A
```

## Best Practices

- **Use `trust-manager` (or v1.37 `ClusterTrustBundle`)** for CA distribution — during CA rotation, include **both old and new root CAs** in the bundle before flipping issuers.
- **Keep `OpenBao` auto-unseal** backed by cloud KMS (AWS KMS, GCP KMS, Azure Key Vault) or Transit auto-unseal in HA Raft mode.
- Pair `cert-manager` **`gateway-shim`** with [Gateway API](../04-networking/gateway-api.md) listeners to eliminate manual Ingress TLS secret plumbing.
- Enforce **short certificate TTLs** (e.g., 24h–7d for internal mTLS) so renewals are exercised continuously rather than failing once a year.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `trust-manager` doesn't sync to a namespace | Missing namespace label matching `namespaceSelector` | Label the target namespace (`inject-internal-ca=true`) |
| `OpenBao` Issuer stuck `Ready: False` | Kubernetes Auth token reviewer misconfigured or wrong role name | Check `kubectl describe clusterissuer openbao-pki` and OpenBao audit logs |
| Renewal fails silently until expiry | Missing alert on `certmanager_certificate_expiration_timestamp_seconds` | Alert when cert expires in `< 7 days` (or `< 25%` of TTL) |

## Related Concepts

- [TLS Certificates](certificates.md)
- [Native Pod Certificates & `ClusterTrustBundle`](pod-certificates.md)
- [External Secrets Operator](external-secrets.md)
- [Secrets](secrets.md)
- [SPIFFE & SPIRE](spiffe-spire.md)
