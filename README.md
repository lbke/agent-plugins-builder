# Agent Plugins Builder

An AI plugin to **design, build and publish multi-plugin marketplaces** that work in Claude, Claude Code, ChatGPT/Codex, GitHub Copilot, VS Code, Cursor, Goose and other [Agent Plugins](https://agent-plugins.org/) clients, from one source of truth.

It packages what LBKE learned while publishing its training plugins on the Claude and ChatGPT directories. That knowledge covers manifests that differ per platform, the Claude directory's file-type restrictions, OpenAI's naming and MCP requirements, MCP servers on Vercel, evals and security audits. It also ships a **template** with dependency-free scripts to scaffold new marketplace repositories.

## Skills

| Skill | Use it to... |
|---|---|
| `get-started-with-agent-plugins` | Understand the architecture and pick the right skill (entry point) |
| `scaffold-plugin-marketplace` | Create a new marketplace repository from the template |
| `add-plugin-to-marketplace` | Add a plugin: `plugin.json`, logo, `mcp.json`, generated Claude files |
| `write-plugin-skills` | Write focused skills that trigger well, with multi-plugin conventions |
| `create-skills-from-documents` | Turn slides, guides or PDFs into skills |
| `setup-plugin-evals` | Test skill triggering with `claude plugin eval` |
| `connect-mcp-server` | Add tools with a FastMCP server deployed on Vercel |
| `publish-to-claude` | Publish to Claude Code and the Claude directory |
| `publish-to-chatgpt` | Publish to ChatGPT/Codex and the OpenAI directory |
| `publish-to-other-clients` | Copilot, VS Code, Cursor, Goose, Mistral Vibe, skills.sh |
| `manage-private-plugins` | License, list and distribute proprietary plugins or private repositories |
| `release-plugin-versions` | Bump versions, tag, build ZIP archives |
| `audit-plugin-security` | Audit skills with SkillSpector and a manual checklist |

The plugin builds on each editor's built-in tools rather than replacing them: for example Anthropic's `skill-creator`, the ChatGPT/Codex skill creator, `claude plugin validate` and `claude plugin eval`.

## Installation

### Claude Code

In a Claude Code session (version 2.1.275 or later), in one step:

```
/plugin install agent-plugins-builder --marketplace lbke/agent-plugins-builder
```

Or from the terminal:

```sh
claude plugin marketplace add lbke/agent-plugins-builder
claude plugin install agent-plugins-builder@lbke-ai-tools
```

This install includes the template scripts locally.

### Claude apps (claude.ai, desktop)

Install from the Claude directory once published, or upload `agent-plugins-builder-claude.zip` from the [releases](https://github.com/lbke/agent-plugins-builder/releases). That version contains no scripts, because the directory refuses them. The scaffold skill then downloads the template from GitHub at a release tag.

### ChatGPT / Codex and other Agent Plugins clients

Upload `agent-plugins-builder.zip` from the releases, or open this repository as a trusted local project in the ChatGPT desktop app, where the `lbke-ai-tools` marketplace then appears. The plugin is not submitted to the OpenAI directory, which only accepts plugins with an MCP server.

### GitHub Copilot

```sh
copilot plugin marketplace add lbke/agent-plugins-builder
copilot plugin install agent-plugins-builder@lbke-ai-tools
```

### A single skill

```sh
npx skills add https://github.com/lbke/agent-plugins-builder/tree/main/plugins/agent-plugins-builder/skills/get-started-with-agent-plugins
```

## Using the scripts without the plugin

The template lives in `plugins/agent-plugins-builder/skills/scaffold-plugin-marketplace/template/`. Each script is a single stdlib-only Python file that [uv](https://docs.astral.sh/uv/) can run from GitHub, so you always get the latest version:

```sh
uv run https://raw.githubusercontent.com/lbke/agent-plugins-builder/main/plugins/agent-plugins-builder/skills/scaffold-plugin-marketplace/template/scripts/sync_claude_plugin.py --plugin-path plugins --check
```

## Data

The plugin has no connector or MCP server and stores no data. The scaffold skill may download the template from GitHub. Your messages are processed by your AI assistant under the terms of your account.

## Development

See `AGENTS.md`. The repository builds itself with its own template: install [just](https://github.com/casey/just) and run `just` to list commands.

## Roadmap

- Migrate the LBKE marketplaces (`agent-plugins-formation-ia-agentique`, CIR, prospection) to the template scripts.
- An MCP server, to be listed in the OpenAI directory.
- A Python package if the scripts need frequent updates.

## License

MIT, see `LICENSE`.
