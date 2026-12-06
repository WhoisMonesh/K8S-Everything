# Networking Examples

> Modern Kubernetes networking manifests using Gateway API (`GatewayClass`, `Gateway`, `HTTPRoute`).

## Contents
- `gateway-api-httproute.yaml` — `GatewayClass`, `Gateway`, and weighted canary `HTTPRoute`.

## Usage

```bash
kubectl apply -R -f .          # deploy all in this directory
kubectl apply -f . --dry-run=client   # validate first
kubectl delete -R -f .            # remove
```
