# Instructions for coding agents

<!-- Scaffolded by agent-plugins-builder (https://github.com/lbke/agent-plugins-builder).
     Replace every <placeholder>, then delete this comment. -->

This repository is the **<marketplace-display-name>** marketplace by <owner>: a bundle of AI plugins (skills, manifests, optional MCP servers) published to Claude, Claude Code, ChatGPT/Codex, GitHub Copilot and other [Agent Plugins](https://agent-plugins.org/) clients. It is not a traditional application.

<One paragraph about the domain of the plugins and their audience.>

For platform-specific knowledge (publishing to Claude or ChatGPT, MCP servers, evals...), install the `agent-plugins-builder` plugin or read its skills: https://github.com/lbke/agent-plugins-builder

## Organisation

- `plugins/<plugin>/plugin.json`: Agent Plugins manifest, **source of truth**. Public listing fields live in `extensions.com.openai.interface`.
- `plugins/<plugin>/mcp.json`: Agent Plugins MCP config (optional), source of truth for `.mcp.json`.
- `plugins/<plugin>/skills/<skill>/SKILL.md` (+ `references/`): published skills.
- `plugins/<plugin>/evals/`: `claude plugin eval` cases. Development only: never shipped (excluded from ZIPs and `.dist-claude-tracked/`).
- `plugins/<plugin>/.claude-plugin/plugin.json`, `.claude-plugin/icon.png`, `.mcp.json`: **generated** by `just sync-claude`. Never edit by hand.
- `.agents/plugins/marketplace.json` and `.claude-plugin/marketplace.json`: **generated** marketplaces (plugin lists rewritten by `just sync-claude`).
- `.agents/skills/`: internal skills that help develop this repository. Never shipped in a plugin.
- `.dist-claude-tracked/<plugin>/`: **generated**, Git-tracked copy restricted to the file types the Claude directory accepts. Never edit by hand.
- `mcp-servers/<plugin>/`: optional, one self-contained MCP server per plugin.
- `scripts/`: small stdlib-only Python helpers called by the `justfile`.
- `data/`: source material used to write skills (not shipped).

## Skill conventions

- Language of the published content: **<language>**. <Audience naming rules, e.g. "the user is called 'l'apprenant'".>
- One skill = one concrete use case. Prefer several small skills that work together over one big skill.
- Frontmatter `name` (kebab-case, equal to the folder name) and `description` (what it does + when to use it + key capabilities).
- Keep links in `references/` files and point to them from `SKILL.md`.
- Mention other skills of the same plugin with backticks: `skill-name`. A skill must not reference a skill of another plugin. `just validate` checks this.
- When a skill is renamed, moved or its scope changes, search the repository for its name and fix every mention (README, other skills, manifests, evals).
- When a published skill is added or removed, update the README.
- Helper scripts inside a skill are stripped from the Claude directory version: the `SKILL.md` must stay usable without them.
- <Domain rules: sources to cite, disclaimers, things never to claim...>

## Platform rules (summary)

- **Claude directory**: from non-Verified organizations it only accepts Markdown, text, JSON, YAML and PNG/JPEG/GIF/WebP/ICO files (no `.py`, `.svg`, build files, `AGENTS.md`/`CLAUDE.md`). It is fed from a Git branch: `just update-claude-tracked`, commit, then `just publish-claude-branch` pushes `claude/<plugin>` branches to submit. Never commit on `claude/*` branches.
- **Claude directory listing**: the "Data" sections (root README, `plugins/<plugin>/README.md`, submission form, privacy policy) must name every remote server in `mcp.json`. A "local-only" or "no data sent" claim next to an MCP server is rejected (`DP_TAG_BOUNCE`). Re-check them whenever `mcp.json` changes.
- **Claude Code** reads `.claude-plugin/plugin.json`, `.mcp.json` and `.claude-plugin/marketplace.json`, which points to `plugins/` (full plugin, scripts included).
- **OpenAI**: plugin names use only letters, digits, `_` and `-` (no dots). The OpenAI directory refuses skills-only plugins: an MCP server is required.
- **OpenAI review test cases** (`extensions.com.openai.review.test_cases` in `plugin.json`): exactly 5 positive and 3 negative cases. Each positive `tools_triggered` must be the tool a model picks *spontaneously* for that prompt; negative prompts are outside the plugin's domain. After changing test cases or MCP tool descriptions, run `just eval-openai <plugin>` until every run passes, before recording the demo video.
- **OpenAI icons**: `logo` and `composerIcon` are both required (same file accepted).
- **Proprietary plugin or private repository**: `license` is `LicenseRef-Proprietary` with a `plugins/<plugin>/LICENSE.md`, no `repository` in `plugin.json`, only public URLs in the listing. The Claude directory lists plugins from public repositories only.
- **GitHub Copilot** reuses `.claude-plugin/marketplace.json`.
- Warnings `UNKNOWN_KEY` on Claude listing fields (`icon`, `...Url`) need no action.

## Commands

`just` lists the commands. Before committing:

```sh
just sync-claude
just validate
just validate-claude
just update-claude-tracked   # before a Claude directory submission
just eval-openai <plugin>    # if OpenAI test cases or MCP tool descriptions changed (OPENROUTER_API_KEY)
```

Keep the `justfile` lean: a recipe is one or two command lines; any logic goes in `scripts/`.
Scripts come from the agent-plugins-builder template: to update them, re-download them from a newer tag rather than editing them locally, or contribute the change upstream.
