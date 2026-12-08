# Modal Serverless Deployment (`modal-runner`)

Deploys `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF` (`IQ3_XXS` + `Q8_0` n-gram table) on an NVIDIA **L4 (24 GB VRAM, 32 GB RAM)** using `llama-server`, with automatic wake-on-request and scale-to-zero after 3 minutes idle.

> This directory covers only the **compute deployment layer**. For exposing a standard Bearer-authenticated `/v1` endpoint, see [../cf-proxy/README.md](../cf-proxy/README.md). For connecting local tools, see [../clients/README.md](../clients/README.md).

## 1. Authenticate Modal CLI
```bash
modal token new
```

## 2. Stage Model Weights (One-Time)
Downloads `IQ3_XXS` (15.54 GB) + `Q8_0` n-gram table (21.76 GB) directly to a persistent Modal Volume (`qwen4-weights`):
```bash
modal run modal-runner/download_model.py
```

## 3. Deploy Serverless Endpoint
```bash
modal deploy modal-runner/serve.py
```
Modal will print your permanent endpoint URL, e.g.:
`https://<your-workspace>--qwen4-server-qwen4server-serve.us-east.modal.run`

## 4. Create a Modal Proxy Auth Token
`serve.py` sets `requires_proxy_auth=True`, so direct requests require `Modal-Key` and `Modal-Secret` headers. Create a Proxy Auth Token in the Modal dashboard (**Settings → Proxy Auth Tokens**) and pass those values to [cf-proxy](../cf-proxy/README.md).

## Runtime Notes
- **Cold start:** Loading weights onto the L4 takes ~20–25 seconds. A `503` during the first few seconds after idle scale-down is expected—wait and retry.
- **Model ID:** `--alias qwen4-35b-a3b`
- **Context window:** `65536` tokens (`-c 65536`)
- **Spend limit:** Configure a **Spend Limit** in Modal (**Settings → Usage & Billing**) to stay within your free Starter credits.
