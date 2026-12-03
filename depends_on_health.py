"""Lint docker compose files: depends_on must wait on healthchecks that exist."""
import sys
from typing import NamedTuple

import yaml

EXIT_FINDINGS = 1
EXIT_USAGE = 2
CONDITION_HEALTHY = "service_healthy"


class Finding(NamedTuple):
    rule: str
    service: str
    message: str


def normalize_depends_on(raw):
    """Return {dependency: condition or None}; None means short form."""
    if isinstance(raw, list):
        return {name: None for name in raw}
    if isinstance(raw, dict):
        return {name: (opts or {}).get("condition") for name, opts in raw.items()}
    return {}


def healthcheck_state(service):
    """Return 'missing', 'disabled' or 'enabled'."""
    check = service.get("healthcheck")
    if not check:
        return "missing"
    if check.get("disable") is True or check.get("test") in (["NONE"], "NONE"):
        return "disabled"
    return "enabled"


def lint(doc):
    services = (doc or {}).get("services") or {}
    findings = []
    for name, service in services.items():
        deps = normalize_depends_on((service or {}).get("depends_on"))
        for dep, condition in deps.items():
            target = services.get(dep)
            if dep not in services:
                findings.append(Finding("DOH002", name, f"depends_on '{dep}' is not defined in services"))
                continue
            state = healthcheck_state(target or {})
            if state == "disabled":
                findings.append(Finding("DOH004", name, f"healthcheck of '{dep}' is disabled"))
            elif condition == CONDITION_HEALTHY and state == "missing":
                findings.append(Finding("DOH001", name, f"'{dep}' has no healthcheck but is awaited with {CONDITION_HEALTHY}"))
            elif condition is None and state == "enabled":
                findings.append(Finding("DOH003", name, f"'{dep}' defines a healthcheck but depends_on does not wait for it"))
    return findings


def main(argv):
    if len(argv) != 2:
        print("usage: depends_on_health.py <compose.yaml>", file=sys.stderr)
        return EXIT_USAGE
    with open(argv[1], encoding="utf-8") as handle:
        findings = lint(yaml.safe_load(handle))
    for f in findings:
        print(f"{argv[1]}: {f.rule} [{f.service}] {f.message}")
    return EXIT_FINDINGS if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
