# Canary Deployment

Use the canary to expose a candidate from [pre-production](../5-pre-production/)
to a small share of traffic. [Devin](devin/values.yaml) and
[Metaverse](metaverse/values.yaml) are disabled by default. Configure traffic
routing separately after enabling the release.

Compare error rates and latency with [production](../7-prod/). If either
regresses, route traffic back to the stable release. Otherwise, review the
results before promoting the candidate to production.
