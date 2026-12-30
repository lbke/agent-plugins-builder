---
name: scaffold-plugin-marketplace
description: Create a new Git repository that hosts a multi-platform AI plugin marketplace (Claude, Claude Code, ChatGPT/Codex, Copilot...) from the agent-plugins-builder template, with its justfile, helper scripts, JSON schema, AGENTS.md and release workflow. Use when the user starts a new repository or project to host one or several AI plugins or skills, asks how to set up or structure such a repo for Claude and ChatGPT, or wants to add the standard build scripts to an existing plugin repository.
---

# Scaffold a plugin marketplace repository

## 1. Collect the inputs

Ask for, or infer from context, before creating anything:

- target folder (an empty folder, or an existing repository to complete);
- marketplace name in kebab-case (e.g. `acme-tools`), display name, owner name;
- GitHub `<owner>/<repo>` where it will be pushed;
- language of the published content and audience;
- targeted platforms (Claude, Claude Code, ChatGPT/Codex, Copilot...) and whether an MCP server is planned (required to publish in the OpenAI directory);
- license and repository visibility (open source or not: see `manage-private-plugins`);
- name of the first plugin.

## 2. Get the template

The template is the `template/` folder next to this `SKILL.md`. It contains `justfile`, `scripts/`, `schemas/`, `AGENTS.md`, `README.md`, `.gitignore`, `skills-graph-ignore.txt`, `.github/workflows/release-plugin.yml` and `.dist-claude-tracked/README.md`. See [what each file does](references/template-files.md).

1. **Local copy**: if `template/scripts/sync_claude_plugin.py` exists next to this file (plugin installed from source, e.g. Claude Code from the GitHub marketplace), copy the content of `template/` into the target folder.
2. **Download**: otherwise (Claude directory or `-claude.zip` versions strip scripts and the `justfile`), download it from GitHub, preferably at the latest release tag (https://github.com/lbke/agent-plugins-builder/releases/latest):

```sh
git clone --depth 1 --branch <tag> https://github.com/lbke/agent-plugins-builder /tmp/agent-plugins-builder
cp -R /tmp/agent-plugins-builder/plugins/agent-plugins-builder/skills/scaffold-plugin-marketplace/template/. <target-folder>/
```

Alternative without git history: `npx degit lbke/agent-plugins-builder/plugins/agent-plugins-builder/skills/scaffold-plugin-marketplace/template#<tag> <target-folder>`.

If the assistant cannot run commands (e.g. ChatGPT chat), give these commands to the user instead.

Never overwrite an existing file of the target repository without showing the difference and asking.

## 3. Fill in the placeholders

- In `AGENTS.md` and `README.md`, replace every `<placeholder>` and remove the scaffolding comments. Keep the platform rules of `AGENTS.md`: they prevent known publication failures.
- Add domain rules to `AGENTS.md` (sources to cite, disclaimers, audience naming) if the user gives some.
- If no MCP server is planned, the `mcp-*` recipes of the `justfile` can stay: they do nothing without `mcp-servers/`.

## 4. Create the first plugin and the marketplaces

1. Create the first plugin with `add-plugin-to-marketplace`.
2. Generate the Claude files and create both marketplace files (the creation flags are only needed the first time):

```sh
python3 scripts/sync_claude_plugin.py --plugin-path plugins
python3 scripts/update_marketplaces.py --name <marketplace-name> --display-name "<Display name>" --owner "<Owner>" --description "<One sentence>"
```

3. `git init`, then check: `just validate` and, if the Claude CLI is installed, `just validate-claude`.

## 5. Explain the next steps

- `write-plugin-skills` to write skills, `setup-plugin-evals` to test them.
- `publish-to-claude`, `publish-to-chatgpt`, `publish-to-other-clients` to publish, `release-plugin-versions` for versions and ZIP archives.

## Run the latest scripts without copying them

Each script is a single stdlib-only file with an inline script metadata header, so [uv](https://docs.astral.sh/uv/) can run it straight from GitHub, always at the latest version, e.g.:

```sh
uv run https://raw.githubusercontent.com/lbke/agent-plugins-builder/main/plugins/agent-plugins-builder/skills/scaffold-plugin-marketplace/template/scripts/sync_claude_plugin.py --plugin-path plugins --check
```

Useful to try a newer script version before updating the copy in `scripts/`. Replace `main` by a tag for reproducible runs. Only run remote code from a source you trust.

## Common mistakes

- Editing `.claude-plugin/plugin.json`, `.mcp.json` or the marketplaces by hand: they are overwritten by `just sync-claude`.
- Putting repository-maintenance skills in `plugins/<plugin>/skills/`: they belong in `.agents/skills/`.
- Using a dotted plugin name (`com.acme.plugin`): valid for Agent Plugins but refused by OpenAI.
