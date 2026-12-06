# MetalLB & kube-vip (Bare-Metal Load Balancing)

> **Category:** Networking / Bare-Metal & On-Premises

## What It Is

**MetalLB** and **kube-vip** provide native Kubernetes `Service` (`type: LoadBalancer`) IP allocation and advertisement on bare-metal, homelab, and edge clusters — where no cloud provider load balancer exists. **kube-vip** can additionally provide a floating VIP for HA control-plane API servers.

## Why It Exists

In cloud environments (EKS, GKE, AKS), creating a `LoadBalancer` Service provisions an ALB/NLB automatically. On bare metal, `LoadBalancer` Services stay `<pending>` forever unless a controller allocates an IP from a local subnet pool and announces it via **Layer 2 (ARP/NDP)** or **BGP**.

## Architecture

```mermaid
graph LR
    Client["External Client"] -->|"hits VIP 192.168.1.240"| Net["Local Switch / BGP Router"]
    Net -->|"L2 ARP or BGP ECMP"| N1["Worker Node 1 (MetalLB Speaker)"]
    Net -.->|"BGP ECMP"| N2["Worker Node 2 (MetalLB Speaker)"]
    N1 -->|"kube-proxy / CNI"| Svc["Service -> EndpointSlices -> Pods"]
```

## Key Features

- **Layer 2 Mode (ARP / NDP)**: Zero router configuration required; one leader node answers ARP for a VIP and fails over in seconds if the node dies.
- **BGP Mode**: Peers directly with Top-of-Rack (ToR) switches to load-balance traffic across multiple nodes with ECMP and preserve client source IPs (`externalTrafficPolicy: Local`).
- **Control Plane VIP (`kube-vip`)**: Eliminates external HAProxy/Keepalived servers in front of multi-master `kubeadm` API servers by running as a static Pod on control-plane nodes.

## Code Example

```yaml
# MetalLB IPAddressPool + L2Advertisement
apiVersion: metallb.io/v1beta1
kind: IPAddressPool
metadata:
  name: lan-pool
  namespace: metallb-system
spec:
  addresses:
    - 192.168.1.240-192.168.1.250
---
apiVersion: metallb.io/v1beta1
kind: L2Advertisement
metadata:
  name: lan-l2
  namespace: metallb-system
spec:
  ipAddressPools:
    - lan-pool
```

```bash
# Install MetalLB manifests
kubectl apply -f https://raw.githubusercontent.com/metallb/metallb/v0.14.9/config/manifests/metallb-native.yaml

# Verify speaker pods and assigned LoadBalancer IPs
kubectl get pods -n metallb-system
kubectl get svc -A --field-selector spec.type=LoadBalancer
```

## Best Practices

- Exclude MetalLB / kube-vip `IPAddressPool` ranges from your network's DHCP server to prevent IP conflicts.
- Use **BGP mode** instead of L2 mode in multi-rack production clusters to avoid single-node bandwidth bottlenecks and get true ECMP.
- Note that Cilium also offers built-in **BGP Control Plane + L2 Announcements**, so avoid running MetalLB alongside Cilium's own LB IPAM simultaneously.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `LoadBalancer` stays `<pending>` | No `IPAddressPool` or exhausted pool | Check `kubectl describe svc` and `IPAddressPool` status |
| Traffic drops with `externalTrafficPolicy: Local` in L2 mode | Speaker node holds VIP while no matching pod runs on that node | Use `Cluster` policy for L2, or switch to BGP with `Local` |
| ARP flapping on Cilium/Calico | Strict ARP / `kube-proxy` IPVS conflict | Follow CNI-specific MetalLB compatibility flags (`strictARP: true`) |

## Related Concepts

- [Services](services.md)
- [Ingress Controllers](ingress-controllers.md)
- [Gateway API](gateway-api.md)
- [kubeadm Bootstrap](../08-cluster-operations/kubeadm.md)
