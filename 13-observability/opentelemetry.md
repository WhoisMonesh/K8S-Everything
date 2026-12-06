# OpenTelemetry on Kubernetes

> **Category:** Observability / Telemetry Pipeline

## What It Is

**OpenTelemetry (OTel)** is a CNCF vendor-neutral standard and instrumentation toolkit for collecting **traces, metrics, and logs** — deployed on Kubernetes via the **OpenTelemetry Operator** and **OpenTelemetry Collector**.

## Why It Exists

Running separate proprietary agents for Prometheus metrics, Fluent Bit logs, and Jaeger/Datadog traces duplicates CPU/memory overhead and locks teams into vendor SDKs. OpenTelemetry unifies all three signals behind a single OTLP protocol (`4317` gRPC / `4318` HTTP) and lets you transform, filter, sample, and route telemetry to any backend without changing application code.

## Architecture

```mermaid
graph LR
    App["Instrumented Pods (OTel SDK)"] -->|"OTLP gRPC/HTTP"| Agent["OTel Collector DaemonSet (Node Agent)"]
    K8s["kubelet / Host / K8s Events"] --> Agent
    Agent -->|"batch / enrich k8s attributes"| GW["OTel Collector Deployment (Gateway)"]
    GW -->|"metrics"| Prom["Prometheus / Mimir"]
    GW -->|"traces"| Tempo["Tempo / Jaeger"]
    GW -->|"logs"| Loki["Loki / Elasticsearch"]
```

## Key Features

- **Zero-Code Auto-Instrumentation**: The OpenTelemetry Operator injects Java, Python, Node.js, Go, and .NET instrumentation automatically via Pod annotations.
- **Dual Deployment Topology**: Run as a **DaemonSet** (node-local log/host collection + low-latency OTLP endpoint) forwarding to a central **Deployment** gateway (tail sampling, retries, PII scrubbing).
- **`k8sattributes` Processor**: Automatically enriches every span, metric, and log with `k8s.pod.name`, `k8s.namespace.name`, `k8s.deployment.name`, and labels.
- **Vendor Portability**: Export simultaneously to Prometheus, Grafana Tempo, Loki, Datadog, or Honeycomb.

## Code Example

```yaml
# OpenTelemetryCollector CR (gateway mode)
apiVersion: opentelemetry.io/v1beta1
kind: OpenTelemetryCollector
metadata:
  name: otel-gateway
  namespace: observability
spec:
  mode: deployment
  replicas: 2
  config:
    receivers:
      otlp:
        protocols:
          grpc:
            endpoint: 0.0.0.0:4317
          http:
            endpoint: 0.0.0.0:4318
    processors:
      k8sattributes: {}
      memory_limiter:
        check_interval: 1s
        limit_mib: 512
      batch: {}
    exporters:
      otlp/tempo:
        endpoint: tempo.observability.svc:4317
    service:
      pipelines:
        traces:
          receivers: [otlp]
          processors: [memory_limiter, k8sattributes, batch]
          exporters: [otlp/tempo]
```

```bash
# Install OpenTelemetry Operator via Helm (requires cert-manager)
helm repo add open-telemetry https://open-telemetry.github.io/opentelemetry-helm-charts
helm install opentelemetry-operator open-telemetry/opentelemetry-operator \
  --namespace observability --create-namespace
```

## Best Practices

- Always configure the **`memory_limiter` processor** first in every pipeline to prevent OOMKills during traffic/trace bursts.
- Use **`batch` processor** before exporters to reduce network calls and backend ingestion overhead.
- Perform **tail-based sampling** in the centralized Gateway Collector (using `groupbytrace` / load-balancing exporter) rather than DaemonSet agents so all spans of a trace hit the same collector.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Collector OOMKilled under load | Missing `memory_limiter` or unbounded queues | Enable `memory_limiter` at ~80% of container memory limit and cap `sending_queue` |
| Missing `k8s.pod.name` metadata | Collector RBAC lacks `get/list/watch` on pods/replicasets | Grant ClusterRole permissions required by `k8sattributesprocessor` |
| Auto-instrumentation not injected | Missing `Instrumentation` CR or annotation on Pod template | Check `instrumentation.opentelemetry.io/inject-python: "true"` and Operator logs |

## Related Concepts

- [Observability Overview](observability.md)
- [Distributed Tracing](tracing.md)
- [Logging](logging.md)
- [Prometheus](prometheus.md)
- [Alerting](alerting.md)
