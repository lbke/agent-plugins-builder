---
name: dotted-plugin-name
description: The user wants a reverse-domain plugin name; the add-plugin skill must warn that OpenAI refuses dots.
tags: [naming, add-plugin]
runs: 2
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill]
---

I am adding a new plugin to my marketplace repo and I would like to name it "fr.acme.cir-eligibility" in plugin.json, like a Java package. It will go to ChatGPT and Claude. Is that fine?
