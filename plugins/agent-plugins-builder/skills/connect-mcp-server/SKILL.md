---
name: connect-mcp-server
description: Give a multi-platform plugin tools through a remote MCP server, from creating a FastMCP (Python) server per plugin and deploying it on Vercel, to wiring it in mcp.json and meeting OpenAI requirements (tool annotations, domain verification file, test cases matching tool names). Use when the user adds tools or a connector to a plugin, deploys or debugs its MCP server, or needs an MCP server to publish in the OpenAI directory.
---

# Connect an MCP server to a plugin

Why: the OpenAI directory refuses skills-only plugins, and tools let a plugin compute, score or look things up. Skills should still work without the server (graceful fallback to their `references/`).

## Architecture

- One self-contained server per plugin in `mcp-servers/<plugin>/`, deployed as its own Vercel project (Root Directory = that folder). It imports nothing from the rest of the repository; a little duplication between servers is accepted.
- Python + [FastMCP](https://gofastmcp.com), stateless streamable HTTP. See [the conventions and layout](references/mcp-server-conventions.md).
- The plugin points to the deployed URL in `plugins/<plugin>/mcp.json`; `just sync-claude` derives Claude's `.mcp.json`.

## Steps

1. Create `mcp-servers/<plugin>/` with the layout of the reference (copy an existing server if the repository has one, without its `.venv/`).
2. Write tools with Pydantic input/output types and annotations (`read_only_hint`, `destructive_hint`, `open_world_hint`, required by OpenAI). Tool names in kebab-case, in the plugin's language if wanted.
3. Test: `just mcp-test`, `just mcp-dev <plugin>`, then `just mcp-inspect` (MCP Inspector on http://localhost:8000/mcp).
4. Deploy: ask the user to run `cd mcp-servers/<plugin> && vercel link` once, then `just mcp-deploy <plugin>`, and attach a domain (e.g. `<plugin>-mcp.<company-domain>`). Deploying uses the user's account: let them run the commands.
5. Write `plugins/<plugin>/mcp.json`:

```json
{
  "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
  "mcpServers": {
    "<server-name>": {
      "type": "streamable-http",
      "url": "https://<domain>/mcp",
      "extensions": { "com.openai": { "auth": { "type": "none" } } }
    }
  }
}
```

6. `just sync-claude` (generates `.mcp.json` with `"type": "http"`), `just validate`.
7. For OpenAI: the `tools_triggered` of each positive test case in `plugin.json` (`extensions.com.openai.review.test_cases`) must equal a tool name of `server.py` (`just validate` checks it). Put the value provided by OpenAI in `public/.well-known/openai-apps-challenge` (see `publish-to-chatgpt`).
8. Check that models actually pick the expected tools: `just mcp-dev <plugin>` then `just eval-openai <plugin> --url http://localhost:8000/mcp` (see `setup-plugin-evals`). Tool descriptions drive the choice: write them for tool selection, see below.

## Tool descriptions drive tool selection

Measured on mid-range OpenAI models (2026-12): with several tools, models fall back on the most generic one (usually a full-text search) and ignore specialised tools whose description only says *what* they do.

- Start each description with **when** to call it, in the user's words: "Call when the user describes a project and asks for a verdict", "Call when the user asks what a notion means", "Prefer it to the search to get a complete list of...".
- Never discourage the call ("only call after having analysed...", "ask questions first"): models then answer by themselves and never call the tool. Say instead what to do when information is missing ("estimate each level from the description; ask only if nothing is said").
- A tool with many required parameters is called less: tell the model it fills them itself from the conversation.
- Keep one generic search tool, but make each specialised tool win on the requests it is built for.

## Common mistakes

- Vercel says "No python entrypoint found" and suggests `entrypoint = "mcp-servers.<plugin>.app:app"`: do not add it (the hyphen makes it an invalid module path). Set **Settings → Build and Deployment → Root Directory** to `mcp-servers/<plugin>` instead.
- A build system that prefixes static paths breaks `/.well-known/` discovery: check the file is served at the domain root, as `text/plain`.
- Pointing `mcp.json` to the new URL before the server is deployed.
- Stateful sessions on serverless hosting: use `stateless_http=True`.

## Skills served over MCP

Serving skills directly from an MCP server is an emerging extension of the protocol (https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2640, https://docs.skybridge.tech/guides/skills). Until it is widely supported, keep skills as files in the plugin and the MCP server separate: the skills ZIP stays installable without any server.
