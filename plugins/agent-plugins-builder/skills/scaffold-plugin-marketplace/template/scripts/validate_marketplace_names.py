#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Check that each marketplace entry points to an existing plugin whose manifest has the same name.

The Agent Plugins marketplace is checked against `plugin.json`, the Claude marketplace
against `.claude-plugin/plugin.json` (the two names may differ, e.g. a reverse-domain
Agent Plugins name vs a plain Claude name).

Part of the agent-plugins-builder template (https://github.com/lbke/agent-plugins-builder).
Self-contained: stdlib only.
"""

import argparse
import json
import sys
from pathlib import Path

MARKETPLACES = {
    "claude": (Path(".claude-plugin/marketplace.json"), Path(".claude-plugin/plugin.json")),
    "agent": (Path(".agents/plugins/marketplace.json"), Path("plugin.json")),
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."), help="Repository root.")
    root = parser.parse_args().root.resolve()

    errors = []
    for kind, (marketplace_rel, manifest_rel) in MARKETPLACES.items():
        marketplace_path = root / marketplace_rel
        if not marketplace_path.is_file():
            errors.append(f"{marketplace_rel}: missing marketplace file")
            continue
        marketplace = json.loads(marketplace_path.read_text(encoding="utf-8"))

        for entry in marketplace.get("plugins", []):
            source = entry.get("source")
            if isinstance(source, dict):
                source = source.get("path")
            if not source:
                continue
            manifest_path = (root / source).resolve() / manifest_rel
            if not manifest_path.is_file():
                errors.append(f"{marketplace_rel}: plugin manifest not found for {entry['name']} ({manifest_path})")
                continue
            expected_name = json.loads(manifest_path.read_text(encoding="utf-8")).get("name")
            if entry["name"] != expected_name:
                errors.append(
                    f"{marketplace_rel}: marketplace name {entry['name']!r} does not match "
                    f"{kind} manifest {manifest_path.relative_to(root)}: {expected_name!r}"
                )

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Marketplace and plugin names match per ecosystem.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
