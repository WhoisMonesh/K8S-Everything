# Calico CNI

> **Category:** Networking / CNI Plugins

## What It Is

**Project Calico** is an open-source networking and network security solution for Kubernetes that provides **L3 BGP/overlay pod networking** and **advanced NetworkPolicy enforcement** (including eBPF and iptables dataplanes).

## Why It Exists

While Kubernetes delegates pod-to-pod networking and `NetworkPolicy` enforcement to CNI plugins, basic plugins only handle IP connectivity. Calico provides:
- High-performance L3 routing (BGP without overlay overhead when possible, or VXLAN/IP-in-IP overlays)
- Full `NetworkPolicy` support plus Calico `GlobalNetworkPolicy` (cluster-wide rules, egress domains, L7 rules)
- Optional **eBPF dataplane** replacing `kube-proxy` for lower latency and source-IP preservation

## Architecture

```mermaid
graph TD
    subgraph "Control Plane / Nodes"
        API["kube-apiserver / Calico API"] -->|"watches policies &amp; IPAM"| Felix["Felix (Calico Agent)"]
        BIRD["BIRD (BGP Daemon)"] -->|"exchanges pod CIDRs"| BGP["Cluster Nodes / Top-of-Rack"]
        Felix -->|"programs rules"| DP["Dataplane (iptables / eBPF / nftables)"]
    end
    PodA["Pod A"] --> DP
    DP --> PodB["Pod B"]
```

## Key Features

- **Multiple Dataplanes**: Linux `iptables`, `nftables`, `eBPF` (with native `kube-proxy` replacement), and Windows HNS.
- **Flexible Encapsulation**: Unencapsulated BGP on flat networks, IP-in-IP, or VXLAN (including cross-subnet mode).
- **Rich Policy Engine**: Standard Kubernetes `NetworkPolicy` plus Calico `NetworkPolicy` and `GlobalNetworkPolicy` with priority ordering and deny/log actions.
- **IPAM**: Per-node IP pool block allocation (`IPPool`) with fine-grained CIDR and NAT outgoing controls.

## Code Example

```yaml
# Calico GlobalNetworkPolicy: default deny egress except DNS
apiVersion: projectcalico.org/v3
kind: GlobalNetworkPolicy
metadata:
  name: default-deny-egress-allow-dns
spec:
  selector: all()
  types:
    - Egress
  egress:
    - action: Allow
      protocol: UDP
      destination:
        selector: k8s-app == "kube-dns"
        ports:
          - 53
```

```bash
# Install Tigera Calico operator
kubectl create -f https://raw.githubusercontent.com/projectcalico/calico/v3.29.0/manifests/tigera-operator.yaml

# Inspect Calico nodes and BGP peers (with calicoctl)
calicoctl node status
calicoctl get ippool -o wide
```

## Best Practices

- Use **CrossSubnet** encapsulation (IP-in-IP or VXLAN only across subnets) on multi-subnet cloud VPCs to balance performance and compatibility.
- Enable the **eBPF dataplane** for high-throughput clusters needing `kube-proxy` replacement and Direct Server Return (DSR).
- Pair namespace `NetworkPolicy` defaults with `GlobalNetworkPolicy` for cluster-wide baseline egress controls.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Cross-node pod traffic drops | Firewall blocks BGP (TCP 179) or IP-in-IP (proto 4) / VXLAN (UDP 4789) | Allow required ports/protocols between nodes or switch to VXLAN on clouds blocking IP-in-IP |
| MTU packet fragmentation | Overlay header overhead exceeds NIC MTU | Set Calico `veth_mtu` to host MTU minus 20 (IP-in-IP) or 50 (VXLAN) |
| IP exhaustion on nodes | Small `blockSize` or exhausted `IPPool` | Expand IPPool or reclaim unused IPAM blocks with `calicoctl ipam check` |

## Related Concepts

- [Calico vs Cilium vs Flannel](comparison-calico-cilium-flannel.md)
- [Cilium](cilium.md)
- [Flannel](flannel.md)
- [Network Policies](network-policies.md)
- [CNI Plugins](cni-plugins.md)
