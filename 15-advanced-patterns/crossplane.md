# Crossplane (Cloud Infrastructure Control Planes)

> **Category:** Advanced Patterns / Platform Engineering

## What It Is

**Crossplane** is a CNCF framework that turns Kubernetes into a **universal control plane** to provision, compose, and continuously reconcile cloud infrastructure (RDS, S3, VPCs, EKS clusters) using standard Kubernetes YAML CRDs.

## Why It Exists

Traditional IaC tools (like Terraform/OpenTofu) are run externally via CI pipelines and can suffer from state-file drift between runs. Crossplane extends Kubernetes reconciliation loops to external cloud APIs: if someone manually deletes or alters an S3 bucket or security group, Crossplane detects and corrects drift automatically — and lets platform teams expose self-service **Composite Resources (XRs)** to developers without exposing raw cloud IAM credentials.

## Architecture

```mermaid
graph TD
    Dev["App Team"] -->|"creates Claim / XR YAML"| API["kube-apiserver"]
    API -->|"reconciles Composition"| XP["Crossplane Core"]
    XP -->|"creates Managed Resources"| Prov["Provider (AWS / GCP / Azure / Helm)"]
    Prov -->|"reconciles continuously"| Cloud["Cloud APIs (RDS, S3, VPC)"]
```

## Key Features

- **Managed Resources (MRs)**: 1:1 Kubernetes CRDs for cloud primitives (e.g., `Bucket.s3.aws.upbound.io`, `DBInstance.rds.aws.upbound.io`).
- **Compositions & XRDs**: Platform teams bundle complex multi-resource patterns (VPC + Subnet + RDS + Secret) behind a single simple developer API (`CompositePostgres`).
- **Continuous Drift Detection**: Reconciles external cloud state back to desired GitOps state automatically.
- **GitOps Native**: Works seamlessly with Argo CD and Flux without separate state backends.

## Code Example

```yaml
# CompositeResourceDefinition (XRD) defining a platform database API
apiVersion: apiextensions.crossplane.io/v1
kind: CompositeResourceDefinition
metadata:
  name: xdatabases.platform.example.org
spec:
  group: platform.example.org
  names:
    kind: XDatabase
    plural: xdatabases
  claimNames:
    kind: Database
    plural: databases
  versions:
    - name: v1alpha1
      served: true
      referenceable: true
      schema:
        openAPIV3Schema:
          type: object
          properties:
            spec:
              type: object
              properties:
                storageGB:
                  type: integer
              required: [storageGB]
```

```bash
# Install Crossplane via Helm
helm repo add crossplane-stable https://charts.crossplane.io/stable
helm install crossplane crossplane-stable/crossplane \
  --namespace crossplane-system --create-namespace

# Inspect installed providers and managed resources
kubectl get providers
kubectl get managed
```

## Best Practices

- Set **`deletionPolicy: Orphan`** (or `ManagementPolicies`) on stateful production resources (databases, buckets) during initial adoption so accidental Kubernetes deletes do not destroy cloud data.
- Enable **IRSA / Workload Identity** on Crossplane `DeploymentRuntimeConfig` rather than storing static cloud access keys in Secrets.
- Use **Composition Functions** (Go, Python, or KCL) instead of complex inline patches for maintainable infrastructure templates.

## Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Managed Resource stuck `Synced=False` | Missing provider IAM permissions or invalid region | Inspect `kubectl describe <resource>` `Events` and provider pod logs |
| Namespace stuck `Terminating` | Finalizers on Claims/MRs waiting for cloud deletion | Check dependent cloud resources blocking deletion (e.g., non-empty S3 bucket) |
| API server CRD bloat | Installing monolithic AWS/GCP providers all at once | Install family-scoped providers (e.g., `provider-aws-s3`, `provider-aws-rds`) |

## Related Concepts

- [CRDs](crds.md)
- [Operators](operators.md)
- [GitOps](gitops.md)
- [Argo CD](../11-ci-cd-gitops/argo-cd.md)
