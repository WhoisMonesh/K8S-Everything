# KubeVirt (Virtual Machines on Kubernetes)

> **Category:** Workloads / Virtualization

## What It Is

**KubeVirt** is a CNCF project that lets you run and manage **virtual machines (VMs) alongside containers** inside standard Kubernetes clusters using `VirtualMachine` and `VirtualMachineInstance` CRDs.

## Why It Exists

Organizations migrating legacy stateful workloads (Windows services, monolithic databases, kernel-dependent appliances) often cannot containerize everything on day one. KubeVirt lets platform teams manage both containers and VMs through one Kubernetes API, one CNI network, one CSI storage layer, and one GitOps workflow.

## Architecture

```mermaid
graph TD
    User["kubectl / virtctl"] -->|"creates VirtualMachine CR"| API["kube-apiserver"]
    Ctrl["virt-controller"] -->|"creates Pod"| API
    Node["Worker Node (KVM)"] --> VH["virt-handler DaemonSet"]
    Pod["virt-launcher Pod"] -->|"runs QEMU / libvirtd"| VM["Guest VM OS"]
    PVC["CDI DataVolume / PVC"] -->|"attaches virtual disk"| Pod
```

## Key Features

- **Declarative VM Lifecycle**: Define `VirtualMachine` (desired state + `runStrategy`) and `VirtualMachineInstance` (live running VM) in YAML.
- **Containerized Data Importer (CDI)**: `DataVolume` CRs import QCOW2/ISO/containerdisk images directly into PVCs.
- **Live Migration**: Move running VMs across worker nodes without downtime using shared RWX storage.
- **Unified Networking & Storage**: VMs attach directly to Kubernetes Services, `NetworkPolicy`, Multus secondary NICs, and CSI PVCs.

## Code Example

```yaml
apiVersion: kubevirt.io/v1
kind: VirtualMachine
metadata:
  name: ubuntu-vm
spec:
  runStrategy: Always
  template:
    metadata:
      labels:
        kubevirt.io/domain: ubuntu-vm
    spec:
      domain:
        devices:
          disks:
            - name: containerdisk
              disk:
                bus: virtio
        resources:
          requests:
            memory: 2Gi
            cpu: "1"
      volumes:
        - name: containerdisk
          containerDisk:
            image: quay.io/containerdisks/ubuntu:24.04
```

```bash
# Access VM serial console or SSH via virtctl
virtctl console ubuntu-vm
virtctl stop ubuntu-vm
virtctl migrate ubuntu-vm
```

## Best Practices

- Run KubeVirt worker nodes on **bare-metal** (or cloud metal instances with nested KVM enabled) for near-native VM performance.
- Use **`ReadWriteMany` (RWX)** block PVCs (e.g., Rook-Ceph RBD, Longhorn) to enable zero-downtime live migrations.
- Separate VM workloads onto dedicated tainted nodes (`workload=vm:NoSchedule`) to isolate noisy-neighbor memory and CPU pressure.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `virt-launcher` Pod stuck `Pending` | Nodes lack `/dev/kvm` hardware virtualization | Label/schedule onto bare-metal nodes with KVM or enable emulation only for dev |
| Live migration fails | PVC uses `ReadWriteOnce` instead of `ReadWriteMany` | Migrate disks to an RWX-capable StorageClass |
| Slow disk boot | `containerDisk` pulling large base OS image on every node | Pre-populate a golden PVC via CDI `DataVolume` and clone it |

## Related Concepts

- [Pods](pods.md)
- [Sandboxed Runtimes](../15-advanced-patterns/sandbox-runtimes.md)
- [CSI Storage Engines](../05-storage/csi-storage-engines.md)
- [Talos Linux](../09-cloud-integrations/talos-linux.md)
