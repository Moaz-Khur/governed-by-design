# Kubernetes manifests

Chapter: **IMP-18** (Kubernetes Deployment).

```
kubernetes/
├── base/                  # deployment, service, configmap, hpa, pdb,
│                          # networkpolicy, serviceaccount, kustomization
└── overlays/
    └── uk/                # UK example: jurisdiction ConfigMap, region affinity
```

Render and validate (no cluster needed):

```bash
kubectl kustomize overlays/uk \
  | docker run --rm -i ghcr.io/yannh/kubeconform:latest -strict -summary
```

Deploy:

```bash
kubectl create namespace ai-agents
kubectl -n ai-agents create secret generic ai-agent-secrets --from-literal=LLM_API_KEY=...
kubectl apply -k overlays/uk
```

Notes:
- `overlays/uk/uk.yaml` is a copy of `config/jurisdictions/uk.yaml`,
  because kustomize does not read files outside the overlay. A Python test
  fails if they differ.
- The region node affinity is a firm-policy residency choice, not a UK GDPR
  requirement. Region labels depend on your cloud provider.
- The NetworkPolicy is only enforced if your network plugin supports it;
  its last egress rule allows HTTPS to any public address.
- The image reference `registry.example.com/ai-agent-platform:0.2.0` is a
  placeholder.
- Only the `uk` overlay exists. Staging and production overlays are left to you.
