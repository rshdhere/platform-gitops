# Devin

Change the [staging values](../../environments/3-staging/devin/values.yaml)
or [production values](../../environments/7-prod/devin/values.yaml) for the
target release. Both use [shared chart defaults](values.yaml) and external
execution hosts.

## Release settings

- Set `images.{orchestrator,server,web,brain}.tag` to the commit SHA.
  Only the staging web image uses the `-staging` suffix.
- Set `ingress.webHost` and `ingress.apiHost`. Configure at least one entry in
  `execution.hosts` with a name, address, scheduler address and capacity.
  The name must match the worker's `SCHEDULER_HOST_NAME`.
- The first host's `schedulerAddress` supplies `EXECUTION_WORKER_URL` unless
  `execution.workerURL` overrides it.

## Secrets and storage

Before enabling a release, provision the Vault KV v2 entries
`secret/<environment>/server`, `secret/<environment>/brain` and
`secret/<environment>/postgres`. Use the unnumbered environment name.
Keep plaintext credentials out of Git.

PostgreSQL needs `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB`.
The [External Secrets template](templates/external-secrets.yaml) uses the
[`vault-backend` store](../../argocd/bootstrap/external-secrets/cluster-secret-store.yaml)
to build `DATABASE_URL` in the cluster. The default storage class is `gp2`.

## Release ownership

Production owns the [shared CRDs](templates/crds/) and the `devin-app`,
`devin-system`, `devin-sandboxes` and `devin-firecracker` namespaces. Staging
uses `devin-staging` and its own cluster role.

**Switching a running release to `execution.mode: in-cluster` would prune
application and database resources.** This mode keeps only the orchestrator
and KVM worker pool workloads.

## Preview the manifests

Run from the repository root.

```sh
helm template devin-staging charts/devin -n devin-staging -f environments/3-staging/devin/values.yaml
helm template devin charts/devin -n devin-system -f environments/7-prod/devin/values.yaml
```
