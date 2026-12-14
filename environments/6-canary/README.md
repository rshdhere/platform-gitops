# Canary Deployment

The canary runs a candidate from [pre-production](../5-pre-production/) in a
separate release and namespace. [Devin](devin/values.yaml) and
[Metaverse](metaverse/values.yaml) are disabled by default. After enabling the
release, configure traffic routing separately to send it a small share of traffic.

Compare error rates and latency with [production](../7-prod/). If either
regresses, route traffic back to the stable release. Otherwise, review the
results before promoting the candidate to production.
