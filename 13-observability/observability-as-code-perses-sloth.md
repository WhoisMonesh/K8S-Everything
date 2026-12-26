# Observability-as-Code (`Perses` & `Sloth`)

> **Category:** Observability / Dashboards & SLOs-as-Code

## What It Is

**`Perses`** (CNCF open-source dashboard-as-code platform) and **`Sloth`** (automated Prometheus SLO & multi-window burn-rate alert generator) bring GitOps rigor, typed schemas, and reusable standards to dashboards and alerting.

## Why It Exists

Hand-clicked Grafana JSON dashboards drift between environments, break during upgrades, and lack schema validation in PRs. Similarly, hand-writing multi-window, multi-burn-rate Prometheus SLO alerting rules (Google SRE workbook style) is tedious and error-prone. `Perses` and `Sloth` let teams define dashboards and SLOs declaratively in Git and validate them in CI.

## Architecture

```mermaid
flowchart LR
    Git["Git Repo (Dashboards &amp; SLO Specs)"] -->|"PR validation (percli / sloth)"| CI["CI Pipeline"]
    CI --> Sloth["Sloth Operator / CLI"]
    CI --> Perses["Perses Operator / Server"]
    Sloth -->|"generates PrometheusRule CRs"| Prom["Prometheus / VictoriaMetrics"]
    Perses -->|"queries PromQL / TraceQL"| Prom
    Perses --> UI["Versioned Dashboards &amp; Variables"]
```

## Tool Overview

| Tool | Role | Key Advantage |
|------|------|---------------|
| **`Perses`** | CNCF dashboard visualization & **dashboards-as-code** | Native Kubernetes CRDs (`PersesDashboard`), OpenTelemetry/Prometheus support, Cue/JSONnet/YAML validation, Apache-2.0 |
| **`Sloth`** | **SLO** specification → Prometheus recording & alert rules | Generates Google SRE multi-window burn-rate `PrometheusRule` manifests from ~15 lines of YAML |

## Code Example: `Sloth` `PrometheusServiceLevel`

```yaml
apiVersion: sloth.slok.dev/v1
kind: PrometheusServiceLevel
metadata:
  name: checkout-api-slo
  namespace: monitoring
spec:
  service: checkout-api
  labels:
    team: payments
  slos:
    - name: requests-availability
      objective: 99.9
      description: "99.9% of non-5xx HTTP requests succeed over 30 days."
      sli:
        events:
          errorQuery: sum(rate(http_requests_total{service="checkout-api",code=~"(5..)"}[{{.window}}]))
          totalQuery: sum(rate(http_requests_total{service="checkout-api"}[{{.window}}]))
      alerting:
        name: CheckoutHighErrorRate
        labels:
          severity: critical
        pageAlert:
          labels:
            severity: page
        ticketAlert:
          labels:
            severity: ticket
```

```bash
# Generate and validate PrometheusRule locally via Sloth CLI
sloth generate -i checkout-slo.yaml -o checkout-prometheus-rule.yaml

# Validate Perses dashboards in CI
percli lint -f ./dashboards/
```

## Best Practices

- **Page on burn rate, not raw errors** — Sloth's 2-window alerts (fast burn: 5m/1h page; slow burn: 6h/3d ticket) dramatically cut alert fatigue.
- **Version dashboards alongside the service** they observe so metrics renames and dashboard updates land in the same PR.
- **Use `Perses` variable templates** (`$cluster`, `$namespace`, `$service`) to eliminate duplicating identical dashboards per environment.
- Ensure your `totalQuery` uses `sum(rate(...))` with guards for low-traffic services to prevent false pages during quiet hours.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Sloth generates alerts that never fire | `service` label mismatch in PromQL selector | Verify exact label names directly in Prometheus before committing |
| Perses panel shows "No data" | Datasource proxy misconfigured or time-range mismatch | Check `PersesDatasource` CRD endpoint and test query via `percli` |
| Burn-rate alert flaps on tiny QPS | Low-volume endpoint produces noisy ratios | Add minimum request volume filter or extend objective window |

## Related Concepts

- [Observability Overview](observability.md)
- [Prometheus](prometheus.md)
- [Grafana](grafana.md)
- [Alerting](alerting.md)
- [Telemetry Pipelines & Continuous Profiling](telemetry-pipelines-profiling.md)
