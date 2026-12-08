# Qwen4-35B-A3B Serverless Runner

On-demand serverless coding LLM backend running `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF` (`IQ3_XXS` + `Q8_0` n-gram table) on Modal's NVIDIA **L4 (24 GB VRAM, 32 GB RAM)** with 3-minute idle scale-to-zero and an OpenAI-compatible Bearer-authenticated proxy.

The repository is split into two independent layers:

## 1. Deployment Layer
Host the model and expose an OpenAI-compatible `/v1` endpoint:
- **Compute Backend ([modal-runner/](modal-runner/README.md)):** Stages weights to a Modal Volume (`download_model.py`) and serves `llama-server` on an L4 GPU (`serve.py`).
- **Auth Proxy ([cf-proxy/](cf-proxy/README.md)):** Cloudflare Worker that translates standard `Authorization: Bearer <API_KEY>` headers into Modal Proxy Auth (`Modal-Key` / `Modal-Secret`).

## 2. Local Setup Layer
Connect your preferred local coding agent or CLI tool to the deployed endpoint:
- **[Client Overview & Connection Contract](clients/README.md)**
- **[OpenAI Codex CLI](clients/codex.md)** (`codex --profile qwen`)
- **[OpenCode](clients/opencode.md)** (`opencode.json` with `@ai-sdk/openai-compatible`)

## Quick Commands
```bash
# 1. Stage weights (one-time) & deploy Modal backend
modal run modal-runner/download_model.py
modal deploy modal-runner/serve.py

# 2. Deploy Cloudflare Bearer-auth proxy
cd cf-proxy && npx wrangler deploy

# 3. Run a local client (see clients/ for setup)
codex --profile qwen
opencode
```

## Account, Billing & Free Credits (Modal)
1. **Create a Modal account** and add a payment card in the Modal dashboard to unlock **$30/month in free Starter credits** (required to run GPU workloads).
2. **Protect yourself from charges:** Before deploying, manually set a **Spend Limit of $29.50** in the Modal dashboard (**Settings → Usage & Billing**). Keeping the cap just under $30 ensures your account stops before ever hitting your card.
3. **Auto scale-to-zero:** `serve.py` sets `scaledown_window=3 * MINUTES`, so the L4 GPU stops billing shortly after you finish a session.

## Using an AI Agent for Setup & Deployment
Once you authenticate and provide the required dashboard credentials, an AI coding agent can run the deployment and local client setup on your behalf:

- **What you do manually (one-time):**
  - Create your Modal & Cloudflare accounts and set the **$29.50 Spend Limit** in Modal (**Settings → Usage & Billing**).
  - Run browser-based login (`modal token new` and `npx wrangler login`, or provide `MODAL_TOKEN_ID`/`MODAL_TOKEN_SECRET` and `CLOUDFLARE_API_TOKEN`).
  - Create a **Modal Proxy Auth Token** in the Modal dashboard (**Settings → Proxy Auth Tokens**) to get `MODAL_KEY` and `MODAL_SECRET`.
  - Approve agent prompts for network commands (`modal`, `wrangler`) and writing local client configs (`~/.codex/...`, `~/.config/opencode/...`).
- **What the agent can do for you:**
  - Stage weights (`modal run modal-runner/download_model.py`) and deploy the L4 server (`modal deploy modal-runner/serve.py`).
  - Update `MODAL_ORIGIN` in `cf-proxy/wrangler.jsonc`, generate a random `API_KEY`, push `API_KEY` / `MODAL_KEY` / `MODAL_SECRET` via `wrangler secret put`, and deploy `cf-proxy`.
  - Write and verify your local client config (`clients/codex.md`, `clients/opencode.md`, etc.).

## Why `Qwen4-35B-A3B-GSQ-RCO` (`IQ3_XXS` + `Q8_0` n-gram)?
This setup specifically targets `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF` (`IQ3_XXS` + `Q8_0` n-gram table) to maximize coding quality and context length on Modal's most cost-effective 24 GB GPU:
- **Fits an NVIDIA L4 (24 GB VRAM, 32 GB RAM):** The `IQ3_XXS` weights (15.54 GB) plus a quantized `Q8_0` 64k KV cache (`-c 65536 -ctk q8_0 -ctv q8_0`) fit inside 24 GB VRAM, while `-ot per_layer_token_embd=CPU` keeps the 21.76 GB `Q8_0` n-gram table in 32 GB system RAM (`memory=32768`).
- **Preserves accuracy:** `GSQ-RCO` retains strong reasoning/coding performance at `IQ3_XXS`, and keeping the n-gram embeddings at `Q8_0` avoids lookup degradation.
- **Stretches free credits:** Running on an L4 instead of an A100 keeps per-minute usage low so the $30/month free Starter credits last much longer.

### Using a Different Quantization or Model
You can swap in any other GGUF quant or model from HuggingFace:
1. Edit `REPO_ID`, `PART_1`, and `PART_2_SRC`/`PART_2_LINK` in [modal-runner/download_model.py](modal-runner/download_model.py) (for single-file GGUFs, you can remove the `PART_2_*` download and symlink lines).
2. Stage the new weights to the Modal Volume:
   ```bash
   modal run modal-runner/download_model.py
   ```
3. Update `MODEL_PATH` (and `--alias` if you want a different model ID) in [modal-runner/serve.py](modal-runner/serve.py). If your chosen quant or model exceeds 24 GB VRAM (for example, `Q4_K_M` or larger), upgrade `gpu="L4"` (e.g. to `"A100-40GB"` or `"A100-80GB"`) or reduce `-c` (context length), and remove `-ot per_layer_token_embd=CPU` if the model does not use an n-gram table.
4. Redeploy:
   ```bash
   modal deploy modal-runner/serve.py
   ```


