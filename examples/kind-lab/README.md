# Local Kubernetes v1.37/v1.38 `kind` Lab

> Test modern Kubernetes features locally in under 2 minutes using [`kind`](https://kind.sigs.k8s.io/).

## Files

- `kind-config.yaml` — Multi-node `kind` cluster config enabling `GenericWorkload` / `scheduling.k8s.io/v1beta1` (Beta in v1.37+) and mapping ports for Gateway API testing.
- `kuberc-example.yaml` — Ready-to-use `kubectl.config.k8s.io/v1` (`kuberc`, GA v1.38) preferences file.

## Quick Start

```bash
# 1. Create the cluster (pin a v1.37/v1.38 kindest/node image once published)
kind create cluster --name k8s-modern-lab --config examples/kind-lab/kind-config.yaml

# 2. Try kuberc without modifying your global ~/.kube/kuberc
kubectl --kuberc=examples/kind-lab/kuberc-example.yaml getn

# 3. Apply the modern v1.37/v1.38 sample manifests
kubectl apply -f examples/scheduling/workload-podgroup.yaml
kubectl apply -f examples/common-patterns/storage-version-migration.yaml

# 4. Inspect enabled APIs
kubectl api-versions | grep -E 'metrics|certificates|storagemigration|scheduling|resource'

# 5. Cleanup
kind delete cluster --name k8s-modern-lab
```

> **Note:** Replace `kindest/node` image tag if testing a specific minor release (`v1.37.x` or `v1.38.x`). Always verify `kubectl version` is within ±1 minor of the cluster API server.
