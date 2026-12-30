---
name: manage-private-plugins
description: Handle plugins that are not open source or whose repository is private, by choosing the right license identifier (LicenseRef-Proprietary rather than UNLICENSED or MIT), writing the license file, cleaning the manifest and listing, and picking a distribution channel (private marketplace, organization or workspace, public directory with closed source). Use when a plugin is proprietary, internal, for clients only or closed source, when a repository switches from MIT to private, or when a listing links to a private repository.
---

# Manage private and proprietary plugins

## 1. Separate three questions

Ask the user when the answer is not clear, they are independent:

| Question | Values |
|---|---|
| Is the **repository** public? | public / private |
| What may **users** do with the plugin? | open source / free to use but not to redistribute / clients only / internal only |
| Where is it **distributed**? | public directories / private marketplace / organization or workspace / ZIP |

A plugin can be free, listed in a public directory and still proprietary.

**Whoever installs a plugin can read its files** (skills, references, `plugin.json`), whatever the license. Keep confidential know-how, data or algorithms on the MCP server, never in `skills/`. Never ship secrets, client names or internal URLs.

## 2. License

- In `plugin.json`, use `"license": "LicenseRef-Proprietary"`. `LicenseRef-<name>` is the SPDX form for a license outside the SPDX list. Claude documents `license` as an SPDX identifier; Agent Plugins and OpenAI accept any string.
- Avoid `UNLICENSED`: an npm convention, not an SPDX identifier, and one letter away from `Unlicense`, a public-domain dedication. `Proprietary` alone is not valid SPDX either.
- The identifier grants nothing: the terms are in the file. Write `plugins/<plugin>/LICENSE.md` from [the license template](references/license-template.md), so it ships in every build. Keep the `.md`: the Claude export drops files without an extension.
- With no license text, all rights are reserved: users have no written permission even to use the plugin, and the Claude directory blocks a plugin without a license (checked 2026-12).
- At the repository root, `LICENSE` says which license covers which folder (plugins, MCP servers, scripts). Remove any contradictory statement: `grep -rniE "MIT|open.?source|licen[cs]e" --include=*.md --include=*.json --include=*.toml .`
- The license file, terms of service, website and listing must say the same thing.
- Leaving MIT is not retroactive: copies already received under MIT stay under MIT. Check that every contributor agrees or has assigned their rights, and keep the notices of third-party code and content (template scripts from agent-plugins-builder are MIT).

You draft, the user decides: recommend a review by a lawyer for paid or sensitive plugins.

## 3. Manifest and listing

- Remove `repository` when the repository is private: users and reviewers get a 404. `just sync-claude` removes it from the Claude manifest too.
- `homepage`, `websiteURL`, `supportURL`, `privacyPolicyURL`, `termsOfServiceURL`: public pages, never GitHub issues or files of the private repository. Open each one in a signed-out browser.
- READMEs shipped in the plugin: no install command or link that needs access to the private repository.
- `just validate` rejects `UNLICENSED`, requires a license file with `LicenseRef-*`, and warns about a remaining `repository`.

## 4. Distribution (checked 2026-12, re-check before relying on it)

| Channel | Private repository? | Notes |
|---|---|---|
| Claude Code marketplace | Yes | Every user needs read access and working git credentials (SSH key in the agent, or `gh auth login` then `gh auth setup-git`). A `GITHUB_TOKEN` alone does not authenticate background updates. |
| Claude Team/Enterprise | Yes, required: private or internal | An admin syncs the marketplace repository in organization settings; members need no repository access. Keep plugins inside the repository with relative paths. No top-level `bin/`. |
| ChatGPT workspace | Yes | A workspace admin publishes the local plugin to chosen roles. |
| OpenAI public directory | Yes | Submitted as a ZIP (see `publish-to-chatgpt`). No open source requirement found in the guidelines. |
| Claude public directory | For validation and review only | The repository **must be public before the listing goes live**. See below. |
| ZIP | Yes | Release assets of a private repository are private too: host the ZIP on the company site or send it. |

### Claude directory with a private source repository

Create a second, **public** repository holding only the exported plugin, and keep sources, MCP server and evals private:

```sh
git remote add public git@github.com:<owner>/<public-repo>.git
just update-claude-tracked   # then commit
just publish-claude-branch public
```

Warn the user first and get their agreement: this makes the plugin files public (readable, still proprietary), and the pushed branch carries the messages and authors of the commits that touched the export. Submit the `claude/<plugin>` branch of the public repository (see `publish-to-claude`).

## Common mistakes

- Making a repository public only to satisfy a form: check the history for secrets, client data and third-party documents first.
- Publishing a proprietary plugin from a repository whose root `LICENSE` is still MIT.
- Forbidding all copies in the license: directories must be allowed to host, scan and distribute the plugin, and users to install it.

## References

- Claude Code private marketplaces: https://code.claude.com/docs/en/plugins/host-marketplace
- Claude organization sync: https://claude.com/docs/plugins/org-sync
- Claude directory submission: https://claude.com/docs/plugins/submit
- OpenAI, publish to a workspace: https://developers.openai.com/plugins/build/plugins
- SPDX license expressions: https://spdx.github.io/spdx-spec/
