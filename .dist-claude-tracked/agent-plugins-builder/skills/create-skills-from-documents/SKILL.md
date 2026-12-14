---
name: create-skills-from-documents
description: Turn source material (training slides, practical guides, internal procedures, regulatory guides, PDFs) into a set of small, operational skills for a published plugin. Use when the user wants to build or extend a plugin from existing documents, or asks how to split a long document into skills.
---

# Create skills from documents

Source documents go in a non-shipped folder such as `data/` (add it to `.gitignore` if they are confidential or heavy).

## Steps

1. If the source is a Markdown slide deck, split it to read slides one by one: `just split-slides data/<deck>.md` (writes `data/<deck>/01.md`, `02.md`...). For PDFs, extract the text first, keeping page numbers if the skills must cite pages.
2. Read the whole material in order; note each section's topic, its dependencies, and the question a user would ask about it.
3. Group sections that serve the same operational goal. Create **one skill per autonomous use case**, not one skill that summarises the whole document.
4. Before concluding, account for every section: either turned into (part of) a skill, or identified as a title, transition or content without actionable procedure.
5. Write each skill with `write-plugin-skills`, in the language of the plugin's audience. Each skill answers: when to use it, prerequisites, steps, how to verify, common mistakes.
6. Correct factual or technical errors of the source rather than reproducing them; never invent a step, a figure, a validation or a guarantee. If the domain requires it, cite the source (document and page) for each claim.
7. Do not present changing information (versions, free tiers, prices, interfaces) as permanent: tell the user to check the current official documentation, and keep the links in `references/`.
8. Leave out purely organisational content (dates, schedules, contacts, internal rules, logistics). Keep reusable actions, diagnostics, validations and setup steps.
9. Prerequisite sections make good onboarding skills: one to *check* readiness, one to *diagnose* an environment, one to *set it up*, rather than one summary.
10. Add evals for the new skills with `setup-plugin-evals`, especially for skills whose scopes are close.

## Example

A practical guide for a programming course says "set up Python before the course", lists tools and Python basics, and gives the schedule. It became four skills:

- start with Python for the course (install and first checks);
- validate the course prerequisites (with the official course page kept in `references/`);
- test the Python environment (diagnose only, install nothing);
- prepare the development environment (install what is missing, used together with the test skill).

The schedule and contacts were dropped.
