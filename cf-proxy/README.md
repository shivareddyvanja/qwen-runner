# Cloudflare Worker Auth Proxy (`cf-proxy`)

Lightweight Cloudflare Worker that sits in front of the Modal `qwen4-server` endpoint so local coding tools can use standard `Authorization: Bearer <API_KEY>` authentication instead of Modal's custom `Modal-Key` / `Modal-Secret` headers.

> For the Modal backend deployment, see [../modal-runner/README.md](../modal-runner/README.md). For connecting local tools once deployed, see [../clients/README.md](../clients/README.md).

## 1. Set Your Modal Origin
Update `MODAL_ORIGIN` in [wrangler.jsonc](wrangler.jsonc) to match your Modal endpoint URL (without `/v1`):
```jsonc
"vars": {
  "MODAL_ORIGIN": "https://<your-workspace>--qwen4-server-qwen4server-serve.us-east.modal.run"
}
```

## 2. Configure Worker Secrets
From the `cf-proxy/` directory, set the three required secrets:
```bash
cd cf-proxy

# Generate a random Bearer key for your local clients (e.g. sk-qwen-<random>)
npx wrangler secret put API_KEY

# Paste your Modal Proxy Auth Token credentials
npx wrangler secret put MODAL_KEY
npx wrangler secret put MODAL_SECRET
```

## 3. Deploy the Worker
```bash
npx wrangler deploy
```
Wrangler will output your Worker URL, e.g.:
`https://qwen4-modal-proxy.<your-subdomain>.workers.dev`

Use `https://qwen4-modal-proxy.<your-subdomain>.workers.dev/v1` as the `base_url` / `baseURL` in your local client configuration.
