---
name: setup-plugin-evals
description: Set up and run trigger evaluations (evals) for a plugin, with `claude plugin eval` for skills (right skill chosen, close skills told apart, related skills combined, off-topic requests ignored) and with `just eval-openai` for MCP tools (OpenAI review test cases replayed with OpenAI models through OpenRouter). Use when the user wants to test skills or tools, compare with and without the plugin, add eval cases, or prepare the ChatGPT review and demo video.
---

# Set up plugin evals

We use the Claude plugin eval format (`claude plugin eval`) even for plugins published elsewhere: it evaluates the plugin as a whole, runs with and without it, and is easy to automate. Do **not** use the `evals.json` format of the skill creator: it targets one skill, not a plugin.

## Where evals live

- `plugins/<plugin>/evals/<case-name>/prompt.md` + `graders/*.md`, next to the plugin, because `claude plugin eval` reads them from the plugin folder.
- `evals/` is **development-only**: `package_plugin.py` and `export_claude_plugin.py` exclude it from ZIPs and `.dist-claude-tracked/`.
- Add `results/` to `plugins/<plugin>/evals/.gitignore`.

## What to cover

For each skill, at least one realistic case. Then, across skills:

- **Subtle choice**: the right skill is picked when two are close (e.g. *diagnose* an environment vs *set up* an environment).
- **Combination**: related skills are used together (e.g. check prerequisites and the environment).
- **Off-topic**: an unrelated request does not trigger the plugin (`max: 0`).
- Domain guarantees: no invented facts, mandatory disclaimers, etc.

Skills are not Claude-specific: evaluate the skill choice and the answer, not Claude-only tools.

## Writing cases

See [the case format](references/eval-format.md). Rules:

- Each run starts in an empty workspace: put every input document inside `prompt.md`.
- Never copy an eval case into a skill as an example: it would make the eval meaningless.
- Write the prompts in the plugin's language, as a real user would.

## Run

```sh
claude plugin eval init          # optional, to see the generated skeleton
just eval <plugin>               # with and without the plugin, results not published
```

Read the report, fix descriptions first (they drive the choice), then the skill bodies.

## MCP tool evals with OpenAI models (plugins with an MCP server)

`claude plugin eval` tests skills with Claude. The OpenAI review instead plays the `extensions.com.openai.review.test_cases` of `plugin.json` in ChatGPT and checks the MCP tools called; failures show up in the demo video. Set this up when the plugin gets an MCP server:

1. Write the test cases (see `publish-to-chatgpt`): 5 positive cases, each with the tool a model picks on its own; up to 3 negative cases outside the domain.
2. `just validate` (static checks), then `just eval-openai <plugin>`: replays every case against the deployed server (or `--url http://localhost:8000/mcp` with `just mcp-dev <plugin>`), with mid-range and cheap OpenAI models through OpenRouter, the server instructions and a decoy `web_search` tool, as in ChatGPT. It needs `OPENROUTER_API_KEY` and costs a few cents: tell the user before running it.
3. Read the table: `ok` = expected tool called at some point (positive) or no MCP tool called (negative), `first` = expected tool called first. Details in `dist/evals/<plugin>/openai-tools.json` (tool arguments and answers).
4. Fix until every run passes on every model: tool descriptions first (see `connect-mcp-server`), then the prompts. Rerun after any change of test cases or tool descriptions.

Typical failures: every model uses the generic search tool instead of the expected one; a tool whose description says "only call after..." is never called; a negative case that is in the domain triggers the tools.

## References

- Claude plugin evals: https://code.claude.com/docs/en/plugin-evals
- Skill evals with the skill creator (for inspiration): https://code.claude.com/docs/en/skills#run-evals-with-skill-creator
- GitHub Action for skill evals (skills, not plugins): https://github.com/marketplace/actions/skill-eval
- OpenRouter models and API: https://openrouter.ai/docs
