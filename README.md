# GautamTheAnalyst.io — Business Analyst Portfolio

[![CI & Accessibility Verification](https://github.com/reddygautam98/GautamTheAnalyst.io/actions/workflows/ci.yml/badge.svg)](https://github.com/reddygautam98/GautamTheAnalyst.io/actions/workflows/ci.yml)
[![WCAG 2.2 AA](https://img.shields.io/badge/accessibility-WCAG%202.2%20AA-059669.svg)](https://www.w3.org/WAI/WCAG22/quickref/)
[![Zero Frontend Dependencies](https://img.shields.io/badge/runtime-zero%20dependencies-3b82f6.svg)](https://developer.mozilla.org/en-US/docs/Web)
[![Python 3.10+](https://img.shields.io/badge/build-Python%203.10+-3776ab.svg)](https://www.python.org/)

> **GitHub Pages:** [https://reddygautam98.github.io/GautamTheAnalyst.io/](https://reddygautam98.github.io/GautamTheAnalyst.io/)  
> **Cloudflare Workers:** [https://gautam-portfolio.gautam-the-analyst.workers.dev](https://gautam-portfolio.gautam-the-analyst.workers.dev)  
> **AI Discovery Proxy:** [https://gautam-portfolio-agent-proxy.gautam-the-analyst.workers.dev](https://gautam-portfolio-agent-proxy.gautam-the-analyst.workers.dev)

Executive Business Analyst & Data Analytics portfolio for **Gautam Reddy** (Bengaluru), engineered with semantic HTML5, responsive Light/Dark design tokens, deterministic Python static-site compilation, downloadable BA/SQL/BI artifacts, an auto-welcoming Portfolio AI Agent, and dual GitHub Pages + Cloudflare Workers deployment.

---

## 1. Architecture Overview

- **Pure Vanilla Web Frontend:** Standard HTML5, CSS3 design system (`docs/assets/style.css`), and modular vanilla JS (`site.js`, `card-fx.js`, `bg-anim.js`, `ascii-wave.js`, `globe.js`, `grid-trail.js`, `agent-search.js`).
- **Deterministic Static Generator:** Compiled via Python standard library (`docs/build.py` + `docs/flows.py`), generating all 8 HTML pages, `sitemap.xml`, `robots.txt`, `assets/agent-index.js`, and SHA-256 cache-busting asset URLs (`?v=...`).
- **Agentic Portfolio Search & Serverless AI Proxy:** Grounded retrieval across all 10 portfolio repositories and downloadable artifacts runs locally in browser memory, upgraded cleanly through `proxy/` on Cloudflare Workers (`GEMINI_API_KEY` stored encrypted as `secret_text`, never in client code) with optional session-only BYOK support and graceful offline fallback.
- **WCAG 2.2 AA & Reduced-Motion Integrity:** Strict Light/Dark contrast budgets, accessible dialogs/drawers with focus traps, keyboard navigation (`Ctrl+K` agent search), and unified pause/reduced-motion handling (`#animToggle` + `prefers-reduced-motion`).
- **Dual Static Hosting:** Published automatically from `docs/` via GitHub Pages (`.nojekyll`) and Cloudflare Workers Static Assets (`wrangler.jsonc`, `.assetsignore` excluding build scripts).

---

## 2. Repository Structure

```text
GautamTheAnalyst.io/
├── .github/
│   └── workflows/
│       └── ci.yml                  # GitHub Actions: build check, Playwright + axe-core, Lighthouse CI
├── docs/                           # Canonical web root (GitHub Pages & Cloudflare Static Assets)
│   ├── .assetsignore               # Excludes build.py, flows.py, __pycache__ from Cloudflare Workers
│   ├── .nojekyll                   # Bypasses Jekyll on GitHub Pages
│   ├── build.py                    # Static site, sitemap, robots.txt & agent-index.js generator
│   ├── flows.py                    # SVG generator for UML 2.5 sequence, BPMN & ERD diagrams
│   ├── README.md                   # docs/ asset & rebuild guide
│   ├── index.html                  # Home: Hero traceability slider, proof metrics, work & experience
│   ├── projects.html               # 10 showcase projects with interactive filter chips & previews
│   ├── about.html                  # Professional background, BA operating principles & stakeholders
│   ├── services.html               # Service kits, deliverables & scoping calculator
│   ├── resume.html                 # Experience timeline, searchable competencies & print layout
│   ├── contact.html                # Enquiry draft builder, scoping HUD & interactive 3D globe
│   ├── 404.html                    # Custom 404 error page with dynamic base resolution & ASCII wave
│   ├── robots.txt                  # Search engine directives
│   ├── sitemap.xml                 # Sitemap for all public pages
│   ├── assets/                     # CSS design tokens, JS modules, vendor Lenis & project previews
│   └── samples/                    # Portfolio deliverable repository & gallery
│       ├── index.html              # Interactive sample artifacts gallery
│       ├── README.md               # PayTrack sample study documentation
│       ├── ddpg/                   # Data-Driven Payment Gateway Requirements case-study deliverables
│       ├── diagrams/               # BPMN, ERD, UML & Power BI diagrams (.svg, .png, .mmd)
│       ├── docs/                   # Formal BA documents (.pdf, .docx)
│       ├── projects/               # Project SQL, Python, Power BI (.pbix), Excel & brief archives
│       └── specs/                  # Structured CSV, SQL, OpenAPI YAML & JSON payloads
├── proxy/                          # Cloudflare Workers AI synthesis proxy (server-side secret)
│   ├── gemini-worker.js            # Worker proxy supporting Gemini AI Studio (AQ./AIza) & Vertex Express
│   ├── wrangler.jsonc              # Proxy Worker deployment & observability config
│   └── README.md                   # Secret rotation & Wrangler CLI deployment instructions
├── reports/                        # Archived engineering audits & historical bug dossiers
│   ├── README.md                   # Archive index
│   ├── audits/                     # Consolidated technical, UI/UX & resume audit reports
│   └── bug-reports/                # Individual BUG-001 through BUG-005 reports
├── tests/                          # Automated QA & integrity verification suite
│   ├── __init__.py
│   └── test_a11y_responsive.py     # Unit, HTML/CSS integrity, contrast & multi-viewport tests
├── .editorconfig                   # Cross-editor indentation & UTF-8 settings
├── .gitattributes                  # LF text normalization & binary tracking (.pdf, .docx, .pbix, .zip)
├── .gitignore                      # Python, Wrangler, OS & scratch exclusions
├── .lighthouserc.json              # Lighthouse CI accessibility & performance budgets
├── pyproject.toml                  # PEP 621 metadata & pytest configuration
├── requirements.txt                # CI/testing dependencies (Playwright, axe-core, pytest)
├── serve.py                        # Zero-dependency local HTTP dev server (http://127.0.0.1:8000)
└── wrangler.jsonc                  # Root Cloudflare Workers Static Assets deployment config
```

---

## 3. Local Development & Testing

### Prerequisites
- **Python 3.10+** (building pages and serving locally require only the standard library).
- **Node.js 20+ / Wrangler** (optional, for deploying Cloudflare Workers locally).

### Rebuild Static Site & Serve Locally
```bash
python docs/build.py
python serve.py
```
Open **`http://127.0.0.1:8000/`** cleanly in your browser.

### Run Verification Suite
```bash
# Standard-library integrity tests:
python -m unittest discover -s tests -v

# Full Playwright + axe-core suite (with requirements.txt installed):
pytest tests/test_a11y_responsive.py -v
```

### Cloudflare Deployment
```bash
# Deploy static portfolio from root wrangler.jsonc:
npx wrangler deploy

# Rotate AI key or redeploy proxy Worker:
cd proxy
npx wrangler secret put GEMINI_API_KEY
npx wrangler deploy
```
