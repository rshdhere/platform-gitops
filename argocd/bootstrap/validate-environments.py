#!/usr/bin/python3
"""Check the project layout and render all Helm releases without a cluster."""

import subprocess
from pathlib import Path

import yaml


ARGOCD = Path(__file__).resolve().parents[1]
ROOT = ARGOCD.parent
ENVIRONMENTS = ROOT / "environments"
STAGES = (
    "1-dev", "2-sit", "2.1-qa-testing", "2.2-performance-testing", "2.3-security-testing",
    "3-staging", "4-uat", "5-pre-production", "6-canary", "7-prod", "8-disaster-recovery",
)


def read(path):
    return yaml.safe_load(path.read_text())


def check_layout():
    projects = {p.parent.name for p in (ROOT / "charts").glob("*/Chart.yaml")}
    if not projects:
        raise SystemExit("No Helm charts found")
    expected = {ENVIRONMENTS / s / p / "values.yaml" for s in STAGES for p in projects}
    actual = set(ENVIRONMENTS.glob("*/*/values.yaml"))
    if actual != expected:
        for path in sorted(expected ^ actual):
            print("Missing" if path in expected else "Unexpected", path.relative_to(ROOT))
        raise SystemExit(1)
    return expected


def check_ownership(paths):
    standalone = {}
    for path in (ARGOCD / "applications").glob("*.yaml"):
        app = read(path)
        source = app["spec"].get("source", {})
        if not source.get("path", "").startswith("charts/"):
            continue
        chart = ROOT / source["path"]
        values = (chart / source["helm"]["valueFiles"][0]).resolve()
        if values not in paths or values.parent.name != chart.name or values in standalone:
            raise SystemExit(f"Invalid or duplicate Helm values reference in {path}")
        standalone[values] = (app["metadata"]["name"], app["spec"]["destination"]["namespace"])

    appset = read(ARGOCD / "applicationsets/workloads.yaml")
    generator = appset["spec"]["generators"][0]
    if generator["selector"]["matchLabels"].get("enabled") != "true":
        raise SystemExit("The ApplicationSet must select enabled releases")
    included, excluded = set(), set()
    for rule in generator["git"]["files"]:
        target = excluded if rule.get("exclude") else included
        target.update(ROOT.glob(rule["path"]))
    recovery = {p for p in paths if p.parent.parent.name == "8-disaster-recovery"}
    expected = paths - recovery - standalone.keys()
    if standalone.keys() & recovery or included - excluded != expected:
        raise SystemExit("ApplicationSet paths overlap other owners or miss a release")
    return standalone


def main():
    paths = check_layout()
    standalone = check_ownership(paths)
    for path in sorted(paths):
        app = path.parent.name
        env = path.parent.parent.name.split("-", 1)[1]
        values = read(path)
        if values.get("environment") != env or not isinstance(values.get("enabled"), bool):
            raise SystemExit(f"Check the environment and enabled fields in {path}")
        name = f"{app}-{env}"
        release, namespace = standalone.get(path, (name, name))
        chart = ROOT / "charts" / app
        subprocess.run(["helm", "lint", "--strict", "--quiet", chart, "-f", path], check=True)
        rendered = subprocess.check_output(
            ["helm", "template", release, chart, "-n", namespace, "-f", path]
        )
        if any(yaml.safe_load_all(rendered)) != values["enabled"]:
            raise SystemExit(f"Rendered resources disagree with enabled in {path}")
    print(f"Validated {len(paths)} values files across {len(STAGES)} environments.")


if __name__ == "__main__":
    main()
