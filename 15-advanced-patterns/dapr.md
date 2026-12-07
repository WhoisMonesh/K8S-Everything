# Dapr (Distributed Application Runtime)

> **Category:** Advanced Patterns / Microservice Building Blocks

## What It Is

**Dapr** (Distributed Application Runtime, CNCF-graduated) provides **portable microservice building blocks**—service-to-service invocation, pub/sub messaging, state management, distributed locks, bindings, and secret retrieval—through a **sidecar (`daprd`)** over standard HTTP or gRPC APIs on localhost.

## Why It Exists

Every polyglot microservice team keeps re-implementing vendor SDKs for Redis state stores, Kafka consumers, retry backoff loops, mTLS discovery, and secret lookups.

| Without Dapr | With Dapr (`daprd` Sidecar) |
|--------------|-----------------------------|
| App imports AWS SQS, Redis, and Vault SDKs directly | App calls `http://localhost:3500/v1.0/publish/orders-pubsub/orders` |
| Swapping Kafka for RabbitMQ requires rewriting application code | Swap a declarative Kubernetes `Component` YAML file—**zero app code changes** |
| Local laptop setup differs from prod EKS/GKE | Run the exact same Dapr APIs locally with Redis/Docker and deploy to Kubernetes with cloud backends |

## Architecture

```mermaid
flowchart LR
    App["App Container<br/>HTTP/gRPC localhost:3500"] <-->|"Localhost API"| Sidecar["daprd Sidecar"]
    Sidecar <-->|"State API"| State["Redis / PostgreSQL / DynamoDB"]
    Sidecar <-->|"Pub/Sub API"| Broker["Kafka / RabbitMQ / SNS-SQS"]
    Sidecar <-->|"mTLS Service Invocation"| Other["Target App + daprd"]
    Ctrl["Dapr Control Plane<br/>Operator + Sentry mTLS + Placement"] --> Sidecar
```

## Kubernetes Pod Annotations & `Component` CRD

Enable the Dapr sidecar injector on a Deployment via annotations, and bind portable `Component` resources separately:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: checkout-service
  namespace: shop
spec:
  replicas: 2
  selector:
    matchLabels:
      app: checkout
  template:
    metadata:
      labels:
        app: checkout
      annotations:
        dapr.io/enabled: "true"
        dapr.io/app-id: "checkout-service"
        dapr.io/app-port: "8080"
        dapr.io/enable-metrics: "true"
    spec:
      containers:
        - name: app
          image: ghcr.io/company/checkout:1.2.0
          ports:
            - containerPort: 8080
---
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: orders-pubsub
  namespace: shop
spec:
  type: pubsub.kafka
  version: v1
  metadata:
    - name: brokers
      value: "events-kafka-kafka-bootstrap.streaming.svc:9092"
    - name: consumerGroup
      value: "checkout"
scopes:
  - checkout-service
```

## Dapr Core Building Blocks

| Building Block | Endpoint / Purpose | Common Backing Stores |
|----------------|-------------------|-----------------------|
| **Service Invocation** | Resilient RPC with retries, mTLS & tracing | Built-in (`daprd` -> `daprd`) |
| **State Management** | Key/value state + ETags + actors | Redis, PostgreSQL, DynamoDB, Cosmos DB |
| **Pub/Sub** | At-least-once event messaging + dead-letter topics | Kafka, NATS JetStream, RabbitMQ, GCP Pub/Sub |
| **Secrets** | Unified secret reads across stores | Kubernetes Secrets, AWS Secrets Manager, Vault |
| **Bindings & Jobs** | Cron triggers and external SaaS/queue triggers | Kafka, S3, Cron, Twilio |

## Dapr vs Service Mesh (Istio / Linkerd)

Dapr and a Service Mesh overlap on mTLS service invocation and retries, but solve different layers:
- **Service Mesh** operates **transparently at the network layer** (L4/L7) without app code calling mesh APIs.
- **Dapr** acts as an **explicit developer runtime API** inside the Pod for application concerns (state, pub/sub brokers, distributed locks, actors, bindings). Many teams run **Cilium/Ambient for network mTLS + Dapr strictly for state/pub-sub**.

## Commands & Debugging

```bash
# Check Dapr control plane and component status
dapr status -k
kubectl get components,subscriptions -n shop

# Tail daprd sidecar logs separately from your app container
kubectl logs -n shop deploy/checkout-service -c daprd
```

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| Sidecar missing on Pod | `dapr-sidecar-injector` down or missing `dapr.io/enabled: "true"` annotation | Verify `kubectl get pods -n dapr-system` and Pod template annotations |
| App gets connection refused on `localhost:3500` during startup | App boots faster than `daprd` sidecar readiness | Retry localhost `/v1.0/healthz` on app startup or configure sidecar startup ordering |
| Unauthorized pub/sub access across apps | Missing `scopes` restriction on sensitive `Component` specs | Always set explicit `scopes:` on every Dapr `Component` |

## Best Practices

1. **Always scope `Component` CRDs with `scopes:`** so unrelated Pods in a namespace cannot read sensitive secret stores or pub/sub topics.
2. **Disable unnecessary features** (`dapr.io/enable-api-logging`) in noisy prod workloads and export OTel metrics/traces cleanly.
3. **Avoid double-mTLS overhead** if running Dapr side-by-side with an existing Service Mesh—configure Dapr + mesh boundaries intentionally.

## Interview Questions

**Q: How is Dapr different from Istio?**
A: Istio is a network-layer service mesh transparent to application code (mTLS, L7 traffic splitting). Dapr provides explicit developer APIs over localhost for application-level state management, pub/sub messaging, actors, and external bindings.

**Q: How does Dapr decouple an application from cloud vendor lock-in?**
A: Application code talks only to Dapr's portable localhost API (`/v1.0/state/...`, `/v1.0/publish/...`). Switching from Redis locally to DynamoDB or Kafka in production requires changing only the Kubernetes `Component` YAML.

## Related Resources

- [Pod Patterns (Sidecar, Ambassador, Adapter)](pod-patterns.md)
- [Service Mesh Overview](../12-service-mesh/service-mesh.md)
- [Stateful Operators & Databases](stateful-operators-databases.md)
- [KEDA Event-Driven Autoscaling](../03-workloads/keda.md)