# Kubernetes Certifications Guide

> **Category:** Certification / Interview Prep

## Overview

The Cloud Native Computing Foundation (CNCF) offers five Kubernetes certifications that validate your skills across roles:

| Certification | Level | Focus | Format | Prerequisites |
|--------------|-------|-------|--------|---------------|
| **KCNA** | Associate (entry) | Cloud Native & K8s Fundamentals | Multiple-choice (90 min) | None |
| **KCSA** | Associate (entry) | Cloud Native Security Fundamentals | Multiple-choice (90 min) | None |
| **CKA** | Administrator | Cluster Architecture, Upgrades & Ops | Hands-on terminal (120 min) | None |
| **CKAD** | Developer | App Design, Packaging & Debugging | Hands-on terminal (120 min) | None (CKA recommended) |
| **CKS** | Specialty | Hardening, Runtime & Supply Chain Security | Hands-on terminal (120 min) | Active CKA |

---

## CKA — Certified Kubernetes Administrator

### Exam Details
- **Duration**: 2 hours (120 minutes)
- **Format**: Hands-on, performance-based labs
- **Cost**: $445
- **Passing Score**: 66%
- **Attempts**: 1 free retake within 1 year (plus 2 `killer.sh` simulator sessions)
- **Validity**: 2 years
- **Environment**: Proctored remote desktop terminal with official Kubernetes docs access

### Curriculum (Updated 2025+ — CKA v1.32+)

| Domain | Weight | Topics |
|--------|--------|--------|
| **Cluster Architecture, Installation & Configuration** | 25% | - `kubeadm` install/configure HA control plane<br>- Upgrades, etcd backup/restore, CRI, RBAC, Helm & Kustomize |
| **Workloads & Scheduling** | 15% | - Deployments, StatefulSets, DaemonSets<br>- ConfigMaps, Secrets, Resource limits, autoscaling |
| **Services & Networking** | 20% | - Service networking, CoreDNS<br>- Ingress **& Gateway API (`Gateway`/`HTTPRoute`)**<br>- NetworkPolicies |
| **Storage** | 10% | - StorageClasses, PV/PVC dynamic provisioning<br>- Access modes & reclaim policies |
| **Troubleshooting** | 30% | - Control plane & worker node (`kubelet`) debugging<br>- Pod, networking & storage troubleshooting |

### Key Skills Tested

```bash
# Cluster setup & maintenance (25%)
kubeadm init
kubeadm join
kubectl config view/set-credentials/set-cluster
kubectl apply -f /etc/kubernetes/manifests/

# Workload management (15%)
kubectl create deploy web --image=nginx
kubectl expose deploy web --port=80
kubectl rollout status deploy/web

# Networking (20%)
kubectl apply -f ingress.yaml
kubectl apply -f network-policy.yaml

# Storage (10%)
kubectl apply -f pv-pvc.yaml
kubectl get sc

# Troubleshooting (30%)
kubectl describe pod <pod>
kubectl logs <pod> --previous
kubectl exec -it <pod> -- /bin/sh
```

---

## CKAD — Certified Kubernetes Application Developer

### Exam Details
- **Duration**: 2 hours (120 minutes)
- **Format**: Hands-on labs
- **Cost**: $445
- **Passing Score**: 66%
- **Validity**: 2 years
- **Environment**: Proctored Linux terminal with `kubectl`

### Curriculum Highlights

| Domain | Weight | Topics |
|--------|--------|--------|
| **Application Design & Build** | 20% | - Multi-container pods (sidecar, init, native sidecars)<br>- Jobs, CronJobs, container images<br>- Persistent & ephemeral volumes |
| **Application Deployment** | 20% | - Deployments, rolling updates, blue-green/canary<br>- Helm charts and Kustomize |
| **Application Observability & Maintenance** | 15% | - Liveness, readiness, startup probes<br>- Container logs, debugging, API deprecations |
| **Application Environment, Configuration & Security** | 25% | - ConfigMaps, Secrets, ServiceAccounts<br>- SecurityContext, ResourceQuotas, LimitRanges |
| **Services & Networking** | 20% | - Services, Ingress, Gateway API<br>- NetworkPolicies |

---

## CKS — Certified Kubernetes Security Specialist

### Exam Details
- **Duration**: 2 hours (120 minutes)
- **Prerequisites**: Valid CKA certification
- **Cost**: $445
- **Passing Score**: 67%
- **Validity**: 2 years

### Curriculum (Updated — CKS)

| Domain | Weight | Topics |
|--------|--------|--------|
| **Cluster Setup** | 15% | - NetworkPolicies, CIS benchmarks (`kube-bench`), Ingress/Gateway TLS |
| **Cluster Hardening** | 15% | - RBAC least privilege, ServiceAccount tokens, API server hardening, upgrades |
| **System Hardening** | 10% | - Minimize host OS footprint, AppArmor/seccomp, kernel/IAM hardening |
| **Minimize Microservice Vulnerabilities** | 20% | - Pod Security Admission (PSA), SecurityContext, Secrets, RuntimeClass (gVisor/Kata), Pod-to-Pod mTLS |
| **Supply Chain Security** | 20% | - ImagePolicyWebhook, ValidatingAdmissionPolicy, Cosign/SBOM, Trivy image scanning |
| **Monitoring, Logging & Runtime Security** | 20% | - Falco behavioral analytics, audit logging, immutability, container forensics |

```bash
# Security commands tested
kubectl auth can-i list pods --namespace=prod
kubectl api-resources --namespaced=true
kubectl get secrets -o jsonpath='{.data.token}'

# Policy enforcement
kubectl apply -f kyverno-policy.yaml
kubectl get clusterpolicy -o wide

# Network policies
kubectl apply -f network-policy-default-deny.yaml
kubectl get networkpolicy
```

---

## Study Plan (12 Weeks)

### Weeks 1-2: Foundation
- Read [Core Concepts](01-core-concepts/)
- Practice `kubectl` commands in a playground
- Understand Pods, Deployments, Services

### Weeks 3-4: Architecture & Workloads
- Study [Architecture](02-architecture/)
- Master workload resources (ReplicaSets, StatefulSets, DaemonSets)
- Practice YAML manifests

### Weeks 5-6: Networking & Storage
- Learn Services, Ingress, NetworkPolicies
- Master PV/PVC/StorageClass
- Practice port forwarding and service discovery

### Weeks 7-8: Security & Configuration
- Study [Security](06-security/) — RBAC, ServiceAccounts
- Practice ConfigMaps, Secrets, PSP/PSA
- Learn admission controllers

### Weeks 9-10: Troubleshooting
- Practice [Troubleshooting](14-troubleshooting/) scenarios
- Learn debugging techniques
- Use `kubectl describe`, `kubectl logs`

### Weeks 11-12: Practice Exams
- Use [killer.sh](https://killer.sh) for CKA/CKS practice
- Take full-length mock exams
- Review weak areas

### Resources

| Resource | CKA | CKAD | CKS |
|----------|-----|------|-----|
| [killer.sh](https://killer.sh) | ✅ | ✅ | ✅ |
| [KodeKloud](https://kodekloud.com) | ✅ | ✅ | ✅ |
| [Linux Academy / A Cloud Guru](https://acloudguru.com) | ✅ | ✅ | ✅ |
| [CNCFS Accredited](https://training.linuxfoundation.org) | ✅ | ✅ | ✅ |

---

## Exam Day Tips

1. **Print the docs cheat sheet** — `kubectl explain`, `kubectl api-resources`, `kubectl api-versions` work during exam
2. **Bookmark the Kubernetes documentation** — the exam allows one tab open to kubernetes.io/docs
3. **Use `--save-config`** on all `kubectl apply` so you can easily update
4. **Use context shortcuts** — `kubectl config use-context`
5. **Use `-o yaml`** and `-o json` to debug resources
6. **Time management** — flag hard questions, come back
7. **Copy/paste YAML** — you can save your own YAML files and re-apply them

```bash
# Useful aliases for the exam (add to ~/.bashrc)
alias k='kubectl'
alias kk='kubectl -n'
export DOCKER_API_VERSION=1.39
```

## Related Resources

- [Exam Curriculum](https://github.com/cncf/curriculum)
- [killer.sh](https://killer.sh) — Official practice environment
- [Study Plan](16-interview-prep/study-plan.md)
- [Practice Tests](16-interview-prep/cka-practice.md)