# OpenAI Codex CLI Setup

Connect **OpenAI Codex CLI** (`codex-cli >= 0.174`) to your deployed Qwen4 endpoint without overwriting your default `~/.codex/config.toml`.

## 1. Export Your API Key
Add your `cf-proxy` Bearer key to your shell profile (`~/.zshrc` or `~/.bashrc`):
```bash
export LLM_API_KEY="sk-qwen-<your-key>"
```
Reload your shell (`source ~/.zshrc`).

## 2. Create `~/.codex/qwen.config.toml`
Create (or update) `~/.codex/qwen.config.toml` with the following profile:
```toml
model = "qwen4-35b-a3b"
model_provider = "qwen_modal"
model_reasoning_effort = "high"

[model_providers.qwen_modal]
name = "Qwen4 Modal Serverless"
base_url = "https://<your-worker>.workers.dev/v1"
env_key = "LLM_API_KEY"
wire_api = "responses"
```

### Important Codex + Qwen4 Settings
- **`wire_api = "responses"`**: Modern Codex CLI rejects `"chat"`; `llama-server` supports `/v1/responses` out of the box.
- **`model_reasoning_effort = "high"`**: `"medium"` is rejected by Qwen4's chat template (supported levels are `low`, `high`, `xhigh`).
- **Separate config file**: Keeping this in `~/.codex/qwen.config.toml` preserves your default `~/.codex/config.toml`.

## 3. Launch & Verify
Run a quick non-interactive smoke test (allow ~20–25s if the Modal container is cold-starting):
```bash
codex exec --profile qwen --skip-git-repo-check "Reply with only the word OK."
```

Start an interactive session:
```bash
codex --profile qwen
```
