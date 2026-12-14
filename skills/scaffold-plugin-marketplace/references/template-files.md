# Template files

| File | Role |
|---|---|
| `justfile` | Task runner recipes (`just --list`). Variables `scripts`, `schema` and `plugins` at the top. |
| `scripts/sync_claude_plugin.py` | Generates `.claude-plugin/plugin.json`, `.claude-plugin/icon.png` and `.mcp.json` from `plugin.json` / `mcp.json`. `--check` exits 1 if anything is out of date. |
| `scripts/update_marketplaces.py` | Rewrites the plugin lists of `.agents/plugins/marketplace.json` and `.claude-plugin/marketplace.json`; creates them with `--name`, `--display-name`, `--owner`, `--description`. |
| `scripts/validate_agent_plugin_extensions.py` | Validates `extensions.com.openai.interface` against the schema (lengths, category, HTTPS URLs). |
| `scripts/validate_marketplace_names.py` | Checks that marketplace entries match their manifests' names. |
| `scripts/skills_graph.py` | Checks skill mentions (unknown skills, cross-plugin references, missing backticks) and draws one PNG graph per plugin (Graphviz). Ignore list: `skills-graph-ignore.txt`. |
| `scripts/package_plugin.py` | Builds `dist/<plugin>.zip`, or with `--claude` a ZIP restricted to Claude-accepted file types. Always excludes `evals/` and caches. |
| `scripts/export_claude_plugin.py` | Regenerates `.dist-claude-tracked/<plugin>/` with the same filter as the Claude ZIP. |
| `scripts/publish_claude_branches.py` | Pushes each `.dist-claude-tracked/<plugin>/` to a `claude/<plugin>` branch with `git subtree split`. |
| `scripts/bump_version.py` | Sets the same new version in every plugin's manifests and prints it. |
| `scripts/split_slides.py` | Splits a Markdown slide deck into numbered files, to turn training material into skills. |
| `schemas/agent-plugin-with-extensions.schema.json` | Local schema of the OpenAI extension block. |
| `.github/workflows/release-plugin.yml` | On a `v*` tag, builds both ZIPs of every plugin and attaches them to a GitHub release. |
| `.dist-claude-tracked/README.md` | Explains the generated folder. |
| `AGENTS.md`, `README.md` | Instructions for coding agents and users, with placeholders. |

All scripts use only the Python standard library (Python 3.10+) and accept `--help`.
