# Systems Integration Testing

Use SIT to verify that each project's services work together after development.
The Helm values for [Devin](devin/values.yaml) and [Metaverse](metaverse/values.yaml)
are disabled by default.

Run [QA testing](../2.1-qa-testing/), [performance testing](../2.2-performance-testing/), and
[security testing](../2.3-security-testing/) in parallel against the same release
candidate. Review the results before promoting it to [staging](../3-staging/).
