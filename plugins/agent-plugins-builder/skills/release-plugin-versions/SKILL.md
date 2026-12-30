---
name: release-plugin-versions
description: Release a new version of the plugins of a multi-platform marketplace, bumping one shared version in every Agent Plugins and Claude manifest, tagging, building the Agent Plugins and Claude ZIP archives through a GitHub release workflow, and refreshing the Claude directory branches. Use when the user wants to ship changes, bump a version, create a release, or produce installable ZIP files.
---

# Release plugin versions

## Versioning policy

All plugins of the repository share **one version** (semantic versioning), bumped together. It keeps tags, release archives and directory submissions simple. Revisit only if plugins get independent release cycles.

## Release checklist

1. Check the content: `just sync-claude`, `just validate`, `just validate-claude`, and `just eval <plugin>` if skills changed.
2. Bump, refresh `.dist-claude-tracked/`, commit, tag and push: `just bump-version patch` (or `minor`, `major`). `scripts/bump_version.py --dry-run` previews the next version.
3. The tag triggers `.github/workflows/release-plugin.yml`: for every plugin it builds `<plugin>.zip` (Agent Plugins: ChatGPT, Codex, Goose...) and `<plugin>-claude.zip` (Claude file types only), and attaches them to a GitHub release.
4. Claude directory: `just publish-claude-branch`, then submit the updated `claude/<plugin>` branch (see `publish-to-claude`).
5. OpenAI directory: upload the new version and redo the demo video if test cases or tools changed (see `publish-to-chatgpt`).

If the repository is private, so are its release assets: see `manage-private-plugins` to give users a ZIP.

Build the archives locally with `just zip` (output in `dist/`, ignored by Git).

## What the archives contain

- Both: the plugin folder, without `evals/`, `__pycache__`, `.venv` and other caches.
- `-claude.zip`: only Markdown, text, JSON, YAML and images; no Agent Plugins `plugin.json`/`mcp.json`, no `AGENTS.md`/`CLAUDE.md`.

## Common mistakes

- Submitting to the Claude directory without regenerating `.dist-claude-tracked/`: the directory publishes the previous version.
- Bumping with uncommitted unrelated changes: `just bump-version` commits all tracked changes. Commit or stash them first.
