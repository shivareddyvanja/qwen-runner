# Agent Setup & Operations Guide

This repository deploys `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF` (`IQ3_XXS` + `Q8_0` n-gram table) on Modal serverless GPUs for use with OpenAI Codex CLI.

## Mandatory Rules for AI Agents

### 1. Modal Image & Runtime
- **Use the pre-built CUDA image:** Keep `modal.Image.from_registry("ghcr.io/ggml-org/llama.cpp:server-cuda", add_python="3.11").entrypoint([])` in `modal-runner/serve.py`.
  - **Why `.entrypoint([])` is required:** The upstream image defines `ENTRYPOINT ["/app/llama-server"]`. Without clearing it, Modal's runner passes `python ...` as arguments to `llama-server`, causing `error: invalid argument: python`.
  - **Do not compile `llama.cpp` from source** unless explicitly requested; source builds take 20–40 minutes and can hit linker stub (`libcuda.so.1`) and gRPC heartbeat issues.
- **Memory & Engram Placement:** Keep `memory=32768` (32 GiB RAM) and `-ot per_layer_token_embd=CPU` so the 21.76 GB `Q8_0` n-gram table stays in system RAM while model weights and KV cache fit in 24 GB L4 VRAM.
- **Sampling Defaults:** Keep `--temp 0.6 --top-p 0.95 --top-k 20 --presence-penalty 0.5`. Low temperatures (e.g., `0.2`) without `presence_penalty` cause Qwen4 thinking loops; avoid tight `--reasoning-budget` caps that can hurt accuracy on complex debugging.

### 2. OpenAI Codex CLI Integration
- **Never overwrite `~/.codex/config.toml`:** Create or update `~/.codex/qwen.config.toml` instead, and invoke Codex with `codex --profile qwen`.
- **Required Codex settings for `codex-cli >= 0.174` + Qwen4:**
  - `wire_api = "responses"` (`"chat"` is rejected by modern Codex CLI; `llama-server` supports `/v1/responses`).
  - `model_reasoning_effort = "high"` (`"medium"` is rejected by Qwen4's chat template; supported levels are `low`, `high`, `xhigh`).

### 3. Deployment & Verification Workflow
1. Authenticate Modal: `modal token new`
2. Generate a random key locally and store it in Modal Secrets:
   `modal secret create qwen-api-key LLAMA_API_KEY="sk-qwen-<random>"`
3. Stage weights once to Modal Volume `qwen4-weights`:
   `modal run modal-runner/download_model.py`
4. Deploy serverless endpoint:
   `modal deploy modal-runner/serve.py`
5. **Cold-start handling during verification:** The L4 container takes ~21 seconds to load weights on cold start. A `503` during the first few seconds is normal—wait ~20–25s and retry before treating it as an error.
6. Verify with `codex exec --profile qwen --skip-git-repo-check "Reply with only the word OK."`.

### 4. Security & Cost Guardrails
- **Never commit** `.modal.toml`, `.env`, API keys, or tokens.
- **Explain billing & spend limits upfront:** Before helping a user deploy, explain that Modal requires adding a payment card to unlock **$30/month in free Starter credits**, and instruct them to manually set a **$29.50 Spend Limit** in Modal (*Settings → Usage & Billing*) so they are never charged.
- **Explain manual vs. agent-automated steps:** Clearly tell the user what they must do manually (browser auth for Modal/Cloudflare, creating the Modal Proxy Auth Token for `MODAL_KEY`/`MODAL_SECRET`, setting the $29.50 Spend Limit, and approving network/outside-workspace prompts) vs. what you can automate once authenticated.
- Keep `scaledown_window` short (default `3 * MINUTES`) so idle GPUs scale to zero quickly.
