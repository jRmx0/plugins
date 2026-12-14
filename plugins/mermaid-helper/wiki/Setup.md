# Setup

## Prerequisites

[Bun](https://bun.sh) must be on the `PATH` of the Claude Code process: the plugin runs `bun server/adapter.ts` and starts its daemon with Bun. Check in the terminal you start Claude Code from:

```
bun --version
```

If you just installed Bun, restart Claude Code. Apps launched from a desktop icon (for example the Claude desktop app) keep the `PATH` they started with, so restart them too.

## Install

In Claude Code:

```
/plugin marketplace add jRmx0/plugins
/plugin install mermaid-helper@plugins
```

Then check `/mcp`: the `plugin:mermaid-helper:drafts` server should be connected.

## Update

The marketplace follows the `development` branch of `jRmx0/plugins`. A new `version` in `plugin.json` is a new version.

- By hand: `/plugin marketplace update plugins` (CLI: `claude plugin marketplace update plugins`) refreshes the listing only; then update the plugin from the **Installed** tab of `/plugin`, or run `claude plugin update mermaid-helper@plugins`.
- Automatically: run `/plugin`, open the **Marketplaces** tab, select `plugins` and turn auto-update on. It is off by default for third-party marketplaces.

## Try a local change

`claude --plugin-dir <clone>/plugins/mermaid-helper`. It loads for that session only and shows in `claude --plugin-dir <path> plugin list` as `mermaid-helper@inline`. An installed plugin of the same name is skipped while it is loaded.

## Switch off the old loose skills

Earlier versions of these skills were loose `mermaid-viewer` and `mermaid-agentflow` skills (for example uploaded to Claude Desktop). They trigger on the same requests and draw with browser tools. Remove or disable them so only the plugin's skills answer.

## Where drafts live

`~/.mermaid-helper/drafts/<id>/` (the daemon log is `~/.mermaid-helper/daemon.log`). Drafts are deleted only when you ask for it. See [Troubleshooting](Troubleshooting.md#reset-data) and the [API](API.md#storage).
