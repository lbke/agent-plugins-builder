---
name: publish-to-chatgpt
description: Prepare and submit a plugin to ChatGPT and the OpenAI plugin directory, or install it locally in the ChatGPT desktop app or Codex, using the Agent Plugins manifest and its extensions.com.openai block (listing interface, review test cases, publication countries, demo video, MCP domain verification). Use when the user targets ChatGPT, Codex or OpenAI, prepares an OpenAI submission, or gets an OpenAI naming or review error.
---

# Publish to ChatGPT / OpenAI

## Local install (no review)

- Open the repository as a trusted local project in the ChatGPT desktop app and restart it: the marketplace in `.agents/plugins/marketplace.json` appears in the plugin directory (https://chatgpt.com/plugins). A plugin with an MCP server needs the desktop app.
- Or install `dist/<plugin>.zip` (from `just zip` or the GitHub release).

## OpenAI directory: requirements

- **An MCP server is required**: since 2026-10, skills-only plugins are refused. See `connect-mcp-server`.
- **Name**: "Use only letters, numbers, underscores, or hyphens, starting with a letter or number". No dots, even though Agent Plugins accepts reverse-domain names.
- Listing fields in `extensions.com.openai.interface`: validated by `just validate` (max 30 characters for `displayName` and `shortDescription`, category enum, HTTPS URLs).
- **Icons**: `logo` and `composerIcon` are both required, square, 48 to 4096 px, 5 MiB max. The same file can be used for both.
- `extensions.com.openai.onboardingSkill`: the entry-point skill.
- `extensions.com.openai.publication`: `countries` (ISO codes) and `release_notes`.
- `extensions.com.openai.review`:
  - exactly 5 positive and 3 negative test cases;
  - `test_cases.positive`: `description`, `prompt`, `tools_triggered` (exact MCP tool name), `expected_behavior`;
  - `test_cases.negative`: `description`, `prompt` (no tool must be called);
  - `demo_recording_url`: public URL of the demo video.
- Domain verification: OpenAI gives a value to serve at `https://<mcp-domain>/.well-known/openai-apps-challenge` (a text file without extension). A new submission can show a new value: compare it with the served file. If another plugin already uses that URL, use a distinct hostname rather than replacing its value.
- Remote server authentication declared in `mcp.json` (`auth.type`: `none`, `mixed` or `oauth`). API keys and fixed tokens are not supported.
- Tool annotations: all three hints on every tool. The guidelines say justifications are no longer required, the submission-errors page still lists them (2026-12): follow what the portal asks.
- **Private repository or proprietary plugin**: accepted, see `manage-private-plugins`.

See [an annotated review block](references/openai-review-example.md).

## Test cases that pass on camera

The reviewer (and the demo video) plays each test case in ChatGPT: a positive case that does not call its `tools_triggered` tool, or a negative case that calls a tool, ruins the take. Design them as soon as the MCP server exists, not at submission time:

- Pick each positive prompt so that its tool is the obvious choice; negatives are outside the plugin's domain (details in the annotated block).
- `just validate` checks the counts (5 positive, 3 negative) and that each `tools_triggered` exists in `mcp-servers/<plugin>/`.
- `just eval-openai <plugin>` replays the cases against the real MCP server with mid-range and cheap OpenAI models through OpenRouter (`OPENROUTER_API_KEY`, a few cents, tell the user before running it). Every run must pass; otherwise improve the tool descriptions (see `connect-mcp-server`) or the prompts, and rerun. See `setup-plugin-evals`.

## Demo video

Only once `just eval-openai <plugin>` passes, record the plugin in the ChatGPT desktop app, playing every positive and negative test case, with tool calls expanded. One raw take is enough: no editing, titles or subtitles are required as far as we know (check the submission doc). Host it on any public static host, e.g. a Cloudflare Worker with static assets (25 MiB max per file, checked 2026-12) or, for larger files, a Cloudflare R2 public bucket. Either keeps large files out of Git and out of the MCP server bundle. Domain does not need to be the company's. A semi-automated recording design is in [demo-video.md](references/demo-video.md).

## Submit

1. Go through the pre-submission check below, then `just sync-claude && just validate`, `just zip`.
2. Upload on https://platform.openai.com/plugins ("upload" button).
3. Follow https://developers.openai.com/plugins/deploy/submission and the guidelines https://developers.openai.com/plugins/plugin-guidelines.

If the portal reports an error code, look it up in https://developers.openai.com/plugins/deploy/submission-errors.

### Pre-submission check

- [ ] `just validate` passes **without warnings**; `just mcp-test` and `just eval-openai <plugin>` pass.
- [ ] Every URL of the listing answers 200 when signed out, and the deployed MCP server exposes the current tools, annotations and data statements.
- [ ] The website, terms, privacy policy and `license` do not contradict each other.
- [ ] The video at `demo_recording_url` plays the **current** test cases, prompt by prompt (see [how to check it](references/demo-video.md)). A video that merely loads proves nothing.
- [ ] `release_notes` describe this version, and `version` differs from the published one.

Redo the video whenever test cases or server tools change (rerun `just eval-openai <plugin>` first).
