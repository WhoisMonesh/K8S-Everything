# Contributing to K8S-Everything

Contributions are welcome — whether fixing outdated API references, adding new Kubernetes feature guides, or improving YAML examples and troubleshooting scenarios.

## Document Template

Concept guides follow this structure:

1. **What It Is** — Concise one-line summary
2. **Why It Exists** — Problem solved and trade-offs
3. **Architecture** — Mermaid diagram (GitHub-compatible syntax)
4. **Key Features** — Core capabilities and APIs
5. **Code Example** — Valid YAML manifests and `kubectl` / CLI commands
6. **Best Practices** — Production recommendations
7. **Common Issues & Solutions** — Symptoms, root causes, and fixes
8. **Related Concepts** — Relative links to related docs in the repository

## Mermaid & Link Rules

Before opening a pull request, verify all internal links and Mermaid diagrams locally:

```bash
python3 scripts/validate-links.py
python3 scripts/check-mermaid.py
```

- Always wrap Mermaid node labels containing parentheses, slashes, or colons in double quotes (e.g. `A["Pod (Running)"]`).
- Use `<br/>` for line breaks inside Mermaid nodes instead of `\n` or `</br>`.
- Quote `subgraph` names (e.g. `subgraph "Control Plane"`).
- Add any new `.md` file to both the category `README.md` and [COMPLETE-INDEX.md](COMPLETE-INDEX.md).
