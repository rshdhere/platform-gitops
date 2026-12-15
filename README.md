# Platform GitOps

Each project has one Helm chart and a separate values file for each environment.

![A pull request takes local changes into the GitOps workflow in Dev. Systems integration testing covers performance, security and QA. Releases move through staging, user acceptance testing, pre-production and canary to production, with failover to disaster recovery.](charts/docs/release-overview.png)

[Environments](environments/README.md) · [Helm charts](charts/README.md) · [Argo CD](argocd/README.md) · [Cluster setup](argocd/bootstrap/README.md)
