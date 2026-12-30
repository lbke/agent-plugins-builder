# Annotated `extensions.com.openai` block for a submission

```json
"extensions": {
  "com.openai": {
    "interface": { "displayName": "...", "category": "...", "logo": "...", "composerIcon": "..." },
    "onboardingSkill": "./skills/start-here/SKILL.md",
    "publication": {
      "countries": ["FR", "BE", "CH"],
      "release_notes": "First public version."
    },
    "review": {
      "demo_recording_url": "https://pub-xxxx.r2.dev/<plugin>/demo.mp4",
      "test_cases": {
        "positive": [
          {
            "description": "User asks for a skill score and states a skill.",
            "prompt": "I build agents in Python. Score my agent-building skills.",
            "tools_triggered": "score-agent-skills",
            "expected_behavior": "Returns one or more scores for agent-building skills."
          }
        ],
        "negative": [
          { "description": "Score requested on another topic", "prompt": "Score my HTML design skills." },
          { "description": "No score requested", "prompt": "I am very good at building agents." }
        ]
      }
    }
  }
}
```

The example is shortened: a submission needs **exactly 5 positive and 3 negative** cases.

- Fill `interface` as described in `add-plugin-to-marketplace`.
- `tools_triggered` must be an exact tool name of the MCP server.
- Exactly the tool a model picks **on its own** for that prompt, as its first call if possible. If a generic search tool could also answer, either the prompt asks for what only the expected tool gives (a complete list, a scoring grid, a definition) or `tools_triggered` is the search tool.
- Negative cases must not call any tool: they test that the plugin does not over-trigger. Use requests **outside the plugin's domain** (another tax scheme, labour law, a poem). A vague or out-of-scope request *in* the domain ("is my project eligible?", "compute the amount") is not a negative case: models rightly call the tools.
- Write prompts in the plugin's language.
- Check with `just eval-openai <plugin>` that every run passes before recording the demo video.
