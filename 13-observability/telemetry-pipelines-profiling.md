# Modern Telemetry Pipelines & Continuous Profiling

> **Category:** Observability / Scalable Pipelines & eBPF Profiling

## What It Is

At cluster scale, naive sidecar/Prometheus setups hit memory limits and billing spikes. Modern Kubernetes observability combines **lightweight collection pipelines** (**Grafana Alloy**, **Vector**, **OpenTelemetry Collector**), **high-cardinality backends** (**VictoriaMetrics**, **Loki**, **Tempo**), and **eBPF Continuous Profiling** (**Parca**, **Grafana Pyroscope**) for zero-instrumentation CPU/memory flamegraphs.

## Why It Exists

| Traditional Bottleneck | Modern Pattern |
|------------------------|----------------|
| Fluentd Ruby workers consume GiBs of RAM per node | Rust/Go collectors (**Vector** / **Fluent Bit** / **Grafana Alloy**) parse & filter logs with ~30–80 MiB RAM |
| Single Prometheus server OOMs on millions of active series | **VictoriaMetrics** / Prometheus Agent remote-write compresses TSDB series up to 5–10x |
| Metrics tell you CPU spiked, logs don't show which Go/Python function | **Continuous eBPF Profiling** captures always-on stack traces across all Pods |

## Architecture

```mermaid
flowchart LR
    Pods["Application Pods<br/>stdout logs + OTLP + CPU/Mem"] --> Agent["DaemonSet Collector<br/>Vector / Grafana Alloy"]
    Kernel["Linux Kernel perf / eBPF"] --> Prof["Parca / Pyroscope Agent<br/>~1% CPU overhead"]
    Agent -->|"Filtered Logs"| Loki["Loki / ClickHouse"]
    Agent -->|"Prom Remote Write / OTLP"| VM["VictoriaMetrics / Mimir"]
    Agent -->|"Tail-Sampled Traces"| Tempo["Tempo / Jaeger"]
    Prof -->|"pprof Flamegraphs"| UI["Grafana Explore Profiles"]
    Loki --> UI
    VM --> UI
    Tempo --> UI
```

## 1. High-Efficiency Log & Metric Pipelines (`Vector` / `Grafana Alloy`)

**Vector** (Datadog open-source, Rust) and **Grafana Alloy** (OpenTelemetry-native unified agent) collect Kubernetes logs, host metrics, and OTLP telemetry while dropping noisy debug lines *before* ingestion charges apply.

```yaml
# Example Vector transform: drop healthcheck logs and extract Pod metadata
transforms:
  drop_healthchecks:
    type: filter
    inputs:
      - kubernetes_logs
    condition: '!match(string!(.message), r"/healthz|/readyz")'
```

### Collector Comparison

| Tool | Language | Strengths | Best Fit |
|------|----------|-----------|----------|
| **Vector** | Rust | Blazing VRL log filtering, low RAM, multi-sink routing | High-volume log/metric shaping before SIEM/Loki |
| **Grafana Alloy** | Go | Native OTel Collector + Prometheus scrape + eBPF profiling in one agent | Standardized Grafana LGTM stacks |
| **Fluent Bit** | C | Tiny footprint (< 20 MiB) | Edge / k3s / bare-minimum log forwarding |
| **OTel Collector** | Go | Vendor-neutral standard (traces + metrics + logs) | Multi-vendor telemetry pipelines & tail sampling |

## 2. Scalable TSDB Storage (`VictoriaMetrics`)

**VictoriaMetrics** runs as either a drop-in single binary (`vmsingle`) or distributed cluster (`vminsert`/`vmstorage`/`vmselect`) compatible with Prometheus `ServiceMonitor`/`PodMonitor` CRDs via its operator (`VMAgent` + `VMServiceScrape`):

- **MetricsQL** extends PromQL cleanly with better missing-data handling and rollup defaults.
- **High compression & deduplication** make long-term retention (months/years) affordable without Thanos sidecar complexity.

## 3. Continuous Profiling (`Parca` & `Grafana Pyroscope`)

Continuous profiling runs an eBPF `perf_event` DaemonSet on worker nodes to sample call stacks (~19 Hz, < 1% CPU) across compiled (Go, Rust, C++) and JIT/interpreted runtimes—producing historical **flamegraphs** for any Pod or incident window *after* it happens.

```yaml
# DaemonSet privileges typically required for node-wide eBPF profiling
securityContext:
  privileged: true        # or CAP_PERFMON + CAP_BPF + CAP_SYS_PTRACE on modern kernels
```

### Connecting Signals via Exemplars

Link **Metric → Trace → Profile**: a Prometheus latency histogram attaches a `trace_id` **exemplar** pointing to Tempo, which links directly to Pyroscope's CPU flamegraph for the exact span duration.

## Verification & Debugging

```bash
# Check Collector / Vector DaemonSet memory usage across nodes
kubectl top pods -n monitoring -l app.kubernetes.io/name=vector

# Query VictoriaMetrics cardinality top offenders
curl -s http://vmsingle.monitoring.svc:8428/api/v1/status/tsdb | jq '.data.seriesCountByMetricName[:10]'
```

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| Skyrocketing metrics bill / TSDB OOM | Unbounded label cardinality (`user_id`, `pod_ip`, `request_id`) | Drop or relabel high-cardinality labels in `Alloy`/`VMAgent` `relabel_configs` |
| Missing symbol names in eBPF flamegraphs | Stripped binaries without DWARF debuginfo | Upload debug symbols in CI or ship `.gopclntab`/build-id metadata |
| Duplicate metrics in HA scrape | Two active Prometheus/VMAgent replicas writing without dedup | Enable `-dedup.minScrapeInterval` on VictoriaMetrics or shard targets with `StatefulSet` hashmod |

## Best Practices

1. **Filter & aggregate at the node edge** — drop `/healthz`, `/metrics`, and debug chatter before shipping across AZs.
2. **Audit cardinality weekly** — enforce `metricRelabelings` guardrails against unbounded labels.
3. **Enable continuous eBPF profiling in staging and prod** — catch memory leaks and mutex contention long before OOMKills.

## Interview Questions

**Q: Why add continuous eBPF profiling if you already have Prometheus metrics and OpenTelemetry tracing?**
A: Metrics tell you CPU or latency increased; traces show which microservice span was slow; continuous profiling pinpoints the exact function, line of code, and memory allocation causing it—even for uninstrumented code.

**Q: How can you curb Kubernetes logging and metric storage costs without losing visibility?**
A: Drop healthcheck/noisy logs at the DaemonSet collector (`Vector`/`Alloy`), use tail-based sampling in OTel so 100% of error traces are kept while normal traffic is sampled, and strip high-cardinality labels before TSDB ingestion.

## Related Resources

- [Monitoring Fundamentals](monitoring-fundamentals.md)
- [Prometheus](prometheus.md)
- [Logging Architecture](logging.md)
- [OpenTelemetry](opentelemetry.md)
- [Performance Tuning Guide](../docs/performance-tuning-guide.md)