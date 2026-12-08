# OpenCode Setup

Connect **OpenCode** to your deployed Qwen4 endpoint using its built-in `@ai-sdk/openai-compatible` provider.

## 1. Provide Your API Key
Either export `LLM_API_KEY` in your shell profile (`~/.zshrc` or `~/.bashrc`):
```bash
export LLM_API_KEY="sk-qwen-<your-key>"
```
*(Alternatively, you can run `opencode auth login`, choose **Other**, enter `qwen_modal` as the provider ID, and omit `apiKey` from `options` below.)*

## 2. Configure `opencode.json`
Add the `qwen_modal` provider to your global `~/.config/opencode/opencode.json` (or a project-local `opencode.json`):
```json
{
  "$schema": "https://opencode.ai/config.json",
  "provider": {
    "qwen_modal": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "Qwen4 Modal Serverless",
      "options": {
        "baseURL": "https://<your-worker>.workers.dev/v1",
        "apiKey": "{env:LLM_API_KEY}"
      },
      "models": {
        "qwen4-35b-a3b": {
          "name": "Qwen4 35B-A3B (Modal)",
          "limit": {
            "context": 65536,
            "output": 16384
          }
        }
      }
    }
  },
  "model": "qwen_modal/qwen4-35b-a3b"
}
```

## 3. Launch & Verify
Start OpenCode in your project directory:
```bash
opencode
```
Inside the TUI, run `/models` to confirm `qwen_modal/qwen4-35b-a3b` is active, then send a test prompt (allow ~20–25s on the first request if the Modal container is cold-starting).
