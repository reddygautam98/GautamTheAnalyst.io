# Gautam Reddy Portfolio — Published Web Root (`docs/`)

Static website root deployed directly by **GitHub Pages** (`main /docs`, bypassing Jekyll via `.nojekyll`) and **Cloudflare Workers Static Assets** (root `wrangler.jsonc`, excluding `build.py` and `flows.py` via `.assetsignore`). Zero client-side frameworks or build bundlers are required at runtime.

## Published Pages & Modules
- **Pages (8):** `index.html`, `about.html`, `services.html`, `projects.html`, `resume.html`, `contact.html`, `samples/index.html`, `404.html`
- **Core UI & Design System:** `assets/style.css`, `assets/site.js`, `assets/vendor/lenis.min.js` (v1.1.18, bundled offline)
- **Interactive Visual Effects:** `assets/card-fx.js`, `assets/bg-anim.js`, `assets/ascii-wave.js`, `assets/grid-trail.js`, `assets/globe.js`, `assets/cobe.js`
- **Portfolio Discovery AI Agent & Welcome Assistant:** `assets/agent-index.js`, `assets/agent-search.js` (instant local grounded search across 10 portfolio projects & BA artifacts, plus Cloud AI proxy synthesis via `window.GR_AGENT_ENDPOINT` or visitor session key)
- **Media & Branding:** `assets/mark.svg`, `assets/og-card.png`, `assets/apple-touch-icon.png`, `assets/projects/*`
- **Deliverables & Case Studies (`samples/`):**
  - `samples/ddpg/` — Data-Driven Payment Gateway Requirements (99,441-order Kaggle + simulated gateway layers pack: PDFs, DOCX, OpenAPI YAML, SQL, Postman JSON, CSVs, diagrams, ZIP bundles)
  - `samples/docs/`, `samples/diagrams/`, `samples/specs/` — Illustrative **PayTrack** BA deliverables (BRD, FRD, User Stories, RTM, UAT Plan, MoM/RAID, STTM CSV, OpenAPI YAML, SQL, SVG/PNG/Mermaid diagrams)
  - `samples/projects/` — Downloadable SQL scripts, Power BI `.pbix` dashboards, briefs, and ZIP bundles for featured analytics & engineering projects

## Editing & Rebuilding
Regenerate all 8 HTML pages, `sitemap.xml`, `robots.txt`, and `assets/agent-index.js`:

```bash
python docs/build.py
```

Run locally from the repository root:

```bash
python serve.py
```
