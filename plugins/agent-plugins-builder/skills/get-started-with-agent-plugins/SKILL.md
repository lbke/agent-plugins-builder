---
name: get-started-with-agent-plugins
description: Entry point for building AI plugins and plugin marketplaces that work across Claude, Claude Code, ChatGPT/Codex, GitHub Copilot, VS Code, Cursor and other Agent Plugins clients. Use when the user wants to create, structure, maintain or publish a plugin, a skill bundle or a marketplace for several AI platforms, or asks which manifest or directory a given platform reads. Explains the one-source-of-truth architecture and routes to the specialised skills.
---

# Agent Plugins Builder

Help the user design and maintain a **Git repository that hosts several plugins** (a marketplace) and publishes each of them to several AI platforms from **one source of truth**.

## Core architecture (explain it before acting)

- One repository = one marketplace, containing `plugins/<plugin-name>/` folders.
- Each plugin follows the [Agent Plugins](https://agent-plugins.org/) standard: `plugin.json` at the plugin root is the **source of truth**, its `extensions.com.openai.interface` block holds the public listing fields (display name, logo, URLs, category).
- Skills follow the [Agent Skills](https://agentskills.io/) standard: `skills/<skill-name>/SKILL.md` with `name` and `description` frontmatter, plus a `references/` folder.
- Claude-specific files (`.claude-plugin/plugin.json`, `.claude-plugin/icon.png`, `.mcp.json`) are **generated** from the Agent Plugins files by a script. Never edit them by hand.
- Two marketplace files are generated from the manifests: `.agents/plugins/marketplace.json` (Agent Plugins) and `.claude-plugin/marketplace.json` (Claude Code, also read by GitHub Copilot).
- A `justfile` orchestrates small, dependency-free Python scripts (sync, validate, zip, export, bump version).
- Repository-internal skills that help *develop* the repository live in `.agents/skills/` and are never shipped; user-facing skills live in `plugins/<plugin>/skills/`.

See [the platform matrix](references/platform-matrix.md) for what each client reads and where to publish.

## Route to the right skill

| The user wants to... | Use |
|---|---|
| Start a new marketplace repository | `scaffold-plugin-marketplace` |
| Add a plugin to an existing marketplace | `add-plugin-to-marketplace` |
| Write or review the skills of a plugin | `write-plugin-skills` |
| Turn slides, guides or documents into skills | `create-skills-from-documents` |
| Test that skills trigger correctly | `setup-plugin-evals` |
| Give a plugin tools through an MCP server | `connect-mcp-server` |
| Publish to the Claude directory or Claude Code | `publish-to-claude` |
| Publish to ChatGPT / OpenAI | `publish-to-chatgpt` |
| Install or publish for Copilot, VS Code, Cursor, Goose, Mistral Vibe, skills.sh | `publish-to-other-clients` |
| Handle a proprietary plugin or a private repository (license, listing, distribution) | `manage-private-plugins` |
| Release a new version, build ZIP archives | `release-plugin-versions` |
| Audit the security of skills before shipping or installing them | `audit-plugin-security` |

## Built-in tools to reuse rather than reimplement

- To draft or refine a **single** skill, the user's editor may ship a skill creator: Anthropic's `skill-creator` skill in Claude and Claude Code, the built-in skill creator in ChatGPT/Codex. Use them for one skill, then come back to `write-plugin-skills` for multi-plugin conventions.
- `claude plugin validate <dir>` validates manifests and marketplaces; `claude plugin eval` runs trigger evals.
- `npx skills add <github-url>` installs a single skill in many agents.

## Working rules

- Ask which platforms are targeted first: Claude and ChatGPT have conflicting constraints (file types, naming, MCP requirement).
- Each plugin's content uses **the language of its audience** (e.g. French for a French training plugin), even if repository tooling is in English.
- Platforms change fast: when a constraint below matters for a decision, check the current official documentation linked in the references and tell the user the date of the information you rely on.
