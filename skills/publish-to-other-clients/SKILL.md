---
name: publish-to-other-clients
description: Install or distribute plugins and skills for AI clients other than Claude and ChatGPT, namely GitHub Copilot (CLI and VS Code), VS Code agent plugins, Cursor, Goose, Mistral Vibe, and skills.sh / `npx skills add`, reusing the marketplaces already generated for Claude and Agent Plugins. Use when the user asks how to make their plugin available in one of these tools or wants to list it on other marketplaces.
---

# Publish to other clients

The repository already contains what most clients need: Agent Plugins manifests, `.agents/plugins/marketplace.json` and `.claude-plugin/marketplace.json`. Write install instructions in the README for each targeted client.

## GitHub Copilot (CLI, VS Code)

Copilot reuses the Claude Code marketplace location and format (`.claude-plugin/marketplace.json`). There is no unified marketplace: users add yours, then install each plugin.

```sh
copilot plugin marketplace add <github-owner>/<github-repo>
copilot plugin marketplace browse <marketplace-name>
copilot plugin install <plugin>@<marketplace-name>
```

Docs: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-finding-installing, https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-marketplace, VS Code: https://code.visualstudio.com/docs/agent-customization/agent-plugins

## VS Code agent plugins

Agent Plugins format. Reference: https://code.visualstudio.com/docs/agents/reference/agent-plugin-reference

## Cursor

Cursor marketplace: https://cursor.com/marketplace. Cursor also reads repository skills from `.agents/skills/` (https://cursor.com/docs/skills#skill-directories).

## Goose

Supports plugin install, not marketplaces yet: users install the plugin (ZIP or folder). Docs: https://goose-docs.ai/docs/guides/context-engineering/plugins, skills: https://goose-docs.ai/docs/guides/context-engineering/using-skills/. Background: https://github.com/aaif-goose/goose/discussions/10830, https://github.com/aaif-goose/goose/issues/13150

## Mistral Vibe

Agent Plugins plugins: https://docs.mistral.ai/vibe/code/cli/plugins

## Single skills: skills.sh

`npx skills add` installs one skill folder in many agents, and downloads feed the skills.sh leaderboard (plugins are not supported). Good for a "quick try" section in the README:

```sh
npx skills add https://github.com/<github-owner>/<github-repo>/tree/main/plugins/<plugin>/skills/<entry-skill>
```

A `skill.sh.json` file customises the page shown on skills.sh. Docs: https://www.skills.sh/docs/faq, https://www.skills.sh/docs/customize, https://github.com/vercel-labs/skills/blob/main/docs/commands.md

## MCP registry

If the plugin has a public MCP server, it can also be listed in the official MCP registry: https://github.com/modelcontextprotocol/registry

## Compatible clients

Up-to-date list: https://agent-plugins.org/compatible-clients
