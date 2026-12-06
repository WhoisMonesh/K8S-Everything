# Gateway API Inference Extension (LLM Routing)

> **Category:** Networking / AI Infrastructure Routing

## What It Is

The **Gateway API Inference Extension** (`inference.networking.k8s.io`) extends Kubernetes **Gateway API** with AI-specific primitives—**`InferencePool`** and **`InferenceObjective`** (or `InferenceModel`)—and an Endpoint Picker (EPP) side-channel that routes LLM requests based on **real-time KV-cache locality, active queue depth, and LoRA adapter availability** rather than naive round-robin load balancing.

## Why It Exists

Standard Kubernetes Services and L7 proxies assume short, uniform stateless HTTP calls. LLM inference breaks those assumptions:

| Challenge with Standard Load Balancing | Inference Extension Solution |
|----------------------------------------|------------------------------|
| Round-robin sends follow-up prompts to cold GPUs without matching prefix KV cache | **KV-cache-aware routing** steers prompts to the replica holding the warm prefix |
| A single slow 32k-token generation blocks other requests queued behind the same Pod | **Queue-depth & saturation scoring** avoids overloaded replicas (`WaitingQueueSize`) |
| Multiple fine-tuned LoRA adapters share base GPU weights across a pool | **LoRA-aware & criticality routing** prioritizes interactive chat over batch evals |

## Architecture

```mermaid
flowchart LR
    Client["LLM Client<br/>OpenAI-compatible POST"] --> GW["Gateway<br/>Envoy / kgateway / GKE"]
    GW -->|"ext-proc / Endpoint Picker"| EPP["Inference Endpoint Picker (EPP)"]
    EPP -->|"Reads KV cache, queue depth &amp; LoRA metrics"| Pool["InferencePool"]
    Pool --> P1["vLLM Pod 1<br/>Low queue + warm KV prefix"]
    Pool --> P2["vLLM Pod 2<br/>High queue"]
    GW -->|"Streams tokens directly to best endpoint"| P1
```

## Core CRDs

| Resource | Role | Persona |
|----------|------|---------|
| **`InferencePool`** | Selects GPU model-server Pods and connects them to the Endpoint Picker | Platform / Infra Engineer |
| **`InferenceObjective` / `InferenceModel`** | Declares model names, target LoRA adapters, and request criticality (`Critical`, `Standard`, `Sheddable`) | AI / ML Platform Team |
| **`HTTPRoute`** | Attaches standard Gateway API host/path matching with `backendRefs` pointing to `kind: InferencePool` | App / API Team |

## Example Manifests (`HTTPRoute` + `InferencePool`)

```yaml
apiVersion: inference.networking.k8s.io/v1
kind: InferencePool
metadata:
  name: vllm-llama3-pool
  namespace: ai-serving
spec:
  targetPorts:
    - number: 8000
  selector:
    matchLabels:
      app: vllm-llama3-8b
  endpointPickerRef:
    name: vllm-epp
    port:
      number: 9002
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: llm-chat-route
  namespace: ai-serving
spec:
  parentRefs:
    - name: ai-gateway
      namespace: gateway-system
  rules:
    - matches:
        - path:
            type: PathPrefix
            value: /v1/chat/completions
      backendRefs:
        - group: inference.networking.k8s.io
          kind: InferencePool
          name: vllm-llama3-pool
```

### Priority & Shedding Semantics

Under GPU saturation, `Sheddable` workloads (offline batch embeddings, synthetic evals) can be rejected cleanly with HTTP `429` at the Gateway so latency-sensitive `Critical` user chat stays within TTFT (Time To First Token) SLOs.

## Ecosystem Implementations

- **Envoy Gateway / `kgateway`** (via Envoy `ext_proc` Endpoint Picker integration)
- **`llm-d` / vLLM Production Stack** (disaggregated prefill/decode + prefix-cache routing)
- **GKE Inference Gateway** (managed Gateway API inference routing)

## Commands & Verification

```bash
# Inspect InferencePool status and ready GPU endpoints
kubectl get inferencepools,httproutes -n ai-serving

# Check Endpoint Picker decisions and metrics
kubectl logs -n ai-serving deploy/vllm-epp --tail=50
```

## Common Issues

| Symptom | Cause | Fix |
|---------|-------|-----|
| High tail TTFT latency despite idle GPUs | Gateway falling back to random selection because EPP unreachable | Check `InferencePool` status conditions and `endpointPickerRef` port (`9002` gRPC) |
| Long streaming responses cut off at 60s | Default Gateway `HTTPRoute` backend timeout too short | Configure `timeouts.request` on the `HTTPRoute` rule for long streaming completions |
| Sheddable batch jobs starving interactive traffic | Priority labels/criticality not differentiated | Separate `Critical` vs `Sheddable` routes/objectives |

## Best Practices

1. **Extend existing Gateway API infrastructure** rather than deploying bespoke reverse proxies per model server.
2. **Expose vLLM/SGLang Prometheus queue & KV-cache metrics** so the EPP scores real backend saturation.
3. **Configure generous streaming timeouts** on `HTTPRoute` while protecting capacity with priority shedding.

## Interview Questions

**Q: Why is least-connections or round-robin suboptimal for LLM inference traffic?**
A: LLM tokens vary massively in cost and depend on KV-cache state on specific GPUs. Routing to a replica with a warm prefix cache cuts Time To First Token drastically, while queue-depth scoring avoids head-of-line blocking behind huge prompts.

**Q: How does `HTTPRoute` integrate with `InferencePool`?**
A: `HTTPRoute` references `kind: InferencePool` in `backendRefs` (under group `inference.networking.k8s.io`), delegating per-request endpoint selection to the Endpoint Picker while retaining standard TLS, auth, and path routing at the Gateway.

## Related Resources

- [Gateway API](gateway-api.md)
- [Gateway API Implementations](gateway-api-implementations.md)
- [AI/ML & GPU Workloads](../15-advanced-patterns/ai-ml-workloads.md)
- [Kueue Job Queueing](../15-advanced-patterns/kueue.md)