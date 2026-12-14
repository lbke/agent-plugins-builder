---
name: maintain-this-repo
description: Maintain the agent-plugins-builder repository itself, including changing the template scripts or justfile, adding a lesson learned to a skill, checking the scaffold still works in an empty folder, and releasing. Use for any change to this repository's structure, template, scripts or published skills.
---

# Maintain agent-plugins-builder

## Where to put a change

| Change | Location |
|---|---|
| New platform constraint or lesson learned | The matching published skill or its `references/` (with a date if time-sensitive) |
| Script fix or feature | `plugins/agent-plugins-builder/skills/scaffold-plugin-marketplace/template/scripts/` (update `references/template-files.md` if the interface changes) |
| New recipe | Template `justfile` (the root `justfile` imports it) |
| Generic repo conventions for scaffolded repos | Template `AGENTS.md` |
| Rules for this repository | Root `AGENTS.md` |

Downstream repositories (LBKE marketplaces and others) copied the scripts: mention script changes in the release notes so they can update.

## Scaffold check (after any template change)

```sh
tmp=$(mktemp -d)
cp -R plugins/agent-plugins-builder/skills/scaffold-plugin-marketplace/template/. "$tmp"/
mkdir -p "$tmp/plugins/demo-plugin/skills/start-demo" "$tmp/plugins/demo-plugin/assets"
cp plugins/agent-plugins-builder/assets/builder_512.png "$tmp/plugins/demo-plugin/assets/logo.png"
# write a minimal plugin.json (with extensions.com.openai.interface and logo) and SKILL.md, then:
cd "$tmp" && python3 scripts/sync_claude_plugin.py --plugin-path plugins \
  && python3 scripts/update_marketplaces.py --name demo-market --owner Demo \
  && just validate && just zip && just update-claude-tracked
```

`dist/demo-plugin-claude.zip` and `.dist-claude-tracked/` must contain no `.py`, no `justfile`, no `evals/`.

## Release

`just bump-version <part>` (refreshes `.dist-claude-tracked/`, commits, tags, pushes; the workflow attaches the ZIPs), then `just publish-claude-branch` and submit `claude/agent-plugins-builder` in the Claude directory.
