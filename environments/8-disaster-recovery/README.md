# Disaster Recovery

Use DR to restore service when [production](../7-prod/) is unavailable.
[Devin](devin/values.yaml) and [Metaverse](metaverse/values.yaml) are disabled
by default. The primary [ApplicationSet](../../argocd/applicationsets/workloads.yaml)
excludes this directory, so enabling these values alone won't deploy a recovery site.

Configure the recovery cluster, Argo CD destination, secrets, storage and
traffic routing separately. During a recovery drill, verify that the restored
data is current and key user workflows succeed. Check data synchronization
again before returning traffic to production.
