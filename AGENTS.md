# Instructions for coding agents

This repository publishes **agent-plugins-builder**, an AI plugin that helps build multi-platform plugin marketplaces (Claude, Claude Code, ChatGPT/Codex, GitHub Copilot and other [Agent Plugins](https://agent-plugins.org/) clients). It is itself such a marketplace (`lbke-ai-tools`), built with its own template.

Read the internal skill `.agents/skills/maintain-this-repo/SKILL.md` before changing the repository structure, the template or the scripts.

## Organisation

- `plugins/agent-plugins-builder/plugin.json`: Agent Plugins manifest, **source of truth**.
- `plugins/agent-plugins-builder/skills/<skill>/`: published skills (English).
- `plugins/agent-plugins-builder/skills/scaffold-plugin-marketplace/template/`: the scaffold payload copied into new repositories: `justfile`, `scripts/`, `schemas/`, `AGENTS.md`, `README.md`, workflow. **The only copy of the scripts.**
- `plugins/agent-plugins-builder/evals/`: `claude plugin eval` cases (development only, never shipped).
- `plugins/agent-plugins-builder/.claude-plugin/`, `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`, `.dist-claude-tracked/`: **generated** by `just sync-claude` / `just update-claude-tracked`. Never edit by hand.
- `.agents/skills/`: internal skills to maintain this repository. Never shipped.
- `justfile`: imports the template `justfile` and only overrides paths (dogfooding).

## Rules

- **Knowledge goes into skills.** Every new lesson about a platform (a refused file, a renamed field, a new client) is written in the relevant published skill or its `references/`, with the date when it is time-sensitive. This file only describes this repository.
- Published skills are written in English and are generic: no domain-specific content from LBKE plugins. They tell the agent to write each target plugin in its audience's language.
- Skills mention each other in backticks; `just validate` checks the mentions.
- Scripts stay stdlib-only, single-file (no imports between scripts) with a PEP 723 header, so `uv run <raw GitHub URL>` works. Duplicating a small helper between scripts is accepted.
- Keep the `justfile` lean: a recipe is one or two command lines; logic goes in scripts.
- The template must stay usable as is in a new repository: after changing it, run the scaffold check of the internal skill.
- Download instructions in `scaffold-plugin-marketplace` point to release tags: tag a release after any template change (`just bump-version`).

## Before committing

```sh
just sync-claude
just validate
just validate-claude
just update-claude-tracked
```
