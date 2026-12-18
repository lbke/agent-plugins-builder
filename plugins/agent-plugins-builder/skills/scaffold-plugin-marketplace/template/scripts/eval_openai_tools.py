#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Replay the OpenAI review test cases of a plugin against its real MCP server with OpenAI models (via OpenRouter).

Reads `extensions.com.openai.review.test_cases` of `plugins/<plugin>/plugin.json`, connects to the MCP server
(streamable HTTP), shows its tools and instructions to each model (plus a decoy `web_search` tool, as in
ChatGPT), runs the tool calls for real and checks:
- positive case: the `tools_triggered` tool is called (and whether it is called first);
- negative case: no MCP tool is called.

Run it before recording the ChatGPT demo video: a case that fails here usually fails on camera too.
Costs a few cents per run (OpenRouter credits). Needs OPENROUTER_API_KEY. Exit code 1 if any run fails.

Part of the agent-plugins-builder template (https://github.com/lbke/agent-plugins-builder).
Self-contained: stdlib only.
"""

import argparse
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# Mid-range and cheap OpenAI models on OpenRouter (checked 2026-12): ChatGPT users are not all on the flagship.
DEFAULT_MODELS = ["openai/gpt-6.2-sol", "openai/gpt-6.1-terra", "openai/gpt-6-luna"]
DECOY = {
    "type": "function",
    "function": {
        "name": "web_search",
        "description": "Search the web for up-to-date information.",
        "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
    },
}
SYSTEM = (
    "You are ChatGPT. The user has connected the app \"{name}\". "
    "Use its tools when they are relevant to the request.\n\nApp instructions:\n{instructions}"
)
MCP_PROTOCOL = "2025-06-18"


def post_json(url: str, payload: dict, headers: dict, timeout: int = 180) -> tuple[dict, dict]:
    request = urllib.request.Request(url, data=json.dumps(payload).encode(), method="POST",
                                     headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = response.read().decode("utf-8")
        response_headers = {k.lower(): v for k, v in response.headers.items()}
    if not body.strip():
        return {}, response_headers
    if "text/event-stream" in response_headers.get("content-type", ""):
        messages = [json.loads(line[5:]) for line in body.splitlines() if line.startswith("data:") and line[5:].strip()]
        replies = [m for m in messages if m.get("id") == payload.get("id")]
        return (replies or messages or [{}])[-1], response_headers
    return json.loads(body), response_headers


class McpClient:
    """Minimal MCP client over streamable HTTP (JSON or SSE responses, optional session id)."""

    def __init__(self, url: str):
        self.url, self.session, self.next_id, self.lock = url, None, 0, threading.Lock()
        result = self.request("initialize", {"protocolVersion": MCP_PROTOCOL, "capabilities": {},
                                             "clientInfo": {"name": "eval-openai-tools", "version": "1.0"}})
        self.instructions = result.get("instructions") or ""
        self.server_name = (result.get("serverInfo") or {}).get("name", "")
        self.notify("notifications/initialized")

    def _headers(self) -> dict:
        headers = {"Accept": "application/json, text/event-stream", "MCP-Protocol-Version": MCP_PROTOCOL}
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        return headers

    def notify(self, method: str) -> None:
        try:
            post_json(self.url, {"jsonrpc": "2.0", "method": method}, self._headers())
        except urllib.error.HTTPError:
            pass  # some stateless servers answer 202/4xx to notifications

    def request(self, method: str, params: dict) -> dict:
        with self.lock:
            self.next_id += 1
            request_id = self.next_id
        reply, headers = post_json(self.url, {"jsonrpc": "2.0", "id": request_id, "method": method, "params": params},
                                   self._headers())
        if method == "initialize" and headers.get("mcp-session-id"):
            self.session = headers["mcp-session-id"]
        if "error" in reply:
            raise RuntimeError(reply["error"].get("message", str(reply["error"])))
        return reply.get("result", {})

    def list_tools(self) -> list[dict]:
        tools, cursor = [], None
        while True:
            result = self.request("tools/list", {"cursor": cursor} if cursor else {})
            tools += result.get("tools", [])
            cursor = result.get("nextCursor")
            if not cursor:
                return tools

    def call_tool(self, name: str, arguments: dict) -> str:
        try:
            result = self.request("tools/call", {"name": name, "arguments": arguments})
        except Exception as exc:  # returned to the model, as ChatGPT would
            return f"Error: {exc}"
        text = "\n".join(block.get("text", "") for block in result.get("content", []) if block.get("type") == "text")
        return ("Error: " if result.get("isError") else "") + text


def chat(base_url: str, api_key: str, payload: dict) -> dict:
    """Chat completion with retries on 402 (in-flight credits), 429 and 5xx."""
    for attempt in range(6):
        try:
            reply, _ = post_json(f"{base_url}/chat/completions", payload, {"Authorization": f"Bearer {api_key}"})
            if "choices" in reply:
                return reply["choices"][0]["message"]
            error = RuntimeError(str(reply.get("error", reply))[:300])
        except urllib.error.HTTPError as exc:
            error = RuntimeError(f"HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:300]}")
            if exc.code not in (402, 429) and exc.code < 500:
                raise error from exc
        if attempt == 5:
            raise error
        time.sleep(5 * (attempt + 1))
    raise RuntimeError("unreachable")


def play(args, mcp: McpClient, tools: list[dict], system: str, model: str, case: dict) -> dict:
    messages = [{"role": "system", "content": system}, {"role": "user", "content": case["prompt"]}]
    calls = []
    for _ in range(args.max_turns):
        message = chat(args.base_url, args.api_key, {"model": model, "messages": messages, "tools": tools})
        if not message.get("tool_calls"):
            return {"calls": calls, "answer": message.get("content") or ""}
        messages.append({k: v for k, v in message.items()
                         if v is not None and k in ("role", "content", "tool_calls", "reasoning_details")})
        for tool_call in message["tool_calls"]:
            name = tool_call["function"]["name"]
            try:
                arguments = json.loads(tool_call["function"].get("arguments") or "{}")
            except json.JSONDecodeError:
                arguments = {}
            calls.append({"tool": name, "arguments": arguments})
            content = "No results." if name == "web_search" else mcp.call_tool(name, arguments)[:args.max_result_chars]
            messages.append({"role": "tool", "tool_call_id": tool_call["id"], "content": content})
    return {"calls": calls, "answer": "(max turns reached)"}


def grade(case: dict, calls: list[dict]) -> dict:
    mcp_calls = [c["tool"] for c in calls if c["tool"] != "web_search"]
    if case["type"] == "negative":
        return {"ok": not mcp_calls, "first": not mcp_calls}
    expected = case.get("tools_triggered")
    return {"ok": expected in mcp_calls, "first": bool(mcp_calls) and mcp_calls[0] == expected}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--plugin-path", type=Path, required=True, help="Plugin folder (with plugin.json).")
    parser.add_argument("--url", help="MCP server URL (default: first server of the plugin's mcp.json). "
                                      "Use http://localhost:8000/mcp with `just mcp-dev <plugin>` to test local changes.")
    parser.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    parser.add_argument("--runs", type=int, default=2, help="Runs per case and model.")
    parser.add_argument("--max-turns", type=int, default=3)
    parser.add_argument("--max-result-chars", type=int, default=3000, help="Tool results are truncated (cost).")
    parser.add_argument("--parallel", type=int, default=2, help="Concurrent conversations (OpenRouter credits).")
    parser.add_argument("--cases", nargs="*", help="Case ids to play, e.g. P1 N2.")
    parser.add_argument("--no-decoy", action="store_true", help="Do not add the web_search decoy tool.")
    parser.add_argument("--base-url", default="https://openrouter.ai/api/v1")
    parser.add_argument("--api-key-env", default="OPENROUTER_API_KEY")
    parser.add_argument("--output", type=Path, help="JSON details (default: dist/evals/<plugin>/openai-tools.json).")
    args = parser.parse_args()

    args.api_key = os.environ.get(args.api_key_env)
    if not args.api_key:
        raise SystemExit(f"Set {args.api_key_env}.")
    plugin_dir = args.plugin_path.resolve()
    manifest = json.loads((plugin_dir / "plugin.json").read_text(encoding="utf-8"))
    openai = (manifest.get("extensions") or {}).get("com.openai") or {}
    test_cases = (openai.get("review") or {}).get("test_cases") or {}
    cases = [{**c, "type": "positive", "id": f"P{i}"} for i, c in enumerate(test_cases.get("positive", []), 1)]
    cases += [{**c, "type": "negative", "id": f"N{i}"} for i, c in enumerate(test_cases.get("negative", []), 1)]
    cases = [c for c in cases if not args.cases or c["id"] in args.cases]
    if not cases:
        raise SystemExit("No review test cases in plugin.json (extensions.com.openai.review.test_cases).")

    url = args.url
    if not url:
        mcp_json = plugin_dir / "mcp.json"
        if not mcp_json.exists():
            raise SystemExit(f"No {mcp_json}: this plugin has no MCP server (see `connect-mcp-server`), or pass --url.")
        servers = json.loads(mcp_json.read_text(encoding="utf-8")).get("mcpServers", {})
        url = next((s["url"] for s in servers.values() if s.get("url")), None)
        if not url:
            raise SystemExit("No MCP server URL: pass --url.")
    mcp = McpClient(url)
    mcp_tools = mcp.list_tools()
    names = {t["name"] for t in mcp_tools}
    for case in cases:
        if case["type"] == "positive" and case.get("tools_triggered") not in names:
            print(f"WARNING {case['id']}: tools_triggered {case.get('tools_triggered')!r} is not a tool of {url}")
    tools = [{"type": "function", "function": {"name": t["name"], "description": t.get("description", ""),
                                               "parameters": t.get("inputSchema") or {"type": "object"}}}
             for t in mcp_tools] + ([] if args.no_decoy else [DECOY])
    display_name = (openai.get("interface") or {}).get("displayName") or manifest.get("name") or mcp.server_name
    system = SYSTEM.format(name=display_name, instructions=mcp.instructions)

    def task(job):
        model, case, run = job
        try:
            result = play(args, mcp, tools, system, model, case)
        except Exception as exc:
            result = {"calls": [], "answer": "", "error": str(exc)}
        graded = grade(case, result["calls"]) if "error" not in result else {"ok": False, "first": False}
        return {"model": model, "case": case["id"], "run": run, **result, **graded}

    jobs = [(m, c, r) for m in args.models for c in cases for r in range(args.runs)]
    print(f"{len(jobs)} conversations on {url} ({len(mcp_tools)} tools)...")
    with ThreadPoolExecutor(args.parallel) as pool:
        results = list(pool.map(task, jobs))

    output = args.output or Path("dist/evals") / plugin_dir.name / "openai-tools.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    for model in args.models:
        print(f"\n## {model}\n{'case':5}{'expected':30}{'ok':>6}{'first':>7}  tools called (all runs)")
        for case in cases:
            runs = [r for r in results if r["model"] == model and r["case"] == case["id"]]
            called = Counter(c["tool"] for r in runs for c in r["calls"])
            errors = [r["error"][:120] for r in runs if r.get("error")]
            print(f"{case['id']:5}{case.get('tools_triggered', '(none)'):30}"
                  f"{sum(r['ok'] for r in runs):>3}/{len(runs):<2}{sum(r['first'] for r in runs):>4}/{len(runs):<2} "
                  f"{dict(called.most_common())}" + (f"  errors: {errors}" if errors else ""))
    failed = sum(not r["ok"] for r in results)
    print(f"\n{len(results) - failed}/{len(results)} runs passed. Details: {output}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
