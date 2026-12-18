# MCP server conventions (FastMCP on Vercel)

```
mcp-servers/<plugin>/
├── pyproject.toml     # dependencies (uv); [tool.vercel] entrypoint = "app:app"
├── uv.lock
├── .python-version    # e.g. 3.12 (Vercel default)
├── .vercelignore
├── vercel.json        # Content-Type text/plain for /.well-known/*
├── public/.well-known/openai-apps-challenge   # value given by OpenAI, no extension
├── app.py             # ASGI entry point: app = mcp.http_app(stateless_http=True, json_response=True)
├── server.py          # FastMCP instance: tools, resources, HTTP routes
├── <domain>.py        # data and business logic, no MCP dependency
└── tests/
```

- Tool names identical to `tools_triggered` in the plugin's review test cases.
- Tool descriptions start with when to call the tool (see "Tool descriptions drive tool selection" in the skill).
- Every tool declares `read_only_hint`, `destructive_hint`, `open_world_hint`.
- Typed inputs and outputs with Pydantic: FastMCP derives `inputSchema`, `outputSchema` and `structuredContent`.
- Stateless HTTP (`stateless_http=True`, `json_response=True`): each serverless invocation is independent.
- Vercel serves `public/` at the domain root; `vercel.json` forces `text/plain` for `/.well-known/*`. Add a FastMCP custom route serving the same file, so it also works outside Vercel (local uvicorn, Docker).
- When skill content is duplicated in a server module (e.g. a list of criteria), the module names the source file to keep in sync.
- Large data: build it offline into a compressed artifact committed in the server folder (e.g. a gzipped SQLite file), never edited by hand.

`vercel.json` example:

```json
{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "headers": [
    {
      "source": "/.well-known/(.*)",
      "headers": [{ "key": "Content-Type", "value": "text/plain; charset=utf-8" }]
    }
  ]
}
```

## References

- FastMCP HTTP deployment: https://gofastmcp.com/deployment/http
- FastMCP tools: https://gofastmcp.com/servers/tools
- Vercel Python runtime: https://vercel.com/docs/functions/runtimes/python
- OpenAI MCP requirements: https://developers.openai.com/plugins/plugin-guidelines#mcp-requirements
- Agent Plugins MCP: https://agent-plugins.org/plugin-authors/mcp-servers, https://agent-plugins.org/client-implementers/mcp-runtime
- MCP Inspector: https://github.com/modelcontextprotocol/inspector
