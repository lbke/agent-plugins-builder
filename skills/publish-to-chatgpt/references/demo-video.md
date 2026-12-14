# Semi-automated demo recording in ChatGPT desktop (design, not yet tested)

ChatGPT desktop does not exist on Linux: record on Windows (or macOS, adapting the tools).

## Principles

- One raw take, pleasant to watch, showing normal use: paste each prompt, visible mouse moves, a 1–2 s pause before sending, 3–5 s after the answer, smooth scrolling.
- One new conversation per test case. Expand the tool call of positive cases (request and result). Negative cases simply show that no tool is called.
- Manual once: sign in, install the plugin in developer mode, connect the MCP server, allow tools, fix the window size (e.g. 1280×800), disable notifications.
- Driving the UI to record a few prompts on your own account is fine; never turn it into an automated client used continuously.

## Proposed tooling

1. `scripts/demo_scenario.py` (stdlib): reads `review.test_cases` of `plugins/<plugin>/plugin.json`, writes `dist/demo/<plugin>/scenario.json` (positives then negatives: `id`, `type`, `description`, `prompt`, `tools_triggered`).
2. A Windows-only uv project (e.g. `tools/demo-recorder/`): `pywinauto` (UI Automation, Unicode typing, mouse moves), `mss` + `numpy` (detect end of answer: screen changes then stays stable N seconds), optional `opencv-python-headless` (template matching when the UIA tree is not enough), `ffmpeg -f gdigrab` for capture. Isolate every ChatGPT UI detail in one driver module (`new_conversation`, `type`, `send`, `wait_answer`, `expand_tool_call`, `confirm_tool_if_asked`): selectors change without notice.
3. Upload: `wrangler r2 object put <bucket>/<plugin>/demo.mp4 --file dist/demo/<plugin>/demo.mp4` to a public bucket, then set `review.demo_recording_url` and run `just sync-claude && just validate`.
4. Optional proof: a FastMCP middleware logs one JSON line per tool call (name, timestamp, no arguments) to check each positive case called its tool before submitting.

Watch the full video before uploading; redo the take if a positive case did not call its tool or a negative case did.

## References

- OpenAI submission: https://developers.openai.com/plugins/deploy/submission
- pywinauto: https://pywinauto.readthedocs.io/
- ffmpeg gdigrab: https://ffmpeg.org/ffmpeg-devices.html#gdigrab
- Cloudflare R2 public buckets: https://developers.cloudflare.com/r2/buckets/public-buckets/
