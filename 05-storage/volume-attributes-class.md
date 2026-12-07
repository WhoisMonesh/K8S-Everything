# VolumeAttributesClass & Live PVC Tuning

> **Category:** Storage / Dynamic Performance Tuning

## What It Is

**`VolumeAttributesClass`** (`storage.k8s.io/v1`, **GA in Kubernetes v1.34**) is a cluster-scoped API object that lets platform admins expose named storage performance profiles (such as `silver-3000-iops` vs `gold-16000-iops`) so teams can **modify the IOPS, throughput, and storage parameters of an existing bound PVC in place**—without detaching disks or recreating Pods.

## Why It Exists

Previously, `StorageClass` parameters were immutable once a `PersistentVolumeClaim` bound to a PV:
- Raising AWS EBS `gp3` IOPS/throughput required manual out-of-band cloud CLI/Terraform edits (causing state drift) or migrating data onto a brand-new PVC.
- Kubernetes `allowVolumeExpansion: true` only grew storage **capacity** (`spec.resources.requests.storage`), never **performance** (`IOPS` / `MB/s`).

`VolumeAttributesClass` separates **mutable runtime performance attributes** from immutable volume provisioning fields.

## Architecture

```mermaid
flowchart LR
    Admin["Platform Admin"] -->|"defines"| VAC["VolumeAttributesClass<br/>(gold-16k-iops)"]
    Dev["App Team"] -->|"patches PVC volumeAttributesClassName"| PVC["Existing Bound PVC"]
    PVC -->|"reconciled by"| Resizer["CSI external-resizer"]
    Resizer -->|"ModifyVolume gRPC call"| CSI["Cloud / Block CSI Driver"]
    CSI -->|"live IOPS/throughput upgrade"| Disk["Underlying Volume (No Pod Restart)"]
```

## Example Manifests

### 1. Admin Defines Mutable Storage Performance Tiers

```yaml
apiVersion: storage.k8s.io/v1
kind: VolumeAttributesClass
metadata:
  name: gp3-standard
driverName: ebs.csi.aws.com
parameters:
  iops: "3000"
  throughput: "125"
---
apiVersion: storage.k8s.io/v1
kind: VolumeAttributesClass
metadata:
  name: gp3-high-perf
driverName: ebs.csi.aws.com
parameters:
  iops: "12000"
  throughput: "500"
```

### 2. Reference or Live-Upgrade on a PVC

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: analytics-db-pvc
  namespace: data
spec:
  accessModes:
    - ReadWriteOnce
  storageClassName: gp3-csi
  volumeAttributesClassName: gp3-standard   # Later patch to: gp3-high-perf
  resources:
    requests:
      storage: 200Gi
```

```bash
# Upgrade a live bound PVC's IOPS/throughput without downtime
kubectl patch pvc analytics-db-pvc -n data \
  -p '{"spec":{"volumeAttributesClassName":"gp3-high-perf"}}'

# Monitor live modification progress in status conditions & fields
kubectl get pvc analytics-db-pvc -n data -o yaml
# Watch: status.currentVolumeAttributesClassName & status.modifyVolumeStatus
```

## `StorageClass` Expansion vs `VolumeAttributesClass`

| Capability | `StorageClass` (`allowVolumeExpansion`) | `VolumeAttributesClass` |
|------------|-----------------------------------------|-------------------------|
| **What it modifies** | Disk size (`Gi` / `Ti`) — grow only | Performance parameters (`iops`, `throughput`, `provisioned-iops-tier`) |
| **Pod restart needed?** | Usually no (online fs resize for ext4/xfs) | No (driver-dependent live `ModifyVolume`) |
| **Mutates existing PV?** | Yes (one-way capacity increase) | Yes (can scale tiers up or down subject to cloud cooldowns) |
| **RBAC / Governance** | Namespaced PVC spec | Admin-controlled named profiles (users can't set arbitrary `500,000` IOPS) |

## Verification & Debugging

```bash
# Inspect all available VolumeAttributesClasses
kubectl get volumeattributesclasses

# Check PVC modification status conditions
kubectl describe pvc analytics-db-pvc -n data
```

## Common Issues

| Symptom | Cause | Fix |
|---------|-------|-----|
| `currentVolumeAttributesClassName` stays unchanged | CSI driver lacks `MODIFY_VOLUME` capability or `external-resizer` < v1.11 | Upgrade CSI driver (`ebs-csi-driver >= 1.32`, `pd-csi-driver`, etc.) and sidecar controller |
| Volume modification fails with rate-limit error | Cloud provider cooldown between volume modifications (e.g., AWS EBS 6-hour cooldown) | Wait for cloud modification cooldown before issuing another tier change |
| `driverName` mismatch error on PVC bind | PVC's `StorageClass` provisioner doesn't match `VolumeAttributesClass.driverName` | Ensure `driverName` matches the exact CSI `provisioner` name |

## Best Practices

1. **Curate 2–4 standardized `VolumeAttributesClass` tiers** (`standard`, `high-iops`, `burst`) rather than letting every workload invent ad-hoc parameters.
2. **Remember cloud modification cooldowns** before automating rapid IOPS autoscaling.
3. **Keep `StorageClass` default capacity clean** and pair `allowVolumeExpansion: true` with `VolumeAttributesClass` for complete day-2 disk elasticity.

## Interview Questions

**Q: Why was `VolumeAttributesClass` introduced if `StorageClass` already has `parameters`?**
A: `StorageClass.parameters` are evaluated only at initial volume creation and cannot be safely edited on existing PVCs. `VolumeAttributesClass` introduces governed, mutable performance profiles (`iops`, `throughput`) that can be changed in place on bound PVCs.

## Related Resources

- [StorageClasses](storage-classes.md)
- [Persistent Volumes](persistent-volumes.md)
- [Distributed CSI Engines](csi-storage-engines.md)
- [Kubernetes Versions](../kubernetes-versions.md)