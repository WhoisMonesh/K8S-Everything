# Structured AuthN/AuthZ & Pod User Namespaces

> **Category:** Security / API Access & Kernel Isolation

## What It Is

Modern Kubernetes replaces brittle static API server flags and shared root UIDs with two structural upgrades:
1. **Structured Authentication & Authorization** (`AuthenticationConfiguration` & `AuthorizationConfiguration`, GA/beta across v1.30–v1.34) — declarative YAML configs with **CEL expressions**, multiple OIDC issuers, and ordered authorization chains.
2. **Linux User Namespaces for Pods** (`spec.hostUsers: false`, GA in **Kubernetes v1.36**) — maps UID `0` inside a container to an unprivileged, isolated non-zero UID/GID range on the Linux host kernel.

## Why It Exists

- **Legacy OIDC flags** (`--oidc-issuer-url`) only allowed a **single identity provider**, couldn't reload cleanly, and lacked expression-based claim mapping.
- **Legacy authorization flags** (`--authorization-mode=Node,RBAC,Webhook`) couldn't short-circuit or filter webhook calls with CEL pre-filters, causing API latency bottlenecks.
- **Shared host UIDs** meant `UID 0` (root) or `UID 1000` inside a container had the same UID on the node—turning container filesystem escapes or host-mounted vulnerabilities into host root compromise.

## Architecture

```mermaid
flowchart TD
    Client["kubectl / External Service"] -->|"1. Bearer JWT"| API["kube-apiserver"]
    API -->|"2. Structured AuthN (CEL claims)"| UserInfo["Mapped User &amp; Groups"]
    UserInfo -->|"3. Ordered AuthZ Chain"| NodeAuth["Node Authorizer"]
    NodeAuth -->|NoOpinion| RBAC["RBAC Authorizer"]
    RBAC -->|NoOpinion + CEL match| WH["Webhook (OPA/Custom)"]
    WH -->|Allow| Kubelet["Kubelet starts Pod (hostUsers: false)"]
    Kubelet -->|"Container UID 0 maps to Host UID 655360"| Kernel["Isolated User Namespace"]
```

## 1. Structured Authentication (`AuthenticationConfiguration`)

Configured on `kube-apiserver` via `--authentication-config=/etc/kubernetes/auth-config.yaml` (replaces `--oidc-*` CLI flags and supports live file reload):

```yaml
apiVersion: apiserver.config.k8s.io/v1beta1
kind: AuthenticationConfiguration
jwt:
  - issuer:
      url: https://token.actions.githubusercontent.com
      audiences:
        - https://k8s.company.internal
    claimMappings:
      username:
        expression: "'gha:' + claims.repository + ':' + claims.actor"
      groups:
        expression: "['ci-runners', 'team:' + claims.repository_owner]"
    userValidationRules:
      - expression: "!user.username.startsWith('system:')"
        message: "OIDC identities cannot claim system: usernames"
  - issuer:
      url: https://idp.company.internal/realms/platform
      audiences:
        - kubernetes
    claimMappings:
      username:
        claim: email
      groups:
        claim: groups
```

**Why this matters:** You can trust multiple identity providers (corporate SSO + GitHub Actions/workload OIDC) simultaneously while preventing privilege-escalation prefixes via `userValidationRules`.

## 2. Structured Authorization (`AuthorizationConfiguration`)

Configured via `--authorization-config=/etc/kubernetes/authz-config.yaml`, enabling deterministic ordering and CEL `matchConditions` before hitting external webhooks:

```yaml
apiVersion: apiserver.config.k8s.io/v1
kind: AuthorizationConfiguration
authorizers:
  - type: Node
    name: node
  - type: RBAC
    name: rbac
  - type: Webhook
    name: external-policy-webhook
    failurePolicy: Deny
    subjectAccessReviewVersion: v1
    matchConditionSubjectAccessReviewVersion: v1
    webhook:
      timeout: 3s
      authorizedTTL: 5m
      unauthorizedTTL: 30s
      connectionInfo:
        type: KubeConfigFile
        kubeConfigFile: /etc/kubernetes/webhook-kubeconfig.yaml
    matchConditions:
      - expression: "!('system:nodes' in request.groups)"
      - expression: "request.resourceAttributes.namespace == 'payments'"
```

## 3. Pod Linux User Namespaces (`hostUsers: false`, GA v1.36)

When `hostUsers: false` is set on a Pod, Kubernetes asks the container runtime (`containerd`/`CRI-O`) and kernel (`idmap` mounts) to isolate the Pod's UIDs/GIDs:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: isolated-legacy-app
  namespace: workloads
spec:
  hostUsers: false             # Container UID/GID isolated from host UIDs
  containers:
    - name: app
      image: nginx:1.27
      securityContext:
        runAsUser: 0           # Even UID 0 inside container maps to unprivileged host UID (e.g. 655360)
        allowPrivilegeEscalation: false
```

### User Namespace Requirements & Guardrails

| Requirement | Detail |
|-------------|--------|
| **Linux Kernel & Runtime** | Linux 6.3+ (idmap mounts) + `containerd >= 2.0` or `CRI-O >= 1.25` |
| **Incompatible Host Flags** | Cannot combine `hostUsers: false` with `hostNetwork: true`, `hostPID: true`, or `hostIPC: true` |
| **Pod Security Standards** | `runAsNonRoot` still applies cleanly if combined with a non-zero UID for defense in depth |

## Verification & Debugging

```bash
# Inspect API server flags for structured config files
ps aux | grep kube-apiserver | grep -E 'authentication-config|authorization-config'

# Verify User Namespace UID mapping inside a running Pod
kubectl exec isolated-legacy-app -- cat /proc/self/uid_map
# Example output:   0     655360      65536   (Container UID 0..65535 -> Host UID 655360..720895)
```

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| Pod with `hostUsers: false` stays `ContainerCreating` | Node kernel < 6.3 or filesystem lacks `idmap` mount support | Upgrade node OS kernel or target nodes labeled with user-namespace capability |
| `JWT` auth succeeds but RBAC denies access | `claimMappings` missing prefix or group mismatch | Verify mapped `username`/`groups` via API server audit logs |
| Webhook auth causes cluster-wide slowdowns | Webhook invoked for `kube-system` / `system:nodes` traffic | Add `matchConditions` in `AuthorizationConfiguration` to skip system traffic |

## Best Practices

1. **Migrate from static `--oidc-*` flags to `AuthenticationConfiguration`** — add CEL `userValidationRules` to block `system:` spoofing.
2. **Use `matchConditions` in `AuthorizationConfiguration`** — shield system components from external webhook outages and latency.
3. **Adopt `hostUsers: false`** for multi-tenant workloads and vendor images that insist on running internal processes as `UID 0`.

## Interview Questions

**Q: What problem does `hostUsers: false` solve if a container still runs as UID 0 internally?**
A: The kernel maps container UID 0 to an unprivileged host UID block (e.g., `655360`). Even if an attacker breaks out of the container namespace onto the host, they have zero root privileges on host files or processes.

**Q: How does `AuthorizationConfiguration` improve over `--authorization-mode` CLI flags?**
A: It supports multiple ordered webhooks, configurable `failurePolicy` (`Deny` vs `NoOpinion`), TTL tuning, and CEL `matchConditions` so webhooks only evaluate relevant requests.

## Related Resources

- [RBAC](rbac.md)
- [Service Accounts](service-accounts.md)
- [Pod Security Context](pod-security-context.md)
- [ValidatingAdmissionPolicy](validating-admission-policy.md)
- [Multi-Tenancy & vCluster](../15-advanced-patterns/multi-tenancy-vcluster.md)