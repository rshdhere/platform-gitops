# Argo CD

The [root Application](bootstrap/argocd.yaml) follows the default branch and
reconciles [projects](projects/), [Applications](applications/) and
[ApplicationSets](applicationsets/). The [platform AppProject](projects/platform.yaml)
defines the allowed repository, namespaces and cluster-scoped resources.

The [directory filter](https://argo-cd.readthedocs.io/en/stable/user-guide/directory/#excluding-certain-files)
keeps [bootstrap](bootstrap/README.md) out of the root's recursive scan.
For clusters installed before the move, [`.argocd-source.yaml`](.argocd-source.yaml)
supplies the same filter through [Argo CD's Git overrides](https://argo-cd.readthedocs.io/en/stable/user-guide/parameters/#store-overrides-in-git).

## Generated Applications

The [workload ApplicationSet](applicationsets/workloads.yaml) uses a
[Git file generator](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/Generators-Git/#git-generator-files)
to read `environments/*/*/values.yaml`. Its
[selector](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/Generators-Post-Selector/)
includes releases with `enabled: true`. Each release uses `charts/<app>`.
The Application and its destination namespace share the name `<app>-<environment>`.

Argo CD syncs each [enabled release](../environments/README.md#configured-releases)
independently. Removing a generated Application preserves its resources for
explicit cleanup.

The generator excludes [disaster recovery](../environments/8-disaster-recovery/README.md)
and the three standalone releases below.

## Standalone Applications

| Application | Values | Destination namespace |
| --- | --- | --- |
| [`devin-staging`](applications/devin-staging.yaml) | [Devin staging](../environments/3-staging/devin/values.yaml) | `devin-staging` |
| [`devin`](applications/devin-prod.yaml) | [Devin production](../environments/7-prod/devin/values.yaml) | `devin-system` |
| [`metaverse`](applications/metaverse.yaml) | [Metaverse production](../environments/7-prod/metaverse/values.yaml) | `metaverse` |

The [Devin chart](../charts/devin/README.md#release-ownership) also manages
shared CRDs and additional namespaces in production. Keep existing Application
names and finalizers intact when [migrating releases](bootstrap/README.md#migrate-existing-releases).

## Infrastructure

The [EBS CSI driver](applications/aws-ebs-csi-driver.yaml) and
[External Secrets Operator](applications/external-secrets.yaml) run as separate
Applications. External Secrets also applies the
[Vault store configuration](bootstrap/external-secrets/cluster-secret-store.yaml).
