# Velero (Kubernetes Backup & Disaster Recovery)

> **Category:** Storage / Backup & Restore

## What It Is

**Velero** is an open-source tool to safely **back up, restore, and migrate Kubernetes cluster resources and persistent volumes** to object storage (S3, GCS, Azure Blob, or MinIO).

## Why It Exists

An `etcd` snapshot restores the whole cluster state at once, which is too coarse when you only need to recover a single deleted namespace, migrate workloads to a new cluster, or coordinate filesystem-consistent volume snapshots. Velero captures Kubernetes API manifests alongside CSI/cloud volume snapshots or file-level backups (Kopia/Restic).

## Architecture

```mermaid
graph TD
    CLI["velero CLI"] -->|"creates Backup/Restore CR"| API["kube-apiserver"]
    Ctrl["Velero Server Controller"] -->|"watches CRs"| API
    Ctrl -->|"uploads manifests"| Obj["Object Storage (S3 / GCS / Azure Blob)"]
    Ctrl -->|"triggers CSI / cloud snapshots"| Vol["PV Snapshots"]
    NodeAgent["Velero Node-Agent (Kopia/Restic)"] -->|"file-level PV backup"| Obj
```

## Key Features

- **Selective Scope**: Back up or restore by namespace, label selector, or resource type.
- **Volume Snapshot Integrations**: Cloud provider snapshots (EBS, PD, Azure Disk), CSI `VolumeSnapshot`, or file-level backup via Kopia (`node-agent`) for hostPath/NFS/EFS.
- **Scheduled Backups**: Declarative `Schedule` CRs with TTL retention policies.
- **Backup Hooks**: Pre-backup and post-backup pod exec hooks (e.g., `fsfreeze` or database flush before snapshotting).
- **Cluster Migration**: Restore resources into a new cluster with StorageClass or namespace remapping (`--namespace-mappings`).

## Code Example

```yaml
# Scheduled daily backup for production namespace with 14-day retention
apiVersion: velero.io/v1
kind: Schedule
metadata:
  name: prod-daily-backup
  namespace: velero
spec:
  schedule: "0 2 * * *"
  template:
    includedNamespaces:
      - production
    snapshotVolumes: true
    ttl: 336h0m0s
```

```bash
# Install Velero with AWS plugin (example)
velero install \
  --provider aws \
  --plugins velero/velero-plugin-for-aws:v1.10.0 \
  --bucket my-velero-backups \
  --backup-location-config region=us-east-1 \
  --snapshot-location-config region=us-east-1 \
  --use-node-agent

# Trigger an on-demand backup and restore a namespace
velero backup create app-backup --include-namespaces production --wait
velero restore create --from-backup app-backup --namespace-mappings production:production-restored
```

## Best Practices

- Pair Velero with **`etcd` snapshots** — Velero covers namespace/PV recovery and cluster migration, while `etcd` covers full control-plane recovery.
- Enable **CSI VolumeSnapshot** support or Kopia `node-agent` and **periodically test restores** into an isolated cluster.
- Store backup buckets in a **separate region/account** with versioning and Object Lock (immutability) enabled to protect against ransomware.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Backup `PartiallyFailed` on PV | Missing CSI snapshot class or `node-agent` not deployed | Verify `VolumeSnapshotClass` labels or deploy `--use-node-agent` |
| Restored pods stuck in `Pending` | Source `StorageClass` missing in target cluster | Define a ConfigMap for `change-storage-class` plugin during restore |
| Slow file-level backups | Large PV data over Kopia/Restic | Prefer native CSI snapshots for block volumes over file-level backups |

## Related Concepts

- [Backup Solutions Comparison](comparison-backup-solutions.md)
- [Volume Snapshots](volume-snapshots.md)
- [Backup & Disaster Recovery](../08-cluster-operations/backup-disaster-recovery.md)
- [Persistent Volumes](persistent-volumes.md)
