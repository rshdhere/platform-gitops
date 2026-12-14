# Platform GitOps

Each project has one Helm chart in `charts/<app>` and a values file in every
`environments/<number>-<environment>/<app>` directory. The numbers sort the
directories. Kubernetes names and Vault paths use the unnumbered `environment`.

## Release flow

![Local development and PR preview lead to 01 development and 02 systems integration testing. The 02.1 QA testing, 02.2 performance testing and 02.3 security testing tracks run in parallel. Releases continue through 03 staging, 04 user acceptance testing, 05 pre-production, 06 canary and 07 production. Arrows show failover to 08 disaster recovery and failback to production.](charts/docs/release-flow.png)

[Editable Excalidraw source](charts/docs/release-flow.excalidraw)

Local development and pull request previews stay in each project's workflow.
GitOps starts at **DEV**. Promote a candidate by updating the destination's
image tags in a pull request. Keep hosts, credentials and storage settings
specific to that destination.

The three test tracks run in parallel against the same SIT candidate.
Review their results together before promoting to staging. Argo CD reconciles
each enabled release independently. Promotions between stages are manual.

| Directory | Metaverse | Devin |
| --- | --- | --- |
| `1-dev` | Disabled | Disabled |
| [`2-sit`](environments/2-sit/README.md) | Disabled | Disabled |
| `2.1-qa` | Disabled | Disabled |
| `2.2-performance-testing` | Disabled | Disabled |
| `2.3-security-testing` | Disabled | Disabled |
| `3-staging` | Disabled | [`devin-staging`](environments/3-staging/devin/values.yaml) |
| [`4-uat`](environments/4-uat/README.md) | Disabled | Disabled |
| `5-pre-production` | Disabled | Disabled |
| [`6-canary`](environments/6-canary/README.md) | Disabled | Disabled |
| `7-prod` | [`metaverse`](environments/7-prod/metaverse/values.yaml) | [`devin`](environments/7-prod/devin/values.yaml) |
| [`8-disaster-recovery`](environments/8-disaster-recovery/README.md) | Disabled | Disabled |

Canary has a separate release and namespace. Configure traffic routing and
observe the candidate before advancing to production. DR is a recovery peer
of production. The primary ApplicationSet excludes it. A recovery cluster,
its own Argo CD destination and permissions, data replication, secrets and
traffic switching must be configured separately for failover and failback.

## Preview a change

Run the layout check from the repository root with Helm and Python 3 with
PyYAML installed. It checks Argo CD ownership, then lints and renders each
chart with each environment's values. These commands leave the cluster untouched.

```sh
./bootstrap/validate-environments.py
helm template devin-staging charts/devin -n devin-staging -f environments/3-staging/devin/values.yaml
helm template devin charts/devin -n devin-system -f environments/7-prod/devin/values.yaml
helm template metaverse charts/metaverse -n metaverse -f environments/7-prod/metaverse/values.yaml
```

Disabled releases render no objects. To render the separately managed production
Metaverse ingress, run

```sh
helm template metaverse charts/metaverse -n metaverse \
  -f environments/7-prod/metaverse/values.yaml \
  --set ingress.enabled=true --show-only templates/ingress.yaml
```

## Add a project

1. Create `charts/<app>` with its templates and shared defaults. Support
   `enabled: false` for an empty render and `environment` for namespacing.
2. Add `<app>/values.yaml` to each directory in the table. Start each file
   disabled and set `environment` to the directory name without its numeric
   prefix, for example `sit` or `performance-testing`.
3. Allow the project's namespaces in [the platform AppProject](argocd/projects/platform.yaml).
   Run `./bootstrap/validate-environments.py` before enabling a release.
   The shared ApplicationSet discovers new project directories automatically.

## Change a release

- **Metaverse** uses `images.{frontend,backend,websocket}.tag`. Set
  `backendSecret.name` to a Secret available in the target namespace. Supply
  `backendSecret.encryptedData` to manage it with Sealed Secrets. Seal new values
  for each namespace and name. The media backend requires a node with an
  external IP. The optional CPU autoscaler targets only the frontend.
- **Devin** uses `images.{orchestrator,server,web,brain}.tag`. Staging uses the
  commit SHA with a `-staging` suffix for web. All other tags use the plain SHA.
  Set both ingress hosts and at least one `execution.hosts` entry. The host name
  must match the worker's `SCHEDULER_HOST_NAME`. The first scheduler address
  supplies `EXECUTION_WORKER_URL` unless `execution.workerURL` overrides it.
- Provision Vault KV v2 entries under `secret/<environment>/{server,brain,postgres}`
  before enabling Devin. PostgreSQL requires `POSTGRES_USER`, `POSTGRES_PASSWORD`
  and `POSTGRES_DB`. The External Secrets Operator builds the in-cluster
  `DATABASE_URL`. Keep plaintext credentials out of Git.

Set `enabled: true` only when a new release is ready. The
[ApplicationSet](argocd/applicationsets/workloads.yaml) uses an Argo CD
[Git file generator](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/Generators-Git/#git-generator-files)
and [selector](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/Generators-Post-Selector/)
to create `<app>-<environment>` Applications in matching namespaces.
Removing a generated Application preserves its resources for explicit cleanup.

The existing [Metaverse](argocd/applications/metaverse.yaml),
[Devin production](argocd/applications/devin-prod.yaml) and
[Devin staging](argocd/applications/devin-staging.yaml) Applications remain
standalone. Devin production owns the shared CRDs and the `devin-app`, `devin-system`,
`devin-sandboxes` and `devin-firecracker` namespaces. Staging uses `devin-staging`
and its own cluster role. Both use external execution hosts. The optional
`execution.mode: in-cluster` renders only the orchestrator and KVM worker pool.
Switching a running release to this mode would prune app and database resources.

## Bootstrap and migration

1. Give Argo CD read access to `https://github.com/rshdhere/platform-gitops.git`.
   The root Application reads the default branch. Publish the new paths before
   changing the live Applications. Update the `devin-ai` registry workflow to
   use the new Helm paths for `3-staging` and `7-prod` if retaining its
   existing direct image updates. Those updates bypass manual promotion.
2. The cluster needs Argo CD with ApplicationSet support, ingress-nginx, cert-manager,
   Vault with Kubernetes authentication and the Sealed Secrets controller for
   Metaverse. Review the ACME account in `bootstrap/cluster-issuer.yaml` before
   applying it. The infrastructure Applications install EBS CSI and External
   Secrets. Devin expects the `gp2` storage class and the `vault-backend` store.
3. Review the target cluster, then apply the issuer and root Application. The
   root reconciles `argocd/projects`, `argocd/applications` and
   `argocd/applicationsets`. Existing Applications are updated in place. Keep
   their names and finalizers intact.

   ```sh
   kubectl apply -f bootstrap/cluster-issuer.yaml
   kubectl apply -f bootstrap/argocd.yaml
   kubectl -n argocd get applications,applicationsets,appprojects
   ```

4. Check the infrastructure and production CRDs before expecting staging to
   sync. Verify the Metaverse certificate, sealed secret and external node IP
   before sending traffic.
