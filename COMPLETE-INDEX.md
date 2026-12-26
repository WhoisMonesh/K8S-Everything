# Complete Kubernetes Components Index

> The exhaustive list of all Kubernetes concepts, components, tools, and patterns in this repository. **Every link points to a real, documented file.**

## Legend

| Legend | Meaning |
|--------|---------|
| ✅ | Documented — detailed architecture, YAML examples, commands, best practices, interview Q&A |

---

## Category Map

| # | Category | Directory | Documents |
|---|----------|-----------|-----------|
| 1 | Core Concepts | [01-core-concepts](01-core-concepts) | [README](01-core-concepts/README.md) + 16 docs |
| 2 | Architecture | [02-architecture](02-architecture) | [README](02-architecture/README.md) + 12 docs |
| 3 | Workloads | [03-workloads](03-workloads) | [README](03-workloads/README.md) + 16 docs |
| 4 | Networking | [04-networking](04-networking) | [README](04-networking/README.md) + 22 docs |
| 5 | Storage | [05-storage](05-storage) | [README](05-storage/README.md) + 10 docs |
| 6 | Security | [06-security](06-security) | [README](06-security/README.md) + 25 docs |
| 7 | Scheduling & Autoscaling | [07-scheduling-autoscaling](07-scheduling-autoscaling) | [README](07-scheduling-autoscaling/README.md) + 15 docs |
| 8 | Cluster Operations | [08-cluster-operations](08-cluster-operations) | [README](08-cluster-operations/README.md) + 18 docs |
| 9 | Cloud Integrations | [09-cloud-integrations](09-cloud-integrations) | [README](09-cloud-integrations/README.md) + 8 docs |
| 10 | Package Management | [10-package-management](10-package-management) | [README](10-package-management/README.md) + 9 docs |
| 11 | CI/CD & GitOps | [11-ci-cd-gitops](11-ci-cd-gitops) | [README](11-ci-cd-gitops/README.md) + 9 docs |
| 11b | Supply Chain Security | [11-supply-chain](11-supply-chain) | [README](11-supply-chain/README.md) + 3 docs |
| 12 | Service Mesh | [12-service-mesh](12-service-mesh) | [README](12-service-mesh/README.md) + 7 docs |
| 13 | Observability | [13-observability](13-observability) | [README](13-observability/README.md) + 11 docs |
| 14 | Troubleshooting | [14-troubleshooting](14-troubleshooting) | [README](14-troubleshooting/README.md) + 4 docs + [incidents/](14-troubleshooting/incidents) (49 case studies + README) |
| 15 | Advanced Patterns | [15-advanced-patterns](15-advanced-patterns) | [README](15-advanced-patterns/README.md) + 19 docs + chaos-lab |
| 16 | Interview Prep | [16-interview-prep](16-interview-prep) | [README](16-interview-prep/README.md) + 19 docs |
| 17 | Company Cases | [17-company-cases](17-company-cases) | [README](17-company-cases/README.md) + 32 docs |
| 18 | Learning & Reference | [docs](docs) | [README](docs/README.md) + 9 docs |
| 19 | Cheat Sheets | [cheat-sheets](cheat-sheets) | [README](cheat-sheets/README.md) + 8 docs |
| 20 | Examples | [examples](examples) | [README](examples/README.md) + 54 manifests & tutorials |

**Total: 21 sections, 366 Markdown documents + 42 YAML/script examples.**

---

## 1. Core Concepts (01-core-concepts)

| # | Concept | File |
|---|---------|------|
| 1 | Kubernetes | [kubernetes.md](01-core-concepts/kubernetes.md) |
| 2 | Pod | [pods.md](01-core-concepts/pods.md) |
| 3 | Pod Lifecycle | [pod-lifecycle.md](01-core-concepts/pod-lifecycle.md) |
| 4 | ReplicaSet | [replicasets.md](01-core-concepts/replicasets.md) |
| 5 | Deployment | [deployments.md](01-core-concepts/deployments.md) |
| 6 | Namespace | [namespaces.md](01-core-concepts/namespaces.md) |
| 7 | Service | [services.md](01-core-concepts/services.md) |
| 8 | Label & Selector | [labels-selectors.md](01-core-concepts/labels-selectors.md) |
| 9 | Annotation | [annotations.md](01-core-concepts/annotations.md) |
| 10 | ConfigMap | [configmaps.md](01-core-concepts/configmaps.md) |
| 11 | Secret | [secrets.md](01-core-concepts/secrets.md) |
| 12 | Volume | [volumes.md](01-core-concepts/volumes.md) |
| 13 | PersistentVolume & PVC | [persistent-volumes.md](01-core-concepts/persistent-volumes.md) |
| 14 | Resource Quota | [resource-quotas.md](01-core-concepts/resource-quotas.md) |
| 15 | Limit Range | [limit-ranges.md](01-core-concepts/limit-ranges.md) |
| 16 | Pod Disruption Budget | [pod-disruption-budgets.md](01-core-concepts/pod-disruption-budgets.md) |

## 2. Architecture (02-architecture)

| # | Component | File |
|---|-----------|------|
| 1 | Kubernetes Architecture | [architecture.md](02-architecture/architecture.md) |
| 2 | kube-apiserver | [kube-apiserver.md](02-architecture/kube-apiserver.md) |
| 3 | etcd | [etcd.md](02-architecture/etcd.md) |
| 4 | kube-scheduler | [kube-scheduler.md](02-architecture/kube-scheduler.md) |
| 5 | kube-controller-manager | [kube-controller-manager.md](02-architecture/kube-controller-manager.md) |
| 6 | cloud-controller-manager | [cloud-controller-manager.md](02-architecture/cloud-controller-manager.md) |
| 7 | kubelet | [kubelet.md](02-architecture/kubelet.md) |
| 8 | kube-proxy | [kube-proxy.md](02-architecture/kube-proxy.md) |
| 9 | Container Runtimes | [container-runtimes.md](02-architecture/container-runtimes.md) |
| 10 | CNCF Landscape | [cncf-landscape.md](02-architecture/cncf-landscape.md) |
| 11 | API Priority and Fairness | [api-priority-fairness.md](02-architecture/api-priority-fairness.md) |
| 12 | etcd vs Consul vs ZooKeeper | [comparison-etcd-consul-zookeeper.md](02-architecture/comparison-etcd-consul-zookeeper.md) |

## 3. Workloads (03-workloads)

| # | Component | File |
|---|-----------|------|
| 1 | Pod | [pods.md](03-workloads/pods.md) |
| 2 | ReplicaSet | [replicasets.md](03-workloads/replicasets.md) |
| 3 | Deployment | [deployments.md](03-workloads/deployments.md) |
| 4 | Deployment Strategies | [deployment-strategies.md](03-workloads/deployment-strategies.md) |
| 5 | StatefulSet | [statefulsets.md](03-workloads/statefulsets.md) |
| 6 | DaemonSet | [daemonsets.md](03-workloads/daemonsets.md) |
| 7 | Job | [jobs.md](03-workloads/jobs.md) |
| 8 | CronJob | [cronjobs.md](03-workloads/cronjobs.md) |
| 9 | Horizontal Pod Autoscaler | [hpa.md](03-workloads/hpa.md) |
| 10 | Vertical Pod Autoscaler | [vpa.md](03-workloads/vpa.md) |
| 11 | KEDA | [keda.md](03-workloads/keda.md) |
| 12 | Cluster Autoscaler | [cluster-autoscaler.md](03-workloads/cluster-autoscaler.md) |
| 13 | Priority Classes | [priority-classes.md](03-workloads/priority-classes.md) |
| 14 | Pod Disruption Budget | [pdb.md](03-workloads/pdb.md) |
| 15 | Native Sidecar Containers | [native-sidecars.md](03-workloads/native-sidecars.md) |
| 16 | KubeVirt (Virtual Machines) | [kubevirt.md](03-workloads/kubevirt.md) |

## 4. Networking (04-networking)

| # | Component | File |
|---|-----------|------|
| 1 | Kubernetes Networking | [networking.md](04-networking/networking.md) |
| 2 | Service | [services.md](04-networking/services.md) |
| 3 | CoreDNS | [coredns.md](04-networking/coredns.md) |
| 4 | Ingress | [ingress.md](04-networking/ingress.md) |
| 5 | Ingress Controllers | [ingress-controllers.md](04-networking/ingress-controllers.md) |
| 6 | NGINX Ingress Controller | [nginx-ingress.md](04-networking/nginx-ingress.md) |
| 7 | Traefik Ingress | [traefik-ingress.md](04-networking/traefik-ingress.md) |
| 8 | Network Policies | [network-policies.md](04-networking/network-policies.md) |
| 9 | CNI & kube-proxy (under the hood) | [cni-kube-proxy.md](04-networking/cni-kube-proxy.md) |
| 10 | CNI Plugins | [cni-plugins.md](04-networking/cni-plugins.md) |
| 11 | Gateway API | [gateway-api.md](04-networking/gateway-api.md) |
| 12 | Gateway API Implementations | [gateway-api-implementations.md](04-networking/gateway-api-implementations.md) |
| 13 | Cilium | [cilium.md](04-networking/cilium.md) |
| 14 | EndpointSlices | [endpoint-slices.md](04-networking/endpoint-slices.md) |
| 15 | Calico vs Cilium vs Flannel | [comparison-calico-cilium-flannel.md](04-networking/comparison-calico-cilium-flannel.md) |
| 16 | NGINX vs Traefik vs HAProxy | [comparison-ingress-controllers.md](04-networking/comparison-ingress-controllers.md) |
| 17 | Calico | [calico.md](04-networking/calico.md) |
| 18 | Flannel | [flannel.md](04-networking/flannel.md) |
| 19 | ExternalDNS | [external-dns.md](04-networking/external-dns.md) |
| 20 | MetalLB & kube-vip | [metallb-kube-vip.md](04-networking/metallb-kube-vip.md) |
| 21 | Gateway API Inference Extension (LLM Routing) | [gateway-api-inference.md](04-networking/gateway-api-inference.md) |
| 22 | Migration: `ingress-nginx` to Gateway API (Post-Mar 2026) | [migration-ingress-nginx-to-gateway-api.md](04-networking/migration-ingress-nginx-to-gateway-api.md) |

## 5. Storage (05-storage)

| # | Component | File |
|---|-----------|------|
| 1 | Volume Fundamentals | [storage.md](05-storage/storage.md) |
| 2 | PersistentVolume & PVC | [persistent-volumes.md](05-storage/persistent-volumes.md) |
| 3 | StorageClass | [storage-classes.md](05-storage/storage-classes.md) |
| 4 | Inline Volumes | [inline-volumes.md](05-storage/inline-volumes.md) |
| 5 | Volume Snapshots | [volume-snapshots.md](05-storage/volume-snapshots.md) |
| 6 | Velero vs Kasten vs Stash | [comparison-backup-solutions.md](05-storage/comparison-backup-solutions.md) |
| 7 | Velero Backup & Restore | [velero.md](05-storage/velero.md) |
| 8 | Distributed CSI Engines (Rook-Ceph, Longhorn, OpenEBS) | [csi-storage-engines.md](05-storage/csi-storage-engines.md) |
| 9 | OCI Image Volumes | [oci-image-volumes.md](05-storage/oci-image-volumes.md) |
| 10 | VolumeAttributesClass & Live PVC Tuning | [volume-attributes-class.md](05-storage/volume-attributes-class.md) |

## 6. Security (06-security)

| # | Component | File |
|---|-----------|------|
| 1 | RBAC Overview | [rbac.md](06-security/rbac.md) |
| 2 | ServiceAccount | [service-accounts.md](06-security/service-accounts.md) |
| 3 | Secrets | [secrets.md](06-security/secrets.md) |
| 4 | Pod Security Admission | [pod-security-admission.md](06-security/pod-security-admission.md) |
| 5 | PodSecurityPolicy (Legacy) | [podsecuritypolicy.md](06-security/podsecuritypolicy.md) |
| 6 | Admission Controllers | [admission-controllers.md](06-security/admission-controllers.md) |
| 7 | OPA Gatekeeper | [opa-gatekeeper.md](06-security/opa-gatekeeper.md) |
| 8 | Kyverno | [kyverno.md](06-security/kyverno.md) |
| 9 | TLS Certificates | [certificates.md](06-security/certificates.md) |
| 10 | Security Overview | [security.md](06-security/security.md) |
| 11 | Pod Security Context | [pod-security-context.md](06-security/pod-security-context.md) |
| 12 | ValidatingAdmissionPolicy | [validating-admission-policy.md](06-security/validating-admission-policy.md) |
| 13 | External Secrets Operator | [external-secrets.md](06-security/external-secrets.md) |
| 14 | Falco | [falco.md](06-security/falco.md) |
| 15 | Sealed Secrets | [sealed-secrets.md](06-security/sealed-secrets.md) |
| 16 | OPA vs Kyverno vs Kubewarden | [comparison-opa-kyverno-kubewarden.md](06-security/comparison-opa-kyverno-kubewarden.md) |
| 17 | Migration: PSP to PSA | [migration-psp-to-psa.md](06-security/migration-psp-to-psa.md) |
| 18 | Kubewarden | [kubewarden.md](06-security/kubewarden.md) |
| 19 | MutatingAdmissionPolicy (CEL) | [mutating-admission-policy.md](06-security/mutating-admission-policy.md) |
| 20 | SPIFFE & SPIRE Workload Identity | [spiffe-spire.md](06-security/spiffe-spire.md) |
| 21 | Structured AuthN/AuthZ & Pod User Namespaces | [structured-auth-user-namespaces.md](06-security/structured-auth-user-namespaces.md) |
| 22 | eBPF Runtime Security (Tetragon & Hubble) | [tetragon-ebpf-security.md](06-security/tetragon-ebpf-security.md) |
| 23 | Continuous Posture & Scanning (Kubescape & Trivy Operator) | [kubescape-trivy-operator.md](06-security/kubescape-trivy-operator.md) |
| 24 | Native Pod Certificates & `ClusterTrustBundle` (GA v1.37) | [pod-certificates.md](06-security/pod-certificates.md) |
| 25 | Modern PKI & Secrets (`cert-manager`, `trust-manager` & `OpenBao`) | [cert-manager-trust-manager-openbao.md](06-security/cert-manager-trust-manager-openbao.md) |

## 7. Scheduling & Autoscaling (07-scheduling-autoscaling)

| # | Concept | File |
|---|---------|------|
| 1 | Kubernetes Scheduling | [scheduling.md](07-scheduling-autoscaling/scheduling.md) |
| 2 | Taints & Tolerations | [taints-tolerations.md](07-scheduling-autoscaling/taints-tolerations.md) |
| 3 | Node Affinity | [node-affinity.md](07-scheduling-autoscaling/node-affinity.md) |
| 4 | Pod Affinity & Anti-Affinity | [pod-affinity.md](07-scheduling-autoscaling/pod-affinity.md) |
| 5 | Resource Requests & Limits | [resources.md](07-scheduling-autoscaling/resources.md) |
| 6 | Limit Range | [limit-ranges.md](07-scheduling-autoscaling/limit-ranges.md) |
| 7 | Resource Quota | [resource-quotas.md](07-scheduling-autoscaling/resource-quotas.md) |
| 8 | Priority Classes | [priority-classes.md](07-scheduling-autoscaling/priority-classes.md) |
| 9 | Topology Spread | [topology-spread.md](07-scheduling-autoscaling/topology-spread.md) |
| 10 | HPA/VPA/KEDA | [hpa-vpa.md](07-scheduling-autoscaling/hpa-vpa.md) |
| 11 | Resource Management | [resource-management.md](07-scheduling-autoscaling/resource-management.md) |
| 12 | Dynamic Resource Allocation (DRA) | [dynamic-resource-allocation.md](07-scheduling-autoscaling/dynamic-resource-allocation.md) |
| 13 | In-Place Pod Resource Resizing | [in-place-pod-resize.md](07-scheduling-autoscaling/in-place-pod-resize.md) |
| 14 | Karpenter | [karpenter.md](07-scheduling-autoscaling/karpenter.md) |
| 15 | Workload-Aware & Gang Scheduling (`Workload` / `PodGroup`) | [workload-aware-scheduling.md](07-scheduling-autoscaling/workload-aware-scheduling.md) |

## 8. Cluster Operations (08-cluster-operations)

| # | Topic | File |
|---|-------|------|
| 1 | Cluster Operations Overview | [README.md](08-cluster-operations/README.md) |
| 2 | kubelet | [kubelet.md](08-cluster-operations/kubelet.md) |
| 3 | Debugging | [debugging.md](08-cluster-operations/debugging.md) |
| 4 | Backup & Restore (etcd + Velero) | [backup-restore.md](08-cluster-operations/backup-restore.md) |
| 5 | Cluster & Component Upgrades | [upgrades.md](08-cluster-operations/upgrades.md) |
| 6 | kubeadm Bootstrap | [kubeadm.md](08-cluster-operations/kubeadm.md) |
| 7 | FinOps (cost optimization) | [finops.md](08-cluster-operations/finops.md) |
| 8 | Backup & DR Runbook | [backup-disaster-recovery.md](08-cluster-operations/backup-disaster-recovery.md) |
| 9 | Cluster API | [cluster-api.md](08-cluster-operations/cluster-api.md) |
| 10 | Migration: Bare-Metal to Cloud | [migration-bare-metal-to-cloud.md](08-cluster-operations/migration-bare-metal-to-cloud.md) |
| 11 | Migration: Self-Managed to Managed | [migration-self-managed-to-managed.md](08-cluster-operations/migration-self-managed-to-managed.md) |
| 12 | Migration: Docker to Containerd | [migration-docker-to-containerd.md](08-cluster-operations/migration-docker-to-containerd.md) |
| 13 | Migration: kubeadm to Managed | [migration-kubeadm-to-managed.md](08-cluster-operations/migration-kubeadm-to-managed.md) |
| 14 | Cluster Upgrade Playbook | [cluster-upgrade-playbook.md](08-cluster-operations/cluster-upgrade-playbook.md) |
| 15 | Disaster Recovery Runbook | [disaster-recovery-runbook.md](08-cluster-operations/disaster-recovery-runbook.md) |
| 16 | Production Readiness Checklist | [production-readiness-checklist.md](08-cluster-operations/production-readiness-checklist.md) |
| 17 | Node Graceful Shutdown & Termination Lifecycle | [node-graceful-shutdown.md](08-cluster-operations/node-graceful-shutdown.md) |
| 18 | StorageVersionMigration (`storagemigration.k8s.io/v1`, GA v1.37) | [storage-version-migration.md](08-cluster-operations/storage-version-migration.md) |
| 19 | Kubernetes v1.38 Alpha & v1.39 Readiness Watchlist | [k8s-v1.38-alpha-v1.39-watchlist.md](08-cluster-operations/k8s-v1.38-alpha-v1.39-watchlist.md) |

## 8b. Cloud Integrations (09-cloud-integrations)

| # | Platform | File |
|---|----------|------|
| 1 | Amazon EKS | [eks.md](09-cloud-integrations/eks.md) |
| 2 | Amazon EKS Deep Dive | [eks-deep-dive.md](09-cloud-integrations/eks-deep-dive.md) |
| 3 | Google GKE | [gke.md](09-cloud-integrations/gke.md) |
| 4 | Google GKE Deep Dive | [gke-deep-dive.md](09-cloud-integrations/gke-deep-dive.md) |
| 5 | Microsoft AKS | [aks.md](09-cloud-integrations/aks.md) |
| 6 | Microsoft AKS Deep Dive | [aks-deep-dive.md](09-cloud-integrations/aks-deep-dive.md) |
| 7 | Lightweight K8s (k3s/k0s/kind/minikube) | [k3s.md](09-cloud-integrations/k3s.md) |
| 8 | Talos Linux (Immutable K8s OS) | [talos-linux.md](09-cloud-integrations/talos-linux.md) |

## 9. Package Management (10-package-management)

| # | Tool | File |
|---|------|------|
| 1 | Helm | [helm.md](10-package-management/helm.md) |
| 2 | Helm Charts | [helm-charts.md](10-package-management/helm-charts.md) |
| 3 | Kustomize | [kustomize.md](10-package-management/kustomize.md) |
| 4 | OCI Artifacts | [oci.md](10-package-management/oci.md) |
| 5 | Carvel (kapp + ytt) | [kapp-ytt.md](10-package-management/kapp-ytt.md) |
| 6 | Helm vs Kustomize vs Carvel | [comparison-helm-kustomize-carvel.md](10-package-management/comparison-helm-kustomize-carvel.md) |
| 7 | Migration: Helm v2 to v3 | [migration-helm-v2-to-v3.md](10-package-management/migration-helm-v2-to-v3.md) |
| 8 | Helm 4 (SSA, `kstatus`, WASM Plugins & Helm 3 EOL) | [helm-v4.md](10-package-management/helm-v4.md) |
| 9 | OCI Registries (`Zot`) & Runtimes (`SpinKube`, `Firecracker`) | [oci-registries-zot-spinkube-firecracker.md](10-package-management/oci-registries-zot-spinkube-firecracker.md) |

## 10. CI/CD & GitOps (11-ci-cd-gitops)

| # | Topic | File |
|---|-------|------|
| 1 | CI/CD Overview | [ci-cd.md](11-ci-cd-gitops/ci-cd.md) |
| 2 | Argo CD | [argo-cd.md](11-ci-cd-gitops/argo-cd.md) |
| 3 | Flux | [flux.md](11-ci-cd-gitops/flux.md) |
| 4 | Tekton | [tekton.md](11-ci-cd-gitops/tekton.md) |
| 5 | ArgoCD vs Flux vs JayeX | [comparison-argocd-flux-jenkinsx.md](11-ci-cd-gitops/comparison-argocd-flux-jenkinsx.md) |
| 6 | Local Dev & IDP (Tilt, Skaffold, Backstage) | [local-dev-idp.md](11-ci-cd-gitops/local-dev-idp.md) |
| 7 | Progressive Delivery (Argo Rollouts & Flagger) | [progressive-delivery.md](11-ci-cd-gitops/progressive-delivery.md) |
| 8 | Argo Workflows (DAG & ML Pipelines) | [argo-workflows.md](11-ci-cd-gitops/argo-workflows.md) |
| 9 | Next-Gen GitOps & Delivery (`Kargo`, `Flux Operator`, `Keptn`) | [kargo-flux-operator-keptn.md](11-ci-cd-gitops/kargo-flux-operator-keptn.md) |

## 10b. Supply Chain Security (11-supply-chain)

| # | Topic | File |
|---|-------|------|
| 1 | Cosign (keyless signing + SBoM) | [cosign.md](11-supply-chain/cosign.md) |
| 2 | SBOM (Software Bill of Materials) | [sbom.md](11-supply-chain/sbom.md) |
| 3 | Container Image Scanning | [image-scanning.md](11-supply-chain/image-scanning.md) |

## 11. Service Mesh (12-service-mesh)

| # | Topic | File |
|---|-------|------|
| 1 | Service Mesh Overview (mTLS, sidecar injection) | [service-mesh.md](12-service-mesh/service-mesh.md) |
| 2 | Istio (control plane, VirtualService, PeerAuthentication) | [istio.md](12-service-mesh/istio.md) |
| 3 | Linkerd (lightweight mesh, identity, policy) | [linkerd.md](12-service-mesh/linkerd.md) |
| 4 | Multi-Cluster Federation | [multicluster.md](12-service-mesh/multicluster.md) |
| 5 | Istio vs Linkerd vs Cilium | [comparison-istio-linkerd-cilium.md](12-service-mesh/comparison-istio-linkerd-cilium.md) |
| 6 | Istio Ambient Mesh (Sidecarless) | [istio-ambient-mesh.md](12-service-mesh/istio-ambient-mesh.md) |
| 7 | Multi-Cluster Fleet Tools (`Karmada`, `OCM`, `Liqo`, `Submariner`, `ClusterClass`) | [multi-cluster-fleet-tools.md](12-service-mesh/multi-cluster-fleet-tools.md) |

## 12. Observability (13-observability)

| # | Topic | File |
|---|-------|------|
| 1 | Monitoring Fundamentals (metrics, logs, traces, RED/USE) | [monitoring-fundamentals.md](13-observability/monitoring-fundamentals.md) |
| 2 | Prometheus (Operator, ServiceMonitor, alerts, PromQL) | [prometheus.md](13-observability/prometheus.md) |
| 3 | Grafana (dashboards, data sources, alerting) | [grafana.md](13-observability/grafana.md) |
| 4 | Logging (Fluent Bit, Loki, Elasticsearch, structured logs) | [logging.md](13-observability/logging.md) |
| 5 | Observability Overview | [observability.md](13-observability/observability.md) |
| 6 | Distributed Tracing | [tracing.md](13-observability/tracing.md) |
| 7 | Prometheus vs Datadog vs New Relic | [comparison-prometheus-datadog.md](13-observability/comparison-prometheus-datadog.md) |
| 8 | OpenTelemetry Collector | [opentelemetry.md](13-observability/opentelemetry.md) |
| 9 | Alerting (PrometheusRule & Alertmanager) | [alerting.md](13-observability/alerting.md) |
| 10 | Telemetry Pipelines & Continuous Profiling (Vector, Alloy, VictoriaMetrics) | [telemetry-pipelines-profiling.md](13-observability/telemetry-pipelines-profiling.md) |
| 11 | Observability-as-Code (`Perses` & `Sloth`) | [observability-as-code-perses-sloth.md](13-observability/observability-as-code-perses-sloth.md) |

## 13. Troubleshooting (14-troubleshooting)

| # | Topic | File |
|---|-------|------|
| 1 | Troubleshooting Patterns (Pending, CrashLoopBackOff, ImagePull, Services, DNS) | [troubleshooting-patterns.md](14-troubleshooting/troubleshooting-patterns.md) |
| 2 | kubectl Debug (describe, logs, ephemeral containers, port-forward) | [kubectl-debug.md](14-troubleshooting/kubectl-debug.md) |
| 3 | Troubleshooting Encyclopedia | [troubleshooting-encyclopedia.md](14-troubleshooting/troubleshooting-encyclopedia.md) |
| 4 | Disaster Cases | [disaster-cases.md](14-troubleshooting/disaster-cases.md) |

### Real Company Incident Case Studies (incidents/)

| # | Incident | File |
|---|----------|------|
| 1 | GitLab ORM Migration → Deployment Cascade | [gitlab-orm-migration-outage.md](14-troubleshooting/incidents/gitlab-orm-migration-outage.md) |
| 2 | GitHub ALB Controller + NLB Firewall Drain | [github-alb-nlb-firewall.md](14-troubleshooting/incidents/github-alb-nlb-firewall.md) |
| 3 | Spotify Istio Cert Rotation → 5xx Cascade | [spotify-istio-cert-rotation.md](14-troubleshooting/incidents/spotify-istio-cert-rotation.md) |
| 4 | Slack CoreDNS Cache Thrashing | [slack-coredns-cache-thrashing.md](14-troubleshooting/incidents/slack-coredns-cache-thrashing.md) |
| 5 | Zalando etcd Quorum Loss + Botched Restore | [zalando-etcd-quorum-loss.md](14-troubleshooting/incidents/zalando-etcd-quorum-loss.md) |
| 6 | Roblox CPU Throttling Under Load | [roblox-cpu-throttling.md](14-troubleshooting/incidents/roblox-cpu-throttling.md) |
| 7 | Capital One CNI Plugin Upgrade → Network Partition | [capital-one-cni-network-partition.md](14-troubleshooting/incidents/capital-one-cni-network-partition.md) |
| 8 | Adidas Helm Hook Partial Rollback | [adidas-helm-hook-partial-rollback.md](14-troubleshooting/incidents/adidas-helm-hook-partial-rollback.md) |
| 9 | Netflix Chaos Engineering Cascade | [netflix-chaos-cascade.md](14-troubleshooting/incidents/netflix-chaos-cascade.md) |
| 10 | Cloudflare BGP Route Leak → Global Outage | [cloudflare-bgp-leak.md](14-troubleshooting/incidents/cloudflare-bgp-leak.md) |
| 11 | Tesla K8s Dashboard Cryptojacking | [tesla-k8s-dashboard-cryptojacking.md](14-troubleshooting/incidents/tesla-k8s-dashboard-cryptojacking.md) |
| 12 | Amazon US-EAST-1 Network Outage | [amazon-us-east-1-outage.md](14-troubleshooting/incidents/amazon-us-east-1-outage.md) |
| 13 | Google Cloud Config Push Outage | [google-cloud-config-push-outage.md](14-troubleshooting/incidents/google-cloud-config-push-outage.md) |
| 14 | Azure Load Balancer Outage | [azure-load-balancer-outage.md](14-troubleshooting/incidents/azure-load-balancer-outage.md) |
| 15 | Shopify OOM Kill Storm | [shopify-oom-kill-storm.md](14-troubleshooting/incidents/shopify-oom-kill-storm.md) |
| 16 | Discord Memory Leak | [discord-memory-leak.md](14-troubleshooting/incidents/discord-memory-leak.md) |
| 17 | Epic Games Fortnite Outage | [epic-games-fortnite-outage.md](14-troubleshooting/incidents/epic-games-fortnite-outage.md) |
| 18 | Apple iCloud Outage | [apple-icloud-outage.md](14-troubleshooting/incidents/apple-icloud-outage.md) |
| 19 | LinkedIn DNS Outage | [linkedin-dns-outage.md](14-troubleshooting/incidents/linkedin-dns-outage.md) |
| 20 | Stripe Certificate Expiry | [stripe-cert-expiry.md](14-troubleshooting/incidents/stripe-cert-expiry.md) |
| 21 | Twilio Dependency Failure | [twilio-dependency-failure.md](14-troubleshooting/incidents/twilio-dependency-failure.md) |
| 22 | GitLab Database Incident | [gitlab-database-incident.md](14-troubleshooting/incidents/gitlab-database-incident.md) |
| 23 | Uber Cascading Failure | [uber-cascading-failure.md](14-troubleshooting/incidents/uber-cascading-failure.md) |
| 24 | Airbnb Resource Exhaustion | [airbnb-resource-exhaustion.md](14-troubleshooting/incidents/airbnb-resource-exhaustion.md) |
| 25 | Pinterest Node Failure Storm | [pinterest-node-failure-storm.md](14-troubleshooting/incidents/pinterest-node-failure-storm.md) |
| 26 | Reddit RBAC Lockout | [reddit-rbac-lockout.md](14-troubleshooting/incidents/reddit-rbac-lockout.md) |
| 27 | Wayfair Storage Failure | [wayfair-storage-failure.md](14-troubleshooting/incidents/wayfair-storage-failure.md) |
| 28 | Bloomberg API Server Overload | [bloomberg-api-server-overload.md](14-troubleshooting/incidents/bloomberg-api-server-overload.md) |
| 29 | JPMorgan Network Policy Misconfiguration | [jpmorgan-network-policy.md](14-troubleshooting/incidents/jpmorgan-network-policy.md) |
| 30 | Goldman Sachs Helm Chart Conflict | [goldman-sachs-helm-conflict.md](14-troubleshooting/incidents/goldman-sachs-helm-conflict.md) |
| 31 | Capital One Data Breach | [capital-one-breach.md](14-troubleshooting/incidents/capital-one-breach.md) |
| 32 | Netflix Chaos Gone Wrong | [netflix-chaos-gone-wrong.md](14-troubleshooting/incidents/netflix-chaos-gone-wrong.md) |
| 33 | Spotify ConfigMap Corruption | [spotify-configmap-corruption.md](14-troubleshooting/incidents/spotify-configmap-corruption.md) |
| 34 | Slack Service Mesh Outage | [slack-service-mesh-outage.md](14-troubleshooting/incidents/slack-service-mesh-outage.md) |
| 35 | Roblox HPA Misconfiguration | [roblox-hpa-misconfiguration.md](14-troubleshooting/incidents/roblox-hpa-misconfiguration.md) |
| 36 | Zalando Operator Crash Loop | [zalando-operator-crash-loop.md](14-troubleshooting/incidents/zalando-operator-crash-loop.md) |
| 37 | Adidas PVC Binding Failure | [adidas-pvc-binding-failure.md](14-troubleshooting/incidents/adidas-pvc-binding-failure.md) |
| 38 | GitLab Helm Corruption | [gitlab-helm-corruption.md](14-troubleshooting/incidents/gitlab-helm-corruption.md) |
| 39 | Airbnb Helm Chart Conflict | [airbnb-helm-conflict.md](14-troubleshooting/incidents/airbnb-helm-conflict.md) |
| 40 | Bloomberg etcd Performance | [bloomberg-etcd-performance.md](14-troubleshooting/incidents/bloomberg-etcd-performance.md) |
| 41 | Capital One RBAC Escalation | [capital-one-rbac-escalation.md](14-troubleshooting/incidents/capital-one-rbac-escalation.md) |
| 42 | Cloudflare Log4j Response | [cloudflare-log4j-response.md](14-troubleshooting/incidents/cloudflare-log4j-response.md) |
| 43 | Discord Node Drain Storm | [discord-node-drain-storm.md](14-troubleshooting/incidents/discord-node-drain-storm.md) |
| 44 | Netflix Encoding Pipeline | [netflix-encoding-pipeline.md](14-troubleshooting/incidents/netflix-encoding-pipeline.md) |
| 45 | Reddit K8s Upgrade Failure | [reddit-k8s-upgrade-failure.md](14-troubleshooting/incidents/reddit-k8s-upgrade-failure.md) |
| 46 | Shopify Flash Sale Outage | [shopify-flash-sale-outage.md](14-troubleshooting/incidents/shopify-flash-sale-outage.md) |
| 47 | Spotify Backstage Failure | [spotify-backstage-failure.md](14-troubleshooting/incidents/spotify-backstage-failure.md) |
| 48 | Stripe Network Policy Lockout | [stripe-network-policy-lockout.md](14-troubleshooting/incidents/stripe-network-policy-lockout.md) |
| 49 | Uber Envoy Memory Leak | [uber-envoy-memory-leak.md](14-troubleshooting/incidents/uber-envoy-memory-leak.md) |
| 50 | Incidents README | [README.md](14-troubleshooting/incidents/README.md) |

---

## 14. Interview Prep (16-interview-prep)

| # | Topic | File |
|---|-------|------|
| 1 | CKA - Certified Kubernetes Administrator | [cka.md](16-interview-prep/cka.md) |
| 2 | CKAD - Certified Kubernetes Application Developer | [ckad.md](16-interview-prep/ckad.md) |
| 3 | CKS - Certified Kubernetes Security Specialist | [cks.md](16-interview-prep/cks.md) |
| 4 | Certification Study Plan | [study-plan.md](16-interview-prep/study-plan.md) |
| 5 | CKA Practice Tests | [cka-practice.md](16-interview-prep/cka-practice.md) |
| 6 | Exam Day Checklist | [exam-checklist.md](16-interview-prep/exam-checklist.md) |
| 7 | CKA/CKAD/CKS Exam Walkthrough (domain→command map) | [exam-walkthrough.md](16-interview-prep/exam-walkthrough.md) |
| 8 | Debugging Commands | [debugging-commands.md](16-interview-prep/debugging-commands.md) |
| 9 | Interview Questions (90 Q&A) | [interview-questions.md](16-interview-prep/interview-questions.md) |
| 10 | Job-Ready Checklist | [job-ready-checklist.md](16-interview-prep/job-ready-checklist.md) |
| 11 | System Design Questions | [system-design-questions.md](16-interview-prep/system-design-questions.md) |
| 12 | Troubleshooting Scenarios | [troubleshooting-scenarios.md](16-interview-prep/troubleshooting-scenarios.md) |
| 13 | Salary Negotiation Tips | [salary-negotiation-tips.md](16-interview-prep/salary-negotiation-tips.md) |
| 14 | Advanced Questions | [advanced-questions.md](16-interview-prep/advanced-questions.md) |
| 15 | CKA Mock Exam | [cka-mock-exam.md](16-interview-prep/cka-mock-exam.md) |
| 16 | CKAD Mock Exam | [ckad-mock-exam.md](16-interview-prep/ckad-mock-exam.md) |
| 17 | CKS Mock Exam | [cks-mock-exam.md](16-interview-prep/cks-mock-exam.md) |
| 18 | KCNA & KCSA Prep Guide & MCQs | [kcna-kcsa-prep.md](16-interview-prep/kcna-kcsa-prep.md) |
| 19 | Modern Kubernetes v1.35–v1.38 Exam & Interview Q&A | [modern-k8s-v1.35-v1.38-qa.md](16-interview-prep/modern-k8s-v1.35-v1.38-qa.md) |

## 14b. Advanced Patterns (15-advanced-patterns)

| # | Pattern | File |
|---|---------|------|
| 1 | CRDs & Operators Overview | [crds-operators.md](15-advanced-patterns/crds-operators.md) |
| 2 | Custom Resource Definitions (CRDs) | [crds.md](15-advanced-patterns/crds.md) |
| 3 | Kubernetes Operators | [operators.md](15-advanced-patterns/operators.md) |
| 4 | Blue-Green & Canary Deployments | [blue-green-canary.md](15-advanced-patterns/blue-green-canary.md) |
| 5 | GitOps Patterns | [gitops.md](15-advanced-patterns/gitops.md) |
| 6 | Helm Hooks | [helm-hooks.md](15-advanced-patterns/helm-hooks.md) |
| 7 | Pod Patterns | [pod-patterns.md](15-advanced-patterns/pod-patterns.md) |
| 8 | Resilience Patterns | [resilience-patterns.md](15-advanced-patterns/resilience-patterns.md) |
| 9 | Knative (Serverless) | [knative.md](15-advanced-patterns/knative.md) |
| 10 | Sandboxed Runtimes (gVisor/Kata) | [sandbox-runtimes.md](15-advanced-patterns/sandbox-runtimes.md) |
| 11 | Chaos Engineering | [chaos-engineering.md](15-advanced-patterns/chaos-engineering.md) |
| 12 | Chaos Lab | [chaos-lab/README.md](15-advanced-patterns/chaos-lab/README.md) |
| 13 | WebAssembly (Wasm) Workloads | [wasm.md](15-advanced-patterns/wasm.md) |
| 14 | Crossplane (Control Planes) | [crossplane.md](15-advanced-patterns/crossplane.md) |
| 15 | Kueue (Batch & AI/ML Queueing) | [kueue.md](15-advanced-patterns/kueue.md) |
| 16 | AI/ML & GPU Workloads (GPU Operator, KubeRay, Kubeflow) | [ai-ml-workloads.md](15-advanced-patterns/ai-ml-workloads.md) |
| 17 | Multi-Tenancy & Virtual Clusters (vCluster, HNC, Capsule) | [multi-tenancy-vcluster.md](15-advanced-patterns/multi-tenancy-vcluster.md) |
| 18 | Stateful Operators & Databases (CloudNativePG, Strimzi) | [stateful-operators-databases.md](15-advanced-patterns/stateful-operators-databases.md) |
| 19 | Dapr (Distributed Application Runtime) | [dapr.md](15-advanced-patterns/dapr.md) |
| 20 | Distributed AI/ML Orchestration (`JobSet`, `LeaderWorkerSet`, `KAITO`, `Dragonfly`) | [ai-distributed-orchestration.md](15-advanced-patterns/ai-distributed-orchestration.md) |

## 14c. Company Case Studies (17-company-cases)

| Company | File | Company | File | Company | File |
|---------|------|---------|------|---------|------|
| Adidas | [adidas.md](17-company-cases/adidas.md) | GitLab | [gitlab.md](17-company-cases/gitlab.md) | Roche | [roche.md](17-company-cases/roche.md) |
| Airbnb | [airbnb.md](17-company-cases/airbnb.md) | Goldman Sachs | [goldman-sachs.md](17-company-cases/goldman-sachs.md) | Shopify | [shopify.md](17-company-cases/shopify.md) |
| Bloomberg | [bloomberg.md](17-company-cases/bloomberg.md) | HashiCorp | [hashicorp.md](17-company-cases/hashicorp.md) | Siemens | [siemens.md](17-company-cases/siemens.md) |
| BMW | [bmw.md](17-company-cases/bmw.md) | HBO Max | [hbo-max.md](17-company-cases/hbo-max.md) | Spotify | [spotify.md](17-company-cases/spotify.md) |
| Boeing | [boeing.md](17-company-cases/boeing.md) | Johnson & Johnson | [jj.md](17-company-cases/jj.md) | Uber | [uber.md](17-company-cases/uber.md) |
| Booking.com | [booking-com.md](17-company-cases/booking-com.md) | JPMorgan | [jpmorgan.md](17-company-cases/jpmorgan.md) | Visa | [visa.md](17-company-cases/visa.md) |
| Capital One | [capital-one.md](17-company-cases/capital-one.md) | Netflix | [netflix.md](17-company-cases/netflix.md) | Walmart | [walmart.md](17-company-cases/walmart.md) |
| CVS Health | [cvs-health.md](17-company-cases/cvs-health.md) | PayPal | [paypal.md](17-company-cases/paypal.md) | Washington Post | [washington-post.md](17-company-cases/washington-post.md) |
| Disney | [disney.md](17-company-cases/disney.md) | Pinterest | [pinterest.md](17-company-cases/pinterest.md) | Wayfair | [wayfair.md](17-company-cases/wayfair.md) |
| DoD | [dod.md](17-company-cases/dod.md) | Reddit | [reddit.md](17-company-cases/reddit.md) | Zalando | [zalando.md](17-company-cases/zalando.md) |
| Elastic | [elastic.md](17-company-cases/elastic.md) | GitHub | [github.md](17-company-cases/github.md) | | |

## 18. Reference (top-level)

| Topic | File |
|-------|------|
| K8s API Groups, Resources & Verbs | [api-groups-reference.md](api-groups-reference.md) |
| Version cycles, skew policy, upgrade paths | [kubernetes-versions.md](kubernetes-versions.md) |
| Companies Using Kubernetes | [companies-using-kubernetes.md](companies-using-kubernetes.md) |
| Certifications (CKA, CKAD, CKS) | [kubernetes-certifications.md](kubernetes-certifications.md) |

## 19. Cheat Sheets (cheat-sheets)

| Tool | File |
|------|------|
| kubectl | [kubectl.md](cheat-sheets/kubectl.md) |
| kuberc (v1.38 GA) | [kuberc.md](cheat-sheets/kuberc.md) |
| Helm | [helm.md](cheat-sheets/helm.md) |
| YAML | [yaml.md](cheat-sheets/yaml.md) |
| CKA/CKAD/CKS exam | [cert-cheatsheet.md](cheat-sheets/cert-cheatsheet.md) |
| Troubleshooting (90-second commands) | [troubleshooting.md](cheat-sheets/troubleshooting.md) |
| Glossary (terms, acronyms, concepts) | [glossary.md](cheat-sheets/glossary.md) |
| YAML Shortcuts & Aliases | [yaml-shortcuts-aliases.md](cheat-sheets/yaml-shortcuts-aliases.md) |

## 16. Examples (examples)

| Topic | Path |
|-------|------|
| README + structure | [examples/README.md](examples/README.md) |
| Common patterns (Deployment, Service, Ingress, ConfigMap/Secret) | [examples/common-patterns/](examples/common-patterns) ([common-patterns.md](examples/common-patterns/common-patterns.md)) |
| Networking (GatewayClass, Gateway, weighted HTTPRoute) | [examples/networking/](examples/networking) |
| Scheduling (HPA, KEDA, VPA, Quota, PDB, affinity) | [examples/scheduling/](examples/scheduling) |
| Advanced (operators, CRDs, hooks) | [examples/advanced/](examples/advanced) |
| CI/CD | [examples/ci-cd/](examples/ci-cd) |
| Monitoring | [examples/monitoring/](examples/monitoring) |
| Security | [examples/security/](examples/security) |
| Storage | [examples/storage/](examples/storage) |
| Local `kind` Lab (v1.37/v1.38 + `kuberc`) | [examples/kind-lab/](examples/kind-lab) |

### Tutorials (examples/tutorials/)

| Tutorial | File |
|----------|------|
| Nginx + Domain + TLS (deploy → service → ingress → cert-manager) | [tutorial-nginx-domain.md](examples/tutorials/tutorial-nginx-domain.md) |
| Nginx + Istio Service Mesh (mTLS, VirtualService, canary) | [tutorial-nginx-istio.md](examples/tutorials/tutorial-nginx-istio.md) |
| Full Stack App (ConfigMap, Secret, PVC, HPA, PDB, monitoring) | [tutorial-full-stack.md](examples/tutorials/tutorial-full-stack.md) |

## 16b. Learning Path (docs/)

| Topic | File |
|-------|------|
| Zero to Expert learning path (4 phases, 52 topics, 5 labs) | [learning-path.md](docs/learning-path.md) |
| CKA/CKAD/CKS Certification Study Plan (4-week plans) | [certification-study-plan.md](docs/certification-study-plan.md) |
| Security Hardening Guide (defense in depth, RBAC, Network Policies, Pod Security) | [security-hardening-guide.md](docs/security-hardening-guide.md) |
| Performance Tuning Guide (HPA, networking, storage, monitoring) | [performance-tuning-guide.md](docs/performance-tuning-guide.md) |
| Advanced YAML Examples (multi-container, init, StatefulSet, DaemonSet, HPA) | [advanced-yaml-examples.md](docs/advanced-yaml-examples.md) |
| CIS Benchmarks (kube-bench, compliance) | [cis-benchmarks.md](docs/cis-benchmarks.md) |

### Tools

| Tool | File |
|------|------|
| Headlamp (extensible cluster UI) & `kubectl krew` plugins | [tools/headlamp-krew.md](docs/tools/headlamp-krew.md) |
| k9s (terminal UI) | [tools/k9s.md](docs/tools/k9s.md) |
| stern (multi-pod log tailer) | [tools/stern.md](docs/tools/stern.md) |

---

## Added / Updated — new playbooks & reference

These were added to close gaps for learners and operators; every link below resolves to a real file.

| Topic | File |
|-------|------|
| kubeadm cluster bootstrap (init/join/HA, certs, upgrades) | [kubeadm.md](08-cluster-operations/kubeadm.md) |
| FinOps (cost buckets, right-sizing, spot, allocation, idle nodes) | [finops.md](08-cluster-operations/finops.md) |
| Backup & DR runbook (etcd snapshots + Velero + restore) | [backup-disaster-recovery.md](08-cluster-operations/backup-disaster-recovery.md) |
| Gateway API implementations (controller matrix) | [gateway-api-implementations.md](04-networking/gateway-api-implementations.md) |
| WASM as a workload (runtimes, RuntimeClass, OCI) | [wasm.md](15-advanced-patterns/wasm.md) |
| OCI artifacts (images, charts, sigs, SBOM, WASM) | [oci.md](10-package-management/oci.md) |
| Multi-Cluster federation (Istio multi-primary, Cilium Mesh) | [multicluster.md](12-service-mesh/multicluster.md) |
| Supply chain / Cosign (keyless signing + SBoM) | [cosign.md](11-supply-chain/cosign.md) |
| Security overview (defense in depth, PSA, etcd encryption) | [security.md](06-security/security.md) |
| HPA/VPA/KEDA + Cluster Autoscaler | [hpa-vpa.md](07-scheduling-autoscaling/hpa-vpa.md) |
| Resource requests/limits & QoS | [resource-management.md](07-scheduling-autoscaling/resource-management.md) |
| Observability overview (golden signals, OTel, Prometheus) | [observability.md](13-observability/observability.md) |
| Troubleshooting Encyclopedia (symptom to diagnosis tables) | [troubleshooting-encyclopedia.md](14-troubleshooting/troubleshooting-encyclopedia.md) |
| Disaster Cases (real incidents and runbooks) | [disaster-cases.md](14-troubleshooting/disaster-cases.md) |
| Pod Security Context (runAsUser, readOnlyRootFilesystem) | [pod-security-context.md](06-security/pod-security-context.md) |
| Version history (v1.0 to current) | [kubernetes-versions.md](kubernetes-versions.md) |
| Real company incident case studies (9 outages) | [incidents/](14-troubleshooting/incidents/) |
| Troubleshooting cheat sheet (90-second commands) | [troubleshooting.md](cheat-sheets/troubleshooting.md) |
| K8s glossary (terms, acronyms, concepts) | [glossary.md](cheat-sheets/glossary.md) |
| SBOM (Software Bill of Materials) | [sbom.md](11-supply-chain/sbom.md) |
| Container image scanning (Trivy, Grype, CI/CD) | [image-scanning.md](11-supply-chain/image-scanning.md) |
| Chaos Engineering (experiments, Chaos Mesh, PDB) | [chaos-engineering.md](15-advanced-patterns/chaos-engineering.md) |
| Learning Path (Zero to Expert, 4 phases) | [learning-path.md](docs/learning-path.md) |
| Tutorial: Nginx + Domain + TLS | [tutorial-nginx-domain.md](examples/tutorials/tutorial-nginx-domain.md) |
| Tutorial: Nginx + Istio Service Mesh | [tutorial-nginx-istio.md](examples/tutorials/tutorial-nginx-istio.md) |
| Tutorial: Full Stack App | [tutorial-full-stack.md](examples/tutorials/tutorial-full-stack.md) |
| Amazon EKS Deep Dive (VPC CNI, IRSA, ALB Controller) | [eks-deep-dive.md](09-cloud-integrations/eks-deep-dive.md) |
| Google GKE Deep Dive (Autopilot, Workload Identity) | [gke-deep-dive.md](09-cloud-integrations/gke-deep-dive.md) |
| Microsoft AKS Deep Dive (Azure CNI, Workload Identity) | [aks-deep-dive.md](09-cloud-integrations/aks-deep-dive.md) |
| Custom Resource Definitions (CRDs) | [crds.md](15-advanced-patterns/crds.md) |
| Kubernetes Operators | [operators.md](15-advanced-patterns/operators.md) |
| Lab workbook (5 hands-on labs: deploy, troubleshoot, RBAC, Helm, GitOps) | [lab-instructions.md](examples/common-patterns/lab-instructions.md) |
| Certification Study Plan (CKA/CKAD/CKS 4-week plans) | [certification-study-plan.md](docs/certification-study-plan.md) |
| Security Hardening Guide (defense in depth, RBAC, Network Policies, Pod Security) | [security-hardening-guide.md](docs/security-hardening-guide.md) |
| Performance Tuning Guide (HPA, networking, storage, monitoring) | [performance-tuning-guide.md](docs/performance-tuning-guide.md) |
| Advanced YAML Examples (multi-container, init, StatefulSet, DaemonSet, HPA) | [advanced-yaml-examples.md](docs/advanced-yaml-examples.md) |

---

**Legend of "needs work" (if any):** None — every file listed above is present and linked.