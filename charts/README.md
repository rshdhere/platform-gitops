# Helm charts

Each project keeps its templates and shared defaults in `charts/<app>/`.
For a release, edit the project's [environment values](../environments/README.md#configured-releases).

| Chart | Release guide |
| --- | --- |
| [Devin](devin/README.md) | Image tags, Vault, execution hosts and namespace ownership |
| [Metaverse](metaverse/README.md) | Image tags, Sealed Secrets, media networking and ingress |

## Preview a change

Run the [validator](../argocd/bootstrap/validate-environments.py) from the repository
root with Helm, Python 3 and PyYAML installed.

```sh
./argocd/bootstrap/validate-environments.py
```

It checks the directory layout and Argo CD ownership, then lints and renders
each chart with every environment's values. A disabled release must render no
objects. The validator and the `helm template` commands in each release guide
run locally without changing the cluster.

## Add a project

1. Create `charts/<app>/Chart.yaml`, `values.yaml` and `templates/`. Use
   `environment` for namespacing and guard resources with `enabled` so that
   `enabled: false` produces an empty render.
2. Add `<app>/values.yaml` to [every environment](../environments/README.md#configured-releases).
   Start with `enabled: false` and set `environment` to the directory name
   without the numeric prefix, such as `sit` or `performance-testing`.
3. Allow the project's namespaces in the [platform AppProject](../argocd/projects/platform.yaml).
   Run the validator before enabling the first release.

The [workload ApplicationSet](../argocd/README.md#generated-applications)
discovers new projects from their environment values files.
