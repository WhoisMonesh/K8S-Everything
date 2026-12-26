# Migrating from `ingress-nginx` to Gateway API

> **Category:** Networking / Migration Playbook (Post-March 2026 `ingress-nginx` Retirement)

## What It Is

A step-by-step migration guide for moving clusters off the **retired community `kubernetes/ingress-nginx` controller** (archived in **March 2026**) — and deprecated `service.spec.externalIPs` — onto **Kubernetes Gateway API** (`gateway.networking.k8s.io/v1`).

## Why It Exists

In **March 2026**, Kubernetes SIG Network and the Security Response Committee formally retired and archived `kubernetes/ingress-nginx`. While the core `networking.k8s.io/v1` Ingress API remains supported (feature-frozen) and commercial/separate NGINX builds (F5 `nginxinc/kubernetes-ingress`, **NGINX Gateway Fabric**) stay on separate lifecycles, running the unmaintained community controller leaves clusters exposed to unpatched CVEs and upgrade drift. Gateway API provides role-oriented, annotation-free L4/L7 routing (`GatewayClass`, `Gateway`, `HTTPRoute`, `GRPCRoute`).

## Architecture

```mermaid
graph LR
    DNS["DNS / External LB"] -->|"parallel cutover"| Old["Legacy ingress-nginx<br/>(retired Mar 2026)"]
    DNS -->|"new traffic"| New["Gateway API Controller<br/>(Envoy Gateway / Cilium / Istio / kgateway)"]
    Old --> Svc["Backend Services"]
    New -->|"HTTPRoute / GRPCRoute"| Svc
    Infra["Platform Team"] -->|"manages"| GW["GatewayClass &amp; Gateway"]
    Dev["App Teams"] -->|"manage independently"| HR["HTTPRoute"]
    GW --> New
    HR --> New
```

## Choosing a Replacement Controller

| Controller | Data Plane | Best For | Key Advantage |
|------------|-----------|----------|---------------|
| **Envoy Gateway** | Envoy | General-purpose Ingress replacement | CNCF-aligned reference Gateway API controller, strong `BackendTrafficPolicy` |
| **Cilium Gateway API** | Envoy / eBPF | Clusters already running Cilium CNI | Unified CNI + L4/L7 + Hubble observability, no extra ingress tier |
| **Istio** | Envoy (Sidecar or Ambient) | Service mesh + ingress combined | Single control plane for north-south & east-west mTLS |
| **kgateway** | Envoy | AI/LLM inference + API gateway | Rich Gateway API + `InferencePool` extension support |
| **NGINX Gateway Fabric** | NGINX | Teams wanting NGINX semantics | Minimal proxy behavior delta from NGINX |

## Annotation Translation Matrix

| `ingress-nginx` Annotation | Gateway API Equivalent |
|----------------------------|------------------------|
| `rewrite-target` | `HTTPRoute` `URLRewrite` filter (`ReplacePrefixMatch`) |
| `ssl-redirect: "true"` | Separate HTTP `HTTPRoute` with `RequestRedirect` (`scheme: https`, `301`) |
| `proxy-body-size` / timeouts | Controller policy CRD (e.g., Envoy Gateway `ClientTrafficPolicy` / `BackendTrafficPolicy`) |
| `limit-rps` / rate limiting | `BackendTrafficPolicy` rate-limit rules or `ext_authz` |
| `canary` / `canary-weight` | Native `backendRefs[].weight` on `HTTPRoute` |
| `auth-url` / `auth-signin` | `SecurityPolicy` (OIDC / ext-auth) |
| `service.spec.externalIPs` (deprecated v1.36) | `Service` `type: LoadBalancer`, MetalLB/kube-vip, or `Gateway` listener |

## Side-by-Side Migration Example

### Legacy `Ingress`

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web-ingress
  namespace: myapp
spec:
  ingressClassName: nginx
  rules:
    - host: app.example.com
      http:
        paths:
          - path: /api
            pathType: Prefix
            backend:
              service:
                name: api-svc
                port:
                  number: 80
```

### Modern `Gateway` + `HTTPRoute`

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: external-gw
  namespace: gateway-infra
spec:
  gatewayClassName: eg            # e.g., eg (Envoy Gateway), cilium, istio, nginx
  listeners:
    - name: https
      protocol: HTTPS
      port: 443
      tls:
        mode: Terminate
        certificateRefs:
          - name: app-example-tls
      allowedRoutes:
        namespaces:
          from: Selector
          selector:
            matchLabels:
              gateway-access: "true"
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: web-api-route
  namespace: myapp
spec:
  parentRefs:
    - name: external-gw
      namespace: gateway-infra
  hostnames:
    - app.example.com
  rules:
    - matches:
        - path:
            type: PathPrefix
            value: /api
      backendRefs:
        - name: api-svc
          port: 80
```

## Step-by-Step Zero-Downtime Cutover

1. **Inventory existing Ingresses & annotations** across all namespaces:
   ```bash
   kubectl get ingress -A -o json | jq -r '.items[] | "\(.metadata.namespace)/\(.metadata.name): \(.metadata.annotations // {} | keys | join(", "))"'
   ```
2. **Audit deprecated `service.spec.externalIPs`** (deprecated in Kubernetes v1.36):
   ```bash
   kubectl get svc -A -o json | jq -r '.items[] | select(.spec.externalIPs != null) | "\(.metadata.namespace)/\(.metadata.name): \(.spec.externalIPs)"'
   ```
3. **Install Gateway API Standard CRDs** and deploy your target controller **side-by-side** with `ingress-nginx` (separate LoadBalancer IP).
4. **Translate & verify** `HTTPRoute` rules against the new Gateway IP using `curl --resolve app.example.com:443:<NEW_LB_IP> https://app.example.com/api`.
5. **Shift DNS incrementally** (weighted records / low TTL), monitor 4xx/5xx/p99 latency for 48–72 hours.
6. **Decommission** `ingress-nginx` Deployment, RBAC, webhooks, and `IngressClass`.

## Best Practices

- **Never do a big-bang switch** — run both controllers in parallel behind separate LoadBalancer IPs.
- **Label namespaces** with `allowedRoutes.namespaces.from: Selector` instead of `All` in multi-tenant clusters.
- **Automate TLS** with `cert-manager` Gateway API integration (`gateway-shim`) and verify certificate renewal before DNS cutover.
- **Pin Gateway API CRD versions** and keep them aligned with your controller release matrix.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `HTTPRoute` status `Accepted: False` (`NotAllowedByListeners`) | Namespace missing label required by `Gateway.allowedRoutes` | Add matching label or adjust `allowedRoutes` selector |
| TLS secret rejected (`RefNotPermitted`) | `Gateway` references a Secret in another namespace without a `ReferenceGrant` | Create a `ReferenceGrant` in the Secret's namespace |
| 404 on rewritten paths | Old `rewrite-target` regex not replicated | Use `URLRewrite` filter or verify `PathPrefix` stripping semantics |

## Related Concepts

- [Gateway API](gateway-api.md)
- [Gateway API Implementations](gateway-api-implementations.md)
- [Gateway API Inference Extension](gateway-api-inference.md)
- [NGINX Ingress (Legacy)](nginx-ingress.md)
- [Ingress Controllers Comparison](comparison-ingress-controllers.md)
