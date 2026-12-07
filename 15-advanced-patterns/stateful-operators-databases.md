# Stateful Operators & Databases (CloudNativePG & Strimzi)

> **Category:** Advanced Patterns / Stateful Workloads

## What It Is

Running stateful databases and streaming brokers on Kubernetes requires more than a bare `StatefulSet`. **Stateful Operators** such as **CloudNativePG (CNPG)** for PostgreSQL and **Strimzi** for Apache Kafka encode day-2 database operations—automated primary failover, continuous WAL archiving, Point-in-Time Recovery (PITR), rolling TLS rotation, and partition rebalancing—directly into Kubernetes control loops.

## Why It Exists

| Problem with Raw `StatefulSet` | How Stateful Operators Solve It |
|--------------------------------|---------------------------------|
| Manual primary election & split-brain risk | Operator monitors health checks, fences failed primaries, and promotes the most caught-up replica |
| Generic `pod-0` startup order doesn't understand replication | Declarative CRDs model primary/replica roles (`-rw`, `-ro`, `-r` Services) and ISR health |
| Ad-hoc `pg_dump` backups lock tables | Continuous WAL/binlog streaming to S3/GCS/Azure Blob + VolumeSnapshots with PITR |
| Config & major upgrades require manual restarts | Staged primary-last rolling upgrades, schema/parameter reconciliation, and declarative poolers |

## Architecture

```mermaid
flowchart TD
    App["Application Pods"] -->|read-write| RW["Service: pg-cluster-rw"]
    App -->|read-only| RO["Service: pg-cluster-ro"]
    Ctrl["CloudNativePG Operator"] -->|"reconciles &amp; fences"| P["Primary Pod (pg-cluster-1)"]
    Ctrl -->|reconciles| R1["Replica Pod (pg-cluster-2)"]
    Ctrl -->|reconciles| R2["Replica Pod (pg-cluster-3)"]
    P -->|streaming replication| R1
    P -->|streaming replication| R2
    P -->|WAL archive + basebackup| Obj["Object Storage (S3/GCS)"]
    R1 --> PVC1["PVC 1 (Block CSI)"]
    R2 --> PVC2["PVC 2 (Block CSI)"]
    RW --> P
    RO --> R1
    RO --> R2
```

## CloudNativePG (PostgreSQL on Kubernetes)

CloudNativePG manages PostgreSQL **without needing external Patroni/etcd**—it uses the Kubernetes API server itself for consensus and manages direct PVCs per instance (never relying on `StatefulSet` indirection).

### Declarative HA Cluster with Continuous Backup

```yaml
apiVersion: postgresql.cnpg.io/v1
kind: Cluster
metadata:
  name: prod-pg
  namespace: databases
spec:
  instances: 3
  imageName: ghcr.io/cloudnative-pg/postgresql:17.2

  storage:
    size: 200Gi
    storageClass: gp3-csi

  walStorage:
    size: 50Gi
    storageClass: gp3-csi

  postgresql:
    parameters:
      max_connections: "300"
      shared_buffers: "4GB"
      synchronous_commit: "on"

  minSyncReplicas: 1
  maxSyncReplicas: 1

  topologySpreadConstraints:
    - maxSkew: 1
      topologyKey: topology.kubernetes.io/zone
      whenUnsatisfiable: DoNotSchedule
      labelSelector:
        matchLabels:
          cnpg.io/cluster: prod-pg

  backup:
    barmanObjectStore:
      destinationPath: s3://company-pg-backups/prod-pg/
      s3Credentials:
        accessKeyId:
          name: backup-creds
          key: ACCESS_KEY_ID
        secretAccessKey:
          name: backup-creds
          key: ACCESS_SECRET_KEY
      wal:
        compression: gzip
        maxParallel: 4
    retentionPolicy: "30d"
```

### Key CNPG Features

| Feature | Benefit |
|---------|---------|
| **Three Generated Services** | `prod-pg-rw` (primary only), `prod-pg-ro` (healthy replicas only), `prod-pg-r` (any healthy instance) |
| **Built-in PgBouncer `Pooler`** | Declarative connection pooling CRD scaling read/write pools independently |
| **Fencing & Self-Healing** | Prevents split-brain if a primary node loses kubelet heartbeat |
| **Declarative PITR (`bootstrap.recovery`)** | Spin up a cloned test/recovery cluster to any exact `recoveryTarget.targetTime` |

## Strimzi (Apache Kafka on Kubernetes — KRaft Mode)

Modern Kafka runs in **KRaft mode** (eliminating ZooKeeper). Strimzi models `Kafka`, `KafkaNodePool`, `KafkaTopic`, and `KafkaUser` as Kubernetes CRDs.

```yaml
apiVersion: kafka.strimzi.io/v1beta2
kind: KafkaNodePool
metadata:
  name: dual-role
  namespace: streaming
  labels:
    strimzi.io/cluster: events-kafka
spec:
  replicas: 3
  roles:
    - controller
    - broker
  storage:
    type: jbod
    volumes:
      - id: 0
        type: persistent-claim
        size: 500Gi
        class: gp3-csi
        deleteClaim: false
---
apiVersion: kafka.strimzi.io/v1beta2
kind: Kafka
metadata:
  name: events-kafka
  namespace: streaming
  annotations:
    strimzi.io/node-pools: enabled
    strimzi.io/kraft: enabled
spec:
  kafka:
    version: 3.9.0
    listeners:
      - name: tls
        port: 9093
        type: internal
        tls: true
    config:
      offsets.topic.replication.factor: 3
      transaction.state.log.replication.factor: 3
      min.insync.replicas: 2
  entityOperator:
    topicOperator: {}
    userOperator: {}
```

## Choosing a Stateful Architecture

| Workload | Recommended Operator | Key Operational Pattern |
|----------|----------------------|-------------------------|
| **PostgreSQL** | CloudNativePG (CNCF) | Zone-spread instances + separate WAL PVC + `minSyncReplicas: 1` + S3 PITR |
| **Apache Kafka** | Strimzi (CNCF) | KRaft node pools + `min.insync.replicas: 2` + Cruise Control partition balancing |
| **Redis / Valkey** | Spotahome / OT-Container-Kit | Sentinel or Cluster mode + PodAntiAffinity + `appendonly yes` |
| **ClickHouse** | Altinity ClickHouse Operator | Separate Keeper ensemble + tiered object-storage cold data |

## Essential Day-2 Commands

```bash
# CloudNativePG kubectl plugin status (primary, replication lag, TLS, backups)
kubectl cnpg status prod-pg -n databases

# Trigger an ad-hoc base backup or switch primary for maintenance
kubectl cnpg backup prod-pg -n databases
kubectl cnpg promote prod-pg prod-pg-2 -n databases

# Strimzi: inspect topics and cluster readiness
kubectl get kafkatopics -n streaming
kubectl describe kafka events-kafka -n streaming
```

## Common Issues

| Symptom | Cause | Fix |
|---------|-------|-----|
| Database I/O stalls during checkpoints | Shared PVC saturating IOPS with WAL writes | Put `walStorage` on a dedicated fast NVMe/gp3 `StorageClass` |
| Node drain hangs indefinitely | PodDisruptionBudget blocks evicting last healthy primary/ISR broker | Ensure `instances >= 3` and keep `minAvailable` tolerant of 1 voluntary drain |
| Split-brain / stale reads after network partition | Client cached Pod IP instead of using `-rw` Service or read-only replica lag | Connect exclusively to the `-rw` Service; monitor replication lag alerts |
| Kafka under-replicated partitions after node loss | Broker evicted with local disk only | Use networked CSI block storage with `WaitForFirstConsumer` binding |

## Best Practices

1. **Always separate compute zones** — configure `topologySpreadConstraints` across availability zones with `DoNotSchedule` for quorum members.
2. **Use dedicated WAL / journal volumes** — isolate synchronous write paths from bulk table scans.
3. **Automate restore drills** — verify PITR backups regularly in an isolated namespace rather than assuming snapshots work.
4. **Never set `deleteClaim: true` in prod** — protect PVCs from accidental CRD deletion.
5. **Pair with PDBs and PriorityClasses** — keep database Pods from being evicted before stateless web tiers.

## Interview Questions

**Q: Why use an operator like CloudNativePG instead of a plain `StatefulSet` for PostgreSQL?**
A: A `StatefulSet` only gives stable names and storage—it does not know which Pod is primary vs replica, cannot fence a split-brain node, cannot automate streaming WAL backups/PITR, and cannot safely upgrade replicas before promoting and upgrading the primary.

**Q: How does CloudNativePG avoid needing an external DCS like etcd or Consul?**
A: CNPG stores cluster leadership and instance status inside Kubernetes Custom Resource status/annotations backed by the cluster's own etcd, letting the Kubernetes API server act as the single source of truth.

## Related Resources

- [Operators & CRDs](crds-operators.md)
- [CSI Storage Engines](../05-storage/csi-storage-engines.md)
- [Volume Snapshots](../05-storage/volume-snapshots.md)
- [StatefulSets](../03-workloads/statefulsets.md)
- [Backup & Disaster Recovery](../08-cluster-operations/backup-disaster-recovery.md)