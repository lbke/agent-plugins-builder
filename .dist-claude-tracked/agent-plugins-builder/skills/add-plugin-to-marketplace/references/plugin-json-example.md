# Annotated `plugin.json` example

```json
{
  "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
  "name": "acme-onboarding",
  "version": "1.0.0",
  "description": "One or two sentences: what the plugin helps users do.",
  "author": { "name": "ACME", "url": "https://www.acme.example" },
  "homepage": "https://www.acme.example/plugins",
  "repository": "https://github.com/acme/agent-plugins",
  "license": "MIT",
  "keywords": ["onboarding", "hr"],
  "extensions": {
    "com.openai": {
      "interface": {
        "displayName": "ACME Onboarding",
        "shortDescription": "Onboard new hires faster",
        "longDescription": "Longer description shown on the listing page.",
        "developerName": "ACME",
        "category": "Productivity",
        "websiteURL": "https://www.acme.example/plugins",
        "supportURL": "https://github.com/acme/agent-plugins/issues",
        "privacyPolicyURL": "https://www.acme.example/privacy",
        "termsOfServiceURL": "https://www.acme.example/terms",
        "defaultPrompt": ["Help me prepare the first day of a new hire."],
        "logo": "./assets/acme_512.png",
        "composerIcon": "./assets/acme_512.png",
        "brandColor": "#222d8f",
        "brandColorDark": "#ffffff"
      },
      "onboardingSkill": "./skills/start-onboarding/SKILL.md"
    }
  }
}
```

Generated Claude manifest (`.claude-plugin/plugin.json`), after `just sync-claude`:

```json
{
  "name": "acme-onboarding",
  "version": "1.0.0",
  "description": "One or two sentences: what the plugin helps users do.",
  "author": { "name": "ACME", "url": "https://www.acme.example" },
  "homepage": "https://www.acme.example/plugins",
  "repository": "https://github.com/acme/agent-plugins",
  "license": "MIT",
  "keywords": ["onboarding", "hr"],
  "displayName": "ACME Onboarding",
  "supportUrl": "https://github.com/acme/agent-plugins/issues",
  "privacyPolicyUrl": "https://www.acme.example/privacy",
  "termsOfServiceUrl": "https://www.acme.example/terms",
  "icon": "./.claude-plugin/icon.png"
}
```

Fields added by hand to the Claude manifest that are not derived (e.g. `documentationUrl`) are kept by the sync.

References:
- Agent Plugins manifest: https://agent-plugins.org/
- Claude manifest reference: https://code.claude.com/docs/en/plugins/manifest-reference
- OpenAI submission fields: https://developers.openai.com/plugins/deploy/submission
