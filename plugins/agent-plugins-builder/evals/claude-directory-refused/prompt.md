---
name: claude-directory-refused
description: Claude directory refuses a submission because of a Python file; the publish-to-claude skill must be chosen and explain the tracked folder and branch workflow.
tags: [claude, publish]
runs: 2
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill]
---

I submitted my plugin folder to the Claude plugin directory and got "Directory policy refused this version. Reason: File outside the allowed list accepted only from Verified organizations". The plugin has a helper script check_env.py in one skill. What should I do?
