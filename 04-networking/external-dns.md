# ExternalDNS (Automated Kubernetes DNS)

> **Category:** Networking / Service Discovery & Automation

## What It Is

**ExternalDNS** is a Kubernetes controller that watches `Service`, `Ingress`, and `Gateway API` (`HTTPRoute` / `Gateway`) resources and automatically creates, updates, and cleans up **public or private DNS records** in Route 53, Cloud DNS, Azure DNS, Cloudflare, or RFC2136 DNS servers.

## Why It Exists

CoreDNS handles *internal* cluster DNS (`my-svc.ns.svc.cluster.local`), while cloud/ingress load balancers get dynamic IPs or CNAMEs. Without ExternalDNS, teams must manually update DNS records (or run separate Terraform applies) every time a new `Ingress` or `HTTPRoute` is deployed. ExternalDNS turns Kubernetes manifests into the single source of truth for external DNS, pairing directly with **cert-manager** (covered in [TLS Certificates](../06-security/certificates.md#cert-manager-automated-certs)) for end-to-end automated domains + TLS.

## Architecture

```mermaid
graph LR
    User["App Team"] -->|"applies Ingress / HTTPRoute / Service"| API["kube-apiserver"]
    EDNS["ExternalDNS Controller"] -->|"watches hostnames &amp; LB IPs"| API
    EDNS -->|"upserts A / CNAME / TXT ownership records"| DNS["Route 53 / Cloudflare / Cloud DNS"]
    CM["cert-manager"] -.->|"issues TLS cert for same hostname"| API
```

## Key Features

- **Multi-Source Discovery**: Supports `Ingress`, `Service` (`LoadBalancer`/`NodePort`), Gateway API (`HTTPRoute`, `GRPCRoute`, `TLSRoute`), and `DNSEndpoint` CRDs.
- **Ownership Tracking (`TXT` Registry)**: Writes companion `TXT` records so ExternalDNS never overwrites or deletes DNS records managed outside Kubernetes.
- **Sync Policies**: Choose `upsert-only` (never delete records automatically — safest starting mode) or `sync` (full lifecycle including deletion).
- **Domain Filtering**: Restrict management strictly to approved zones (`--domain-filter=apps.example.com`).

## Code Example

```yaml
# Ingress automatically registered in DNS by ExternalDNS
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web-app
  annotations:
    external-dns.alpha.kubernetes.io/hostname: api.example.com
    external-dns.alpha.kubernetes.io/ttl: "60"
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  ingressClassName: nginx
  tls:
    - hosts: [api.example.com]
      secretName: api-example-tls
  rules:
    - host: api.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: api-svc
                port:
                  number: 80
```

```bash
# Deploy ExternalDNS via Helm (AWS Route 53 example with IRSA)
helm repo add external-dns https://kubernetes-sigs.github.io/external-dns/
helm install external-dns external-dns/external-dns \
  --namespace external-dns --create-namespace \
  --set provider.name=aws \
  --set policy=upsert-only \
  --set domainFilters[0]=example.com \
  --set txtOwnerId=prod-eks-cluster
```

## Best Practices

- Start with **`--policy=upsert-only`** in production until you verify `--txt-owner-id` uniqueness across clusters.
- Always set a **unique `--txt-owner-id`** per cluster sharing a DNS zone so one cluster does not delete another cluster's records.
- Restrict permissions with **`--domain-filter`** and scoped cloud IAM policies (only target Hosted Zones).

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| DNS record never created | LoadBalancer IP/hostname not yet populated on `Ingress.status` | Verify Ingress controller updates `.status.loadBalancer` and check `external-dns` logs |
| Records flip-flop between two clusters | Two clusters share the same `--txt-owner-id` and hostname | Assign distinct `--txt-owner-id` values or separate subdomains per cluster |
| Stale DNS records left behind | `policy` set to `upsert-only` | Manually prune or switch to `sync` once ownership isolation is verified |

## Related Concepts

- [CoreDNS](coredns.md)
- [Ingress](ingress.md)
- [Gateway API](gateway-api.md)
- [TLS Certificates & cert-manager](../06-security/certificates.md)
