# Progressive Delivery (Argo Rollouts & Flagger)

> **Category:** CI/CD & GitOps / Automated Release Engineering

## What It Is

**Progressive Delivery** automates canary and blue-green releases using live observability metrics (error rates, P99 latency, saturation) rather than blind `RollingUpdate` pod replacement. **Argo Rollouts** and **Flux Flagger** shift small slices of traffic via Gateway API, Ingress, or Service Mesh, evaluate queries against Prometheus/Datadog, and **promote or roll back automatically**.

## Why It Exists

Standard Kubernetes `Deployment` rolling updates only verify readiness probes and shift traffic strictly by Pod replica count (e.g., 25% of Pods = 25% of traffic). You cannot:
- Route precisely 5% of production traffic to v2 first
- Automatically abort a rollout when HTTP 5xx rate spikes or latency doubles
- Hold a release at an automated or manual gate while keeping canary headers routable

## Architecture

```mermaid
flowchart LR
    Git["GitOps (Argo CD / Flux)"] -->|"updates Rollout / Canary"| Ctrl["Argo Rollouts / Flagger"]
    Ctrl -->|"shifts 5% -> 25% -> 100%"| GW["Gateway API HTTPRoute / Mesh"]
    GW --> Stable["Stable Pods (v1)"]
    GW --> Canary["Canary Pods (v2)"]
    Ctrl -->|"queries error rate &amp; P99 latency"| Prom["Prometheus / Datadog"]
    Prom -->|"Pass: promote"| Ctrl
    Prom -->|"Fail: instant rollback"| Ctrl
```

## Argo Rollouts Example (Canary + Prometheus Analysis)

```yaml
apiVersion: argoproj.io/v1alpha1
kind: AnalysisTemplate
metadata:
  name: success-rate
  namespace: payments
spec:
  args:
    - name: service-name
  metrics:
    - name: http-success-rate
      interval: 1m
      successCondition: result[0] >= 0.99
      failureLimit: 2
      provider:
        prometheus:
          address: http://prometheus-operated.monitoring.svc:9090
          query: |
            sum(rate(http_requests_total{service="{{args.service-name}}",status!~"5.."}[2m]))
            / sum(rate(http_requests_total{service="{{args.service-name}}"}[2m]))
---
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: checkout-api
  namespace: payments
spec:
  replicas: 6
  selector:
    matchLabels:
      app: checkout-api
  template:
    metadata:
      labels:
        app: checkout-api
    spec:
      containers:
        - name: api
          image: ghcr.io/company/checkout-api:2.4.0
          ports:
            - containerPort: 8080
  strategy:
    canary:
      canaryService: checkout-canary
      stableService: checkout-stable
      trafficRouting:
        plugins:
          argoproj-labs/gatewayAPI:
            httpRoute: checkout-route
            namespace: payments
      steps:
        - setWeight: 10
        - pause: { duration: 2m }
        - analysis:
            templates:
              - templateName: success-rate
            args:
              - name: service-name
                value: checkout-canary
        - setWeight: 50
        - pause: { duration: 5m }
        - setWeight: 100
```

## Flagger Example (`Canary` CRD for Flux Environments)

Flagger watches an existing standard `Deployment`, auto-creates `-primary` and `-canary` Services/Deployments, and runs Prometheus load/metric gates:

```yaml
apiVersion: flagger.app/v1beta1
kind: Canary
metadata:
  name: checkout-api
  namespace: payments
spec:
  targetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: checkout-api
  service:
    port: 80
    targetPort: 8080
    gatewayRefs:
      - name: prod-gateway
        namespace: ingress-system
  analysis:
    interval: 1m
    threshold: 3
    maxWeight: 50
    stepWeight: 10
    metrics:
      - name: request-success-rate
        thresholdRange:
          min: 99
        interval: 1m
```

## Argo Rollouts vs Flagger

| Feature | Argo Rollouts | Flagger (Flux) |
|---------|---------------|----------------|
| **Primary Workload Resource** | Custom `Rollout` CRD replacing `Deployment` | Wraps an existing `Deployment` with a `Canary` CRD |
| **GitOps Pairing** | Argo CD (first-class UI & health checks) | Flux CD (native CNCF pairing) |
| **Traffic Providers** | Gateway API, Istio, NGINX, ALB, Linkerd, Envoy | Gateway API, Istio, Linkerd, NGINX, Contour, Cilium |
| **Step Control** | Arbitrary `steps` (weights, pauses, inline `analysis`, webhooks) | Fixed-cadence `stepWeight` up to `maxWeight`, A/B & mirroring |
| **Testing Without Traffic** | Experiments (`kind: Experiment`) | Webhooks (`pre-rollout`, `rollout` synthetic load tests) |

## CLI & GitOps Commands

```bash
# Watch progressive rollout steps & analysis live
kubectl argo rollouts get rollout checkout-api -n payments --watch

# Manually promote a paused step or abort an unhealthy canary
kubectl argo rollouts promote checkout-api -n payments
kubectl argo rollouts abort checkout-api -n payments

# Flagger status check
kubectl get canaries -n payments
```

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| Analysis fails immediately on low-traffic services | Denominator of error-rate PromQL is `0` (`NaN`) | Handle empty traffic via `or vector(1)` in PromQL or inject synthetic load via webhook/pre-rollout |
| Traffic weight stays at 0% with Gateway API | Controller missing RBAC to patch `HTTPRoute` or unsupported controller plugin | Verify `Gateway` / `HTTPRoute` status conditions and controller RBAC permissions |
| Argo CD shows `OutOfSync` during canary | Argo CD fighting mutating traffic-weight fields | Configure `ignoreDifferences` or use Argo Rollouts + Gateway API plugin natively |

## Best Practices

1. **Always check sample size before error rate** — avoid aborting or promoting from 1 stray request.
2. **Enforce `RevisionHistoryLimit` and `maxSurge`** cleanly so rollback images stay pulled on nodes.
3. **Prefer Gateway API `HTTPRoute` weights** over vendor-specific Ingress annotations for portable traffic splitting.

## Interview Questions

**Q: Why use Argo Rollouts or Flagger instead of standard Kubernetes `Deployment` rolling updates?**
A: `Deployment` lacks fine-grained L7 traffic percentage shifting and automated metric-driven rollback. Progressive delivery shifts precise traffic slices and automatically aborts if error rate or latency degrades.

**Q: When do you pick Flagger over Argo Rollouts?**
A: Flagger lets teams keep standard `Deployment` manifests and pairs naturally with Flux, whereas Argo Rollouts provides richer multi-step pipelines, experiments, and native UI integration with Argo CD.

## Related Resources

- [Deployment Strategies](../03-workloads/deployment-strategies.md)
- [Blue-Green & Canary Patterns](../15-advanced-patterns/blue-green-canary.md)
- [Argo CD](argo-cd.md)
- [Flux CD](flux.md)
- [Gateway API](../04-networking/gateway-api.md)