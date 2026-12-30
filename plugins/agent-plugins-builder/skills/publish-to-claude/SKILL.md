---
name: publish-to-claude
description: Publish plugins to Claude Code (Git marketplace) and to the Claude plugin directory for claude.ai and the desktop apps, working around the directory's file-type restrictions with a generated Git-tracked folder and one claude/<plugin> branch per plugin. Use when the user submits or updates a plugin in the Claude directory, gets "LOCAL_CODE_FILE_TYPE", "Directory policy refused this version", "Listing says local-only, the plugin sends data" or "DP_TAG_BOUNCE", or wants Claude users to install a marketplace.
---

# Publish to Claude

## Claude Code: Git marketplace

`.claude-plugin/marketplace.json` points to `plugins/<plugin>`: Claude Code users get the full plugin, helper scripts included.

```sh
claude plugin marketplace add <github-owner>/<github-repo>   # or a local path
claude plugin install <plugin>@<marketplace-name>
```

Since Claude Code 2.1.275, one step inside a session: `/plugin install <plugin> --marketplace <github-owner>/<github-repo>`. Put this line in the root and plugin READMEs: `claude plugin validate` advises it.

During development: `just launch-claude <plugin>` (`claude --plugin-dir plugins/<plugin>`), `just validate-claude`.

## Claude directory (claude.ai, desktop apps)

Submission page: https://claude.ai/directory/manage

### The file-type restriction

From organizations that are not "Verified", the directory only accepts Markdown, text, JSON, YAML and PNG/JPEG/GIF/WebP/ICO images. It refuses (error `LOCAL_CODE_FILE_TYPE`, or "Directory policy refused this version. Reason: File outside the allowed list accepted only from Verified organizations"):

- scripts (`.py`, `.sh`...), package manager and build files, `justfile`;
- `.svg`, unless strictly drawing-only and under 256 KiB;
- `CLAUDE.md` and `AGENTS.md`.

As of 2026-12 Anthropic does not document how to become Verified, so do not rely on it.

### The workflow

The directory is fed from a **folder on a Git branch**, not from a ZIP, and it scans the **whole branch**. So:

1. `just update-claude-tracked`: runs `sync-claude`, then regenerates `.dist-claude-tracked/<plugin>/` with only accepted files (same filter as `<plugin>-claude.zip`). The Agent Plugins `plugin.json`/`mcp.json` and `evals/` are left out.
2. Commit `.dist-claude-tracked/`.
3. `just publish-claude-branch`: from `main`, `git subtree split` pushes each `.dist-claude-tracked/<plugin>/` to its own branch `claude/<plugin>` (plugin at the branch root, nothing else). It refuses to run if `.dist-claude-tracked/` has uncommitted changes.
4. Submit the branch `claude/<plugin>` in the directory.

Do this after every version bump, otherwise the directory publishes a stale version. Never commit on `claude/*` branches (protect them on GitHub): the split is deterministic, so every publication is a fast-forward push. Never edit `.dist-claude-tracked/` by hand.

The repository can stay private during validation and review, but **must be public before the listing goes live**, and the plugin needs a license (checked 2026-12). For a private source repository, publish the branch to a separate public repository: see `manage-private-plugins`.

Skills whose helper scripts are stripped must remain usable without them.

Add a `README.md` in each plugin folder (`plugins/<plugin>/README.md`): on a `claude/<plugin>` branch the plugin folder is the repository root, and the directory reads the README from there. `claude plugin validate plugins/<plugin>` tells which README it picked.

### The listing must disclose every data flow

The directory compares the listing (submission form text, READMEs, privacy statements) with what the plugin actually sends, including its own content scan of the plugin. If the listing says the plugin works locally, has no connector, or that "no data leaves the machine" while the plugin ships a `.mcp.json` pointing to a remote server, the submission bounces with "Listing says local-only, the plugin sends data" (`DP_TAG_BOUNCE`).

This usually happens when an MCP server is added to a plugin that started as skills-only and the README "Data" section is never updated. Fix one of two ways:

- **Narrow the claim**: say the skills need no connector, then name each remote server (URL, host), what its tools receive, whether anything is stored, and hosting logs. Link the privacy policy. Do it in the root README, in `plugins/<plugin>/README.md` (the one the directory reads on `claude/<plugin>`), in the submission form and in the privacy policy page.
- **Remove the sender** from the Claude build, so the local-only claim becomes true.

Re-check every "Data" statement whenever `mcp.json` changes, before `just update-claude-tracked`.

### Direct install without the directory

`just zip` builds `dist/<plugin>-claude.zip` with the same filter; users upload it in the Claude app plugin settings.

## Review warnings that need no action

- `UNKNOWN_KEY` / `UNKNOWN_KEY_CROSS_TOOL` on listing fields (`icon`, `supportUrl`, `privacyPolicyUrl`, `termsOfServiceUrl`, `documentationUrl`): they are read by the directory.
- "Claude Code ignores these URL fields at load time": expected, keep them.
- A root `plugin.json` is ignored by Claude (only `.claude-plugin/plugin.json` is read): this is why the export leaves it out.

See [field mapping and icon rules](references/claude-manifest.md).
