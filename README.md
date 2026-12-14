# Agent Plugins Builder

Design, build and publish multi-plugin marketplaces that work in Claude, Claude Code, ChatGPT/Codex, GitHub Copilot and other Agent Plugins clients, from one source of truth.

Start with the `get-started-with-agent-plugins` skill. It explains the architecture and routes to the right skill: scaffold a repository, add a plugin, write skills, create skills from documents, set up evals, connect an MCP server, publish to Claude, ChatGPT or other clients, release versions, audit security.

The scaffold skill copies a template of dependency-free Python scripts and a `justfile`. Plugin versions without scripts (Claude directory, Claude ZIP) download that template from https://github.com/lbke/agent-plugins-builder at a release tag.

## Install

In Claude Code: `/plugin install agent-plugins-builder --marketplace lbke/agent-plugins-builder`. For Claude apps, ChatGPT and other clients, see https://github.com/lbke/agent-plugins-builder#installation.

## Data

No connector, no MCP server, no data storage. The scaffold skill may download files from GitHub. Your messages are processed by your AI assistant under the terms of your account.

Source, issues and documentation: https://github.com/lbke/agent-plugins-builder (MIT license, by LBKE).
