#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Regenerate the plugin lists of both marketplaces from the plugin manifests.

- `.agents/plugins/marketplace.json` (Agent Plugins: ChatGPT/Codex, VS Code...) lists the
  `name` of each `plugins/<dir>/plugin.json`.
- `.claude-plugin/marketplace.json` (Claude Code, also read by GitHub Copilot) lists the
  `name` of each `plugins/<dir>/.claude-plugin/plugin.json`.

Only the `plugins` arrays are rewritten; other marketplace fields are kept. Missing
marketplace files are created from --name, --display-name, --owner and --description.

Part of the agent-plugins-builder template (https://github.com/lbke/agent-plugins-builder).
Self-contained: stdlib only.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

AGENT_MARKETPLACE = Path(".agents/plugins/marketplace.json")
CLAUDE_MARKETPLACE = Path(".claude-plugin/marketplace.json")


def load_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return data


def plugin_manifests(plugins_dir: Path) -> list[tuple[str, dict[str, Any], dict[str, Any]]]:
    result = []
    for plugin_path in sorted(path for path in plugins_dir.iterdir() if path.is_dir()):
        agent_path = plugin_path / "plugin.json"
        if not agent_path.is_file():
            continue
        claude_path = plugin_path / ".claude-plugin" / "plugin.json"
        if not claude_path.is_file():
            raise FileNotFoundError(
                f"Claude plugin manifest not found for {plugin_path.name}: {claude_path} "
                "(run sync_claude_plugin.py first)"
            )
        agent_manifest = load_json(agent_path)
        claude_manifest = load_json(claude_path)
        if not agent_manifest.get("name") or not claude_manifest.get("name"):
            raise ValueError(f"Both plugin manifests need a name: {plugin_path}")
        result.append((plugin_path.name, agent_manifest, claude_manifest))
    return result


def default_marketplace(kind: str, args: argparse.Namespace) -> dict[str, Any]:
    if not args.name:
        raise ValueError("Marketplace file missing: pass --name (and --owner, --display-name) to create it.")
    if kind == "agent":
        return {"name": args.name, "interface": {"displayName": args.display_name or args.name}, "plugins": []}
    return {
        "name": args.name,
        "description": args.description or "",
        "owner": {"name": args.owner or args.name},
        "plugins": [],
    }


def update_marketplace(path: Path, kind: str, entries: list[dict[str, Any]], args: argparse.Namespace) -> None:
    marketplace = load_json(path) if path.is_file() else default_marketplace(kind, args)
    marketplace["plugins"] = entries
    updated_content = json.dumps(marketplace, indent=2, ensure_ascii=False) + "\n"
    if path.is_file() and path.read_text(encoding="utf-8") == updated_content:
        print(f"Already up to date: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(updated_content, encoding="utf-8")
    print(f"Updated {path}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."), help="Repository root.")
    parser.add_argument("--plugins-dir", default="plugins", help="Plugins folder, relative to the root.")
    parser.add_argument("--name", help="Marketplace name (kebab-case), used only to create a missing file.")
    parser.add_argument("--display-name", help="Agent Plugins marketplace display name (creation only).")
    parser.add_argument("--owner", help="Claude marketplace owner name (creation only).")
    parser.add_argument("--description", help="Claude marketplace description (creation only).")
    args = parser.parse_args()

    root = args.root.resolve()
    agent_plugins = []
    claude_plugins = []

    for directory_name, agent_manifest, claude_manifest in plugin_manifests(root / args.plugins_dir):
        relative_path = f"./{args.plugins_dir}/{directory_name}"
        interface = agent_manifest.get("extensions", {}).get("com.openai", {}).get("interface", {})
        agent_plugins.append(
            {
                "name": agent_manifest["name"],
                "source": {"source": "local", "path": relative_path},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": interface.get("category", "Productivity"),
            }
        )
        claude_plugins.append(
            {
                "name": claude_manifest["name"],
                "source": relative_path,
                "description": claude_manifest.get("description", agent_manifest.get("description", "")),
            }
        )

    update_marketplace(root / AGENT_MARKETPLACE, "agent", agent_plugins, args)
    update_marketplace(root / CLAUDE_MARKETPLACE, "claude", claude_plugins, args)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
