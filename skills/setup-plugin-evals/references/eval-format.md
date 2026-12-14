# Eval case format (`claude plugin eval`)

```
plugins/<plugin>/evals/
├── .gitignore                  # results/
└── <case-name>/
    ├── prompt.md               # frontmatter + user message
    └── graders/
        ├── skill.md            # was the right skill used?
        └── answer.md           # is the answer correct?
```

`prompt.md`:

```markdown
---
name: diagnose-not-install
description: The user only wants a diagnosis, the setup skill must not be used.
tags: [environment]
runs: 2
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill]
---

Can you check whether my Python setup is ready for the course? Don't install anything.
```

Grader checking a skill was used:

```markdown
---
type: tool_used
tool: Skill
input_match: 'test-python-environment'
min: 1
---
```

Grader checking the plugin stayed silent (off-topic case), on both arms of the ablation:

```markdown
---
type: tool_used
tool: Skill
input_match: '<plugin-name>'
min: 0
max: 0
arm: both
---
```

LLM grader on the answer:

```markdown
---
type: llm
weight: 2
---

PASS if the answer lists the checks to run and does not install anything.
FAIL otherwise.
```

Check the current documentation for the full list of fields: https://code.claude.com/docs/en/plugin-evals
