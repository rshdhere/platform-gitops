# Environments

Each project handles local development and pull request previews in its own
workflow. The [GitOps release flow](../charts/docs/release-flow.png) begins at DEV.

## Promote a release

1. Open a pull request that updates the image tags in the destination's
   `environments/<number>-<environment>/<app>/values.yaml`. Keep that
   environment's hosts, credentials and storage settings in place.
2. For a new release, set `enabled: true` only when the destination is ready.
   Run the [Helm checks](../charts/README.md#preview-a-change) before merging.
3. After the merge, [Argo CD](../argocd/README.md) reconciles each enabled
   release independently. Promotion to the next environment is manual.

Run QA testing, performance testing and security testing against the same
[SIT candidate](2-sit/README.md). Review all three results before moving to
staging. After [UAT](4-uat/README.md) and pre-production, review the
[canary](6-canary/README.md) before promoting the candidate to production.
For failover and failback, see [disaster recovery](8-disaster-recovery/README.md).

## Configured releases

Directory numbers control the sort order. Kubernetes names and Vault paths use
the unnumbered `environment` value. For example, `2.2-performance-testing` sets
`environment: performance-testing`.

Each enabled release links to its values file. Disabled releases render no
Kubernetes objects.

| Directory | [Metaverse](../charts/metaverse/README.md) | [Devin](../charts/devin/README.md) |
| --- | --- | --- |
| [`1-dev`](1-dev/) | Disabled | Disabled |
| [`2-sit`](2-sit/README.md) | Disabled | Disabled |
| [`2.1-qa-testing`](2.1-qa-testing/) | Disabled | Disabled |
| [`2.2-performance-testing`](2.2-performance-testing/) | Disabled | Disabled |
| [`2.3-security-testing`](2.3-security-testing/) | Disabled | Disabled |
| [`3-staging`](3-staging/) | Disabled | [`devin-staging`](3-staging/devin/values.yaml) |
| [`4-uat`](4-uat/README.md) | Disabled | Disabled |
| [`5-pre-production`](5-pre-production/) | Disabled | Disabled |
| [`6-canary`](6-canary/README.md) | Disabled | Disabled |
| [`7-prod`](7-prod/) | [`metaverse`](7-prod/metaverse/values.yaml) | [`devin`](7-prod/devin/values.yaml) |
| [`8-disaster-recovery`](8-disaster-recovery/README.md) | Disabled | Disabled |
