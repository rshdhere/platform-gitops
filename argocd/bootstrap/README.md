# Cluster setup and migration

## Before installing

- Give Argo CD read access to `https://github.com/rshdhere/platform-gitops.git`.
  The [root Application](argocd.yaml) follows the repository's default branch.
- Check that the cluster has Argo CD with ApplicationSet support, ingress-nginx,
  cert-manager and Vault with Kubernetes authentication. Metaverse also needs
  the Sealed Secrets controller.
- Review the ACME account in the [cluster issuer](cluster-issuer.yaml).
  The [infrastructure Applications](../README.md#infrastructure) install
  EBS CSI and External Secrets. Devin expects the `gp2` storage class and the
  [`vault-backend` store](external-secrets/cluster-secret-store.yaml).

## Migrate existing releases

Run the [local validation checks](../../charts/README.md#preview-a-change) and
publish the new chart and values paths before changing live Applications.
Update existing Applications in place, preserving their names and finalizers.

Publish `argocd/bootstrap/`, the [source override](../.argocd-source.yaml) and
the [External Secrets Application](../applications/external-secrets.yaml) in
the same commit. The override keeps existing root Applications from managing
the bootstrap files. After sync, confirm that `external-secrets` reads
`argocd/bootstrap/external-secrets` and the `vault-backend` store is ready.

If the `devin-ai` registry workflow still updates image tags directly, point it
at the [staging](../../environments/3-staging/devin/values.yaml) and
[production](../../environments/7-prod/devin/values.yaml) Helm values files.
Direct updates bypass [manual promotion](../../environments/README.md#promote-a-release).

## Apply and verify

Use `kubectl config current-context` to confirm the target cluster. Then apply
the issuer and root Application from the repository root.

```sh
kubectl apply -f argocd/bootstrap/cluster-issuer.yaml
kubectl apply -f argocd/bootstrap/argocd.yaml
kubectl -n argocd get applications,applicationsets,appprojects
```

Check that the [Argo CD Applications](../README.md) for infrastructure
and the [Devin production CRDs](../../charts/devin/templates/crds/) are ready
before expecting staging to sync. Verify the [Metaverse](../../charts/metaverse/README.md)
certificate, SealedSecret and external node IP before sending traffic.
