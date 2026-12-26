# StorageVersionMigration (`storagemigration.k8s.io/v1`)

> **Category:** Cluster Operations / Upgrades & Encryption (`storagemigration.k8s.io/v1`, GA in Kubernetes v1.37)

## What It Is

**`StorageVersionMigration`** (`storagemigration.k8s.io/v1`, **GA in Kubernetes v1.37**) is a built-in Kubernetes control-plane API and controller that rewrites stored API objects (built-in resources or CRDs) in `etcd` to their latest preferred storage version — or re-encrypts them under a new encryption-at-rest / KMS key — **without external migration scripts or out-of-tree operators**.

## Why It Exists

When you update a CRD's `storage: true` version (e.g., from `v1alpha1` to `v1`) or rotate a KMS/AES encryption key in `EncryptionConfiguration`, **existing objects already stored in `etcd` are NOT automatically rewritten**. They remain encoded in the old schema or old key until read/written again. Historically, operators had to deploy `kube-storage-version-migrator` or run fragile `kubectl get ... | kubectl replace` loops. In v1.37+, the control plane handles this safely, declaratively, and natively.

## Architecture

```mermaid
graph LR
    Admin["Platform Operator"] -->|"creates StorageVersionMigration"| API["kube-apiserver"]
    API --> Ctrl["Built-in Migration Controller"]
    Ctrl -->|"lists &amp; triggers safe no-op write"| Etcd["etcd (re-encoded in latest version / new KMS key)"]
    Ctrl -->|"updates status.conditions (Succeeded / Failed)"| API
```

## Key Features

- **GA & Enabled by Default (v1.37+)**: No external controller installation required.
- **Built-In Resources & CRDs**: Works on any resource with an integer `resourceVersion` property (all standard Kubernetes resources and CRDs).
- **Safe KMS Key Rotation**: After putting a new key first in `EncryptionConfiguration`, triggering a `StorageVersionMigration` on `secrets` guarantees every Secret in `etcd` is re-encrypted with the new key before retiring the old key.
- **Declarative Progress Tracking**: Exposes standard `status.conditions` (`Running`, `Succeeded`, `Failed`) for automated upgrade pipelines.

## Code Example

### Migrate a CRD to `v1` Storage Version

```yaml
apiVersion: storagemigration.k8s.io/v1
kind: StorageVersionMigration
metadata:
  name: widgets-crd-v1-migration
spec:
  resource:
    group: "platform.example.com"
    version: "v1"
    resource: "widgets"
```

### Re-Encrypt All Secrets After KMS Key Rotation

```yaml
apiVersion: storagemigration.k8s.io/v1
kind: StorageVersionMigration
metadata:
  name: rotate-secrets-kms-2026-12
spec:
  resource:
    group: ""
    version: "v1"
    resource: "secrets"
```

```bash
# Watch migration progress
kubectl get storageversionmigrations \
  -o=custom-columns=NAME:.metadata.name,RESOURCE:.spec.resource.resource,STATUS:.status.conditions[*].type

# Inspect details if a migration fails or stalls
kubectl describe storageversionmigration rotate-secrets-kms-2026-12
```

## Pre-Upgrade Checklist: v1.36 → v1.38 Removals

Pair `StorageVersionMigration` with these critical upgrade checks:

| Target Version | Mandatory Check Before Upgrading |
|----------------|----------------------------------|
| **v1.35+** | Confirm every node runs **cgroup v2** (cgroup v1 support removed); plan migration off `kube-proxy` `ipvs` mode (deprecated) |
| **v1.36+** | Remove any **`gitRepo` volumes** (removed); audit and replace **`service.spec.externalIPs`** (deprecated) |
| **v1.37+** | Delete stale **`scheduling.k8s.io/v1alpha2`** `Workload`/`PodGroup` manifests before enabling `v1beta1` |
| **v1.38+** | Strip **~30 removed long-GA feature gates** from kubelet/kubeadm/apiserver flags (unknown gates crash startup); verify CRI reports `RuntimeConfig` ahead of v1.39 `cgroupDriver` fallback removal |

## Best Practices

- **Take an `etcd` snapshot** before running bulk migrations across large clusters.
- **Avoid running dozens of migrations simultaneously** on high-churn API servers — pace them to protect `etcd` disk IOPS and compaction lag.
- Confirm **`status.conditions` shows `Succeeded: True`** before removing an old CRD version from `spec.versions` or retiring an old KMS encryption key.
- Re-use declarative migration manifests in GitOps / upgrade pipelines (using unique dated names per rotation).

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| CRD still cannot drop old version | `StorageVersionMigration` has not completed or failed on an invalid object | Inspect `status.conditions` and fix/delete invalid CR instances; verify `status.storedVersions` on CRD |
| Elevated API server latency during migration | Large object count rewritten rapidly | Migrate one resource at a time during low-traffic windows; monitor `etcd_disk_wal_fsync_duration_seconds` |
| `resource not found` | Incorrect `group` (use `""` for core), plural `resource`, or `version` | Verify exact tuple with `kubectl api-resources -o wide` |

## Related Concepts

- [Cluster Upgrade Playbook](cluster-upgrade-playbook.md)
- [Backup & Restore (etcd + Velero)](backup-restore.md)
- [Secrets & KMS v2 Encryption](../06-security/secrets.md)
- [CRDs](../15-advanced-patterns/crds.md)
