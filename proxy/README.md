# Portfolio AI Proxy (Cloudflare Worker Template)

Static GitHub Pages sites (`docs/`) cannot safely store API keys inside HTML or JavaScript—anything shipped in `docs/` is publicly readable in DevTools (`View Source`) and will be flagged or revoked by GitHub Secret Scanning.

Use this serverless Worker proxy to keep your **Gemini Developer API** (`AIza...`) or **Vertex AI Express Mode** (`AQ....`) key encrypted on the server while upgrading answers inside `#agentModal`.

## 1. Security First — Rotate Exposed Keys
If an API key was ever pasted into chat, logs, or unencrypted client code, **revoke and regenerate it** in Google AI Studio / Google Cloud Console before deploying.

## 2. Deploy the Cloudflare Worker (Free Tier)
```bash
npm install -g wrangler
wrangler login
```
Create a minimal `wrangler.toml` inside `proxy/`:
```toml
name = "gautam-portfolio-agent-proxy"
main = "gemini-worker.js"
compatibility_date = "2026-01-01"
```
Store your key securely as an encrypted Worker secret (never in code or `wrangler.toml`):
```bash
wrangler secret put GEMINI_API_KEY
wrangler deploy
```

## 3. Connect the Proxy to Your Website
After deployment, Wrangler prints your HTTPS URL (for example `https://gautam-portfolio-agent-proxy.<subdomain>.workers.dev`).

- **Per-visitor setting:** Open the site's **Ask AI Agent** modal -> click **AI Settings** -> paste your Worker URL into **Serverless Proxy Endpoint URL** -> click **Save URL** -> click **Test Connection**.
- **Site-wide default:** Once verified, set `window.GR_AGENT_ENDPOINT = "https://..."` in `docs/build.py` (safe because the Worker URL contains no secret).

Both `AQ.` (Vertex AI Express global endpoint) and `AIza` (Google AI Studio Gemini API) keys are handled automatically inside `gemini-worker.js`.
