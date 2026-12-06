# Distributed CSI Storage Engines (Rook-Ceph, Longhorn, OpenEBS)

> **Category:** Storage / Cloud-Native Storage

## What It Is

**Rook-Ceph**, **Longhorn**, and **OpenEBS** are CNCF cloud-native **CSI storage engines** that turn local disks attached to Kubernetes worker nodes into replicated, dynamically provisioned `PersistentVolume`s (`RWO`, `RWX`, and snapshots) without relying on managed cloud disks or external SAN appliances.

## Why It Exists

Bare-metal, edge, and multi-cloud clusters do not come with AWS EBS or GCP Persistent Disks. Even on cloud VMs, teams sometimes want **cross-AZ `ReadWriteMany` (RWX)** filesystems, thin-provisioned NVMe local storage for high-IOPS databases, or lower storage costs using local instance NVMe drives.

## Architecture

```mermaid
graph TD
    PVC["Pod + PVC"] -->|"requests StorageClass"| CSI["CSI Provisioner &amp; Node Plugin"]
    CSI --> Engine{"Storage Engine"}
    Engine -->|"Ceph RBD / CephFS"| Rook["Rook-Ceph (OSD Daemons + MONs)"]
    Engine -->|"Replicated Block + NFS"| LH["Longhorn (Engine + Replicas)"]
    Engine -->|"Local PV / ZFS / Mayastor"| OEBS["OpenEBS"]
    Rook --> Disk["Node Raw Disks / NVMe"]
    LH --> Disk
    OEBS --> Disk
```

## Engine Comparison

| Feature | Rook-Ceph | Longhorn | OpenEBS |
|---------|-----------|----------|---------|
| **Access Modes** | RWO (RBD), RWX (CephFS), S3 (RGW) | RWO, RWX (via NFS share-manager) | RWO (LocalPV, Mayastor NVMe-oF) |
| **Footprint & Complexity** | Medium–High (needs >=3 nodes, raw disks) | Low–Medium (easy UI, runs on ext4/xfs) | Very Low (LocalPV) to Medium (Mayastor) |
| **Performance** | High at scale; supports object + file + block | Good for general workloads | Ultra-high IOPS (LocalPV / Mayastor) |
| **Best Use Case** | Production bare-metal, large clusters, object + RWX | Edge, k3s, homelabs, small–mid clusters | Databases with app-level replication (LocalPV) |

## Code Example

```yaml
# Longhorn StorageClass with 3-way replication and retain/snapshot policy
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: longhorn-ha
provisioner: driver.longhorn.io
allowVolumeExpansion: true
reclaimPolicy: Delete
volumeBindingMode: Immediate
parameters:
  numberOfReplicas: "3"
  staleReplicaTimeout: "2880"
  fsType: "ext4"
```

```bash
# Install Longhorn via Helm
helm repo add longhorn https://charts.longhorn.io
helm install longhorn longhorn/longhorn --namespace longhorn-system --create-namespace

# Check CSI drivers and StorageClasses
kubectl get csidrivers
kubectl get sc
```

## Best Practices

- For **distributed databases** (Kafka, Cassandra, CockroachDB, PostgreSQL with Patroni) that already replicate at the application layer, prefer **OpenEBS LocalPV** (`WaitForFirstConsumer`) to avoid double-replication write amplification.
- Dedicate **separate physical disks** (not the OS root partition) to Rook-Ceph OSDs or Longhorn data paths, and reserve CPU/memory for storage daemons.
- Test **node failure and volume rebuild** recovery times before running stateful production workloads.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Rook-Ceph OSD pods fail to start | Disk already has filesystem/partition table | Wipe raw block devices with `wipefs` / `sgdisk --zap-all` before onboarding |
| Volume stuck `Attaching` after unclean node shutdown | Node fencing / `VolumeAttachment` still held | Delete stuck `VolumeAttachment` only after verifying the old node is truly offline |
| Slow disk throughput | 3x synchronous replication over 1 Gbps NIC | Use 10GbE+ dedicated storage network or switch to LocalPV for high-IOPS apps |

## Related Concepts

- [Storage Classes](storage-classes.md)
- [Persistent Volumes](persistent-volumes.md)
- [Volume Snapshots](volume-snapshots.md)
- [Velero](velero.md)
