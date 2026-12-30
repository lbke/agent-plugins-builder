# Platform matrix

Information gathered while publishing plugins up to 2026-12. Re-check official docs before relying on a constraint.

## What each client reads

| Client | Plugin manifest | Marketplace file | MCP config | Notes |
|---|---|---|---|---|
| Claude Code | `.claude-plugin/plugin.json` | `.claude-plugin/marketplace.json` | `.mcp.json` (transport `http`) | Root `plugin.json` is ignored. `claude plugin marketplace add <path-or-github>` |
| Claude apps (claude.ai, desktop) | `.claude-plugin/plugin.json` | Claude directory (submitted from a Git branch) or ZIP upload | `.mcp.json` | Directory only accepts Markdown, text, JSON, YAML and images from non-Verified organizations |
| ChatGPT / Codex | `plugin.json` (Agent Plugins) + `extensions.com.openai` | `.agents/plugins/marketplace.json` (local), OpenAI directory (upload) | `mcp.json` (transport `streamable-http`) | Directory requires an MCP server (skills-only plugins refused since 2026-10). Name: letters, digits, `_`, `-` only |
| GitHub Copilot (CLI, VS Code) | Agent Plugins `plugin.json` | Reuses `.claude-plugin/marketplace.json` | `mcp.json` | `copilot plugin marketplace add <owner>/<repo>` |
| VS Code agent plugins | Agent Plugins | Agent Plugins | Agent Plugins | |
| Cursor | Agent Plugins / `.agents/skills` | Cursor marketplace | | Also reads `.agents/skills/` for repository skills |
| Goose | Agent Plugins | No marketplace support yet (plugin install only) | | |
| Mistral Vibe | Agent Plugins | | | |
| Any agent supporting skills | `skills/<name>/SKILL.md` | skills.sh leaderboard | | `npx skills add <url-to-skill-folder>` |

## Field name differences

| Concept | Agent Plugins / OpenAI (`extensions.com.openai.interface`) | Claude (`.claude-plugin/plugin.json`) |
|---|---|---|
| Logo | `logo` and `composerIcon` (any path, both required by the OpenAI directory) | `icon`, must be `.claude-plugin/icon.png` or `.jpg` |
| URLs | `supportURL`, `privacyPolicyURL`, `termsOfServiceURL`, `websiteURL` | `supportUrl`, `privacyPolicyUrl`, `termsOfServiceUrl`, `homepage`, `documentationUrl` |
| Display name | `displayName` (max 30 chars) | `displayName` |
| MCP transport | `streamable-http` | `http` |

The sync script handles all these conversions.

## Documentation

- Agent Plugins standard: https://agent-plugins.org/ (compatible clients: https://agent-plugins.org/compatible-clients)
- Agent Skills standard: https://agentskills.io/home
- Claude Code plugins: https://code.claude.com/docs/en/plugins/overview, manifest reference: https://code.claude.com/docs/en/plugins/manifest-reference
- OpenAI plugins: https://developers.openai.com/plugins/deploy/submission, guidelines: https://developers.openai.com/plugins/plugin-guidelines
- VS Code agent plugins: https://code.visualstudio.com/docs/agents/reference/agent-plugin-reference
- GitHub Copilot plugins: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating, marketplaces: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-marketplace
- Goose plugins: https://goose-docs.ai/docs/guides/context-engineering/plugins
- Mistral Vibe plugins: https://docs.mistral.ai/vibe/code/cli/plugins
- Cursor skills: https://cursor.com/docs/skills#skill-directories
