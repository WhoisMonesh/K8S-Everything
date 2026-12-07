# In-Cluster Security Posture & Scanning (Kubescape & Trivy Operator)

> **Category:** Security / Continuous Compliance & Posture Management

## What It Is

While CI pipeline scanning catches issues before push, **in-cluster security operators**—such as CNCF **Kubescape** and Aqua **Trivy Operator**—continuously monitor **what is actually running in production** (deployed Pod specs, RBAC drift, outdated base images, exposed Secrets, and NSA/CISA/CIS Kubernetes compliance) and store audit findings directly as Kubernetes CRDs and Prometheus metrics.

## Why It Exists

| Problem Without Continuous In-Cluster Scanning | Solution via Kubescape / Trivy Operator |
|--------------------------------------------------|----------------------------------------|
| Container image scanned 3 weeks ago now has a critical zero-day CVE | Continuous re-scanning of running image digests produces fresh `VulnerabilityReport` CRDs automatically |
| Teams bypass CI or apply hotfixes with `kubectl edit` | Live cluster watcher flags `runAsRoot`, missing NetworkPolicies, or overly broad `ClusterRole` bindings |
| Compliance reports require slow manual `kube-bench` runs on SSH | Declarative CRDs + Grafana dashboards give live compliance scores per namespace |

## Architecture

```mermaid
flowchart TD
    Watch["Operator Watcher<br/>(Trivy Operator / Kubescape)"] -->|"Watches Pods, Deployments, RBAC"| API["kube-apiserver"]
    Watch -->|"Pulls new CVEs"| DB["Vulnerability DB"]
    Watch -->|"Writes CRDs"| CRDs["VulnerabilityReport<br/>ConfigAuditReport<br/>RbacAssessmentReport"]
    CRDs --> Prom["Prometheus / Grafana Alerts"]
    CRDs --> UI["Policy Reporter / Headlamp"]
```

## 1. Aqua Trivy Operator CRDs

Trivy Operator automatically scans workloads in watched namespaces and emits structured reports inside the cluster:

```bash
# Install Trivy Operator via Helm
helm repo add aqua https://aquasecurity.github.io/helm-charts/
helm install trivy-operator aqua/trivy-operator \
  --namespace trivy-system --create-namespace

# Query live workload CVEs & misconfigurations directly with kubectl
kubectl get vulnerabilityreports -A
kubectl get configauditreports -n production
kubectl get exposedsecretreports -A
kubectl get rbacassessmentreports -A
```

### Example Alert / Metric Workflow

Expose `trivy_image_vulnerabilities{severity="Critical"}` and `trivy_resource_configaudits{severity="High"}` to Prometheus so security teams alert when newly disclosed CVEs affect running Pods without waiting for the next CI build.

## 2. CNCF Kubescape (Framework Compliance + Reachability)

**Kubescape** checks the entire cluster (API server flags, control-plane pods, RBAC graphs, NetworkPolicies, and workload manifests) against industry frameworks:
- **NSA / CISA Kubernetes Hardening Guide**
- **MITRE ATT&CK® for Containers**
- **CIS Kubernetes Benchmark**

In addition, Kubescape's **eBPF relevancy engine** (`node-agent`) filters out image CVEs whose vulnerable libraries are **never loaded into memory** at runtime, drastically reducing alert fatigue.

```bash
# Run an instant framework posture scan locally or via CI
kubescape scan framework nsa --exclude-namespaces kube-system,kube-public
kubescape scan framework cis-v1.23-t1.0.1

# List in-cluster operator scan CRDs
kubectl get workloadconfigurationscansummaries,vulnerabilitymanifestsummaries -A
```

## Comparing CI Scanners vs In-Cluster Operators

| Tool / Layer | Trigger Timing | Scope | Output |
|--------------|----------------|-------|--------|
| **CI Image Scan** (`trivy image`, `grype`) | Pre-push / PR build | Single image filesystem/OS packages | SARIF / build failure |
| **Admission Policy** (`Kyverno`, `ValidatingAdmissionPolicy`) | `CREATE` / `UPDATE` API call | Blocks non-compliant specs & unsigned digests | Allow / Deny |
| **In-Cluster Operator** (`Trivy Operator`, `Kubescape`) | Continuous / Scheduled / On-Change | **Live cluster state**, RBAC, new zero-day CVEs on old running Pods | CRDs + Prometheus metrics |

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| etcd storage fills up in huge clusters | Thousands of `VulnerabilityReport` CRDs per historical ReplicaSet | Set `--set="operator.scanJobsConcurrentLimit=5"` and prune old ReplicaSets (`revisionHistoryLimit: 3`) |
| `ImagePullBackOff` on operator scan Jobs for private registries | Scan Jobs lack registry pull credentials | Configure `imagePullSecrets` or node IAM credentials on the Trivy scanner ServiceAccount |
| Alert fatigue from 500+ unexploitable OS CVEs | Scanning non-executed image packages | Enable VEX filtering or Kubescape runtime relevancy (`relevant` CVE prioritization) |

## Best Practices

1. **Combine all three gates** — scan in CI, enforce signatures/hardening at admission, and monitor drift + newly published CVEs continuously in-cluster.
2. **Keep `revisionHistoryLimit` small (2–3)** so dead ReplicaSets don't bloat in-cluster scan CRDs.
3. **Export findings to Prometheus/Alertmanager or SIEM** rather than expecting engineers to run `kubectl get` manually.

## Interview Questions

**Q: If we already scan every container image in CI/CD before push, why run Trivy Operator or Kubescape inside the cluster?**
A: Newly disclosed CVEs (like Log4Shell or OpenSSL zero-days) affect images that passed CI weeks ago and are still running in production. In-cluster operators also catch RBAC privilege creep and manual `kubectl` misconfigurations that never go through CI.

**Q: How does Kubescape reduce CVE noise on large clusters?**
A: Using an eBPF node agent, it checks which libraries/binaries are actually loaded and accessed by the running container at runtime, marking unreachable CVEs as non-relevant.

## Related Resources

- [Image Scanning in CI/CD](../11-supply-chain/image-scanning.md)
- [CIS Benchmarks](../docs/cis-benchmarks.md)
- [Security Hardening Guide](../docs/security-hardening-guide.md)
- [Kyverno](kyverno.md)
- [ValidatingAdmissionPolicy](validating-admission-policy.md)