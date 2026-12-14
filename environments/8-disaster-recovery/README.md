# Disaster Recovery

Use DR to restore service when [production](../7-prod/) is unavailable.
[Devin](devin/values.yaml) and [Metaverse](metaverse/values.yaml) are disabled
by default. The primary [ApplicationSet](../../argocd/applicationsets/workloads.yaml)
excludes this directory, so enabling these values alone won't deploy a recovery site.

Configure the recovery cluster with its own Argo CD destination and permissions,
secrets, storage and data replication. Set up traffic routing for both failover
and failback. During a recovery drill, verify that the restored data is current
and key user workflows succeed. Check data synchronization again before returning
traffic to production.
