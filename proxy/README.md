# Portfolio AI Proxy (Cloudflare Worker Template)

Static GitHub Pages sites (`docs/`) cannot safely store API keys inside HTML or JavaScript—anything shipped in `docs/` is publicly readable in DevTools (`View Source`) and will be flagged or revoked by GitHub Secret Scanning.

Use this serverless Worker proxy to keep your **Gemini Developer API** (`AIza...`) or **Vertex AI Express Mode** (`AQ....`) key encrypted on the server while upgrading answers inside `#agentModal`.

## 1. Security First — Rotate Exposed Keys
If an API key was ever pasted into chat, logs, or unencrypted client code, **revoke and regenerate it** in Google AI Studio / Google Cloud Console before deploying.

## 2. Deploy the Cloudflare Worker (Free Tier)
`proxy/wrangler.jsonc` is already configured. Run these commands from `proxy/`:
```powershell
cd proxy
npx wrangler login
npx wrangler secret put GEMINI_API_KEY
npx wrangler deploy
```

## 3. Connect the Proxy to Your Website
Deployed Worker URL: `https://gautam-portfolio-agent-proxy.gautam-the-analyst.workers.dev` (configured site-wide in `docs/build.py` via `window.GR_AGENT_ENDPOINT`, containing zero secrets).

- Visitors can also inspect **AI Settings -> Test Connection** inside the modal or override the URL temporarily in their own browser.
- Both `AQ.` (Google Auth Keys / Vertex AI Express) and `AIza` keys are routed safely on the server via Cloudflare Worker `secret_text` (`GEMINI_API_KEY`).
