# 08. Cluster Operations & Observability

> **Category:** Cluster Operations / Observability

This category covers **running, inspecting, and debugging** a Kubernetes cluster: the kubelet, cluster debugging, upgrades, backup/restore, logging, and monitoring.

## Core Topics

| File | Topic |
|------|-------|
| [kubelet.md](kubelet.md) | Kubelet — the node agent (pods, volumes, CRI) |
| [kubeadm.md](kubeadm.md) | `kubeadm` cluster bootstrap, HA control plane & certificate renewal |
| [debugging.md](debugging.md) | Debugging Pods & Nodes |
| [upgrades.md](upgrades.md) | Upgrading clusters (control plane + nodes) |
| [cluster-upgrade-playbook.md](cluster-upgrade-playbook.md) | Step-by-step zero-downtime upgrade playbook (updated for v1.37/v1.38) |
| [storage-version-migration.md](storage-version-migration.md) | Native `StorageVersionMigration` (`storagemigration.k8s.io/v1`, GA v1.37) & upgrade checks |
| [k8s-v1.38-alpha-v1.39-watchlist.md](k8s-v1.38-alpha-v1.39-watchlist.md) | v1.38 Alpha features & v1.39+ breaking-change readiness checklist |
| [node-graceful-shutdown.md](node-graceful-shutdown.md) | Kubelet `gracefulNodeShutdown` & Pod `preStop.sleep` drain lifecycle |
| [backup-restore.md](backup-restore.md) | etcd backup + Velero |
| [backup-disaster-recovery.md](backup-disaster-recovery.md) | Production etcd snapshot & DR runbook |
| [disaster-recovery-runbook.md](disaster-recovery-runbook.md) | Emergency cluster recovery procedures |
| [finops.md](finops.md) | Kubernetes FinOps (OpenCost, Kubecost, right-sizing, Spot) |
| [cluster-api.md](cluster-api.md) | Cluster API (declarative multi-cluster lifecycle) |
| [production-readiness-checklist.md](production-readiness-checklist.md) | Pre-production cluster readiness validation |
| [migration-bare-metal-to-cloud.md](migration-bare-metal-to-cloud.md) | Migration: bare-metal to managed cloud |
| [migration-docker-to-containerd.md](migration-docker-to-containerd.md) | Migration: dockershim to `containerd` |
| [migration-kubeadm-to-managed.md](migration-kubeadm-to-managed.md) | Migration: `kubeadm` to managed control plane |
| [migration-self-managed-to-managed.md](migration-self-managed-to-managed.md) | Migration: self-managed to EKS/GKE/AKS |
| [kubectl.md](../cheat-sheets/kubectl.md) | kubectl reference |
| [logging.md](../13-observability/logging.md) | Cluster logging (Fluent Bit, Vector, Loki) |
| [monitoring.md](../13-observability/prometheus.md) | Monitoring (Prometheus + kube-state-metrics) |

## Quick Start: Node Inspection

```bash
kubectl get nodes
kubectl describe node <node>            # Capacity, allocatable, taints, conditions
kubectl top nodes                       # Live usage
kubectl -n kube-system get ds -l name=node-problem-detector   # (optional) node health
```

## Cluster State Overview

```bash
kubectl get cs                      # ComponentStatus (deprecated; use kubelet readyz)
kubectl get --raw /healthz          # Overall health
kubectl get --raw /healthz/kubelet  # Kubelet healthz (per node)
kubectl get --raw /metrics          # Metrics endpoint
```

## Related Resources

- [Workloads](../03-workloads/README.md)
- [Security](../06-security/README.md)
- [Networking](../04-networking/README.md)
- [kubectl Cheatsheet](../cheat-sheets/kubectl.md)