# Kubernetes Alerting (Prometheus & Alertmanager)

> **Category:** Observability / Alerting

## What It Is

**Alerting in Kubernetes** evaluates time-series metrics (via **PrometheusRule** CRDs) and routes firing alerts through **Alertmanager** for deduplication, grouping, silencing, and delivery to Slack, PagerDuty, Opsgenie, or email.

## Why It Exists

Dashboards only help when someone is actively watching them. Production clusters need automated, symptom-driven notifications (like `CrashLoopBackOff`, `etcd` leader loss, certificate expiry, or SLO burn-rate violations) with grouping and inhibition so a single node outage triggers one actionable page instead of 500 pod alerts.

## Architecture

```mermaid
graph LR
    Prom["Prometheus Server"] -->|"evaluates PrometheusRule"| AM["Alertmanager"]
    AM -->|"groups, deduplicates, silences"| Route{"Routing Tree"}
    Route -->|"severity: critical"| PD["PagerDuty / On-Call"]
    Route -->|"severity: warning"| Slack["Slack Channel"]
    Route -->|"inhibition / silence"| Drop["Suppressed Alerts"]
```

## Key Features

- **Declarative Rules (`PrometheusRule`)**: Version-controlled PromQL alert expressions managed alongside workloads via GitOps.
- **Grouping & Deduplication**: Batches related alerts (e.g., by `cluster`, `namespace`, `alertname`) into a single notification.
- **Inhibition Rules**: Suppresses noisy downstream alerts (e.g., `KubePodNotReady`) when a root-cause alert (`KubeNodeNotReady`) is already firing.
- **Multi-Window Burn-Rate Alerts**: SLO-based alerting that catches fast error-budget burn without paging on brief transient blips.

## Code Example

```yaml
# PrometheusRule alerting on CrashLoopBackOff and high error rate
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: kubernetes-workload-alerts
  namespace: monitoring
  labels:
    release: kube-prometheus-stack
spec:
  groups:
    - name: workload.rules
      rules:
        - alert: KubePodCrashLooping
          expr: |
            max_over_time(kube_pod_container_status_waiting_reason{reason="CrashLoopBackOff"}[5m]) >= 1
          for: 10m
          labels:
            severity: warning
          annotations:
            summary: "Pod {{ $labels.namespace }}/{{ $labels.pod }} is crash looping"
            description: "Container {{ $labels.container }} has been in CrashLoopBackOff for >10m."
```

```bash
# Inspect active alerts and Alertmanager status
kubectl get prometheusrules -A
kubectl port-forward -n monitoring svc/kube-prometheus-stack-alertmanager 9093:9093
amtool --alertmanager.url=http://localhost:9093 alert query
```

## Best Practices

- **Page on symptoms, not causes**: Wake engineers up for user-facing SLO/availability impact or imminent outages (e.g., disk >90% full), not transient CPU spikes.
- **Always add `for:` duration** (e.g., `5m`–`15m`) to prevent flapping on brief restarts or rolling deployments.
- **Include a `runbook_url` annotation** on every critical alert linking to diagnostic steps.
- Run **Alertmanager in HA mode** (2–3 replicas forming a gossip mesh) and monitor Alertmanager itself with a dead-man's switch (`Watchdog` alert).

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `PrometheusRule` ignored by Prometheus | Labels do not match `ruleSelector` on the `Prometheus` CR | Match labels (e.g., `release: kube-prometheus-stack`) or set `ruleSelectorNilUsesHelmValues: false` |
| Alert storms during node drain | No inhibition rule for `KubeNodeNotReady` | Add Alertmanager `inhibit_rules` suppressing pod alerts when node is down |
| Missing notifications | Wrong receiver config or silenced matcher | Test routing with `amtool config routes test` |

## Related Concepts

- [Prometheus vs Datadog](comparison-prometheus-datadog.md)
- [Prometheus](prometheus.md)
- [Grafana](grafana.md)
- [Monitoring Fundamentals](monitoring-fundamentals.md)
- [OpenTelemetry](opentelemetry.md)
