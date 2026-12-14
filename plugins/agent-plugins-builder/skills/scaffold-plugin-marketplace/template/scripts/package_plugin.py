#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Package a plugin folder as a ZIP archive (direct install or GitHub release asset).

With --claude, keep only the file types the Claude plugin directory accepts from
non-Verified organizations (see the `publish-to-claude` skill of agent-plugins-builder).

Part of the agent-plugins-builder template (https://github.com/lbke/agent-plugins-builder).
Self-contained: stdlib only.
"""

import argparse
import zipfile
from pathlib import Path

# The Claude directory only accepts these file types from non-Verified organizations
# (error LOCAL_CODE_FILE_TYPE): no scripts, no SVG, no build files...
CLAUDE_ALLOWED_SUFFIXES = {
    ".md", ".txt", ".json", ".yaml", ".yml",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico",
}
# Agent Plugins files that Claude ignores (it reads .claude-plugin/plugin.json and .mcp.json)
CLAUDE_EXCLUDED_ROOT_FILES = {"plugin.json", "mcp.json"}
# Agent instruction files refused by the Claude directory, wherever they are
CLAUDE_EXCLUDED_NAMES = {"AGENTS.md", "CLAUDE.md"}
# Development-only folders kept next to the plugin sources but never shipped to users
# (`claude plugin eval` reads evals/ from the plugin folder).
DEV_ONLY_DIRS = {"evals"}
# Local caches and environments, never shipped
IGNORED_PARTS = {"__pycache__", ".venv", ".pytest_cache", "node_modules", ".DS_Store"}


def is_dev_only(relative_path: Path) -> bool:
    return bool(relative_path.parts) and relative_path.parts[0] in DEV_ONLY_DIRS


def is_ignored(relative_path: Path) -> bool:
    return any(part in IGNORED_PARTS for part in relative_path.parts) or relative_path.suffix == ".pyc"


def is_allowed_for_claude(relative_path: Path) -> bool:
    if len(relative_path.parts) == 1 and relative_path.name in CLAUDE_EXCLUDED_ROOT_FILES:
        return False
    if relative_path.name in CLAUDE_EXCLUDED_NAMES:
        return False
    return relative_path.suffix.lower() in CLAUDE_ALLOWED_SUFFIXES


def iter_shipped_files(plugin_path: Path, claude: bool = False):
    """Yield (absolute path, path relative to the plugin) of every file to ship."""
    for file_path in sorted(plugin_path.rglob("*")):
        if file_path.is_dir():
            continue
        relative_path = file_path.relative_to(plugin_path)
        if is_ignored(relative_path) or is_dev_only(relative_path):
            continue
        if claude and not is_allowed_for_claude(relative_path):
            print(f"Skipped for Claude: {plugin_path.name}/{relative_path}")
            continue
        yield file_path, relative_path


def package_plugin(plugin_path: Path, output_path: Path, claude: bool = False) -> Path:
    plugin_path = plugin_path.resolve()
    if not plugin_path.is_dir():
        raise NotADirectoryError(f"Plugin directory not found: {plugin_path}")

    output_path = output_path.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path, relative_path in iter_shipped_files(plugin_path, claude):
            # The archive contains the plugin folder itself: <plugin>/...
            archive.write(file_path, arcname=str(Path(plugin_path.name) / relative_path))

    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--plugin-path", type=Path, required=True,
                        help="Path to the plugin directory to zip.")
    parser.add_argument("--output", type=Path, required=True,
                        help="Where to write the ZIP archive.")
    parser.add_argument("--claude", action="store_true",
                        help="Only keep the file types accepted by the Claude plugin directory.")
    args = parser.parse_args()

    output = package_plugin(args.plugin_path, args.output, claude=args.claude)
    print(f"Created archive: {output}")


if __name__ == "__main__":
    main()
