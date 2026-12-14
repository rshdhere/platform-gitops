# Platform GitOps

Each project has one Helm chart and a separate values file for each environment.

![Local development and PR preview lead to 01 development and 02 systems integration testing. The 02.1 QA testing, 02.2 performance testing and 02.3 security testing tracks run in parallel. Releases continue through 03 staging, 04 user acceptance testing, 05 pre-production, 06 canary and 07 production. Arrows show failover to 08 disaster recovery and failback to production.](charts/docs/release-flow.png)

[Environments](environments/README.md) · [Helm charts](charts/README.md) · [Argo CD](argocd/README.md) · [Cluster setup](argocd/bootstrap/README.md)
