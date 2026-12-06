# Flannel CNI

> **Category:** Networking / CNI Plugins

## What It Is

**Flannel** is a lightweight, simple Layer 3 overlay CNI plugin for Kubernetes that assigns a subnet to each node and routes pod traffic across nodes using backends like **VXLAN** or **host-gw**.

## Why It Exists

Kubernetes requires every pod to have a unique, routable IP across the cluster without NAT. Flannel solves this with minimal configuration and operational complexity — making it popular for small clusters, homelabs, and lightweight distributions (such as default `k3s`).

## Architecture

```mermaid
graph LR
    subgraph "Node 1 (10.244.1.0/24)"
        P1["Pod 10.244.1.5"] --> B1["cni0 bridge"]
        B1 --> F1["flannel.1 VXLAN"]
    end
    subgraph "Node 2 (10.244.2.0/24)"
        F2["flannel.1 VXLAN"] --> B2["cni0 bridge"]
        B2 --> P2["Pod 10.244.2.8"]
    end
    F1 -->|"UDP 8472 VXLAN tunnel"| F2
```

## Key Features

- **Minimal Footprint**: Single DaemonSet (`kube-flannel-ds`) with zero external database (uses Kubernetes API node annotations/leases).
- **VXLAN Backend (Default)**: Encapsulates pod packets in UDP (port `8472`) across any L3 network.
- **host-gw Backend**: Uses direct L2 host routes for near-native speed when all nodes share the same L2 subnet.
- **WireGuard Backend**: Optional encrypted kernel-space pod-to-pod tunneling.

> **Important Limitation:** Flannel handles **only pod IP connectivity** and does **not** implement Kubernetes `NetworkPolicy` enforcement (pair it with `kube-router` or Calico policy-only mode if network policies are required).

## Code Example

```yaml
# Flannel ConfigMap backend configuration excerpt
apiVersion: v1
kind: ConfigMap
metadata:
  name: kube-flannel-cfg
  namespace: kube-flannel
data:
  net-conf.json: |
    {
      "Network": "10.244.0.0/16",
      "EnableNFTables": false,
      "Backend": {
        "Type": "vxlan"
      }
    }
```

```bash
# Install Flannel CNI
kubectl apply -f https://github.com/flannel-io/flannel/releases/latest/download/kube-flannel.yml

# Verify Flannel pods and node podCIDRs
kubectl get pods -n kube-flannel
kubectl get nodes -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.spec.podCIDR}{"\n"}{end}'
```

## Best Practices

- Use `host-gw` instead of `vxlan` when all nodes sit on the same Layer 2 broadcast domain to avoid encapsulation overhead.
- Ensure `--pod-network-cidr` passed to `kubeadm init` matches Flannel's `net-conf.json` `Network` CIDR (default `10.244.0.0/16`).
- Do not rely on Flannel alone in multi-tenant or compliance environments where `NetworkPolicy` enforcement is mandatory.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `NetworkPolicy` has no effect | Flannel does not enforce `NetworkPolicy` | Switch to Calico/Cilium or add a policy controller |
| Cross-node pod timeouts | UDP `8472` blocked by firewall/security group | Open UDP `8472` between all cluster nodes |
| `node.Spec.PodCIDR` empty | Controller manager missing `--allocate-node-cidrs=true` | Configure `--pod-network-cidr` on `kubeadm` / controller-manager |

## Related Concepts

- [Calico vs Cilium vs Flannel](comparison-calico-cilium-flannel.md)
- [Calico](calico.md)
- [Cilium](cilium.md)
- [CNI Plugins](cni-plugins.md)
