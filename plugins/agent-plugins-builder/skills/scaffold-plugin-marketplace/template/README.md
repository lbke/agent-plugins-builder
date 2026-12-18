# <Marketplace display name>

<!-- Scaffolded by agent-plugins-builder (https://github.com/lbke/agent-plugins-builder). Replace every <placeholder>. -->

<What these plugins do, for whom.>

## Plugins

| Plugin | Description | Skills |
|---|---|---|
| `<plugin-name>` | <description> | `<skill-a>`, `<skill-b>` |

## Installation

### Claude Code

In a Claude Code session: `/plugin install <plugin-name> --marketplace <github-owner>/<github-repo>`. Or from the terminal:

```sh
claude plugin marketplace add <github-owner>/<github-repo>
claude plugin install <plugin-name>@<marketplace-name>
```

### Claude apps (claude.ai, desktop)

Download `<plugin-name>-claude.zip` from the [releases](https://github.com/<github-owner>/<github-repo>/releases) and upload it in the plugin settings. <Or install it from the Claude directory once published.>

### ChatGPT / Codex and other Agent Plugins clients

Download `<plugin-name>.zip` from the releases, or open this repository as a trusted local project in the ChatGPT desktop app: the marketplace defined in `.agents/plugins/marketplace.json` appears in the plugin directory.

### GitHub Copilot

```sh
copilot plugin marketplace add <github-owner>/<github-repo>
copilot plugin install <plugin-name>@<marketplace-name>
```

### Security

Before installing skills from a Git repository, you can audit them with [SkillSpector](https://github.com/NVIDIA/SkillSpector).

## Data

<What data each plugin sends or stores. Keep it in sync with every `mcp.json`, and with each `plugins/<plugin>/README.md` and the privacy policy.
- Skills-only plugin: no connector, nothing sent beyond the conversation with the assistant.
- Plugin with an MCP server: name the server URL and host, what its tools receive, what is stored (hosting logs included), and link the privacy policy.
Never claim "local-only" or "no data sent" for a plugin with a remote MCP server: the Claude directory rejects the listing.>

## Development

See `AGENTS.md`. Install [just](https://github.com/casey/just) and run `just` to list the commands.
