# Claude manifest generated from Agent Plugins

`scripts/sync_claude_plugin.py` (run by `just sync-claude`) writes `.claude-plugin/plugin.json`:

| Claude field | Source |
|---|---|
| `name` | Folder name at creation, then kept as is |
| `version`, `description`, `license`, `repository`, `keywords` | Same field of `plugin.json` |
| `author` | `author` of `plugin.json` (`name`, `url`, `email`) |
| `homepage` | `homepage`, else `interface.websiteURL` |
| `displayName` | `interface.displayName` |
| `supportUrl`, `privacyPolicyUrl`, `termsOfServiceUrl` | `interface.supportURL`, `privacyPolicyURL`, `termsOfServiceURL` |
| `icon` | `interface.logo` copied to `.claude-plugin/icon.png` (or `.jpg`) |

`.mcp.json` is derived from `mcp.json`: only `mcpServers` is kept, `$schema` and vendor `extensions` are dropped, transport `streamable-http` becomes `http`.

`repository`, `license` and `keywords` are removed from the Claude manifest when they are removed from `plugin.json`.

Other fields added by hand to the Claude manifest (e.g. `documentationUrl`) are kept.

References:
- Claude Code plugins: https://code.claude.com/docs/en/plugins/overview
- Manifest reference: https://code.claude.com/docs/en/plugins/manifest-reference
- Directory submission: https://claude.ai/directory/manage
