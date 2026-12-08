# Local Client Setup Layer

This directory contains setup guides for connecting local coding agents and CLI tools to your deployed Qwen4 endpoint.

> Haven't deployed the backend yet? Start with [../modal-runner/README.md](../modal-runner/README.md) and [../cf-proxy/README.md](../cf-proxy/README.md).

## Shared Endpoint Contract

All local tools connect to the same OpenAI-compatible API exposed by `cf-proxy` (or `llama-server` directly):

| Setting | Value |
| :--- | :--- |
| **Base URL** | `https://<your-worker>.workers.dev/v1` |
| **API Key** | Your `API_KEY` secret from `cf-proxy` (recommended env var: `LLM_API_KEY`) |
| **Model ID** | `qwen4-35b-a3b` |
| **Context Window** | `65536` tokens |
| **Supported APIs** | `/v1/chat/completions`, `/v1/responses` |

> **Cold-Start Note:** The Modal L4 container scales to zero after 3 minutes of idle time and takes ~20–25 seconds to load weights on a cold start. If your first request returns `503` or times out, wait ~25 seconds and retry.

## Supported Tools

- [OpenAI Codex CLI](codex.md) — Uses `~/.codex/qwen.config.toml` (`codex --profile qwen`) with `wire_api = "responses"`.
- [OpenCode](opencode.md) — Uses `opencode.json` with `@ai-sdk/openai-compatible`.

## Generic OpenAI-Compatible Tools

Any tool that accepts a custom OpenAI-compatible provider (e.g., Cline, Roo Code, Aider, Continue) can be configured with:
- **Base URL:** `https://<your-worker>.workers.dev/v1`
- **API Key:** `$LLM_API_KEY`
- **Model:** `qwen4-35b-a3b`

## Adding a New Tool Guide

To add a guide for another tool:
1. Create `clients/<tool-name>.md`.
2. Reference the shared values above (`Base URL`, `LLM_API_KEY`, `qwen4-35b-a3b`, `65536` context).
3. Include exact config file paths, any model/template quirks (e.g. reasoning effort or wire API requirements), and a quick verification command.
4. Add a link to the **Supported Tools** list in this file.
