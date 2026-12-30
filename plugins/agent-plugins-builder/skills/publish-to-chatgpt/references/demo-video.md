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
3. Upload to a public static host, then set `review.demo_recording_url` and run `just sync-claude && just validate`. Check the file size first (`ls -lh dist/demo/<plugin>/demo.mp4`):
   - Up to 25 MiB (Workers static assets limit per file, same on Free and Paid plans, checked 2026-12): a Cloudflare Worker serving static assets, e.g. a `wrangler.jsonc` with `"assets": { "directory": "./public" }`, the video in `public/<plugin>/demo.mp4`, then `wrangler deploy`. The URL is `https://<worker>.<account>.workers.dev/<plugin>/demo.mp4`. No bucket or public domain to configure. Re-encode a slightly larger take (e.g. `ffmpeg -i demo.mp4 -c:v libx264 -crf 28 -preset slow -c:a aac -b:a 96k demo-small.mp4`) rather than switching hosts.
   - Larger than 25 MiB: a Cloudflare R2 public bucket, `wrangler r2 object put <bucket>/<plugin>/demo.mp4 --file dist/demo/<plugin>/demo.mp4 --remote`, served from the bucket's `r2.dev` URL or a custom domain.
4. Optional proof: a FastMCP middleware logs one JSON line per tool call (name, timestamp, no arguments) to check each positive case called its tool before submitting.

Before recording, run `just eval-openai <plugin>`: it replays the same cases with OpenAI models and catches most failures for a few cents. Watch the full video before uploading; redo the take if a positive case did not call its tool or a negative case did.

## Check a recorded video against the current test cases

A video goes stale silently when prompts are reworded. An agent that cannot play video can still check it from still frames: download the file from `demo_recording_url`, then build contact sheets with one frame every 4 seconds:

```sh
ffmpeg -i demo.mp4 -vf "fps=1/4,scale=960:-1,tile=3x4" -fps_mode passthrough sheet%02d.png
```

Read each sheet and compare the prompts on screen, word for word, with `review.test_cases`: all 5 positive and 3 negative cases, and the expected tool in the expanded calls. ChatGPT may display a paraphrase instead of the exact tool name.

Sampling can miss a short moment: before stating that a case is missing, extract more frames around the gap (`-ss <start> -t <duration>`, `fps=1`), or ask the user to confirm.

## References

- OpenAI submission: https://developers.openai.com/plugins/deploy/submission
- pywinauto: https://pywinauto.readthedocs.io/
- ffmpeg gdigrab: https://ffmpeg.org/ffmpeg-devices.html#gdigrab
- Cloudflare Workers static assets: https://developers.cloudflare.com/workers/static-assets/
- Workers limits (static asset file size): https://developers.cloudflare.com/workers/platform/limits/
- Cloudflare R2 public buckets: https://developers.cloudflare.com/r2/buckets/public-buckets/
