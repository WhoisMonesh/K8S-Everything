<div align="center">

<img src="assets/banner.svg" alt="K8S-Everything — Complete Kubernetes Encyclopedia" width="100%" />

# Complete Kubernetes Encyclopedia

**Everything you need to master Kubernetes — from core concepts and v1.38 features to AI/ML orchestration, production troubleshooting, CNCF certifications, and real-world outage analysis.**

*Inspired by the structure of [All-AWS-Services-Explained](https://github.com/WhoisMonesh/All-AWS-Services-Explained)*

<p>
  <a href="kubernetes-versions.md"><img src="https://img.shields.io/badge/Kubernetes-v1.38%20(Dec%202026)-326CE5?style=flat-square&logo=kubernetes&logoColor=white" alt="Kubernetes v1.38" /></a>
  <a href="COMPLETE-INDEX.md"><img src="https://img.shields.io/badge/Markdown%20Guides-366-0EA5E9?style=flat-square" alt="366 Markdown Guides" /></a>
  <a href="examples/README.md"><img src="https://img.shields.io/badge/YAML%20%26%20Scripts-42-10B981?style=flat-square" alt="42 YAML and Script Manifests" /></a>
  <a href=".github/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/WhoisMonesh/K8S-Everything/ci.yml?branch=main&style=flat-square&label=CI%20Validation" alt="CI Status" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="MIT License" /></a>
  <a href="https://github.com/WhoisMonesh/K8S-Everything/stargazers"><img src="https://img.shields.io/github/stars/WhoisMonesh/K8S-Everything?style=social" alt="GitHub stars" /></a>
  <a href="https://github.com/WhoisMonesh/K8S-Everything/network/members"><img src="https://img.shields.io/github/forks/WhoisMonesh/K8S-Everything?style=social" alt="GitHub forks" /></a>
</p>

<p>
  <a href="#whats-new-in-kubernetes-v135v138">What's New</a> •
  <a href="#table-of-contents">Table of Contents</a> •
  <a href="#quick-start">Quick Start</a> •
  <a href="#certification-roadmap">Certifications</a> •
  <a href="#real-incidents--learnings">Incidents</a> •
  <a href="#contributing">Contributing</a>
</p>

</div>

---

## At a Glance

| Pillar | What's Inside |
|--------|---------------|
| **Latest Releases** | Full coverage through **Kubernetes v1.38 (*"The Lotus of the Heart"*, Dec 2026)**, v1.37 (*Garhwal*), v1.36 (*Haru*), and v1.35 (*Timbernetes*) |
| **Hands-On Lab** | Local multi-node [`kind` sandbox](examples/kind-lab/README.md) + starter `kuberc` + 42 validated YAML & script manifests |
| **Production Operations** | `kubeadm`, upgrades, [`StorageVersionMigration`](08-cluster-operations/storage-version-migration.md), `ingress-nginx` → Gateway API migration, FinOps, DR & Talos Linux |
| **AI/ML & Platform Stack** | DRA, `Workload`/`PodGroup`, Kueue, `JobSet`, `LeaderWorkerSet`, KubeRay, KAITO, Dragonfly, Gateway Inference Extension, Crossplane & Dapr |
| **Security & Supply Chain** | Pod Certificates, `cert-manager`/`trust-manager`/OpenBao, User Namespaces, CEL Admission Policies, SPIFFE/SPIRE, Tetragon, Cosign & SBOM |
| **Real-World Learning** | **49 incident postmortems**, **31 company case studies**, and full **KCNA / KCSA / CKA / CKAD / CKS** exam prep |

---

## What's New in Kubernetes v1.35–v1.38

| Version | Highlight | Status | Guide |
|---------|-----------|--------|-------|
| **v1.38** *(Dec 2026)* | Pod-Level Resources (`spec.resources`) & In-Place Resize | **GA** | [in-place-pod-resize.md](07-scheduling-autoscaling/in-place-pod-resize.md) |
| **v1.38** *(Dec 2026)* | `kuberc` (`kubectl.config.k8s.io/v1`) & WebSockets streaming | **GA** | [kuberc.md](cheat-sheets/kuberc.md) |
| **v1.38** *(Dec 2026)* | DRA partitionable devices, consumable capacity & binding conditions | **GA** | [dynamic-resource-allocation.md](07-scheduling-autoscaling/dynamic-resource-allocation.md) |
| **v1.38 / v1.39** | Dynamic Pods, `EvictionRequest`, `SecurityProfileOCI`, `cgroupDriver` removal prep | Alpha / Watch | [k8s-v1.38-alpha-v1.39-watchlist.md](08-cluster-operations/k8s-v1.38-alpha-v1.39-watchlist.md) |
| **v1.37** *(Aug 2026)* | `metrics.k8s.io/v1` core metrics API | **GA** | [api-groups-reference.md](api-groups-reference.md) |
| **v1.37** *(Aug 2026)* | Pod Certificates (`PodCertificateRequest`) & `ClusterTrustBundle` | **GA** | [pod-certificates.md](06-security/pod-certificates.md) |
| **v1.37** *(Aug 2026)* | `StorageVersionMigration` (`storagemigration.k8s.io/v1`) | **GA** | [storage-version-migration.md](08-cluster-operations/storage-version-migration.md) |
| **v1.37** *(Aug 2026)* | Native HPA Scale-to-Zero (`HPAScaleToZero`) & `Workload` / `PodGroup` | **Beta** | [hpa.md](03-workloads/hpa.md) · [workload-aware-scheduling.md](07-scheduling-autoscaling/workload-aware-scheduling.md) |
| **v1.36** *(Apr 2026)* | OCI Image Volumes, `MutatingAdmissionPolicy`, User Namespaces (`hostUsers: false`) | **GA** | [oci-image-volumes.md](05-storage/oci-image-volumes.md) · [mutating-admission-policy.md](06-security/mutating-admission-policy.md) |
| **2026 Ecosystem** | `ingress-nginx` → Gateway API migration, **Helm 4** (SSA & `kstatus`), **OpenBao**, **Kargo**, **Perses/Sloth** | Active | [migration-ingress-nginx-to-gateway-api.md](04-networking/migration-ingress-nginx-to-gateway-api.md) · [helm-v4.md](10-package-management/helm-v4.md) |

---

## Table of Contents

| # | Category | Topics | Files |
|---|----------|--------|-------|
| 1 | [Kubernetes Overview](#kubernetes-overview) | What is Kubernetes, Why It Exists, Control Plane | 1 |
| 2 | [Core Concepts](01-core-concepts/README.md) | Pods, ReplicaSets, Deployments, Namespaces, Services, Labels, Annotations, Quotas | 17 |
| 3 | [Architecture](02-architecture/README.md) | Control Plane, Worker Nodes, kube-apiserver, etcd, Scheduler, APF, Runtimes | 13 |
| 4 | [Workloads](03-workloads/README.md) | Pods, Native Sidecars, KubeVirt VMs, Deployments, StatefulSets, DaemonSets, Jobs, CronJobs, HPA/VPA/KEDA | 17 |
| 5 | [Networking](04-networking/README.md) | CNI (Calico, Cilium, Flannel), Services, CoreDNS, ExternalDNS, MetalLB/kube-vip, Ingress & `ingress-nginx` Migration, Gateway API (+ Inference), Network Policies | 23 |
| 6 | [Storage](05-storage/README.md) | Volumes, PV, PVC, StorageClasses, `VolumeAttributesClass`, CSI Engines (Rook-Ceph, Longhorn, OpenEBS), OCI Image Volumes, Snapshots, Velero Backup | 11 |
| 7 | [Security](06-security/README.md) | RBAC, ServiceAccounts, SPIFFE/SPIRE, Pod Certificates, `cert-manager`/`trust-manager`/`OpenBao`, Structured Auth & User Namespaces, PSA, Validating/MutatingAdmissionPolicy, OPA, Kyverno, Kubewarden, Falco, Tetragon, Kubescape/Trivy | 26 |
| 8 | [Scheduling & Autoscaling](07-scheduling-autoscaling/README.md) | Scheduling, Taints, Affinity, DRA, In-Place Pod Resize & Pod-Level Resources, Workload/PodGroup, Karpenter, Topology Spread | 16 |
| 9 | [Cluster Operations](08-cluster-operations/README.md) | kubeadm, Upgrades, StorageVersionMigration, v1.38/v1.39 Watchlist, Node Graceful Shutdown, Backup/DR, FinOps, Cluster API, Migrations, Production Readiness | 19 |
| 10 | [Cloud Integrations](09-cloud-integrations/README.md) | EKS, GKE, AKS, k3s/k0s/kind/minikube, Talos Linux | 9 |
| 11 | [Package Management](10-package-management/README.md) | Helm & Helm 4, Kustomize, Carvel (kapp/ytt), OCI Artifacts, `Zot`/`SpinKube`/`Firecracker` | 10 |
| 12 | [CI/CD & GitOps](11-ci-cd-gitops/README.md) | CI/CD, Argo CD, Flux & Flux Operator, Kargo, Keptn, Tekton, Argo Workflows, Progressive Delivery (Rollouts/Flagger), Local Dev (Tilt/Skaffold/Backstage) | 10 |
| 13 | [Supply Chain Security](11-supply-chain/README.md) | Cosign, SBOM, Image Scanning | 4 |
| 14 | [Service Mesh](12-service-mesh/README.md) | Service Mesh, Istio (Sidecar & Ambient), Linkerd, Multi-Cluster Federation & Fleet (`Karmada`/`OCM`/`Liqo`/`Submariner`/`ClusterClass`) | 8 |
| 15 | [Observability](13-observability/README.md) | Monitoring, Prometheus, Grafana, Logging, Tracing, OpenTelemetry, Vector/Alloy/VictoriaMetrics/Profiling, `Perses`/`Sloth`, Alerting | 12 |
| 16 | [Troubleshooting](14-troubleshooting/README.md) | Debugging Pods, Patterns, Encyclopedia, Disaster Cases, 49 Incident Case Studies | 55 |
| 17 | [Advanced Patterns](15-advanced-patterns/README.md) | CRDs, Operators, Stateful Databases (CNPG/Strimzi), Dapr, Crossplane, Kueue, AI/ML (`JobSet`/`LeaderWorkerSet`/`KubeRay`/`KAITO`/`Dragonfly`), Multi-Tenancy/vCluster, Knative, Chaos, WASM, Sandboxes | 21 |
| 18 | [Interview Prep](16-interview-prep/README.md) | KCNA/KCSA Prep, CKA/CKAD/CKS Mock Exams, v1.35–v1.38 Q&A & Study Plans, Interview Q&A, System Design | 20 |
| 19 | [Company Case Studies](17-company-cases/README.md) | Production Kubernetes journeys at 31 organizations | 33 |
| 20 | [Learning Path, Cheatsheets & Examples](docs/README.md) | Learning path, hardening/tuning guides, Headlamp/`krew`, [cheat-sheets](cheat-sheets/README.md) (incl. `kuberc`), [examples](examples/README.md) (incl. `kind-lab`) | 73 |

**Total: 20+ topic categories, 366 Markdown guides & references, and 42 hands-on YAML/script manifests.**

> 💡 *Covers core concepts through **Kubernetes v1.38 ("The Lotus of the Heart", Dec 2026)** — including Native Sidecars, DRA (partitionable devices, consumable capacity, binding conditions), Pod-Level Resources & In-Place Resize, `kuberc` (`v1`), WebSockets streaming, Workload-Aware Scheduling (`Workload`/`PodGroup`), HPA Scale-to-Zero, Pod Certificates & `ClusterTrustBundle`, `StorageVersionMigration`, `metrics.k8s.io/v1`, MutatingAdmissionPolicy, OCI Image Volumes, Pod User Namespaces — plus Helm 4, `ingress-nginx` → Gateway API migration, AI/ML orchestration, cloud & bare-metal, 49 real-world incident case studies, and 31 company deployments.*

---

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/WhoisMonesh/K8S-Everything.git
cd K8S-Everything

# 2. Validate links, Mermaid diagrams, and index counts locally
python3 scripts/validate-links.py
python3 scripts/check-mermaid.py
python3 scripts/check-counts.py

# 3. Optional: spin up the local v1.37/v1.38 kind sandbox
kind create cluster --name k8s-modern-lab --config examples/kind-lab/kind-config.yaml
kubectl --kuberc=examples/kind-lab/kuberc-example.yaml getn

# 4. Optional: browse locally as a searchable docs site
pip install mkdocs-material
mkdocs serve
```

> Use [COMPLETE-INDEX.md](COMPLETE-INDEX.md) for the exhaustive, categorized directory of every single document and manifest.

---

## Featured Playbooks & Reference Guides

| Topic | Location |
|-------|----------|
| **Learning Path** (Zero to Expert, 4 phases, 52 topics) | [`docs/learning-path.md`](docs/learning-path.md) |
| **Tutorial: Nginx + Domain + TLS** (deploy → ingress → cert-manager) | [`examples/tutorials/tutorial-nginx-domain.md`](examples/tutorials/tutorial-nginx-domain.md) |
| **Tutorial: Nginx + Istio** (mTLS, VirtualService, canary) | [`examples/tutorials/tutorial-nginx-istio.md`](examples/tutorials/tutorial-nginx-istio.md) |
| **Tutorial: Full Stack App** (ConfigMap, Secret, PVC, HPA, PDB, monitoring) | [`examples/tutorials/tutorial-full-stack.md`](examples/tutorials/tutorial-full-stack.md) |
| **Cloud Deep Dives** (EKS, GKE, AKS) | [`eks-deep-dive.md`](09-cloud-integrations/eks-deep-dive.md) · [`gke-deep-dive.md`](09-cloud-integrations/gke-deep-dive.md) · [`aks-deep-dive.md`](09-cloud-integrations/aks-deep-dive.md) |
| **Troubleshooting Encyclopedia** (symptom → diagnosis tables) | [`14-troubleshooting/troubleshooting-encyclopedia.md`](14-troubleshooting/troubleshooting-encyclopedia.md) |
| **Disaster Cases & 49 Real Outage Postmortems** | [`disaster-cases.md`](14-troubleshooting/disaster-cases.md) · [`incidents/`](14-troubleshooting/incidents/) |
| **Kubernetes Version History & Lifecycle** (v1.0 → v1.38) | [`kubernetes-versions.md`](kubernetes-versions.md) |
| **Cluster Upgrade Playbook** (zero-downtime + v1.35–v1.38 checks) | [`08-cluster-operations/cluster-upgrade-playbook.md`](08-cluster-operations/cluster-upgrade-playbook.md) |
| **Migration: `ingress-nginx` → Gateway API** | [`04-networking/migration-ingress-nginx-to-gateway-api.md`](04-networking/migration-ingress-nginx-to-gateway-api.md) |
| **Modern Exam Q&A** (v1.35–v1.38 CKA/CKAD/CKS scenarios) | [`16-interview-prep/modern-k8s-v1.35-v1.38-qa.md`](16-interview-prep/modern-k8s-v1.35-v1.38-qa.md) |
| **Cheat Sheets** (`kubectl`, `kuberc`, Helm, YAML, Troubleshooting, Glossary) | [`cheat-sheets/README.md`](cheat-sheets/README.md) |
| **Security Hardening & Performance Tuning Guides** | [`docs/security-hardening-guide.md`](docs/security-hardening-guide.md) · [`docs/performance-tuning-guide.md`](docs/performance-tuning-guide.md) |
| **Lab Workbook & Local `kind` Sandbox** | [`lab-instructions.md`](examples/common-patterns/lab-instructions.md) · [`examples/kind-lab/`](examples/kind-lab/README.md) |

---

## Kubernetes Overview

### What Is Kubernetes?

**Kubernetes** (K8s) is an open-source **container orchestration platform** that automates the deployment, scaling, and management of containerized applications. Originally designed by Google and now maintained by the Cloud Native Computing Foundation (CNCF), Kubernetes groups containers into **logical units** for easy management across clusters of hosts.

### Why It Exists

| Problem | Before Kubernetes | Kubernetes Solution |
|---------|------------------|---------------------|
| Scaling containers | Manual scaling | Auto-scaling with HPA (incl. scale-to-zero), VPA, KEDA, Karpenter |
| Container failures | Manual intervention | Self-healing with restarts, probes, and rescheduling |
| Service discovery | Manual IP tracking | DNS-based service discovery (CoreDNS & EndpointSlices) |
| Rolling updates | Downtime-prone | Zero-downtime rolling updates, canaries & PDBs |
| Networking | Manual config | Flat Pod networking with CNI & Gateway API |
| Storage | Hard-coded volumes | Dynamic CSI provisioning, snapshots & `VolumeAttributesClass` |
| Configuration | Environment-specific files | ConfigMaps, Secrets, External Secrets & OCI Image Volumes |
| Multi-cloud | Vendor lock-in | Portable declarative workloads & Cluster API |

### The Kubernetes Control Plane

```mermaid
graph TD
    A["User / kubectl / kuberc"] --> B["API Server<br/>kube-apiserver"]
    B --> C["etcd<br/>State store"]
    B --> D["kube-scheduler<br/>Assigns pods &amp; PodGroups to nodes"]
    B --> E["kube-controller-manager<br/>Runs controllers"]
    B --> F["cloud-controller-manager<br/>Cloud integrations"]

    subgraph "Control Plane (Master)"
        B
        C
        D
        E
        F
    end

    D --> G["Worker Node 1<br/>kubelet, kube-proxy (nftables)"]
    D --> H["Worker Node 2<br/>kubelet, kube-proxy (nftables)"]
    D --> I["Worker Node 3<br/>kubelet, kube-proxy (nftables)"]

    subgraph "Worker Nodes"
        G
        H
        I
    end
```

---

## Reference Documentation

| Reference | Description |
|-----------|-------------|
| [Kubernetes Certifications](kubernetes-certifications.md) | KCNA, KCSA, CKA, CKAD, CKS exam paths, domains, and study guides |
| [Kubernetes Version Compatibility](kubernetes-versions.md) | Release cycles (v1.0 → v1.38), skew policy, support windows & upgrade paths |
| [Companies Using Kubernetes](companies-using-kubernetes.md) | Major companies and their production Kubernetes adoption |
| [K8s API Groups Reference](api-groups-reference.md) | All API groups, resources, maturity levels, and verbs |
| [kubectl Cheatsheet](cheat-sheets/kubectl.md) | Complete `kubectl` command reference |
| [kuberc Cheatsheet](cheat-sheets/kuberc.md) | `kubectl.config.k8s.io/v1` defaults, aliases & plugin allowlists |
| [YAML Cheatsheet](cheat-sheets/yaml.md) | Kubernetes YAML quick reference |

---

## Certification Roadmap

| Exam | Focus | Prerequisite | Guide |
|------|-------|--------------|-------|
| **KCNA** — Kubernetes & Cloud Native Associate | Cloud-native fundamentals (MCQ) | — | [kcna-kcsa-prep.md](16-interview-prep/kcna-kcsa-prep.md) |
| **KCSA** — Kubernetes & Cloud Native Security Associate | Security fundamentals (MCQ) | — | [kcna-kcsa-prep.md](16-interview-prep/kcna-kcsa-prep.md) |
| **CKA** — Certified Kubernetes Administrator | Cluster admin & troubleshooting | — | [cka.md](16-interview-prep/cka.md) · [Mock](16-interview-prep/cka-mock-exam.md) |
| **CKAD** — Certified Kubernetes Application Developer | App design, rollout & observability | — | [ckad.md](16-interview-prep/ckad.md) · [Mock](16-interview-prep/ckad-mock-exam.md) |
| **CKS** — Certified Kubernetes Security Specialist | Cluster & supply-chain hardening | CKA required | [cks.md](16-interview-prep/cks.md) · [Mock](16-interview-prep/cks-mock-exam.md) |

### Suggested Learning Path

1. **Fundamentals** — Core Concepts → Architecture
2. **Developer Track** — Workloads → Networking → Storage → Package Management
3. **Administrator Track** — Cluster Operations → Scheduling & Autoscaling → Observability
4. **Platform & Security Track** — Security → Service Mesh → Advanced Patterns & AI/ML → GitOps
5. **Master Debugging** — Troubleshooting → 49 Real Incident Case Studies
6. **Ace Interviews & Exams** — [Interview Prep](16-interview-prep/README.md) & [Modern v1.35–v1.38 Q&A](16-interview-prep/modern-k8s-v1.35-v1.38-qa.md)
7. **Learn from Scale** — [31 Company Case Studies](17-company-cases/README.md)

---

## Companies Using Kubernetes

| Company | Use Case |
|---------|----------|
| [Netflix](companies-using-kubernetes.md) | Microservices & platform orchestration |
| [Spotify](companies-using-kubernetes.md) | Backend services & data infrastructure |
| [Airbnb](companies-using-kubernetes.md) | Containerized microservices |
| [Shopify](companies-using-kubernetes.md) | E-commerce platform & fraud detection |
| [Pinterest](companies-using-kubernetes.md) | Big data & ML workloads |
| [Reddit](companies-using-kubernetes.md) | Microservices migration |
| [Capital One](companies-using-kubernetes.md) | Financial services & compliance |
| [Boeing](companies-using-kubernetes.md) | Aerospace & HPC workloads |
| [Adidas](companies-using-kubernetes.md) | Global e-commerce platform |
| [Booking.com](companies-using-kubernetes.md) | Travel booking & microservices |

> See [Companies Using Kubernetes](companies-using-kubernetes.md) and [`17-company-cases/`](17-company-cases/README.md) for all 31 detailed case studies.

---

## Real Incidents & Learnings

| Pattern | Root Cause | Where It's Covered |
|---------|------------|--------------------|
| Node pool misconfiguration (e.g., GitHub 2022) | Wrong labels/taints → scheduler can't place Pods | [Troubleshooting patterns](14-troubleshooting/troubleshooting-patterns.md) · [Cluster ops](08-cluster-operations/README.md) |
| etcd corruption / quorum loss (e.g., GitLab 2023) | Missing off-cluster etcd backup + restore plan | [Backup & Restore](08-cluster-operations/backup-restore.md) · [etcd](02-architecture/etcd.md) |
| Pod networking plugin failure (e.g., AWS EKS) | CNI/Calico daemon down / bad config | [CNI & kube-proxy](04-networking/cni-kube-proxy.md) · [CNI plugins](04-networking/cni-plugins.md) |
| Resource limits misconfigured (e.g., Slack migration) | CPU throttling / OOM storms | [Resources](07-scheduling-autoscaling/resources.md) · [In-Place Resize](07-scheduling-autoscaling/in-place-pod-resize.md) |
| Cluster security breaches (e.g., Tesla 2018) | Exposed dashboard + missing RBAC | [Security](06-security/README.md) · [RBAC](06-security/rbac.md) |

---

## Document Structure

Each concept guide follows a consistent, skimmable template:
- **What It Is** — Crisp one-line definition
- **Why It Exists** — The problem it solves
- **Architecture** — GitHub-compatible Mermaid diagram
- **Key Features** — Core capabilities and API status
- **Code Example** — Valid YAML manifests and `kubectl` / CLI snippets
- **Best Practices** — Production operational guidance
- **Common Issues & Solutions** — Real-world symptoms and fixes
- **Interview Questions** — Common Q&A *(where relevant)*
- **Related Concepts** — Cross-references across the encyclopedia

---

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for the document template, Mermaid formatting rules, and local validation commands (`validate-links.py`, `check-mermaid.py`, and `check-counts.py`).

## License

Released under the [MIT License](LICENSE). Educational reference for Kubernetes practitioners, platform engineers, SREs, and developers preparing for CNCF certifications.

<div align="center">

**If this encyclopedia helps you, consider giving it a ⭐ to help others discover it!**

</div>
