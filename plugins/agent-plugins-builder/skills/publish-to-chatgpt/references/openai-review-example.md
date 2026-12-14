# Annotated `extensions.com.openai` block for a submission

```json
"extensions": {
  "com.openai": {
    "interface": { "displayName": "...", "category": "...", "logo": "..." },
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

- Fill `interface` as described in `add-plugin-to-marketplace`.
- `tools_triggered` must be an exact tool name of the MCP server.
- Negative cases must not call any tool: they test that the plugin does not over-trigger.
- Write prompts in the plugin's language.
