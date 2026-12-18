---
name: audit-plugin-security
description: Audit the security of AI plugins and skills before publishing or installing them, with NVIDIA SkillSpector and a manual review of scripts, MCP servers, secrets and prompt-injection risks. Use when the user wants a security audit of a plugin repository, is about to install third-party skills from GitHub, or prepares a submission and wants to reduce review risk.
---

# Audit plugin security

Installing skills from a Git repository runs instructions, and sometimes scripts, inside the user's AI assistant. Audit your own plugins before publishing, and third-party ones before installing.

## Automated scan: SkillSpector

```sh
uv tool install git+https://github.com/NVIDIA/skillspector.git
just audit-security      # uv run skillspector scan ./plugins
```

It calls an LLM with `OPENAI_API_KEY`: it is **not free**. Tell the user before running it. Project: https://github.com/NVIDIA/SkillSpector

## Manual review checklist

- **Scripts** in skills: stdlib only or pinned dependencies, documented interface, no network calls that are not required, never print, log or transmit secrets, never modify credentials.
- **Instructions**: no hidden instructions, no request to disable safety checks, no exfiltration of conversation or files, no auto-execution of downloaded code without showing it.
- **Remote content**: skills that download files (templates, scripts) pin a tag or commit, and tell the user what is downloaded.
- **MCP server**: tool annotations are accurate (`read_only_hint`, `destructive_hint`, `open_world_hint`), inputs are validated, no data retention beyond what the README states, secrets in the hosting provider's environment variables, never in the repository.
- **Repository**: `.env*` ignored, no keys in Git history, generated folders reproducible from sources.
- **README "Data" section** (root and `plugins/<plugin>/README.md`): states what the plugin sends and stores, names every server in `mcp.json`, and claims nothing "local-only" that a remote server contradicts.

Report findings with file paths and a suggested fix; do not change third-party code without the user's approval.
