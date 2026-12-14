---
name: write-plugin-skills
description: Write, review or reorganise the skills of a plugin that is published to several AI platforms, following the Agent Skills format and multi-plugin conventions (small targeted skills, trigger-ready descriptions, references folder, cross-skill mentions, audience language). Use when the user creates, renames, splits or improves a published skill, or asks why a skill does not trigger.
---

# Write plugin skills

For drafting a **single** skill interactively, the user's platform may provide a skill creator (Anthropic's `skill-creator` in Claude and Claude Code, the skill creator built into ChatGPT/Codex). This skill adds the conventions needed when skills live in a multi-plugin, multi-platform repository.

## Published vs internal skills

- Published skills: `plugins/<plugin>/skills/<skill-name>/SKILL.md`. They are shipped to users.
- Internal skills that help develop the repository (create skills, maintain scripts, record a demo...): `.agents/skills/<skill-name>/SKILL.md`. Never shipped. Cursor and GitHub Copilot read this folder.
- Rule of thumb: if the end user would never ask for it, it is internal.

## Structure

```
skills/<skill-name>/
├── SKILL.md            # frontmatter + instructions
├── references/         # links, long reference material, examples
└── scripts/            # optional helper scripts
```

- `name`: kebab-case, identical to the folder name.
- `description`: `[what it does] + [when to use it] + [key capabilities]`, with the words users actually say. It is the only part the model sees before choosing the skill. See [good descriptions](references/descriptions.md).
- Write in the language of the plugin's audience and name the user consistently (decide once in `AGENTS.md`).

## Content

- One skill = one concrete use case. Prefer several small skills that the model combines over one summary skill.
- Each skill answers: when to use it, prerequisites, steps, how to verify the result, common mistakes.
- Keep every useful link in a `references/` file and point to it from `SKILL.md`, rather than scattering URLs.
- Cite current official documentation; never present prices, free tiers or UI details as permanent.
- Mention other skills of the **same plugin** in backticks: `other-skill`. A plugin is installed alone: never rely on a skill of another plugin. `just validate` (skills graph) flags unknown names, cross-plugin references and missing backticks; `just skills-graph` draws the graph.
- Helper scripts: only for a check tightly tied to the use case, stdlib only, documented, never printing or sending secrets. The Claude directory strips scripts, so `SKILL.md` must still work without them (give the manual equivalent).
- Never reuse an eval case as an example inside a skill (it would make evals meaningless).

## After a change

- Renamed, moved, or scope changed: search the repository for the skill name and fix every mention (README, other skills, `plugin.json` `onboardingSkill`, evals).
- Added or removed: update the README.
- Run `just validate`, and `just eval <plugin>` if evals exist (`setup-plugin-evals`).
