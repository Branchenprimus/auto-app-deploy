#!/usr/bin/env python3
"""Compare the ACCESS_AUD in apps/*.yaml with the audience tags Cloudflare Access really uses.

An app that verifies Access tokens itself (env ACCESS_AUD) rejects every login once Terraform has
recreated its Access application, because that gives it a new tag. Run after `terraform apply`:

    terraform output -json protected_access_applications | scripts/check_access_aud.py apps/*.yaml

Prints a GitHub Actions error per mismatch and exits with 1.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml


def problems(apps: dict[str, dict], live: dict[str, dict]) -> list[str]:
    """apps: file stem -> app YAML; live: the same key -> Terraform's {aud, ...}."""
    found = []
    for key, app in sorted(apps.items()):
        env = {e["name"]: e for e in app.get("env") or []}
        if "ACCESS_AUD" not in env:
            continue
        expected = env["ACCESS_AUD"].get("value")
        aud = (live.get(key) or {}).get("aud")
        if not aud:
            found.append(f"{key}: ACCESS_AUD is set, but Terraform manages no Access login for this app")
        elif expected != aud:
            found.append(f"{key}: every login fails, ACCESS_AUD must be {aud} (is {expected})")
    return found


def main(paths: list[str]) -> int:
    apps = {Path(p).stem: yaml.safe_load(Path(p).read_text(encoding="utf-8")) or {} for p in paths}
    found = problems(apps, json.load(sys.stdin))
    for text in found:
        print(f"::error title=Access audience mismatch::{text}. Fix it here and in app.yaml of the app's repository.")
    if not found:
        print("ACCESS_AUD matches everywhere it is used.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
