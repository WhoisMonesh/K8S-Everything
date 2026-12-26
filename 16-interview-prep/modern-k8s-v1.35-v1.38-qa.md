# Modern Kubernetes (v1.35–v1.38) Exam & Interview Q&A

> **Category:** Interview Prep / CKA, CKAD & CKS Modern Topics

## Why This Guide Exists

Certification exams (CKA, CKAD, CKS) and senior SRE interviews increasingly test **Kubernetes v1.35–v1.38** features that replace legacy workarounds. Use these concise scenario Q&As and hands-on commands alongside the main mock exams.

---

## Q1: Resize a Pod's Shared CPU & Memory Budget Without Restarting (CKA / CKAD)

**Question:** A running Pod `shared-budget-pod` has Pod-level `spec.resources` configured (`v1.38+` GA). Increase its shared CPU limit to `2` without recreating the Pod.

**Answer:**
```bash
kubectl patch pod shared-budget-pod --subresource resize --patch \
  '{"spec":{"resources":{"requests":{"cpu":"1"},"limits":{"cpu":"2"}}}}'

# Verify resize status (Deferred / Infeasible / allocated resources)
kubectl get pod shared-budget-pod -o jsonpath='{.status.conditions}{"\n"}'
```

---

## Q2: Scale a Queue Worker Deployment to Zero Using Native HPA (CKAD)

**Question:** Can `HorizontalPodAutoscaler` scale a Deployment down to `0` replicas without KEDA?

**Answer:** Yes on **Kubernetes v1.37+** (`HPAScaleToZero`, Beta & enabled by default) — **provided you use `Object` or `External` metrics** (not CPU/memory, which vanish at 0 replicas):
```yaml
minReplicas: 0
maxReplicas: 20
metrics:
  - type: External
    external:
      metric:
        name: jobs_queue_depth
      target:
        type: Value
        value: "10"
```
Check the **`ScaledToZero`** status condition via `kubectl describe hpa <name>`.

---

## Q3: Lock Down `kubectl` Exec Credential Plugins (CKS)

**Question:** A developer regularly switches between multiple downloaded `kubeconfig` files. How do you block arbitrary `exec` credential plugins using Kubernetes v1.38 GA configuration?

**Answer:** Use `~/.kube/kuberc` (`apiVersion: kubectl.config.k8s.io/v1`, `kind: Preference`) with `credentialPluginPolicy: Allowlist` and explicit **`command:`** entries (note: the beta `name:` alias was dropped in `v1`):
```yaml
apiVersion: kubectl.config.k8s.io/v1
kind: Preference
credentialPluginPolicy: Allowlist
credentialPluginAllowlist:
  - command: gke-gcloud-auth-plugin
  - command: kubelogin
```

---

## Q4: Re-Encrypt All Secrets After Rotating a KMS v2 Key (CKA / CKS)

**Question:** You placed a new KMS key first in `EncryptionConfiguration` and restarted `kube-apiserver`. How do you ensure existing Secrets in `etcd` are rewritten under the new key without external scripts?

**Answer:** On **Kubernetes v1.37+**, create a built-in **`StorageVersionMigration`** (`storagemigration.k8s.io/v1`, GA):
```yaml
apiVersion: storagemigration.k8s.io/v1
kind: StorageVersionMigration
metadata:
  name: rotate-secrets-2026-12
spec:
  resource:
    group: ""
    version: "v1"
    resource: "secrets"
```
Wait for `status.conditions` to show `Succeeded: True` before retiring the old key.

---

## Q5: Upgrade Pitfalls — What Breaks in v1.35 → v1.38? (CKA)

**Answer:**
- **v1.35**: **cgroup v1 removed** (kubelet fails to start without cgroup v2); `kube-proxy` **`ipvs` deprecated**.
- **v1.36**: **`gitRepo` volume removed**; **`service.spec.externalIPs` deprecated**; community `ingress-nginx` retired (March 2026) → migrate to Gateway API.
- **v1.37**: Purge legacy `scheduling.k8s.io/v1alpha2` `Workload`/`PodGroup` manifests; `metrics.k8s.io/v1` is GA; `PodCertificateRequest` & `ClusterTrustBundle` are GA.
- **v1.38**: **~30 old GA feature gates purged** (leaving them in `--feature-gates` crashes startup); `KUBECTL_REMOTE_COMMAND_WEBSOCKETS` & `KUBECTL_PORT_FORWARD_WEBSOCKETS` removed; `kuberc` `v1alpha1`/`v1beta1` deprecated; verify CRI `RuntimeConfig` ahead of v1.39 `cgroupDriver` fallback removal.

---

## Q6: Native Pod Certificates vs Legacy CSRs (CKS)

**Question:** How does `PodCertificateRequest` (`certificates.k8s.io/v1`, GA v1.37) improve on `CertificateSigningRequest`?

**Answer:** `kubelet` generates the private key locally, binds immutable Pod/Node identity enforced by `NodeAuthorizer`/`NodeRestriction`, skips the **manual approval step**, mounts the cert + **`ClusterTrustBundle`** via projected volumes, and rotates certs automatically before expiration.

---

## Q7: Why Does `kube-scheduler` Need `Workload` / `PodGroup` for AI Training? (CKA)

**Answer:** Single-Pod scheduling can deadlock distributed jobs (two jobs each holding half the GPUs waiting for the rest). **`Workload` & `PodGroup`** (`scheduling.k8s.io/v1beta1`, Beta v1.37) enable native **all-or-nothing gang scheduling** (`gang.minCount`), workload-aware preemption, and queueing directly inside `kube-scheduler`.

## Related Resources

- [Kubernetes Versions & Lifecycle](../kubernetes-versions.md)
- [kuberc Cheat Sheet](../cheat-sheets/kuberc.md)
- [CKA Mock Exam](cka-mock-exam.md)
- [CKAD Mock Exam](ckad-mock-exam.md)
- [CKS Mock Exam](cks-mock-exam.md)
