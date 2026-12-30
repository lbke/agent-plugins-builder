---
name: add-plugin-to-marketplace
description: Add a new plugin to a multi-platform plugin marketplace repository, writing its Agent Plugins plugin.json (with the OpenAI interface block), logo, optional mcp.json, then generating the Claude manifest, icon and both marketplace entries. Use when the user wants to create a plugin, split a plugin in two, or fix a plugin manifest, name, logo or listing metadata.
---

# Add a plugin to the marketplace

Prerequisite: a repository scaffolded with `scaffold-plugin-marketplace` (a `justfile` and `scripts/` at the root).

## 1. Choose the names

- Folder: `plugins/<plugin-name>/`, kebab-case.
- `name` in `plugin.json`: letters, digits, `-` and `_` only, starting with a letter or digit. A dotted reverse-domain name (`fr.acme.plugin`) is valid for Agent Plugins but **refused by OpenAI**.
- The Claude manifest `name` is created from the folder name the first time and then kept: it can differ from the Agent Plugins name. Marketplace entries use the name of the matching manifest.
- Several small plugins with a clear audience are easier to list and review than one large plugin.

## 2. Write `plugins/<plugin-name>/plugin.json` (source of truth)

Start from [the annotated example](references/plugin-json-example.md). Rules:

- `version` is the same for every plugin of the repository (see `release-plugin-versions`).
- `extensions.com.openai.interface` holds the listing fields used by every platform: `displayName` and `shortDescription` (max 30 characters each), `longDescription`, `developerName`, `category` (enum in `schemas/agent-plugin-with-extensions.schema.json`), HTTPS `websiteURL`, `supportURL`, `privacyPolicyURL`, `termsOfServiceURL`, up to a few `defaultPrompt`, `logo`, `brandColor`.
- `logo`: a square PNG (512×512 recommended) in `assets/`. The sync copies it to `.claude-plugin/icon.png`, where the Claude directory expects it. No SVG for Claude.
- `composerIcon`: required by the OpenAI directory in addition to `logo`; the same file works.
- `license`: an SPDX identifier (`MIT`...). Not open source, or private repository: see `manage-private-plugins` before filling `license` and `repository`.
- `onboardingSkill`: the entry-point skill of the plugin.
- `review` and `publication` blocks are only needed to submit to OpenAI (see `publish-to-chatgpt`).

## 3. Optional: `mcp.json`

Only if the plugin calls an MCP server (see `connect-mcp-server`). Write the Agent Plugins format (`"type": "streamable-http"`, OpenAI `extensions` allowed); the sync derives Claude's `.mcp.json` (`"type": "http"`, extensions removed).

With an MCP server, write the OpenAI review test cases now, with the tools, not at submission time: they are the contract the ChatGPT review and demo video will check. In `extensions.com.openai.review.test_cases`, exactly 5 positive cases (each `tools_triggered` = the tool a model picks on its own) and exactly 3 negative cases outside the domain (see `publish-to-chatgpt`). Then set up `just eval-openai <plugin-name>` (see `setup-plugin-evals`).

## 4. README

Write `plugins/<plugin-name>/README.md`: what the plugin does, its entry-point skill, install command, and a "Data" section. The Claude directory reads it when the plugin is published from its own branch.

The "Data" section must match `mcp.json`. Skills-only plugin: it sends nothing beyond the conversation with the assistant. With an MCP server: give its URL and host, what its tools receive, what is stored (including hosting logs), and a link to the privacy policy. Never write "no connector" or "no data leaves the machine" next to a remote server: the Claude directory rejects that listing (see `publish-to-claude`).

## 5. Skills

Create at least the entry-point skill in `skills/<skill-name>/SKILL.md` (see `write-plugin-skills`).

## 6. Generate and validate

```sh
just sync-claude      # .claude-plugin/plugin.json, icon, .mcp.json, both marketplaces
just validate
just validate-claude  # if the Claude CLI is installed
just launch-claude <plugin-name>   # try it in Claude Code
just eval-openai <plugin-name>     # with an MCP server: OpenAI models call the expected tools (OPENROUTER_API_KEY, a few cents)
```

Then add the plugin to the README table and its install commands.

## Common mistakes

- Missing `.claude-plugin/plugin.json` when running `update_marketplaces.py`: run `sync_claude_plugin.py` first (`just sync-claude` does both).
- Display name or short description over 30 characters: `just validate` reports it.
- Editing the generated Claude files instead of `plugin.json`.
