# SPIFFE & SPIRE (Cryptographic Workload Identity)

> **Category:** Security / Zero-Trust Identity

## What It Is

**SPIFFE** (Secure Production Identity Framework for Everyone) is a CNCF specification for workload identity, and **SPIRE** is its production runtime that automatically issues short-lived **X.509 / JWT SVIDs** (SPIFFE Verifiable Identity Documents) to Kubernetes Pods based on verified node and Pod attributes.

## Why It Exists

Static API keys, long-lived TLS certificates, and IP-based allowlists break down in dynamic clusters where Pods scale and move across nodes continuously. Even cloud IAM integrations (like IRSA) are provider-specific. SPIFFE/SPIRE gives every workload a portable, cryptographically attested identity (`spiffe://trust-domain/ns/prod/sa/payments`) for mutual TLS across multi-cloud, hybrid, and bare-metal clusters.

## Architecture

```mermaid
graph TD
    Server["SPIRE Server (Control Plane CA)"] -->|"syncs entries &amp; signs SVIDs"| Agent["SPIRE Agent DaemonSet"]
    API["kube-apiserver"] -->|"workload attestation (SA, UID, labels)"| Agent
    Agent -->|"exposes Workload API Unix socket"| Pod["App Pod (CSI / HostPath Socket)"]
    Pod -->|"presents X.509 SVID mTLS"| Peer["Peer Service / Envoy / Vault"]
```

## Key Features

- **Platform-Agnostic Identity**: Standard URI format `spiffe://<trust-domain>/<workload-path>` works identically across Kubernetes, VMs, and bare metal.
- **Zero Secret Zero**: Workloads receive SVIDs directly over a local Unix domain socket (`spire-agent.sock` via CSI driver) — no bootstrap tokens inside container images or Env vars.
- **Short-Lived Automatic Rotation**: Certificates rotate automatically (often hourly) with zero application downtime.
- **Mesh & Secret Broker Integration**: Integrates natively with Istio, Envoy SDS, Cilium, and HashiCorp Vault JWT auth.

## Code Example

```yaml
# ClusterSPIFFEID CR (using spire-controller-manager)
apiVersion: spire.spiffe.io/v1alpha1
kind: ClusterSPIFFEID
metadata:
  name: payments-workload-id
spec:
  spiffeIDTemplate: "spiffe://prod.example.org/ns/{{ .PodMeta.Namespace }}/sa/{{ .PodSpec.ServiceAccountName }}"
  namespaceSelector:
    matchLabels:
      spiffe-enabled: "true"
  workloadSelectorTemplates:
    - "k8s:sa:payments-sa"
```

```bash
# Install SPIRE via Helm (Hardened Chart)
helm upgrade --install -n spire-system --create-namespace spire-crds spire-crds \
  --repo https://spiffe.github.io/helm-charts-hardened
helm upgrade --install -n spire-system spire spire \
  --repo https://spiffe.github.io/helm-charts-hardened

# Verify attested workload entries
kubectl exec -n spire-system spire-server-0 -- /opt/spire/bin/spire-server entry show
```

## Best Practices

- Use the **SPIFFE CSI driver** (`csi.spiffe.io`) rather than raw `hostPath` mounts to expose the SPIRE Workload API socket safely to unprivileged Pods.
- Enforce **Pod Security Admission (`restricted`)** and least-privilege `ServiceAccount`s, since SPIRE attests Pods from `kubelet` metadata.
- Set up **SPIFFE Federation** when workloads in two separate trust domains (e.g., AWS + on-prem) need to verify each other's SVIDs.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Pod gets `No identity issued` | `ClusterSPIFFEID` selector does not match Pod labels/SA | Check `spire-server entry show` and `namespaceSelector` |
| Node attestation fails | `kubelet` certificate verification or node token mismatch | Inspect `spire-agent` logs for `k8s_psat` attestation errors |
| App does not pick up rotated SVID | App reads cert file once on startup instead of watching/SDS | Use Envoy SDS or `spiffe-helper` / Go `go-spiffe` SDK to reload live |

## SPIFFE/SPIRE vs Native Pod Certificates (v1.37 GA)

Starting in **Kubernetes v1.37**, native **[Pod Certificates & `ClusterTrustBundle`](pod-certificates.md)** (`certificates.k8s.io/v1`) let Pods obtain short-lived X.509 certs directly from `kubelet` without a node DaemonSet. Choose **SPIFFE/SPIRE** when you need:
- Unified identity across **Kubernetes + VMs + bare metal + multi-cloud** clusters
- Native **cross-trust-domain federation** and Envoy SDS / gRPC integration
- Rich workload selectors beyond Pod/ServiceAccount identity

## Related Concepts

- [Native Pod Certificates & `ClusterTrustBundle`](pod-certificates.md)
- [Modern PKI & OpenBao](cert-manager-trust-manager-openbao.md)
- [Service Accounts](service-accounts.md)
- [TLS Certificates](certificates.md)
- [Service Mesh Overview](../12-service-mesh/service-mesh.md)
- [Istio](../12-service-mesh/istio.md)
