# KCNA & KCSA Prep Guide & Practice Questions

> **Category:** Certification & Interview Prep

## Overview

The **KCNA** (Kubernetes and Cloud Native Associate) and **KCSA** (Kubernetes and Cloud Native Security Associate) are CNCF's **90-minute multiple-choice entry certifications**—ideal stepping stones before hands-on **CKA**, **CKAD**, and **CKS** exams, as well as solid conceptual prep for platform/cloud-native interviews.

| Exam | Target Audience | Format & Duration | Passing Score | Domains Covered |
|------|-----------------|-------------------|---------------|-----------------|
| **KCNA** | Engineers, architects & cloud practitioners | 60 MCQs / 90 min (proctored) | 75% | K8s Fundamentals (46%), Container Orchestration (22%), Cloud Native Architecture (16%), Observability (8%), App Delivery (8%) |
| **KCSA** | Security-minded devs, SREs & pre-CKS candidates | 60 MCQs / 90 min (proctored) | 75% | Cloud Native Security Overview (14%), Cluster Component Security (22%), Security Fundamentals (22%), Threat Model (16%), Platform Security (16%), Compliance (10%) |

---

## KCNA Domain Focus Map

```mermaid
flowchart TD
    KCNA["KCNA Certification (100%)"] --> F["Kubernetes Fundamentals (46%)<br/>Pods, Services, APIs, Scheduling"]
    KCNA --> O["Container Orchestration (22%)<br/>CRI, CNI, CSI, Security, Networking"]
    KCNA --> A["Cloud Native Architecture (16%)<br/>Autoscaling, Serverless, CNCF Personas"]
    KCNA --> Ob["Cloud Native Observability (8%)<br/>Prometheus, Telemetry, Cost/FinOps"]
    KCNA --> D["Cloud Native App Delivery (8%)<br/>GitOps, CI/CD, Helm, Kustomize"]
```

---

## KCNA Practice Questions (Conceptual)

**Q1. Which Kubernetes control-plane component watches for newly created Pods with no assigned node and selects a healthy node for them?**
- A) `kube-controller-manager`
- B) `kube-scheduler`
- C) `kubelet`
- D) `etcd`
> **Answer:** **B (`kube-scheduler`)** — filters eligible nodes and scores them before binding the Pod; `kubelet` then pulls images and starts containers on the chosen node.

**Q2. What standard interface allows Kubernetes to interact dynamically with external block and file storage vendors without baking driver code into core Kubernetes?**
- A) CNI (Container Network Interface)
- B) CRI (Container Runtime Interface)
- C) CSI (Container Storage Interface)
- D) OCI (Open Container Initiative)
> **Answer:** **C (`CSI`)**.

**Q3. In GitOps (Argo CD / Flux), how is drift between the live cluster and the Git repository detected and corrected?**
- A) A CI webhook pushes `kubectl apply` scripts every commit only
- B) An in-cluster pull controller continuously compares live API state against Git and reconciles differences
- C) `kube-proxy` syncs manifests across nodes
- D) Developers manually run `helm diff`
> **Answer:** **B** — continuous pull-based reconciliation loops detect and fix drift automatically.

**Q4. Which Kubernetes Service type exposes an application internally only within the cluster on a stable virtual IP?**
- A) `NodePort`
- B) `LoadBalancer`
- C) `ClusterIP`
- D) `ExternalName`
> **Answer:** **C (`ClusterIP`)**.

**Q5. Which CNCF observability signals make up the standard three pillars?**
- A) Metrics, Logs, and Traces
- B) Dashboards, Snapshots, and Hooks
- C) Pods, Services, and Ingresses
- D) Alerts, Events, and Audits
> **Answer:** **A (Metrics, Logs, and Traces)**.

---

## KCSA Practice Questions (Security)

**Q1. What are the "4C's of Cloud Native Security" ordered from outermost layer inward?**
- A) Container -> Cluster -> Code -> Cloud
- B) Cloud -> Cluster -> Container -> Code
- C) Code -> Container -> Cloud -> Cluster
- D) Cluster -> Cloud -> Code -> Container
> **Answer:** **B (Cloud -> Cluster -> Container -> Code)** — vulnerabilities at outer layers undermine guarantees at inner layers.

**Q2. Which built-in Kubernetes admission controller replaced the removed `PodSecurityPolicy` (removed in v1.25) with `Privileged`, `Baseline`, and `Restricted` profiles?**
- A) `MutatingAdmissionWebhook`
- B) `PodSecurity` (Pod Security Admission / PSA)
- C) `NamespaceLifecycle`
- D) `ResourceQuota`
> **Answer:** **B (`PodSecurity` / PSA)**.

**Q3. By default without an explicit `NetworkPolicy` in a namespace, how does Kubernetes handle Pod-to-Pod network traffic?**
- A) All ingress and egress traffic is denied by default
- B) Only same-namespace traffic is allowed
- C) All Pod-to-Pod traffic is allowed across namespaces unless a selecting `NetworkPolicy` restricts it
- D) All traffic requires mTLS
> **Answer:** **C** — Pods are non-isolated until selected by at least one `NetworkPolicy`.

**Q4. Why is encrypting Kubernetes `Secret` objects at rest in `etcd` (e.g., via KMS v2 `EncryptionConfiguration`) recommended?**
- A) Because Kubernetes Secrets only use base64 encoding by default, which anyone with etcd disk/snapshot access can decode trivially
- B) Because TLS certificates fail to mount without it
- C) Because RBAC cannot filter `secrets` otherwise
- D) Because Pods read etcd directly over plaintext HTTP
> **Answer:** **A** — Base64 is encoding, not encryption; `EncryptionConfiguration` protects raw `etcd` snapshots and backend disks.

**Q5. In supply-chain security, what do Cosign + SBOMs + SLSA attestations collectively verify before admission?**
- A) Container CPU limits match cluster Node allocatable memory
- B) Provenance, cryptographic image integrity, and software component inventory (SBOM) before a Pod can run
- C) CoreDNS upstream forwarders are reachable
- D) PersistentVolume snapshots succeed
> **Answer:** **B** — cryptographic signing, build provenance, and SBOM transparency stop tampered or unverified artifacts from entering production.

---

## Study Checklist Before Booking

1. Complete [Core Concepts](../01-core-concepts/README.md), [Architecture](../02-architecture/README.md), [Networking](../04-networking/README.md), and [Security](../06-security/README.md).
2. Review [Security Hardening Guide](../docs/security-hardening-guide.md) and [CNCF Landscape](../02-architecture/cncf-landscape.md).
3. Pair this guide with [Kubernetes Certifications](../kubernetes-certifications.md) and [Certification Study Plan](../docs/certification-study-plan.md) when transitioning to hands-on CKA/CKS labs.

## Related Resources

- [Kubernetes Certifications Overview](../kubernetes-certifications.md)
- [CKA Study Guide](cka.md)
- [CKS Study Guide](cks.md)
- [Interview Questions](interview-questions.md)
- [CNCF Landscape](../02-architecture/cncf-landscape.md)