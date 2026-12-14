# Metaverse

Change the [production values](../../environments/7-prod/metaverse/values.yaml)
to update the live release. The [chart defaults](values.yaml) apply across
environments.

## Release settings

- Pin `images.{frontend,backend,websocket}.tag` for the target environment.
- Set `backendSecret.name` to the Secret shared by the backend and WebSocket
  server in the target namespace. To have the chart create a
  [SealedSecret](templates/sealed-secret.yaml), supply `backendSecret.encryptedData`.
  Seal the values again when the Secret name or namespace changes.
- The media backend needs a node with an external IP. The optional
  [CPU autoscaler](templates/hpa.yaml) scales only the frontend.

## Preview the manifests

Run from the repository root.

```sh
helm template metaverse charts/metaverse -n metaverse -f environments/7-prod/metaverse/values.yaml
```

The production ingress is managed separately. Leave `ingress.enabled` set to
`false` in the production values and use a local override to preview just the
[ingress](templates/ingress.yaml).

```sh
helm template metaverse charts/metaverse -n metaverse \
  -f environments/7-prod/metaverse/values.yaml \
  --set ingress.enabled=true --show-only templates/ingress.yaml
```
