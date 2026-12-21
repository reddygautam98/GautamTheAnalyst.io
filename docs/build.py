"""Regenerates all 8 HTML pages. Run:  python docs/build.py
Edit copy / links here, then rebuild. Diagrams come from flows.py."""
import html, json, urllib.parse, os, itertools, re, hashlib
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def asset_hash(rel_path):
    """Computes first 8 hex characters of SHA-256 for asset cache-busting."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), rel_path)
    if os.path.exists(p):
        with open(p, "rb") as f:
            data = f.read()
            if rel_path.endswith((".css", ".js", ".svg", ".html", ".mmd", ".csv", ".sql")):
                data = data.replace(b"\r\n", b"\n")
            return hashlib.sha256(data).hexdigest()[:8]
    return "1"

from collections import Counter
import flows as F

SITE = "https://reddygautam98.github.io/GautamTheAnalyst.io/"
GH = "https://github.com/reddygautam98/"
LI = "https://www.linkedin.com/in/gautam-reddy-analyst"
HR = "https://www.hackerrank.com/profile/reddygautam98"
EMAIL = "gautamreddy098@gmail.com"
FONTS = "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:ital,wght@0,400;0,500;0,600;1,400&amp;family=IBM+Plex+Sans:wght@400;500;600;700&amp;family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&amp;display=swap"
# Breakpoint standards (px)
BP_MOBILE_SM = 320    # Compact mobile floor
BP_MOBILE = 480       # Mobile portrait boundary
BP_TABLET_SM = 768    # Tablet portrait / foldable
BP_TABLET = 860       # Tablet landscape / spec rack boundary
BP_DESKTOP_SM = 1024  # Small desktop / iPad Pro
BP_DESKTOP = 1180     # Max content wrapper width
BP_DESKTOP_LG = 1440  # Standard widescreen desktop

class Markup(str):
    """Explicit wrapper for safe pre-rendered HTML/SVG markup."""
    pass

def esc(s):
    return s if isinstance(s, Markup) else html.escape(html.unescape(str(s)), quote=True)

NAV = [("projects.html", "Projects"), ("samples/index.html", "BA samples"), ("services.html", "Services"), ("about.html", "About"), ("contact.html", "Contact")]

# Core BA & technical skills for single-row marquee
MARQ_ITEMS = ["Requirements Gathering", "BRD / FRD / SRS", "User Stories &amp; BDD", "Traceability Matrix (RTM)", "Process Modelling (BPMN / UML)", "REST API &amp; Payment Gateways", "Swagger / OpenAPI", "JSON / XML Data Mapping", "SQL &amp; Python (Pandas)", "Power BI, Excel &amp; Azure", "SIT / UAT &amp; Defect Triage", "Agile / Scrum &amp; SAFe"]

def ext(u, t): return f'<a href="{u}" target="_blank" rel="noopener noreferrer">{t} <span class="sr-only">(opens in new tab)</span>&rarr;</a>'
def rv(i=0, base=0.0, step=0.07): return f'rv" style="--d:{base + i * step:.2f}s'

ICO_MAIL = '<svg class="ico-gmail" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="#4285F4" d="M3.2 5.5A2.5 2.5 0 0 0 .7 8v10.5A2.5 2.5 0 0 0 3.2 21H5V11.25L3.2 9.8z"/><path fill="#34A853" d="M20.8 5.5a2.5 2.5 0 0 1 2.5 2.5V18.5a2.5 2.5 0 0 1-2.5 2.5H19V11.25l1.8-1.45z"/><path fill="#FBBC05" d="M19 11.25L12 16.5 5 11.25V21h14z"/><path fill="#EA4335" d="M3.2 5.5c-.8 0-1.5.5-1.8 1.25L12 13.5l10.6-6.75c-.3-.75-1-1.25-1.8-1.25z"/></svg>'
ICO_LI = '<svg class="ico-li" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#0A66C2"/><circle cx="19.5" cy="4.5" r="2" fill="#38bdf8" fill-opacity="0.8"/><path fill="#ffffff" d="M19 19h-3.14v-4.9c0-1.17-.02-2.67-1.63-2.67-1.63 0-1.88 1.27-1.88 2.58V19H9.21V9h3.01v1.37h.04c.42-.79 1.44-1.63 2.96-1.63 3.17 0 3.75 2.09 3.75 4.8V19zM5.34 7.63a1.74 1.74 0 1 1 0-3.48 1.74 1.74 0 0 1 0 3.48zM6.91 19H3.77V9h3.14v10z"/></svg>'
ICO_GH = '<svg class="ico-gh" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect width="24" height="24" rx="12" fill="#24292f"/><circle cx="18" cy="6" r="3" fill="#8b5cf6" fill-opacity="0.4"/><path fill="#ffffff" fill-rule="evenodd" clip-rule="evenodd" d="M12 4C7.58 4 4 7.58 4 12c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0020 12c0-4.42-3.58-8-8-8z"/></svg>'
ICO_HR = '<svg class="ico-hr" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#00EA64"/><circle cx="19" cy="5" r="2" fill="#facc15"/><path fill="#0b0f19" d="M9.95 8.002h1.805c.061 0 .111.05.111.111v7.767c0 .061-.05.111-.11.111H9.95c-.061 0-.111-.05-.111-.11v-2.87H7.894v2.87c0 .06-.05.11-.11.11H5.976a.11.11 0 01-.11-.11V8.112c0-.06.05-.11.11-.11h1.806c.061 0 .11.05.11.11v2.869H9.84v-2.87c0-.06.05-.11.11-.11zm2.999 0h5.778c.061 0 .111.05.111.11v7.767a.11.11 0 01-.11.112h-5.78a.11.11 0 01-.11-.11V8.111c0-.06.05-.11.11-.11z"/></svg>'
ICO_LOC = '<svg class="ico-loc" viewBox="0 0 24 24" width="20" height="20" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#ef4444" fill-opacity="0.15"/><path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7z" fill="#ef4444"/><circle cx="12" cy="9" r="3.5" fill="#ffffff"/><circle cx="12" cy="9" r="1.8" fill="#06b6d4"/></svg>'
MENU_ICO = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="18" x2="21" y2="18"/></svg>'

def page(path, title, desc, body, p="", cur="", ld="", robots="index, follow, max-image-preview:large, max-snippet:-1"):
    url = SITE if path == "index.html" else SITE + path
    home = p if p else "./"
    if robots.startswith("noindex"):
        url_tags = ''
    else:
        url_tags = f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n'
    res_cur = ' aria-current="page"' if cur == "resume.html" else ""
    nav = "".join('<a href="%s%s"%s>%s</a>' % (p, h, ' aria-current="page"' if h == cur else "", t) for h, t in NAV)

    drawer_markup = ""
    if path == "samples/index.html":
        drawer_markup = '''<aside id="previewDrawer" class="preview-drawer" role="dialog" aria-modal="true" aria-labelledby="pdTitle" hidden>
  <div class="pd-backdrop" id="pdBackdrop" aria-hidden="true"></div>
  <div class="pd-panel">
    <div class="pd-head">
      <div><span class="pd-badge">In-Page Preview</span><div class="pd-pane-h" id="pdTitle">Document Preview</div></div>
      <button class="icon-btn pd-close" id="pdClose" type="button" aria-label="Close document preview">&times;</button>
    </div>
    <div class="pd-tabs" role="tablist" aria-label="Sample document types" data-lenis-prevent>
      <button class="pd-tab is-active" role="tab" id="pdtab-brd" aria-selected="true" aria-controls="pd-brd" type="button" data-pdtab="brd">01 BRD</button>
      <button class="pd-tab" role="tab" id="pdtab-frd" aria-selected="false" aria-controls="pd-frd" tabindex="-1" type="button" data-pdtab="frd">02 FRD</button>
      <button class="pd-tab" role="tab" id="pdtab-stories" aria-selected="false" aria-controls="pd-stories" tabindex="-1" type="button" data-pdtab="stories">03 Stories</button>
      <button class="pd-tab" role="tab" id="pdtab-rtm" aria-selected="false" aria-controls="pd-rtm" tabindex="-1" type="button" data-pdtab="rtm">04 RTM</button>
      <button class="pd-tab" role="tab" id="pdtab-mom" aria-selected="false" aria-controls="pd-mom" tabindex="-1" type="button" data-pdtab="mom">05 MoM</button>
    </div>
    <div class="pd-body" id="pdBody" data-lenis-prevent>
      <div class="pd-pane is-active" id="pd-brd" role="tabpanel" tabindex="0" aria-labelledby="pdtab-brd">
        <div class="pd-pane-h">PayTrack Business Requirements Document (BRD)</div>
        <p class="muted">Document ID: BRD-PT-001 &bull; Status: Draft &mdash; Controlled Sample &bull; Author: Gautam Reddy</p>
        <div class="pd-sample-box">
          <div class="pd-pane-sub">1. Executive Summary &amp; Problem Statement</div>
          <p>Settlement operations manually reconcile over 100,000 monthly transaction events across 2 payment gateways (Stripe &amp; Razorpay). Discrepancies historically take up to 48 hours to discover in spreadsheets. PayTrack introduces real-time ingestion, automated daily batch matching, and a 4-hour exception triage SLA.</p>
          <div class="pd-pane-sub">2. Key Objectives</div>
          <ul>
            <li>Achieve 99.8% straight-through automated transaction matching.</li>
            <li>Flag unsettled transaction exceptions within 5 minutes of ingestion.</li>
            <li>Establish 100% audit traceability connecting payment authorizations to bank settlement feeds.</li>
          </ul>
        </div>
      </div>
      <div class="pd-pane" id="pd-frd" role="tabpanel" tabindex="0" aria-labelledby="pdtab-frd" hidden>
        <div class="pd-pane-h">PayTrack Functional Requirements Document (FRD)</div>
        <p class="muted">Document ID: FRD-PT-001 &bull; Status: Draft &mdash; Controlled Sample &bull; Author: Gautam Reddy</p>
        <div class="pd-sample-box">
          <div class="pd-pane-sub">1. Ingestion Pipeline &amp; Validation</div>
          <p>System validates inbound webhook events via HMAC-SHA256 signature verification. Invalid payloads return HTTP 401 with structured JSON error schemas.</p>
          <div class="pd-pane-sub">2. Business Rules &amp; Reconciliation Logic</div>
          <ul>
            <li><strong>Rule 101:</strong> If transaction amount matches within 0.00 currency units and gateway_ref matches, mark record as RECONCILED.</li>
            <li><strong>Rule 102:</strong> If gateway_ref matches but amount differs, tag as AMOUNT_MISMATCH and alert Tier-2 Operations within 5 minutes.</li>
          </ul>
        </div>
      </div>
      <div class="pd-pane" id="pd-stories" role="tabpanel" tabindex="0" aria-labelledby="pdtab-stories" hidden>
        <div class="pd-pane-h">PayTrack User Stories &amp; Acceptance Criteria (BDD)</div>
        <p class="muted">Sprint 24 Backlog &bull; Prioritized via MoSCoW &bull; Status: Sprint Ready</p>
        <div class="pd-sample-box">
          <div class="us-story-card">
            <div class="us-meta"><span class="kwd-tag kwd-story">USER STORY US-04</span><span class="mono-meta">Priority: MUST</span></div>
            <p class="us-text"><strong>As an</strong> Operations Analyst,<br><strong>I want</strong> exceptions created for unmatched records,<br><strong>So that</strong> work is not lost in manual trackers and breaches are prevented before gateway cutoff.</p>
          </div>
          <div class="bdd-block" style="margin-top:12px">
            <div class="bdd-head"><span class="kwd-tag kwd-bdd">GHERKIN SCENARIO</span></div>
            <div class="bdd-code">
              <div><span class="bdd-kw">Given</span> internal order #1089 has status 'PAID' via Razorpay</div>
              <div><span class="bdd-kw">When</span> bank settlement feed arrives with missing auth code</div>
              <div><span class="bdd-kw">Then</span> generate exception record with severity 'HIGH'</div>
              <div><span class="bdd-kw">And</span> route to triage queue with a 4-hour SLA timer</div>
            </div>
          </div>
        </div>
      </div>
      <div class="pd-pane" id="pd-rtm" role="tabpanel" tabindex="0" aria-labelledby="pdtab-rtm" hidden>
        <div class="pd-pane-h">Requirements Traceability Matrix (RTM Extract)</div>
        <p class="muted">End-to-End Delivery Verification &bull; Status: Approved</p>
        <div class="pd-sample-box table-scroll" tabindex="0" role="region" aria-label="Requirements Traceability Matrix Table">
          <table class="pd-table">
            <thead>
              <tr><th>Req ID</th><th>Summary</th><th>Functional Spec</th><th>User Story</th><th>Test Scenario</th><th>UAT Status</th></tr>
            </thead>
            <tbody>
              <tr><td>BR-01</td><td>Single operational view</td><td>FR-002, FR-004</td><td>US-01, US-03</td><td>TC-001, TC-002</td><td><span class="status-badge notrun">Not Run</span></td></tr>
              <tr><td>BR-02</td><td>Identify unmatched records</td><td>FR-005, FR-006, FR-007</td><td>US-03, US-04</td><td>TC-003, TC-004</td><td><span class="status-badge notrun">Not Run</span></td></tr>
              <tr><td>BR-03</td><td>Assign, comment and resolve</td><td>FR-008..011</td><td>US-05..07</td><td>TC-006..008</td><td><span class="status-badge notrun">Not Run</span></td></tr>
            </tbody>
          </table>
        </div>
      </div>
      <div class="pd-pane" id="pd-mom" role="tabpanel" tabindex="0" aria-labelledby="pdtab-mom" hidden>
        <div class="pd-pane-h">Discovery Workshop Minutes &amp; RAID Log</div>
        <p class="muted">Phase 1 Elicitation &bull; Status: Signed Off</p>
        <div class="pd-sample-box">
          <div class="pd-pane-sub">1. Workshop Alignment Summary</div>
          <p>Finance, Operations, and Engineering aligned on batch window timing (23:00 IST cutoff), HMAC webhook security, and a 4-hour SLA on critical exception investigation.</p>
        </div>
      </div>
    </div>
    <div class="pd-foot">
      <a class="btn btn-primary btn-sm" href="docs/BA_Document_Pack_Payment_Reconciliation.pdf" target="_blank" rel="noopener noreferrer">Download Full 35-Page BA Pack PDF <span class="sr-only">(opens in new tab)</span>&rarr;</a>
    </div>
  </div>
</aside>'''

    h_card_fx = asset_hash("assets/card-fx.js")
    h_bg_anim = asset_hash("assets/bg-anim.js")
    h_ascii_wave = asset_hash("assets/ascii-wave.js")
    h_grid_trail = asset_hash("assets/grid-trail.js")
    h_globe = asset_hash("assets/globe.js")

    extra_scripts_list = [f'<script src="{p}assets/card-fx.js?v={h_card_fx}" defer></script>']
    if 'data-bg-anim' in body:
        extra_scripts_list.append(f'<script src="{p}assets/bg-anim.js?v={h_bg_anim}" defer></script>')
    if 'data-ascii-wave' in body:
        extra_scripts_list.append(f'<script src="{p}assets/ascii-wave.js?v={h_ascii_wave}" defer></script>')
    if 'data-grid-trail' in body:
        extra_scripts_list.append(f'<script src="{p}assets/grid-trail.js?v={h_grid_trail}" defer></script>')
    if 'data-globe' in body:
        extra_scripts_list.append(f'<script type="module" src="{p}assets/globe.js?v={h_globe}"></script>')
    extra_scripts = ('\n' + '\n'.join(extra_scripts_list)) if extra_scripts_list else ''

    base_tag = ''
    if path == "404.html":
        base_tag = '\n<script>(function(){var p=location.pathname;var b=p.indexOf("/GautamTheAnalyst.io/")===0?"/GautamTheAnalyst.io/":"/";document.write(\'<base href="\'+b+\'">\');})();</script>'

    return f'''<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">{base_tag}
<meta name="color-scheme" content="light dark">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="{robots}">
<meta name="author" content="Gautam Reddy">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:site_name" content="Gautam Reddy - Business Analyst Portfolio">
<meta property="og:locale" content="en_IN">
<meta property="og:image" content="{SITE}assets/og-card.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Gautam Reddy, Business Analyst in Bengaluru: requirements analysis, REST APIs, BRD/FRD, SQL and UAT">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{SITE}assets/og-card.png">
<meta name="theme-color" content="#f8fafc" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0b0f19" media="(prefers-color-scheme: dark)">
{url_tags}<link rel="icon" href="{p}assets/mark.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{p}assets/apple-touch-icon.png">
<script>document.documentElement.classList.add("js");try{{var t=localStorage.getItem("gr-theme")||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light");document.documentElement.dataset.theme=t}}catch(e){{}}try{{var m=localStorage.getItem("gr-motion")||(matchMedia("(prefers-reduced-motion: reduce)").matches?"paused":"running");if(m==="paused")document.documentElement.classList.add("is-anim-paused")}}catch(e){{}}setTimeout(function(){{document.documentElement.classList.add("rv-fallback")}},1200);</script>
<noscript><style>.rv{{opacity:1!important;transform:none!important}}</style></noscript>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="{FONTS}">
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{p}assets/style.css?v={asset_hash('assets/style.css')}">
{ld}</head>
<body data-root="{p}">
<a class="skip" href="#main">Skip to content</a>
<div class="progress" aria-hidden="true"></div>
<header class="site-header"><div class="wrap bar">
<a class="brand" href="{home}"><img src="{p}assets/mark.svg" alt="" aria-hidden="true" width="30" height="30">Gautam Reddy</a>
<nav class="nav" id="nav" aria-label="Main">{nav}<a href="{p}resume.html" class="nav-resume-btn"{res_cur}>Resume</a></nav>
<div class="tools">
<button class="agent-trigger-btn" id="agentTrigger" type="button" aria-haspopup="dialog" aria-controls="agentModal" aria-label="Search portfolio with AI Agent (Ctrl+K)" title="Ask Portfolio Agent (Ctrl+K)"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3z"/><circle cx="19" cy="19" r="2"/></svg><span class="agent-trigger-lbl">Ask AI</span><kbd class="agent-kbd" aria-hidden="true">Ctrl K</kbd></button>
<button class="icon-btn" id="animToggle" type="button" aria-label="Pause motion" aria-pressed="false" title="Pause motion"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/></svg></button>
<button class="icon-btn" id="theme" type="button" aria-label="Toggle dark theme" aria-pressed="false" title="Toggle dark theme"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg></button>
<button class="icon-btn menu-btn" id="menu" type="button" aria-expanded="false" aria-controls="nav" aria-label="Open navigation menu">{MENU_ICO}</button>
</div></div></header><div class="nav-backdrop" id="navBackdrop" aria-hidden="true"></div>
<main id="main" tabindex="-1">
{body}
</main>
{drawer_markup}
<aside id="imageLightbox" class="image-lightbox erd-lightbox" role="dialog" aria-modal="true" aria-label="Artifact Zoom Preview" hidden>
  <div class="ilb-backdrop" id="ilbBackdrop" aria-hidden="true"></div>
  <div class="ilb-dialog">
    <div class="ilb-head">
      <span class="feat-badge ilb-title" id="ilbTitle">Artifact Preview &bull; Full Resolution</span>
      <button class="icon-btn ilb-close" id="ilbClose" type="button" aria-label="Close image viewer">&times;</button>
    </div>
    <div class="ilb-body">
      <p class="ilb-caption" id="ilbCaption" hidden></p>
    </div>
  </div>
</aside>
<aside id="agentModal" class="agent-modal" role="dialog" aria-modal="true" aria-labelledby="agentTitle" data-lenis-prevent hidden>
  <div class="agent-backdrop" id="agentBackdrop" aria-hidden="true"></div>
  <div class="agent-dialog">
    <div class="agent-head">
      <div class="agent-head-l">
        <span class="agent-spark-pill">&#10022; AI Profile &amp; Portfolio Assistant</span>
        <h2 id="agentTitle">Gautam Reddy &mdash; Profile &amp; Project Assistant</h2>
        <span class="agent-mode-badge" id="agentModeBadge" data-mode="local">Local Agent</span>
      </div>
      <div class="agent-head-actions">
        <button class="btn btn-sm btn-ghost" id="agentConfigBtn" type="button" aria-expanded="false" aria-controls="agentConfigPanel">AI Settings</button>
        <button class="btn btn-sm btn-ghost" id="agentClear" type="button">Reset</button>
        <button class="icon-btn" id="agentClose" type="button" aria-label="Close AI Agent search">&times;</button>
      </div>
    </div>
    <div class="agent-config" id="agentConfigPanel" hidden>
      <p class="agent-config-note">
        <strong>Security &amp; AI Mode:</strong> Retrieval is always instant and grounded in the portfolio index.
        For enhanced LLM synthesis on GitHub Pages, point to your server-side proxy Worker URL (keeps keys off client JS) or enter a temporary browser-session API key (stored in <code>sessionStorage</code> only, cleared when tab closes).
      </p>
      <div class="agent-config-grid">
        <div class="agent-config-field">
          <label for="agentProxyInput">Serverless Proxy Endpoint URL (Recommended for Production)</label>
          <div class="agent-config-row">
            <input id="agentProxyInput" type="url" placeholder="https://portfolio-ai-proxy.your-name.workers.dev" autocomplete="off">
            <button class="btn btn-sm btn-ghost" id="agentSaveProxy" type="button">Save URL</button>
          </div>
        </div>
        <div class="agent-config-field">
          <label for="agentKeyInput">Session-Only Gemini / Vertex Express Key + Model</label>
          <div class="agent-config-row">
            <input id="agentKeyInput" type="password" placeholder="Temporary session key (never saved to repo)..." autocomplete="off">
            <select id="agentModelSelect" aria-label="Gemini model">
              <option value="gemini-3.5-flash-lite">gemini-3.5-flash-lite</option>
              <option value="gemini-3.5-flash">gemini-3.5-flash</option>
              <option value="gemini-2.5-flash">gemini-2.5-flash</option>
              <option value="gemini-2.5-pro">gemini-2.5-pro</option>
            </select>
            <button class="btn btn-sm btn-primary" id="agentSaveKey" type="button">Use Session Key</button>
            <button class="btn btn-sm btn-ghost" id="agentClearKey" type="button">Clear</button>
          </div>
        </div>
      </div>
      <div class="agent-config-foot">
        <span class="agent-config-status" id="agentConfigStatus">Mode: Local Grounded Agent (offline-safe).</span>
        <button class="btn btn-sm btn-ghost" id="agentTestConn" type="button">Test Connection</button>
      </div>
    </div>
    <div class="agent-feed" id="agentFeed" aria-live="polite" data-lenis-prevent></div>
    <form class="agent-foot-form" id="agentForm">
      <label class="sr-only" for="agentInput">Ask Gautam Reddy's Profile Assistant about experience, skills, projects, or contact details</label>
      <input id="agentInput" type="search" placeholder="Ask about Gautam's experience, skills, SQL/Power BI projects, BRDs, or contact..." autocomplete="off">
      <button class="btn btn-primary btn-sm" type="submit">Ask Assistant &rarr;</button>
    </form>
  </div>
</aside>
<aside id="agentWelcomePop" class="agent-pop" aria-label="Profile Assistant Welcome" hidden>
  <div class="agent-pop-head">
    <div class="agent-pop-title">
      <span class="agent-pop-dot" aria-hidden="true"></span>
      <span>&#10022; Profile Assistant</span>
    </div>
    <div class="agent-pop-actions">
      <button class="agent-pop-expand" id="agentPopExpand" type="button" title="Open full AI Profile Assistant" aria-label="Open full AI Profile & Portfolio Assistant">&#8599; Full View</button>
      <button class="icon-btn agent-pop-close" id="agentPopClose" type="button" aria-label="Close welcome assistant">&times;</button>
    </div>
  </div>
  <div class="agent-pop-body">
    <p class="agent-pop-msg" id="agentPopMsg">Hi! I&rsquo;m Gautam Reddy&rsquo;s Profile Assistant. Ask me about his 4+ years of BA experience, skills, SQL/Power BI projects, Payment Gateway specs, or contact info.</p>
    <div class="agent-pop-chips" aria-label="Quick help topics">
      <button type="button" class="agent-chip" data-pop-q="Tell me about Gautam Reddy's experience, skills and background">Profile &amp; Experience</button>
      <button type="button" class="agent-chip" data-pop-q="Show Data Analyst projects and SQL work">Data Analyst &amp; SQL</button>
      <button type="button" class="agent-chip" data-pop-q="Payment Gateway integration OpenAPI and ROI">Payment Gateway</button>
    </div>
  </div>
  <form class="agent-pop-form" id="agentPopForm">
    <label class="sr-only" for="agentPopInput">Ask the Profile Assistant anything about Gautam Reddy or his projects</label>
    <input id="agentPopInput" type="search" placeholder="Ask about experience, skills, SQL..." autocomplete="off">
    <button class="btn btn-primary btn-sm" id="agentPopSubmit" type="submit">Ask AI &rarr;</button>
  </form>
</aside>
<footer class="site-footer"><div class="wrap foot">
<div class="foot-main">
  <div class="foot-copy">&copy; <span data-year>2026</span> Gautam Reddy &bull; Business Analyst, Bengaluru, India (IST / UTC+5:30).<br>Sample artifacts on this site are fictional and are labelled as such.</div>
  <nav class="foot-sitemap" aria-label="Footer Navigation">
    <a href="{home}">Home</a>
    <a href="{p}projects.html">Projects</a>
    <a href="{p}samples/index.html">BA Samples</a>
    <a href="{p}services.html">Services</a>
    <a href="{p}about.html">About</a>
    <a href="{p}resume.html">Resume</a>
    <a href="{p}contact.html">Contact</a>
  </nav>
</div>
<nav class="foot-social" aria-label="Social and professional profiles">{ext(GH, "GitHub")}{ext(LI, "LinkedIn")}{ext(HR, "HackerRank")}<a href="mailto:{EMAIL}">Email</a><a href="#main" class="back-to-top" title="Back to top">&uarr; Top</a></nav>
</div></footer>

<script src="{p}assets/vendor/lenis.min.js?v={asset_hash('assets/vendor/lenis.min.js')}" defer></script>
<script src="{p}assets/site.js?v={asset_hash('assets/site.js')}" defer></script>
<script>window.GR_AGENT_ENDPOINT="https://gautam-portfolio-agent-proxy.gautam-the-analyst.workers.dev";</script>
<script src="{p}assets/agent-index.js?v={asset_hash('assets/agent-index.js')}" defer></script>
<script src="{p}assets/agent-search.js?v={asset_hash('assets/agent-search.js')}" defer></script>
{extra_scripts}
</body>
</html>'''

def cta(p="", h="Hiring a Business Analyst, or scoping a piece of work?", t="Share the role or the problem and the outcome you want. I reply with context.", wave=False):
    cid = f"cta_{abs(sum((i + 1) * ord(c) for i, c in enumerate(h))) % 997}"
    wave_markup = f'\n<div class="ascii-wave" data-ascii-wave data-speed="1" aria-hidden="true"><canvas></canvas></div>' if wave else ""
    return f'''<section class="sec cta-sec has-flow" id="cta">{F.lifecycle(cid)}<div class="wrap">
<div class="cta-panel">{wave_markup}
<h2>{h}</h2><p class="lead">{t}</p>
<div class="actions"><a class="btn btn-primary" href="{p}contact.html">Send an enquiry <span class="arr" aria-hidden="true">&rarr;</span></a><a class="btn btn-ghost" href="{p}samples/index.html">View BA samples</a></div>
</div></div></section>'''

def head(crumb, h, lead, flow, p="", trail=False):
    trail_attr = ' data-grid-trail' if trail else ''
    trail_markup = '<canvas class="grid-trail-canvas" aria-hidden="true"></canvas>' if trail else ''
    return f'''<section class="page-head has-flow"{trail_attr}>{flow}{trail_markup}<div class="wrap">
<div class="crumb"><a href="{p}index.html">Home</a> / <span>{crumb}</span></div>
<h1>{h}</h1><p class="lead">{lead}</p>
</div></section>'''

def sh(n, tag, h, p=None):
    p_html = f"<p>{p}</p>" if p else ""
    return f'''<div class="sec-head {rv(0)}"><span class="eyebrow">0{n} &bull; {tag}</span><h2>{h}</h2>{p_html}</div>'''

def tags(l): return '<ul class="tags">' + "".join(f"<li>{t}</li>" for t in l) + '</ul>'

# ---------------------------------------------------------------- projects
GHIMG = "https://opengraph.githubassets.com/1/reddygautam98/"
PROJECTS = [
 ("case-study", "Executed BA Case Study \u2022 9.6 / 10 Audit", "Data-Driven Payment Gateway Requirements & Integration", "Analyzed 99,441 orders in DuckDB and Snowflake (6/6 pytest passed), specified BR-01..06, FR-01..10, OpenAPI 3.0 and PG DDL, and modeled R$ 53,271 Net Y1 ROI.", ["Requirements", "OpenAPI 3.0", "SQL & Python", "UAT"], GH + "Data-Driven-Payment-Gateway-Requirements"),
 ("analytics", "Personal Analytics Project", "Sales Data Analysis", "SQL analysis of product performance, sales by region, and high-value first-quarter transactions.", ["SQL"], GH + "Sales-data-analysis"),
 ("analytics", "Personal Analytics Project", "Loan Data Analytics", "SQL financial analysis covering loan interest rates, loan grades, default patterns and state-level risk trends.", ["SQL", "Finance"], GH + "Loan-data-analytics"),
 ("analytics", "Personal Analytics Project", "Sales Forecasting Report", "Excel reporting on monthly profit trends, sales performance and shipment metrics across business units.", ["Reporting"], GH + "Sales-Forecasting-Report"),
 ("analytics", "Power BI Workforce Analytics", "HR Data Analysis", "Power BI workforce analysis covering employee performance, turnover, tenure and HR trends.", ["Power BI"], GH + "Hr-data-analysis"),
 ("bi", "BI Reporting Prototype", "Business Insights Report", "A structured business report for reviewing sales performance, financial indicators and selected KPIs.", ["BI", "KPIs"], GH + "Business_Insights_Report"),
 ("bi", "BI Dashboard Prototype", "GameZone Business Intelligence", "A business-intelligence dashboard for exploring player retention, user lifecycle and monetization metrics.", ["BI"], GH + "gamezone-business-intelligence"),
 ("data", "Data Pipeline Project", "MetaLayer", "A staged data-engineering workflow organised around structured ingestion, transformation and validation layers.", ["Pipelines"], GH + "MetaLayer"),
 ("ai", "Experimental AI Prototype", "ClinChat-style RAG App", "An experimental retrieval-augmented generation prototype with chunk reference retrieval. Not a clinical product.", ["RAG", "Prototype"], GH + "ClinChat-style-RAG-app"),
 ("writing", "Writing & BA Notes", "Daily Posts & Notes", "Knowledge-sharing notes, BA Field Guide, Excel dashboard workbook, and automated Python EDA profiler.", ["Notes", "Excel"], GH + "daily_post"),
]

PROJECT_FILES = {
    "Data-Driven-Payment-Gateway-Requirements": [
        ("samples/ddpg/W5-3_Executive_Summary.pdf", "Exec Summary PDF", "pdf", True),
        ("samples/ddpg/W4-1_BRD_FRD_and_Hero_Traceability.pdf", "BRD / FRD PDF", "pdf", True),
        ("samples/ddpg/DDPG_Complete_Case_Study_Pack.zip", "Complete Pack (.zip)", "zip", True),
        ("samples/ddpg/W4-2_openapi.yaml", "OpenAPI (.yaml)", "api", True),
        ("samples/ddpg/W4-2_Database_Schema.sql", "SQL DDL (.sql)", "sql", True),
        ("samples/ddpg/W4-4_UAT_Plan_24_Test_Cases.csv", "24 UAT Cases (.csv)", "csv", True),
    ],
    "Sales-data-analysis": [
        ("samples/projects/Sales-data-analysis/Sales_Data_Analysis_Brief.pdf", "Brief PDF", "pdf", True),
        ("samples/projects/Sales-data-analysis/Sales_Data_SQL_Scripts.zip", "50 SQL Scripts (.zip)", "zip", True),
        ("samples/projects/Sales-data-analysis/problem_10_sample.sql", "Sample (.sql)", "sql", True),
    ],
    "Loan-data-analytics": [
        ("samples/projects/Loan-data-analytics/Loan_Data_Analytics_Brief.pdf", "Brief PDF", "pdf", True),
        ("samples/projects/Loan-data-analytics/Loan_Data_SQL_Scripts.zip", "38 SQL Scripts (.zip)", "zip", True),
        ("samples/projects/Loan-data-analytics/Statewise_Loan_Performance_Sample.sql", "Sample (.sql)", "sql", True),
    ],
    "Sales-Forecasting-Report": [
        ("samples/projects/Sales-Forecasting-Report/Sales_Forecasting_Report_Brief.pdf", "Brief PDF", "pdf", True),
        ("samples/projects/Sales-Forecasting-Report/Sales_Forecasting_Report.pbix", "Power BI (.pbix)", "bi", True),
        ("samples/projects/Sales-Forecasting-Report/sales_data.csv", "Dataset (.csv)", "csv", True),
    ],
    "Hr-data-analysis": [
        ("samples/projects/Hr-data-analysis/Hr_Data_Analysis_Brief.pdf", "Brief PDF", "pdf", True),
        ("samples/projects/Hr-data-analysis/Hr_Data_Analysis_Metrics_Guide.pdf", "Metrics PDF", "pdf", True),
        ("samples/projects/Hr-data-analysis/Hr_Data_Analysis.pbix", "Power BI (.pbix)", "bi", True),
    ],
    "Business_Insights_Report": [
        ("samples/projects/Business_Insights_Report/Business_Insights_Report_Brief.pdf", "Brief PDF", "pdf", True),
        ("samples/projects/Business_Insights_Report/business-sql-analysis.sql", "SQL (.sql)", "sql", True),
        ("samples/projects/Business_Insights_Report/business-analysis.py", "Python (.py)", "api", True),
        ("samples/projects/Business_Insights_Report/Business_Insights_Report.pbix", "Power BI (.pbix)", "bi", True),
    ],
    "gamezone-business-intelligence": [
        ("samples/projects/gamezone-business-intelligence/GameZone_BI_Executive_Brief.pdf", "Brief PDF", "pdf", True),
        ("samples/projects/gamezone-business-intelligence/GameZone_BI_Package.zip", "BI Package (.zip)", "zip", True),
        ("samples/projects/gamezone-business-intelligence/analytics_queries_foundational.sql", "SQL (.sql)", "sql", True),
    ],
    "MetaLayer": [
        ("samples/projects/MetaLayer/MetaLayer_Architecture_Brief.pdf", "Brief PDF", "pdf", True),
        ("samples/projects/MetaLayer/MetaLayer_DAGs_and_Configs.zip", "DAGs & Configs (.zip)", "zip", True),
        ("samples/projects/MetaLayer/01_bronze_layer_docker_sample.py", "Bronze DAG (.py)", "api", True),
    ],
    "ClinChat-style-RAG-app": [
        ("samples/projects/ClinChat-style-RAG-app/ClinChat_RAG_Architecture_Brief.pdf", "Brief PDF", "pdf", True),
        ("samples/projects/ClinChat-style-RAG-app/ClinChat_RAG_Source_Pack.zip", "Source Pack (.zip)", "zip", True),
        ("samples/projects/ClinChat-style-RAG-app/ClinChat_API_Roadmap.md", "API Roadmap (.md)", "word", True),
    ],
    "daily_post": [
        ("samples/projects/daily_post/Daily_Posts_Workflow_Brief.pdf", "Brief PDF", "pdf", True),
        ("samples/projects/daily_post/BA_Field_Guide.pdf", "BA Field Guide PDF", "pdf", True),
        ("samples/projects/daily_post/excel_dashboards.xlsx", "Excel (.xlsx)", "xlsx", True),
        ("samples/projects/daily_post/analysis.py", "Python (.py)", "api", True),
    ],
}

PROJECT_META = {
    "Data-Driven-Payment-Gateway-Requirements": ("Analyzed 99,441 orders (DuckDB/Snowflake) &amp; authored BR-01..06, FR-01..10, OpenAPI 3.0 &amp; PG DDL", "SQL, Python, OpenAPI 3.0, BPMN", "Gateway failover &gt;= R$ 302.80, split-pay recovery &amp; modeled R$ 53,271 Net Y1 ROI"),
    "Sales-data-analysis": ("Regional sales and product data analysis", "PostgreSQL, Aggregate Queries", "Summary tables of top revenue drivers and regional patterns"),
    "Loan-data-analytics": ("Loan risk and repayment profiling", "SQL, Risk Analysis", "Identified risk patterns across loan grades and terms"),
    "Sales-Forecasting-Report": ("Monthly profit and sales trend analysis", "Excel, Business Reporting", "Structured quarterly metrics for operational planning"),
    "Hr-data-analysis": ("Workforce turnover &amp; tenure analytics", "Power BI, DAX, Data Modeling", "Interactive HR dashboard tracking retention &amp; performance"),
    "Business_Insights_Report": ("Executive business KPI &amp; margin modeling", "Power BI, KPI Dashboards", "Standardized monthly profit &amp; sales metrics across units"),
    "gamezone-business-intelligence": ("User retention &amp; monetization event analysis", "SQL, Business Intelligence", "Identified drop-off stages in player lifecycle"),
    "MetaLayer": ("Multi-tier ETL pipeline architecture", "Python, Staged Ingestion", "Organised data transformation layers with error tracking"),
    "ClinChat-style-RAG-app": ("Experimental RAG question-answering prototype", "Python, Vector Search", "Traceable chunk reference retrieval with guardrails"),
    "daily_post": ("Business analysis documentation templates", "Technical Writing, Markdown", "Reusable BRD, user story &amp; acceptance criteria templates"),
}

_n = itertools.count()
def repo_of(u): return u[len(GH):].split("/")[0]

LOCAL_PROJECT_IMAGES = {
    "Data-Driven-Payment-Gateway-Requirements": "assets/projects/Data-Driven-Payment-Gateway-Requirements.png",
    "Sales-data-analysis": "assets/projects/Sales-data-analysis.png",
    "Loan-data-analytics": "assets/projects/Loan-data-analytics.png",
    "Sales-Forecasting-Report": "assets/projects/Sales-Forecasting-Report.jpg",
    "Business_Insights_Report": "assets/projects/Business_Insights_Report.jpg",
    "Hr-data-analysis": "assets/projects/Hr-data-analysis.png",
    "ClinChat-style-RAG-app": "assets/projects/ClinChat-style-RAG-app.png",
    "gamezone-business-intelligence": "assets/projects/gamezone-business-intelligence.png",
    "MetaLayer": "assets/projects/MetaLayer.png",
    "daily_post": "assets/projects/daily_post.png"
}

ZOOM_ICO = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="#38bdf8" fill-opacity="0.25" stroke="#2563eb" stroke-width="2.2"/><line x1="16.5" y1="16.5" x2="21" y2="21" stroke="#4f46e5" stroke-width="2.5" stroke-linecap="round"/><circle cx="9" cy="9" r="1.5" fill="#fde047"/></svg>'

def pcard(c, i=0, base=0.0):
    k, cat, t, d, tg, u = c
    repo = repo_of(u)
    img_src = LOCAL_PROJECT_IMAGES.get(repo, f"{GHIMG}{repo}")
    img = f'<img src="{img_src}" alt="Screenshot preview of {html.escape(t)} ({html.escape(cat)})" width="1200" height="750" loading="lazy" decoding="async">'
    lbl = f'View repository for {html.escape(t)} on GitHub (opens in new tab)' if k != 'writing' else f'Read notes for {html.escape(t)} on GitHub (opens in new tab)'
    txt = 'Read notes' if k == 'writing' else 'View repository'
    meta = PROJECT_META.get(repo)
    meta_html = ""
    if meta:
        did, tls, outc = meta
        meta_html = f'''<div class="pcard-meta-table">
<div class="pcard-meta-row"><span class="pcard-meta-label">What I did:</span><span>{did}</span></div>
<div class="pcard-meta-row"><span class="pcard-meta-label">Tools:</span><span>{tls}</span></div>
<div class="pcard-meta-row"><span class="pcard-meta-label">Outcome:</span><span>{outc}</span></div>
</div>'''
    sample_href = "samples/index.html#ddpg" if k == "case-study" else ("samples/index.html#power-bi" if repo == "Hr-data-analysis" else "")
    extra_link = f'<a class="more" href="{sample_href}" style="color:var(--accent-2)">BA deliverables &rarr;</a>' if sample_href else ""
    dl_items = PROJECT_FILES.get(repo, [])
    dl_btns = "".join(
        flink(href, label, ico_t, download=dl, target_blank=not dl, doc_title=f"{t} - {label}")
        for href, label, ico_t, dl in dl_items
    )
    dl_bar = f'<div class="pcard-downloads" role="group" aria-label="Downloadable files for {esc(t)}">{dl_btns}</div>' if dl_btns else ""
    foot_html = f'<div class="pcard-foot"><div class="pcard-foot-links"><a class="more" href="{u}" target="_blank" rel="noopener noreferrer" aria-label="{lbl}">GitHub URL &#8599;<span class="sr-only"> (opens in new tab)</span></a>{extra_link}</div>{dl_bar}</div>'
    lead_cls = " pcard-lead" if k == "case-study" else ""
    badge_html = '<span class="project-transparency-badge badge-executed">Executed GitHub Case Study</span>' if k == "case-study" else '<span class="project-transparency-badge">Repository Sample</span>'
    return f'''<article class="card pcard{lead_cls} magic-card {rv(i, base)}" data-cat="{k}"><div class="thumb browser-frame"><div class="bf-bar" aria-hidden="true"><span class="bf-dot red"></span><span class="bf-dot yellow"></span><span class="bf-dot green"></span><span class="bf-url">{repo}</span></div><div class="bf-viewport"><span class="ph">{F.mini("m" + str(next(_n)))}<em>{esc(t)}</em></span>{img}</div></div><div class="pbody">{badge_html}<span class="cat">{esc(cat)}</span><h3>{esc(t)}</h3><p>{d}</p>{meta_html}{tags(tg)}{foot_html}</div></article>'''

TRACE = [
    ("BR-01", "Single operational view", ["FR-002", "FR-004"], ["US-01", "US-03"], ["TC-001", "TC-002"]),
    ("BR-02", "Identify unmatched records", ["FR-005", "FR-006", "FR-007"], ["US-03", "US-04"], ["TC-003", "TC-004", "TC-005"]),
    ("BR-03", "Assign, comment and resolve", ["FR-008", "FR-009", "FR-010", "FR-011"], ["US-05", "US-06", "US-07"], ["TC-006", "TC-007", "TC-008"]),
]

def _ids(items):
    return '<span class="idrow">' + "".join(f'<span class="id" data-id="{i}">{i}</span>' for i in items) + '</span>'

def trace():
    rows = ""
    for br, label, frs, uss, tcs in TRACE:
        links = " ".join([br] + frs + uss + tcs)
        aria_lbl = f"{br}: {label}. Links to {', '.join(frs)}, {', '.join(uss)}, {', '.join(tcs)}"
        rows += (f'<tr tabindex="0" data-links="{links}" aria-label="{aria_lbl}">'
                 f'<th scope="row"><span class="id" data-id="{br}">{br}</span><br>{label}</th>'
                 f'<td>{_ids(frs)}</td><td>{_ids(uss)}</td><td>{_ids(tcs)}</td></tr>\n')
    return (f'''<div class="trace hero-slider" id="heroSlider" data-tilt role="region" aria-label="PayTrack deliverables showcase">
<div class="trace-top slider-top">
  <div class="slider-tabs" role="tablist" aria-label="Deliverable slides">
    <button class="slider-tab is-active" role="tab" id="tab-0" aria-selected="true" aria-controls="slide-0" data-slide="0" tabindex="0" type="button"><span class="tab-ico-pill ico-trace"><svg class="tab-ico" viewBox="0 0 24 24" width="13" height="13" fill="none" aria-hidden="true"><circle cx="6" cy="6" r="3" fill="#2563eb"/><circle cx="6" cy="18" r="3" fill="#10b981"/><circle cx="18" cy="12" r="3" fill="#f59e0b"/><path d="M8.5 7.5l6.5 3.5m-6.5 5.5l6.5-3.5" stroke="#ffffff" stroke-width="1.8"/></svg></span><span class="tab-txt">Traceability</span></button>
    <button class="slider-tab" role="tab" id="tab-1" aria-selected="false" aria-controls="slide-1" data-slide="1" tabindex="-1" type="button"><span class="tab-ico-pill ico-story"><svg class="tab-ico" viewBox="0 0 24 24" width="13" height="13" fill="none" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" fill="#7c3aed"/><polyline points="14 2 14 8 20 8" fill="#c4b5fd"/><rect x="7" y="12" width="6" height="1.8" rx="0.9" fill="#facc15"/></svg></span><span class="tab-txt">User story</span></button>
    <button class="slider-tab" role="tab" id="tab-2" aria-selected="false" aria-controls="slide-2" data-slide="2" tabindex="-1" type="button"><span class="tab-ico-pill ico-api"><svg class="tab-ico" viewBox="0 0 24 24" width="13" height="13" fill="none" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="3" fill="#0f766e"/><polyline points="15 16 19 12 15 8" stroke="#34d399" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><polyline points="9 8 5 12 9 16" stroke="#38bdf8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><line x1="13" y1="7" x2="11" y2="17" stroke="#facc15" stroke-width="1.8"/></svg></span><span class="tab-txt">REST API</span></button>
    <button class="slider-tab" role="tab" id="tab-3" aria-selected="false" aria-controls="slide-3" data-slide="3" tabindex="-1" type="button"><span class="tab-ico-pill ico-sql"><svg class="tab-ico" viewBox="0 0 24 24" width="13" height="13" fill="none" aria-hidden="true"><ellipse cx="12" cy="5" rx="8" ry="2.5" fill="#38bdf8"/><path d="M20 5v6c0 1.5-3.6 2.5-8 2.5s-8-1-8-2.5V5" fill="#0284c7"/><path d="M20 11v6c0 1.5-3.6 2.5-8 2.5s-8-1-8-2.5v-6" fill="#1d4ed8"/><path d="M12 9l2 3h-4l2-3z" fill="#fde047"/></svg></span><span class="tab-txt">SQL logic</span></button>
  </div>
  <div class="slider-subbar">
    <div class="subbar-status"><span class="subbar-dot" aria-hidden="true"></span><span>PAYTRACK ARTIFACT SPEC</span></div>
    <div class="slider-nav-ctrls">
      <button class="slider-arrow" id="slidePrev" type="button" aria-label="Previous slide"><svg viewBox="0 0 24 24" width="12" height="12" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#2563eb" fill-opacity="0.15"/><polyline points="14 17 9 12 14 7" stroke="#2563eb" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
      <div class="slider-dots" role="group" aria-label="Slide indicators">
        <button class="s-dot is-active" type="button" data-slide="0" aria-label="Slide 1" aria-pressed="true"></button>
        <button class="s-dot" type="button" data-slide="1" aria-label="Slide 2" aria-pressed="false"></button>
        <button class="s-dot" type="button" data-slide="2" aria-label="Slide 3" aria-pressed="false"></button>
        <button class="s-dot" type="button" data-slide="3" aria-label="Slide 4" aria-pressed="false"></button>
      </div>
      <button class="slider-arrow" id="slideNext" type="button" aria-label="Next slide"><svg viewBox="0 0 24 24" width="12" height="12" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#2563eb" fill-opacity="0.15"/><polyline points="10 17 15 12 10 7" stroke="#2563eb" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
      <button class="slider-arrow" id="slidePauseBtn" type="button" aria-label="Pause slide rotation" aria-pressed="false"><svg viewBox="0 0 24 24" width="12" height="12" fill="none" aria-hidden="true"><rect x="6" y="4" width="4" height="16" rx="1.5" fill="#f59e0b"/><rect x="14" y="4" width="4" height="16" rx="1.5" fill="#ef4444"/></svg></button>
      <span class="slider-counter" id="slideCount">1 / 4</span>
    </div>
  </div>
</div>

<div class="slider-slides">
  <!-- Slide 1: Traceability matrix -->
  <div class="slider-slide is-active" id="slide-0" role="tabpanel" aria-labelledby="tab-0" data-index="0">
    <div class="slide-subhead"><b>PayTrack traceability extract</b><span>Fictional sample &bull; Hover, tap or focus a row to trace</span></div>
    <div class="tbl-wrap" tabindex="0" role="region" aria-label="PayTrack Traceability Table"><table><thead><tr><th scope="col">Business requirement</th><th scope="col">Functional</th><th scope="col">Stories</th><th scope="col">Tests</th></tr></thead><tbody>
{rows}</tbody></table></div>
    <div class="trace-foot">Every requirement links forward to a story and a test. <a href="samples/index.html">Open the samples &rarr;</a></div>
  </div>

  <!-- Slide 2: User story &amp; BDD -->
  <div class="slider-slide" id="slide-1" role="tabpanel" aria-labelledby="tab-1" data-index="1" hidden>
    <div class="slide-subhead"><b>US-04: Automated Exception Record Creation</b><span>User story &bull; Gherkin acceptance criteria &bull; Sprint 24</span></div>
    <div class="slide-content-wrap">
      <div class="us-story-card">
        <div class="us-meta"><span class="kwd-tag kwd-story">USER STORY US-04</span><span class="mono-meta">Priority: Must &bull; Traceability: BR-02 / FR-007</span></div>
        <p class="us-text"><b>As an</b> Operations Analyst,<br><b>I want</b> exceptions created for unmatched records,<br><b>So that</b> work is not lost in manual trackers and breaches are prevented before gateway cutoff.</p>
      </div>
      <div class="bdd-block">
        <div class="bdd-head"><span class="kwd-tag kwd-bdd">GHERKIN SCENARIO</span><span class="mono-meta">Scenario: Unmatched gateway authorization code</span></div>
        <div class="bdd-code">
          <div class="bdd-line"><span class="bdd-kw">Given</span> <span class="bdd-tx">internal order #1089 has status <mark class="m-val">'PAID'</mark> via Razorpay</span></div>
          <div class="bdd-line"><span class="bdd-kw">When</span> <span class="bdd-tx">bank settlement feed arrives with missing authorization code</span></div>
          <div class="bdd-line"><span class="bdd-kw">Then</span> <span class="bdd-tx">generate exception record with severity <mark class="m-warn">'HIGH'</mark></span></div>
          <div class="bdd-line"><span class="bdd-kw">And</span> <span class="bdd-tx">route to triage queue with a 4-hour SLA timer</span></div>
        </div>
      </div>
    </div>
    <div class="trace-foot">Gherkin criteria ready for Cucumber/BDD automation. <a href="samples/index.html#user-stories">View stories &rarr;</a></div>
  </div>

  <!-- Slide 3: REST API flow -->
  <div class="slider-slide" id="slide-2" role="tabpanel" aria-labelledby="tab-2" data-index="2" hidden>
    <div class="slide-subhead"><b>PayTrack REST API &amp; Webhook Integration</b><span>POST /v1/payments/verify &bull; Idempotent contract</span></div>
    <div class="slide-content-wrap">
      <div class="api-pipeline">
        <div class="api-node">
          <span class="node-step">01</span>
          <div class="node-info">
            <div class="node-top-row">
              <span class="node-verb verb-post">POST</span>
              <span class="node-path">/payments/verify</span>
            </div>
            <span class="node-detail">Idempotency-Key &bull; 200</span>
          </div>
        </div>
        <div class="api-arrow" aria-hidden="true">&rarr;</div>
        <div class="api-node">
          <span class="node-step">02</span>
          <div class="node-info">
            <div class="node-top-row">
              <span class="node-verb verb-event">EVENT</span>
              <span class="node-path">webhook.captured</span>
            </div>
            <span class="node-detail">HMAC-SHA256 verified</span>
          </div>
        </div>
        <div class="api-arrow" aria-hidden="true">&rarr;</div>
        <div class="api-node">
          <span class="node-step">03</span>
          <div class="node-info">
            <div class="node-top-row">
              <span class="node-verb verb-match">RECON</span>
              <span class="node-path">Daily Batch Recon</span>
            </div>
            <span class="node-detail">99.8% match (1.4K tx)</span>
          </div>
        </div>
      </div>
      <div class="schema-preview term-card">
        <div class="schema-head term-head">
          <div class="term-dots" aria-hidden="true"><span class="t-red"></span><span class="t-yellow"></span><span class="t-green"></span></div>
          <span class="kwd-tag kwd-api">PAYLOAD CONTRACT</span>
          <span class="mono-meta">application/json</span>
          <button class="btn btn-ghost copy-btn" id="copyJsonBtn" type="button" aria-label="Copy JSON schema" data-target="#schemaJsonCode">Copy JSON</button>
        </div>
        <pre class="schema-json" tabindex="0" role="region" aria-label="JSON Response Schema"><code id="schemaJsonCode">&#123;
  <span class="j-k">"batch_id"</span>: <span class="j-s">"REC-2026-9420"</span>,
  <span class="j-k">"total_records"</span>: <span class="j-n">1423</span>,
  <span class="j-k">"matched"</span>: <span class="j-n">1420</span>,
  <span class="j-k">"unmatched_exceptions"</span>: <span class="j-n">3</span>,
  <span class="j-k">"match_rate_pct"</span>: <span class="j-n">99.8</span>,
  <span class="j-k">"sla_status"</span>: <span class="j-s">"WITHIN_SLA"</span>
&#125;</code></pre>
      </div>
    </div>
    <div class="trace-foot">Documented with OpenAPI 3.0 &amp; Postman collections. <a href="samples/index.html#rest-api">View API specs &rarr;</a></div>
  </div>

  <!-- Slide 4: SQL query -->
  <div class="slider-slide" id="slide-3" role="tabpanel" aria-labelledby="tab-3" data-index="3" hidden>
    <div class="slide-subhead"><b>PostgreSQL Exception Detection Query</b><span>Extracts from PayTrack PostgreSQL query templates</span></div>
    <div class="slide-content-wrap">
      <div class="sql-code-box term-card">
        <div class="sql-head term-head">
          <div class="term-dots" aria-hidden="true"><span class="t-red"></span><span class="t-yellow"></span><span class="t-green"></span></div>
          <span class="kwd-tag kwd-sql">SQL SCRIPT</span>
          <span class="mono-meta">sample_reconciliation_queries.sql</span>
          <button class="btn btn-ghost copy-btn" id="copySqlBtn" type="button" aria-label="Copy SQL query" data-target="#sqlViewCode">Copy SQL</button>
        </div>
        <pre class="sql-view" tabindex="0" role="region" aria-label="SQL Script"><code id="sqlViewCode"><span class="s-c">-- Identify unmatched records breaching 4-hour triage SLA</span>
<span class="s-k">SELECT</span> pt.payment_id, pt.amount, ge.amount <span class="s-k">AS</span> gateway_amount,
       ROUND(CAST(EXTRACT(EPOCH <span class="s-k">FROM</span> (CURRENT_TIMESTAMP - ec.created_at)) / 3600.0 <span class="s-k">AS</span> numeric), 1) <span class="s-k">AS</span> hours_open,
       <span class="s-k">CASE</span>
         <span class="s-k">WHEN</span> ge.event_id <span class="s-k">IS NULL THEN</span> <span class="s-s">'MISSING_GATEWAY_EVENT'</span>
         <span class="s-k">WHEN</span> pt.amount &lt;&gt; ge.amount <span class="s-k">THEN</span> <span class="s-s">'AMOUNT_MISMATCH'</span>
         <span class="s-k">ELSE</span> <span class="s-s">'OTHER'</span>
       <span class="s-k">END AS</span> mismatch_reason
<span class="s-k">FROM</span> PAYMENT_TRANSACTION pt
<span class="s-k">LEFT JOIN</span> GATEWAY_EVENT ge <span class="s-k">ON</span> pt.payment_id = ge.payment_id
<span class="s-k">JOIN</span> EXCEPTION_CASE ec <span class="s-k">ON</span> pt.payment_id = ec.payment_id
<span class="s-k">WHERE</span> pt.status = <span class="s-s">'UNMATCHED'</span> <span class="s-k">AND</span> ec.case_status &lt;&gt; <span class="s-s">'RESOLVED'</span>
<span class="s-k">ORDER BY</span> hours_open <span class="s-k">DESC LIMIT</span> 4;</code></pre>
      </div>
    </div>
    <div class="trace-foot">Extracts from PayTrack PostgreSQL query templates. <a href="samples/index.html#sql">View SQL repository &rarr;</a></div>
  </div>
</div>
</div>''')

def marquee():
    items = "".join(f"<li>{i}</li>" for i in MARQ_ITEMS)
    return f'''<section class="marq-wrap rv" aria-label="Core competencies marquee">
<button class="marq-toggle icon-only" id="marqToggle" type="button" aria-label="Toggle marquee animation" aria-pressed="false"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><rect x="5" y="4" width="5" height="16" rx="1.5" fill="#06b6d4"/><rect x="14" y="4" width="5" height="16" rx="1.5" fill="#8b5cf6"/></svg></button>
<div class="marq"><ul class="marq-track">{items}</ul><ul class="marq-track" aria-hidden="true">{items}</ul></div>
</section>'''

ICO_PHASE1 = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="#2563eb" fill-opacity="0.2" stroke="#2563eb" stroke-width="2"/><line x1="21" y1="21" x2="16" y2="16" stroke="#38bdf8" stroke-width="2.5" stroke-linecap="round"/><circle cx="11" cy="11" r="2.5" fill="#fbbf24"/></svg>'
ICO_PHASE2 = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" fill="#7c3aed"/><polyline points="14 2 14 8 20 8" fill="#c4b5fd"/><rect x="7" y="11" width="10" height="2" rx="1" fill="#ffffff"/><rect x="7" y="15" width="6" height="2" rx="1" fill="#fde047"/></svg>'
ICO_PHASE3 = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><path d="M12 2L4 5v6c0 5.5 3.8 10.7 8 12 4.2-1.3 8-6.5 8-12V5l-8-3z" fill="#0d9488"/><polyline points="8 12 11 15 16 9" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><circle cx="12" cy="5" r="1.5" fill="#fde047"/></svg>'
ICO_PHASE4 = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#059669"/><path d="M12 6l2 4 4.5.5-3.5 3 1 4.5-4-2.5-4 2.5 1-4.5-3.5-3 4.5-.5z" fill="#fde047"/></svg>'

METHOD_STEPS = [
    (1, "Phase 1: Discover", "Workshops turn scattered requests into one agreed problem statement with assumptions, constraints and named decision owners.", ICO_PHASE1, 20, "+", "workshops run"),
    (2, "Phase 2: Define", "BRD and FRD, business rules, user stories and acceptance criteria, linked to process, API and data flows.", ICO_PHASE2, 2, "", "payment-gateway integrations documented"),
    (3, "Phase 3: Validate", "Traceability from requirement to test, UAT scenarios, expected results and defect triage with QA &amp; Engineering.", ICO_PHASE3, 0, "", "critical defects reported at release"),
    (4, "Phase 4: Hand over", "Business rules, data dictionaries and field mappings are maintained in Confluence and Excel so delivery teams work from one source.", ICO_PHASE4, 100, "%", "RTM coverage maintained")
]

SERVICE_STEPS = [
    (1, "Phase 1: Understand", "Discuss the problem, users, data or systems, constraints, deadlines and what success looks like.", ICO_PHASE1, None, "", "1–2 days &bull; Alignment workshop"),
    (2, "Phase 2: Scope", "Agree deliverables, assumptions, dependencies, review points, responsibilities and a practical timeline.", ICO_PHASE2, None, "", "2–4 days &bull; Scope agreement"),
    (3, "Phase 3: Deliver", "Share drafts, analysis or requirements in checkpoints; collect feedback and resolve agreed changes.", ICO_PHASE3, None, "", "1–3 weeks &bull; Review checkpoints"),
    (4, "Phase 4: Hand over", "Review against acceptance criteria and provide agreed documents, findings or handover notes.", ICO_PHASE4, None, "", "2–3 days &bull; Deliverable sign-off")
]

def make_steps(items):
    out = []
    total = len(items)
    phase_links = {
        1: ("Discovery Workshop MoM &amp; Decisions", "samples/index.html#discovery"),
        2: ("BRD &amp; FRD Specifications", "samples/index.html#brd"),
        3: ("RTM &amp; Test Scenarios", "samples/index.html#uat"),
        4: ("Traceability Matrix (RTM)", "samples/index.html#rtm"),
    }
    for i, (num, title, desc, icon_svg, stat_val, stat_suf, stat_lbl) in enumerate(items):
        link_html = ""
        if num in phase_links and total == 4:
            pl_title, pl_href = phase_links[num]
            link_html = f'<div class="step-link-wrap"><a class="step-link" href="{pl_href}">Inspect {pl_title} &rarr;</a></div>'
        out.append(f'''<li class="step-card step-{num} {rv(i)}">
<div class="step-top">
<div class="step-badge" aria-hidden="true">
<span class="step-num">0{num}</span>
<span class="step-ico">{icon_svg}</span>
</div>
<span class="step-phase-label">Phase {num} of {total}</span>
</div>
<div class="step-head-row">
<h3>{title.split(': ', 1)[1] if ': ' in title else title}</h3>
</div>
<p>{desc}</p>
<div class="step-metric-foot">
<span class="step-metric-chip">{(f'<b data-count="{stat_val}" data-suf="{stat_suf}">{stat_val}{stat_suf}</b> ') if stat_val is not None else ''}<span>{stat_lbl}</span></span>
</div>
{link_html}
</li>''')
    return "".join(out)

BA_WORKFLOW = [
    ("Stakeholder Mgmt", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><circle cx="8" cy="8" r="4" fill="#2563eb"/><circle cx="16" cy="8" r="4" fill="#8b5cf6"/><circle cx="12" cy="16" r="4" fill="#f59e0b"/><path d="M8 8l4 8M16 8l-4 8M8 8h8" stroke="#ffffff" stroke-width="1.5"/></svg>', "Facilitated 20+ workshops with 13+ cross-functional stakeholders"),
    ("Requirements Elicitation", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><circle cx="10" cy="10" r="6" fill="#f59e0b" fill-opacity="0.25" stroke="#d97706" stroke-width="2"/><line x1="14.5" y1="14.5" x2="20" y2="20" stroke="#f59e0b" stroke-width="2.5" stroke-linecap="round"/><circle cx="10" cy="10" r="2.5" fill="#38bdf8"/></svg>', "Captured requirements across 4 business units"),
    ("BRD / FRD Specs", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" fill="#1d4ed8"/><polyline points="14 2 14 8 20 8" fill="#60a5fa"/><rect x="7" y="11" width="10" height="2" rx="1" fill="#ffffff"/><rect x="7" y="15" width="6" height="2" rx="1" fill="#fde047"/></svg>', "Documented BRDs, FRDs, SRS, use cases and compliance requirements"),
    ("User Stories &amp; BDD", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="3" fill="#0f766e"/><path d="M7 12l3 3 7-7" stroke="#34d399" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="18" cy="18" r="2" fill="#facc15"/></svg>', "Wrote Given/When/Then (BDD) acceptance criteria"),
    ("Traceability (RTM)", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><circle cx="8" cy="8" r="5" stroke="#4f46e5" stroke-width="2" fill="#818cf8" fill-opacity="0.2"/><circle cx="16" cy="16" r="5" stroke="#10b981" stroke-width="2" fill="#34d399" fill-opacity="0.2"/><line x1="11.5" y1="11.5" x2="12.5" y2="12.5" stroke="#fbbf24" stroke-width="3" stroke-linecap="round"/></svg>', "Maintained requirements traceability (RTM) through delivery"),
    ("Scope &amp; Impact", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><polygon points="12 2 15 9 22 9 17 14 19 21 12 17 5 21 7 14 2 9 9 9" fill="#f59e0b" stroke="#d97706" stroke-width="1.2"/><circle cx="12" cy="12" r="3" fill="#ef4444"/></svg>', "Managed 12+ change requests with formal impact assessments")
]

PROCESS_WORKFLOW = [
    ("AS&#8209;IS / TO&#8209;BE", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><circle cx="5" cy="12" r="3" fill="#ef4444"/><path d="M9 12h8" stroke="#38bdf8" stroke-width="2.2" stroke-linecap="round"/><polygon points="16 9 20 12 16 15" fill="#10b981"/><circle cx="20" cy="12" r="1.5" fill="#ffffff"/></svg>', "Saved 2 weeks per improvement cycle using Lean and Six Sigma methods"),
    ("Process Mapping (BPMN / UML)", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><circle cx="5" cy="5" r="3" fill="#f43f5e"/><polygon points="14 2 17 5 14 8 11 5" fill="#f59e0b"/><rect x="12" y="12" width="7" height="6" rx="1.5" fill="#10b981"/><path d="M8 5h3M14 8v4" stroke="#38bdf8" stroke-width="1.8" stroke-linecap="round"/></svg>', "Mapped AS-IS / TO-BE business processes and UML system flows"),
    ("Root Cause Analysis", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#c026d3" fill-opacity="0.15" stroke="#c026d3" stroke-width="2"/><line x1="6" y1="12" x2="18" y2="12" stroke="#d946ef" stroke-width="2"/><polyline points="10 7 12 12 10 17" stroke="#f59e0b" stroke-width="2"/><circle cx="12" cy="12" r="2.5" fill="#facc15"/></svg>', "Fishbone &amp; 5-Why root cause analysis on recurring SLA shortfalls"),
    ("Business Rules", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" fill="#2563eb"/><polyline points="14 2 14 8 20 8" fill="#93c5fd"/><path d="M8 14l2.5 2.5 5.5-5.5" stroke="#facc15" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>', "Maintained business rules and data dictionaries in Confluence and Excel"),
    ("Data Mapping", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><rect x="3" y="4" width="5" height="16" rx="1.5" fill="#8b5cf6"/><rect x="16" y="4" width="5" height="16" rx="1.5" fill="#06b6d4"/><path d="M8 8l8 4M8 16l8-4" stroke="#f97316" stroke-width="1.8" stroke-linecap="round"/><circle cx="8" cy="8" r="1.5" fill="#facc15"/><circle cx="16" cy="12" r="1.5" fill="#facc15"/></svg>', "JSON/XML payloads, data dictionaries and field mappings for 2 payment gateways"),
    ("MoSCoW Priorities", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><rect x="2" y="14" width="4.5" height="7" rx="1" fill="#ef4444"/><rect x="7.5" y="9" width="4.5" height="12" rx="1" fill="#f59e0b"/><rect x="13" y="5" width="4.5" height="16" rx="1" fill="#0ea5e9"/><rect x="18.5" y="2" width="4.5" height="19" rx="1" fill="#64748b"/></svg>', "Prioritized requirements across 4 modules and challenged 3 feature requests lacking business justification")
]

AGILE_WORKFLOW = [
    ("Agile / Scrum", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" stroke="#a855f7" stroke-width="2.5" stroke-dasharray="8 4"/><polygon points="12 4 16 8 12 12" fill="#06b6d4"/><polygon points="12 20 8 16 12 12" fill="#10b981"/><circle cx="12" cy="12" r="2.5" fill="#facc15"/></svg>', "Agile / Scrum and SAFe delivery across 2 SAFe releases"),
    ("Sprint Planning", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2.5" fill="#0284c7"/><rect x="3" y="4" width="18" height="5" rx="2" fill="#0369a1"/><circle cx="7" cy="6.5" r="1" fill="#ffffff"/><circle cx="17" cy="6.5" r="1" fill="#ffffff"/><circle cx="12" cy="14" r="3" fill="#fde047"/><path d="M12 12.5v1.5l1 1" stroke="#0284c7" stroke-width="1.5"/></svg>', "Three Amigos sessions and sprint planning"),
    ("Backlog Refinement", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><rect x="3" y="4" width="18" height="4" rx="1.5" fill="#f59e0b"/><rect x="3" y="10" width="14" height="4" rx="1.5" fill="#8b5cf6"/><rect x="3" y="16" width="10" height="4" rx="1.5" fill="#3b82f6"/><circle cx="19" cy="12" r="2" fill="#10b981"/></svg>', "JIRA &amp; Azure DevOps backlog refinement and MoSCoW priority across 4 modules"),
    ("UAT Coordination", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2" fill="#059669"/><rect x="7" y="2" width="10" height="4" rx="1" fill="#34d399"/><polyline points="8 13 11 16 16 10" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>', "Coordinated SIT, UAT and regression testing across 350+ test cases (Marolix) and 50+ (Iinfocomm)"),
    ("Defect Triage", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9.5" fill="#f43f5e" fill-opacity="0.15" stroke="#f43f5e" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="#e11d48"/><path d="M7 8l3 2M17 8l-3 2M7 16l3-2M17 16l-3-2M5 12h3M16 12h3" stroke="#f59e0b" stroke-width="1.8" stroke-linecap="round"/></svg>', "Supported JIRA defect triage with QA and Engineering; zero critical defects reported"),
    ("Change Management", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><circle cx="9" cy="10" r="6" fill="#ea580c" fill-opacity="0.25" stroke="#ea580c" stroke-width="2"/><circle cx="15" cy="14" r="5" fill="#8b5cf6" fill-opacity="0.25" stroke="#8b5cf6" stroke-width="2"/><circle cx="9" cy="10" r="2" fill="#facc15"/><circle cx="15" cy="14" r="1.5" fill="#06b6d4"/></svg>', "Assessed requirement impacts for 12+ change requests across 2 SAFe releases")
]

TECH_WORKFLOW = [
    ("REST API Specs", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="3" fill="#0f172a"/><rect x="4" y="7" width="5" height="3" rx="0.8" fill="#10b981"/><rect x="10" y="7" width="7" height="3" rx="0.8" fill="#3b82f6"/><circle cx="6" cy="15" r="1.5" fill="#f97316"/><circle cx="11" cy="15" r="1.5" fill="#facc15"/><circle cx="16" cy="15" r="1.5" fill="#a855f7"/></svg>', "Swagger/OpenAPI contract review, JSON/XML payloads &amp; HTTP status codes"),
    ("SQL (Postgres)", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#336791"/><ellipse cx="12" cy="7" rx="6" ry="2" fill="#60a5fa"/><path d="M6 7v6c0 1.2 2.7 2 6 2s6-.8 6-2V7" stroke="#ffffff" stroke-width="1.2"/><polygon points="12 13 14 16 10 16" fill="#facc15"/></svg>', "Analysed 100,000+ records &amp; query optimization"),
    ("Python (Pandas)", '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M11.9 2C8 2 8.3 3.7 8.3 3.7l.01 1.9h3.7v.5h-5.2S4 6 4 10.2c0 4.2 1.8 4 1.8 4h1.1v-1.5s-.06-1.8 1.8-1.8h3.1s1.7.03 1.7-1.7V6.1S14.3 2 11.9 2zm-1.3 1.2a.7.7 0 1 1 0 1.4.7.7 0 0 1 0-1.4z" fill="#387eb8"/><path d="M12.1 22c3.9 0 3.6-1.7 3.6-1.7l-.01-1.9H12v-.5h5.2s2.8.1 2.8-4.1c0-4.2-1.8-4-1.8-4h-1.1v1.5s.06 1.8-1.8 1.8h-3.1s-1.7-.03-1.7 1.7v3.2s-.8 4.1 1.6 4.1zm1.3-1.2a.7.7 0 1 1 0-1.4.7.7 0 0 1 0 1.4z" fill="#ffe052"/><rect x="8" y="9" width="8" height="6" rx="1" fill="#00c853" fill-opacity="0.8"/></svg>', "Transaction validation and reconciliation analysis (100,000+ records) on Azure"),
    ("Power BI &amp; DAX", '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><rect x="3" y="13" width="4.5" height="9" rx="1.2" fill="#d97706"/><rect x="9.5" y="8" width="4.5" height="14" rx="1.2" fill="#f59e0b"/><rect x="16" y="3" width="4.5" height="19" rx="1.2" fill="#fde047"/><path d="M4 11l6-4 6-2" stroke="#06b6d4" stroke-width="1.5" stroke-linecap="round"/></svg>', "Power BI requirements from Finance and Operations stakeholders"),
    ("JIRA &amp; Confluence", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><path d="M11.5 2a9.5 9.5 0 0 0-9.5 9.5V2h9.5z" fill="#0052cc"/><path d="M22 12.5a9.5 9.5 0 0 1-9.5 9.5H22v-9.5z" fill="#2684ff"/><path d="M11.5 12a9.5 9.5 0 0 0-9.5 9.5v-9.5h9.5z" fill="#0052cc"/><circle cx="17" cy="7" r="2.5" fill="#38bdf8"/></svg>', "JIRA, Confluence, Azure DevOps, Visio &amp; Lucidchart workflows"),
    ("Figma &amp; Postman", '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><path d="M12 12a3 3 0 1 1 6 0 3 3 0 0 1-6 0z" fill="#1abcfe"/><path d="M6 18a3 3 0 0 1 3-3h3v3a3 3 0 1 1-6 0z" fill="#0acf83"/><path d="M12 3v6h3a3 3 0 1 0 0-6h-3z" fill="#ff7262"/><path d="M6 6a3 3 0 0 0 3 3h3V3H9a3 3 0 0 0-3 3z" fill="#f24e1e"/><path d="M6 12a3 3 0 0 0 3 3h3V9H9a3 3 0 0 0-3 3z" fill="#a259ff"/><circle cx="18" cy="18" r="3" fill="#ff6c37"/></svg>', "Wireframe reviews &amp; API response verification")
]

def workflow_tiles(items):
    out = []
    sample_links = {
        "BRD / FRD Specs": "samples/index.html#brd",
        "User Stories &amp; BDD": "samples/index.html#user-stories",
        "Traceability (RTM)": "samples/index.html#rtm",
        "Process Mapping (BPMN / UML)": "samples/index.html#process-flow",
        "REST API Specs": "samples/index.html#rest-api",
        "UAT Coordination": "samples/index.html#uat",
        "SQL (Postgres)": "samples/index.html#sql",
        "Power BI &amp; DAX": "samples/index.html#power-bi",
        "Stakeholder Mgmt": "samples/index.html#discovery",
        "AS&#8209;IS / TO&#8209;BE": "samples/index.html#process-flow",
        "Business Rules": "samples/index.html#frd",
        "Data Mapping": "samples/index.html#rest-api",
        "Scope &amp; Impact": "samples/index.html#rtm",
        "Figma &amp; Postman": "samples/index.html#figma",
    }
    for i, (name, icon, context) in enumerate(items):
        slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
        tile_id = f"tk-ev-{slug}"
        link_target = sample_links.get(name)
        link_btn = f'<a class="tk-link-hint" href="{link_target}">View sample artifact &rarr;</a>' if link_target else ''
        out.append(f'''<div class="tk-tile tk-tile-{slug}">
<button class="tk-toggle" type="button" aria-expanded="false" aria-controls="{tile_id}">
  <span class="tk-ico tk-ico-{slug}" aria-hidden="true">{icon}</span>
  <span class="tk-name">{name}</span>
</button>
<div class="tk-evidence" id="{tile_id}"><span>{context}</span>{link_btn}</div>
</div>''')
    return f'<div class="tk-grid">{"".join(out)}</div>'

def paytrack_wireframe_svg():
    return '''<div class="feat-preview" aria-label="PayTrack Reconciliation UI Preview">
  <div class="wf-browser">
    <div class="wf-browser-bar">
      <div class="wf-browser-dots"><span class="wf-dot red"></span><span class="wf-dot yellow"></span><span class="wf-dot green"></span></div>
      <div class="wf-browser-addr"><span>ops.paytrack.internal/reconciliation</span></div>
      <div class="wf-browser-badge">Illustrative Mock-up</div>
    </div>
    <div class="wf-screen">
      <div class="wf-side">
        <div class="wf-side-logo"><span class="wf-side-icon"></span><span class="wf-side-name">PayTrack</span></div>
        <div class="wf-side-nav">
          <div class="wf-nav-item active"><span class="wf-nav-bullet"></span><span class="wf-nav-txt">Exceptions (2)</span></div>
          <div class="wf-nav-item"><span class="wf-nav-bullet"></span><span class="wf-nav-txt">Transactions</span></div>
          <div class="wf-nav-item"><span class="wf-nav-bullet"></span><span class="wf-nav-txt">Audit Log</span></div>
          <div class="wf-nav-item"><span class="wf-nav-bullet"></span><span class="wf-nav-txt">RTM &amp; Trace</span></div>
        </div>
      </div>
      <div class="wf-main">
        <div class="wf-main-head">
          <div><div class="wf-main-title">Reconciliation Exceptions</div><div class="wf-main-sub">FR-005 &bull; Real-time settlement reconciliation (Fictional Sample &bull; Multi-currency USD / INR)</div></div>
          <div class="wf-main-actions"><button type="button" class="wf-btn" id="wfPauseBtn" aria-label="Pause row cycling" aria-pressed="false">Pause cycle</button><span class="wf-btn wf-btn-primary" aria-hidden="true">Resolve Case</span><span class="wf-btn" aria-hidden="true">Export CSV</span></div>
        </div>
        <div class="wf-kpis">
          <div class="wf-kpi-card"><span class="wf-kpi-val">14.2K</span><span class="wf-kpi-lbl">Daily Txns*</span></div>
          <div class="wf-kpi-card warn"><span class="wf-kpi-val">2</span><span class="wf-kpi-lbl">SLA Breaches*</span></div>
          <div class="wf-kpi-card ok"><span class="wf-kpi-val">99.8%</span><span class="wf-kpi-lbl">Reconciled*</span></div>
        </div>
        <div class="wf-table" id="wireframeTable" role="table" aria-label="Reconciliation Exceptions Table">
          <div class="wf-tr wf-th" role="row"><span role="columnheader">TXN_ID</span><span role="columnheader">GATEWAY</span><span role="columnheader">AMOUNT</span><span role="columnheader">STATUS</span><span role="columnheader">SLA DUE</span></div>
          <div class="wf-tr wf-row-cycle is-active-row" id="wfRow1" role="row"><span class="wf-td-code" role="cell">TXN_9841</span><span role="cell">Stripe API</span><span role="cell">$1,420.00</span><span class="wf-badge-warn" role="cell">WARN (Amount)</span><span role="cell">2h 15m</span></div>
          <div class="wf-tr wf-row-cycle" id="wfRow2" role="row"><span class="wf-td-code" role="cell">TXN_9842</span><span role="cell">Razorpay</span><span role="cell">&#8377;68,500.00</span><span class="wf-badge-ok" role="cell">RECONCILED</span><span role="cell">&mdash;</span></div>
          <div class="wf-tr wf-row-cycle" id="wfRow3" role="row"><span class="wf-td-code" role="cell">TXN_9843</span><span role="cell">Stripe Webhook</span><span role="cell">$3,190.00</span><span class="wf-badge-err" role="cell">ERROR (Feed Missing)</span><span role="cell">Overdue (4h 10m)</span></div>
        </div>
      </div>
    </div>
  </div>
</div>'''

def ddpg_feature_card(wrapper_style="margin-top:24px"):
    """Render the shared featured showcase card for the executed Data-Driven Payment Gateway project."""
    ddpg_repo = GH + "Data-Driven-Payment-Gateway-Requirements"
    return f'''<div class="feat-stage-wrap" style="{wrapper_style}">
<div class="feature featured-paytrack featured-ddpg rv" data-tilt>
<div>
  <span class="cat feat-badge">Executed Case Study &bull; 9.6 / 10 Gate 5 Audit</span>
  <h3>Data-Driven Payment Gateway Requirements &amp; Integration</h3>
  <div class="feat-psr feat-psr-stacked">
    <div class="psr-cell"><span class="psr-lbl">Problem</span><p>Single-gateway flow lacked retry, idempotency &amp; timeout controls, leaving 14.11% Boleto SLA breaches &amp; manual month-end reconciliation.</p></div>
    <div class="psr-cell"><span class="psr-lbl">Role</span><p>Lead BA &amp; Architect: Analyzed 99,441 orders (DuckDB/Snowflake, 6/6 pytest), locked 5 hypotheses, specified BR-01..06, FR-01..10, OpenAPI 3.0 &amp; PG DDL.</p></div>
    <div class="psr-cell"><span class="psr-lbl">Result</span><p>Specified Gateway A/B failover (&gt;= R$ 302.80), atomic split-pay compensation &amp; HMAC webhooks; modeled R$ 53,271 Net Y1 ROI (5.29 mo).</p></div>
  </div>
  <div class="mini-dash-stats">
    <div class="mini-stat"><b>99,441</b><span>Orders Analyzed*</span></div>
    <div class="mini-stat"><b>14.11%</b><span>Boleto Breach (H1)</span></div>
    <div class="mini-stat"><b>R$ 53.3K</b><span>Modeled Net Y1 ROI</span></div>
  </div>
  <div class="disclaimer"><b>Data provenance.</b> * Uses real Kaggle Olist customer keys with simulated companion order &amp; settlement layers (Gate 2 8/8 PASS); ROI figures are modeled estimates.</div>
  <div class="actions" style="display:flex;flex-wrap:wrap;gap:12px"><a class="btn btn-primary" href="samples/index.html#ddpg">Open sample deliverables &rarr;</a><a class="btn btn-ghost" href="{ddpg_repo}" target="_blank" rel="noopener noreferrer">View GitHub repo &#8599;<span class="sr-only"> (opens in new tab)</span></a></div>
</div>
<div class="feat-side">
  <div class="thumb browser-frame">
    <div class="bf-bar" aria-hidden="true"><span class="bf-dot red"></span><span class="bf-dot yellow"></span><span class="bf-dot green"></span><span class="bf-url">github.com/reddygautam98/Data-Driven-Payment-Gateway-Requirements</span></div>
    <div class="bf-viewport">
      <a class="feat-img" href="assets/projects/Data-Driven-Payment-Gateway-Requirements.png" data-full="assets/projects/Data-Driven-Payment-Gateway-Requirements.png" data-caption="TO-BE Dual-Gateway Payment &amp; 3-Way Reconciliation Flow (Fixes P1-P7)" aria-label="Open the TO-BE payment flow diagram in high-resolution lightbox" title="Click to inspect high-resolution diagram"><img src="samples/ddpg/W4-3_TO-BE_Payment_Flow_Figma.svg" alt="TO-BE Dual-Gateway Payment and Reconciliation Flow BPMN diagram" width="1760" height="1060" loading="lazy"><span class="feat-zoom-hint" aria-hidden="true">{ZOOM_ICO} Click or tap to expand TO-BE Flow</span></a>
    </div>
  </div>
  <ul class="feat-links">
    <li><a href="samples/ddpg/W5-3_Executive_Summary.pdf" download>Executive Summary (W5-3) <span>PDF</span></a></li>
    <li><a href="samples/ddpg/W4-1_BRD_FRD_and_Hero_Traceability.pdf" download>BRD, FRD &amp; Traceability (W4-1) <span>PDF</span></a></li>
    <li><a href="samples/ddpg/W4-2_openapi.yaml" download>OpenAPI 3.0 Spec (W4-2) <span>YAML</span></a></li>
    <li><a href="samples/ddpg/W4-4_UAT_Plan_24_Test_Cases.csv" download>24-Case UAT Plan (W4-4) <span>CSV</span></a></li>
    <li><a href="samples/ddpg/DDPG_Complete_Case_Study_Pack.zip" download>Complete Case Study Pack <span>ZIP</span></a></li>
  </ul>
</div>
</div>
</div>'''

def agent_inline_bar(input_id="inlineAgentInput", title="Search Portfolio by AI Agent", sub="Ask naturally for Data Analyst SQL work, Power BI dashboards, Payment Gateway specs, BRDs, or UAT evidence."):
    return f'''<div class="agent-inline-bar rv" role="search" aria-label="Search portfolio with AI Agent">
  <div class="agent-inline-head">
    <span class="agent-inline-title"><span class="agent-spark-pill">&#10022; AI Agent</span> {title}</span>
    <span class="agent-inline-sub">{sub}</span>
  </div>
  <form class="agent-inline-form">
    <label class="sr-only" for="{input_id}">{title}</label>
    <input id="{input_id}" type="search" placeholder="Try: Show Data Analyst projects &amp; SQL work, Payment Gateway BRD, Power BI..." autocomplete="off">
    <button class="btn btn-primary btn-sm" type="submit">Search by Agent &rarr;</button>
  </form>
  <div class="agent-inline-chips">
    <span class="agent-chip-lbl">Quick prompts:</span>
    <button type="button" class="agent-chip" data-open-agent="Show Data Analyst projects and SQL work">Data Analyst / SQL</button>
    <button type="button" class="agent-chip" data-open-agent="Power BI dashboards and forecasting reports">Power BI &amp; Excel</button>
    <button type="button" class="agent-chip" data-open-agent="Payment Gateway integration OpenAPI and BRD">Payment Gateway Case Study</button>
    <button type="button" class="agent-chip" data-open-agent="Business Analyst BRD FRD STTM and RTM samples">BA Docs &amp; STTM</button>
    <button type="button" class="agent-chip" data-open-agent="UAT test cases and QA validation work">UAT &amp; Testing</button>
  </div>
</div>'''

def index():
    toolkit_cards = [
        ("Business Analysis", "Elicitation &rarr; Analysis &rarr; Specs &rarr; Agile &rarr; Sign-off", BA_WORKFLOW),
        ("Process Analysis &amp; Documentation", "AS&#8209;IS Discovery &rarr; Root Cause &rarr; BPMN &rarr; Specs", PROCESS_WORKFLOW),
        ("Agile, Testing &amp; Delivery", "SDLC &rarr; Planning &rarr; Testing &rarr; UAT &amp; Release", AGILE_WORKFLOW),
        ("Technical Skills &amp; Tools", "Design &rarr; APIs &amp; Contracts &rarr; Analysis &amp; BI", TECH_WORKFLOW)
    ]
    tk = "".join(f'<div class="card kit {rv(i)}"><div class="kit-head"><h3>{g}</h3><span class="kit-sub">{sub}</span></div>{workflow_tiles(wf)}</div>' for i, (g, sub, wf) in enumerate(toolkit_cards))
    return f'''
<section class="hero has-flow" data-bg-anim="telemetry">{F.lifecycle("h")}<div class="wrap hero-grid">
<div>
<div class="status rv"><i></i><span>Open to full-time, hybrid &amp; remote BA roles</span></div>
<h1 class="{rv(1)}">Business Analyst in Bengaluru who turns requirements into <span class="grad shiny-text">testable specs.</span></h1>
<p class="lead {rv(2)}">Business Analyst with 4+ years in requirements and reporting analysis, including payment gateway and REST API integration projects. Writes the BRDs, FRDs, API requirements, data mappings and acceptance criteria that Engineering and QA build and test from, and follows each release through UAT and go-live.</p>
<div class="actions {rv(3)}"><a class="btn btn-primary" href="samples/index.html">View BA samples <span class="arr" aria-hidden="true">&rarr;</span></a><a class="btn btn-ghost" href="resume.html">View resume</a></div>
<div class="hero-fact-strip {rv(4)}">
  <div class="hfs-item"><b data-count="4" data-suf="+ Years">4+ Years</b><span>BA Experience</span></div>
  <div class="hfs-sep" aria-hidden="true"></div>
  <div class="hfs-item"><b data-count="100" data-suf="K+ Records">100K+ Records</b><span>SQL &amp; API Analysis</span></div>
  <div class="hfs-sep" aria-hidden="true"></div>
  <div class="hfs-item"><b data-count="350" data-suf="+ Test Cases">350+ Test Cases</b><span>SIT &amp; UAT Coordinated</span></div>
</div>
</div>
<div class="hero-showcase-wrap {rv(2)}">
{trace()}
</div>
</div></section>

{marquee()}

<section class="sec" id="proof"><div class="wrap">
{sh(1, "Proof", "Business analyst results from past delivery work")}
<div class="proof">
<div class="proof-card proof-card-1 {rv(0)}"><b data-count="100" data-suf="K+">100K+</b><span class="source-tag">Marolix &bull; SQL &amp; Azure</span><span>transaction records validated with SQL and Python (Pandas) on Azure, surfacing 3 recurring SLA breach patterns</span></div>
<div class="proof-card proof-card-2 {rv(1)}"><b data-count="350" data-suf="+">350+</b><span class="source-tag">SIT &amp; UAT coordination</span><span>test cases cleared with zero critical defects by coordinating SIT, UAT and regression testing in JIRA</span></div>
<div class="proof-card proof-card-3 {rv(2)}"><b data-count="20" data-suf="+">20+</b><span class="source-tag">Requirements Elicitation</span><span>workshops conducted across 13+ stakeholders, documenting BRDs, FRDs, SRS, use cases and BDD criteria</span></div>
<div class="proof-card proof-card-4 {rv(3)}"><b data-count="2" data-suf="">2</b><span class="source-tag">API &amp; System Integration</span><span>payment gateway integrations specified with REST APIs, Swagger/OpenAPI contracts, JSON/XML payloads and UML flows</span></div>
</div>
<p class="note">Metrics from resume and project delivery records (2020&ndash;2024).</p>
</div></section>

<section class="sec band has-flow" id="method">{F.swim("m")}<div class="wrap">
{sh(2, "Method", "How a requirement travels from idea to sign-off", "The same path the sample documents follow.")}
<ol class="steps">{make_steps(METHOD_STEPS)}</ol></div></section>

<section class="sec has-flow" id="work">{F.erd("w")}<div class="wrap">
{sh(3, "Selected work", "Case studies and projects", "Executed payment gateway BA case study, fictional end-to-end BA sample, and personal analytics and data projects.")}
{agent_inline_bar("homeAgentInput", "Search Projects &amp; Case Studies by AI Agent", "Looking for Data Analyst, SQL, Power BI, or Business Analyst demos? Ask the Portfolio Agent to surface exact matching projects and files.")}
{ddpg_feature_card("")}
<div class="feature {rv(0)}" style="margin-top:24px">
{paytrack_wireframe_svg()}
<div><span class="cat feat-badge">Illustrative Case Study &bull; Fictional Sample</span><h3>PayTrack: payment reconciliation, from BRD to UAT</h3>
<div class="feat-psr feat-psr-stacked">
  <div class="psr-cell"><span class="psr-lbl">Problem</span><p>Operations teams manually investigate mismatched payment records across 2 gateways, taking 48 hours to discover SLA breaches.</p></div>
  <div class="psr-cell"><span class="psr-lbl">Role</span><p>Lead BA: Authored BRD, FRD, NFRs, 10 BDD stories, STTM and REST API sequence flows; mapped 8 requirements to 15 test scenarios.</p></div>
  <div class="psr-cell"><span class="psr-lbl">Result</span><p>Specified automated 99.8% reconciliation matching target and 5-minute exception alerting NFR.</p></div>
</div>
<div class="disclaimer"><b>Fictional sample.</b> * Illustrative targets and metrics for the PayTrack case study scenario. No executed-test evidence is claimed.</div>
<div class="actions"><a class="btn btn-primary" href="samples/index.html">View case study artifacts &rarr;</a></div></div>
</div>
<div class="grid g3" style="margin-top:24px">
{pcard(PROJECTS[1], 0, 0.0)}
{pcard(PROJECTS[2], 1, 0.07)}
{pcard(PROJECTS[3], 2, 0.14)}
</div>
<div class="actions rv" style="margin-top:32px;display:flex;flex-wrap:wrap;gap:12px"><a class="btn btn-primary" href="samples/index.html#ddpg">Explore Payment Gateway Case Study &rarr;</a><a class="btn btn-ghost" href="projects.html">View all 10 projects &rarr;</a></div>
</div></section>

<section class="sec band has-flow" id="toolkit">{F.pipeline("tk")}<div class="wrap">
{sh(4, "Skills", "Skills and delivery toolkit", "Processes, standards and tools used across past projects.")}
<div class="grid g2">{tk}</div>
</div></section>

<section class="sec has-flow" id="experience">{F.seq("e")}<div class="wrap">
{sh(5, "Experience", "Professional Business Analyst Experience", "Requirements analysis, stakeholder workshops, system integration, and UAT delivery across past roles.")}
<div class="roles">
<div class="role {rv(0)}"><div class="node" aria-hidden="true"></div><div class="rbody"><h3>Business Analyst &ndash; Marolix Technology Solutions</h3><div class="org">Marolix Technology Solutions Pvt Ltd &bull; Hyderabad, India</div><ul><li>Aligned 13+ stakeholders across Business, Operations, Product, Compliance and PMO on scope through 20+ requirements workshops, and documented the outcome as BRDs, FRDs, SRS, use cases and BDD acceptance criteria.</li><li>Wrote requirements for 2 payment gateway integrations that Engineering and QA could build and test from: REST API requirements, API documentation, UML workflow diagrams, data models and field-level data mappings (Visio, Lucidchart). Reviewed the API contracts and JSON payloads and tested the APIs in Postman.</li><li>Found 3 recurring SLA breach patterns in 100,000+ transaction records using SQL and Python on Azure, and reported them in Power BI. The findings fed process-improvement actions.</li><li>Coordinated UAT and functional, regression and integration testing across 350+ test cases with QA and Engineering. Logged and triaged defects in JIRA and supported go-live and user training. No critical defects were reported.</li></ul><button class="role-expander" type="button" aria-expanded="false" aria-controls="role-metrics-0"><span class="exp-label">Key accomplishments &amp; metrics</span> <span class="exp-arr" aria-hidden="true">&#9662;</span></button><div class="role-metrics" id="role-metrics-0" hidden><div class="role-metrics-grid"><div><b>100K+</b><span>Transactions validated</span></div><div><b>350+</b><span>Test cases cleared</span></div><div><b>0</b><span>Critical defects</span></div><div><b>12+</b><span>Change requests (2 SAFe releases)</span></div></div></div></div></div>
<div class="role {rv(1)}"><div class="node" aria-hidden="true"></div><div class="rbody"><h3>Business Analyst &ndash; Vmoksha Technologies</h3><div class="org">Vmoksha Technologies Pvt. Ltd &bull; Bengaluru, India</div><ul><li>Cut error recurrence and rework, saving 2 weeks per cycle. Analyzed AS-IS and TO-BE processes with SQL, fishbone and 5-Why root-cause analysis on recurring SLA shortfalls, and applied Lean and Six Sigma methods.</li></ul><button class="role-expander" type="button" aria-expanded="false" aria-controls="role-metrics-1"><span class="exp-label">Key accomplishments &amp; metrics</span> <span class="exp-arr" aria-hidden="true">&#9662;</span></button><div class="role-metrics" id="role-metrics-1" hidden><div class="role-metrics-grid"><div><b>2 wks</b><span>Cycle time saved</span></div><div><b>5-Why</b><span>Fishbone &amp; SQL RCA</span></div><div><b>Lean / 6&sigma;</b><span>AS-IS &amp; TO-BE mapping</span></div></div></div></div></div>
<div class="role {rv(2)}"><div class="node" aria-hidden="true"></div><div class="rbody"><h3>Business Analyst &ndash; Iinfocomm IT Services</h3><div class="org">Iinfocomm IT Services Private Limited &bull; Bengaluru, India</div><ul><li>Delivered 3 concurrent modules on time. Ran Three Amigos sessions with Product, Engineering and QA and converted stakeholder needs into functional requirements and BDD acceptance criteria.</li><li>Ran gap analysis across 4 business units and documented functional requirements (SRS), business rules and control requirements in Confluence. Reviewed API contracts against them and maintained the RTM and RACI.</li><li>Coordinated UAT, smoke, sanity and regression testing across 50+ JIRA-tracked test cases with QA and Engineering. The delivered modules had no reported post-launch incidents.</li></ul><button class="role-expander" type="button" aria-expanded="false" aria-controls="role-metrics-2"><span class="exp-label">Key accomplishments &amp; metrics</span> <span class="exp-arr" aria-hidden="true">&#9662;</span></button><div class="role-metrics" id="role-metrics-2" hidden><div class="role-metrics-grid"><div><b>3</b><span>Concurrent modules</span></div><div><b>4</b><span>Business units</span></div><div><b>50+</b><span>JIRA test cases</span></div></div></div></div></div>
<div class="role {rv(3)}"><div class="node" aria-hidden="true"></div><div class="rbody"><h3>Associate Software Engineer &ndash; Iinfocomm IT Services</h3><div class="org">Iinfocomm IT Services Private Limited &bull; Bengaluru, India</div><ul><li>Took 3 reporting features from elicitation through stakeholder acceptance. Promoted to Business Analyst after 17 months, six months ahead of the expected timeline.</li><li>Defined Power BI reporting requirements, data models and BDD user stories from the input of 15+ Finance and Operations stakeholders.</li><li>Won executive approval for a reporting automation business case projecting 3+ hours of weekly manual-effort savings.</li></ul><button class="role-expander" type="button" aria-expanded="false" aria-controls="role-metrics-3"><span class="exp-label">Key accomplishments &amp; metrics</span> <span class="exp-arr" aria-hidden="true">&#9662;</span></button><div class="role-metrics" id="role-metrics-3" hidden><div class="role-metrics-grid"><div><b>17 mos</b><span>Promoted 6 mos early</span></div><div><b>15+</b><span>Finance &amp; Ops stakeholders</span></div><div><b>3+ hrs</b><span>Weekly savings business case</span></div></div></div></div></div>
</div>
<div class="actions"><a class="btn btn-ghost" href="resume.html">Full resume &rarr;</a></div>
</div></section>
''' + cta(wave=True)

# ---------------------------------------------------------------- about
def about_3d_console():
    return '''<div class="about-dossier-wrap" role="region" aria-label="BA Specification Console">
  <div class="about-console" data-tilt>
    <div class="console-head">
      <div class="console-mac-dots" aria-hidden="true">
        <span class="cdot red"></span>
        <span class="cdot yellow"></span>
        <span class="cdot green"></span>
      </div>
      <div class="console-addr">
        <svg class="c-file-ico" viewBox="0 0 24 24" width="13" height="13" fill="none" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" fill="#2563eb"/><polyline points="14 2 14 8 20 8" fill="#93c5fd"/><rect x="7" y="12" width="6" height="1.8" rx="0.9" fill="#fde047"/></svg>
        <span>spec // requirements-spec.yml</span>
      </div>
      <div class="console-live-badge"><span class="c-static-dot" aria-hidden="true"></span> ILLUSTRATIVE SAMPLE</div>
    </div>

    <div class="console-hero-row">
      <div class="console-avatar-wrap">
        <div class="console-avatar-ring">
          <img src="assets/mark.svg" alt="" aria-hidden="true" width="46" height="46">
        </div>
      </div>
      <div class="console-info">
        <h3 class="console-name">Gautam Reddy</h3>
        <p class="console-sub">Business Analyst &bull; REST APIs, Swagger/OpenAPI, SQL &amp; SIT/UAT</p>
        <div class="console-status-pill"><span class="c-status-dot"></span> Traceability &amp; Governance Ready</div>
      </div>
    </div>

    <div class="console-tabs" role="tablist" aria-label="BA Specification Disciplines">
      <button class="console-tab is-active" role="tab" id="ab-tab-0" aria-selected="true" aria-controls="ab-panel-0" data-tab="0" tabindex="0" type="button"><span class="ct-idx">01</span> Rules Engine</button>
      <button class="console-tab" role="tab" id="ab-tab-1" aria-selected="false" aria-controls="ab-panel-1" data-tab="1" tabindex="-1" type="button"><span class="ct-idx">02</span> Change Impact</button>
      <button class="console-tab" role="tab" id="ab-tab-2" aria-selected="false" aria-controls="ab-panel-2" data-tab="2" tabindex="-1" type="button"><span class="ct-idx">03</span> Stakeholders</button>
    </div>

    <div class="console-body">
      <!-- Panel 0: Business Rules Engine (BRE) -->
      <div class="console-panel is-active" id="ab-panel-0" role="tabpanel" tabindex="0" aria-labelledby="ab-tab-0">
        <div class="ba-spec-sheet">
          <div class="ba-spec-hdr">
            <span class="ba-spec-kwd">DECISION TABLE</span>
            <span class="ba-spec-id">SPEC-BRE-204 &bull; Payment &amp; API Business Rules</span>
          </div>
          <div class="ba-rule-rows">
            <div class="ba-rule-row">
              <div class="rule-code">FR-007</div>
              <div class="rule-body">
                <b>API Idempotency &amp; Duplicate Handling</b>
                <p>When a payment request arrives with an existing idempotency key within 24h, return cached status without re-executing transaction.</p>
              </div>
              <span class="rule-tag tag-auto">Automated</span>
            </div>
            <div class="ba-rule-row">
              <div class="rule-code">FR-006</div>
              <div class="rule-body">
                <b>Payload Validation &amp; Error Schema</b>
                <p>When mandatory gateway authorization fields are missing or malformed, reject payload immediately with HTTP 422 and structured JSON schema.</p>
              </div>
              <span class="rule-tag tag-auto">Validation</span>
            </div>
            <div class="ba-rule-row">
              <div class="rule-code">FR-005</div>
              <div class="rule-body">
                <b>Transaction SLA Breach Notification</b>
                <p>When transaction processing exceeds agreed 4-hour SLA window, automatically flag event and route to tier-2 operational queue.</p>
              </div>
              <span class="rule-tag tag-p1">SLA Alert</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Panel 1: Change Impact Analysis -->
      <div class="console-panel" id="ab-panel-1" role="tabpanel" tabindex="0" aria-labelledby="ab-tab-1" hidden>
        <div class="ba-spec-sheet">
          <div class="ba-spec-hdr">
            <span class="ba-spec-kwd">CHANGE TRIAGE</span>
            <span class="ba-spec-id">CR-208 &bull; Payment Gateway API Migration</span>
          </div>
          <div class="ba-impact-grid">
            <div class="impact-card">
              <span class="impact-lbl">Business &amp; Technical Trigger</span>
              <p>Upgrade to latest payment gateway REST API specification to support unified multi-currency webhook callbacks.</p>
            </div>
            <div class="impact-card">
              <span class="impact-lbl">Upstream Architecture</span>
              <p>Checkout payment gateway client, merchant mobile integration, and order status webhook listeners.</p>
            </div>
            <div class="impact-card">
              <span class="impact-lbl">Downstream Data Impact</span>
              <p>Transaction reconciliation DB schema and internal reporting data dictionary field mappings.</p>
            </div>
            <div class="impact-card">
              <span class="impact-lbl">Mitigation &amp; Rollback Plan</span>
              <p>Dual-endpoint routing during pilot release with automated fallback to previous stable gateway API version.</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Panel 2: Stakeholder Triangulation -->
      <div class="console-panel" id="ab-panel-2" role="tabpanel" tabindex="0" aria-labelledby="ab-tab-2" hidden>
        <div class="ba-spec-sheet">
          <div class="ba-spec-hdr">
            <span class="ba-spec-kwd">STAKEHOLDER TRIANGULATION</span>
            <span class="ba-spec-id">GOV-88 &bull; Competing Priorities Reconciled</span>
          </div>
          <div class="stakeholder-list">
            <div class="sh-item">
              <div class="sh-role"><span class="sh-dot blue"></span>Finance &amp; Operations</div>
              <div class="sh-desc"><strong>Requirement:</strong> Reporting needs captured from Finance and Operations stakeholders.<br><strong>BA Resolution:</strong> Translated into Power BI requirements and BDD user stories.</div>
            </div>
            <div class="sh-item">
              <div class="sh-role"><span class="sh-dot purple"></span>Engineering &amp; Architecture</div>
              <div class="sh-desc"><strong>Requirement:</strong> Clear API contracts and standardized JSON error definitions before sprint commitment.<br><strong>BA Resolution:</strong> OpenAPI 3.0 documentation, sequence diagrams, and Postman collection mockups.</div>
            </div>
            <div class="sh-item">
              <div class="sh-role"><span class="sh-dot green"></span>QA &amp; Product Management</div>
              <div class="sh-desc"><strong>Requirement:</strong> Testable acceptance criteria agreed before development.<br><strong>BA Resolution:</strong> Three Amigos alignment sessions, BDD Given/When/Then scenarios, and end-to-end RTM.</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="console-foot">
      <span class="cfoot-id"><span class="cfoot-dot"></span> SPEC-DOC: <code>BA-GOV-2026</code> &bull; Fictional example, not client work</span>
      <a class="cfoot-link" href="samples/index.html">Explore living BA samples &rarr;</a>
    </div>
  </div>
</div>'''

def about():
    return head("About", "Business Analyst: requirements teams can build and validate.", "I connect stakeholder needs, requirements, data, systems and delivery teams, so ambiguous business problems become clear, testable work.", F.seq_about("a"), trail=True) + f'''
<section class="sec sec--first has-flow" data-bg-anim="blueprint">{F.seq_bre("ab0")}<div class="wrap about-hero-grid">
<div><h2 class="h2-lg {rv(0)}">Who I am</h2>
<div class="about-lead-row {rv(1)}">
  <div class="about-monogram-ring" aria-hidden="true"><div class="about-monogram-inner"><span class="monogram-txt">GR</span></div></div>
  <p class="about-lead">I&rsquo;m Gautam Reddy, a Business Analyst with 4+ years in requirements and reporting analysis, including payment gateway and REST API integration projects &mdash; writing the BRDs, FRDs, API requirements, data mappings and acceptance criteria that Engineering and QA build and test from, and following each release through UAT and go-live.</p>
</div>
<div class="{rv(2)}">
<h3 class="about-subhead">What I do</h3>
<div class="what-i-do-grid">
  <div class="what-card magic-card">
    <div class="what-head"><span class="wid-ico blue" aria-hidden="true">{ICO_PHASE1}</span><b>Elicitation &amp; Scoping</b></div>
    <p>Facilitating stakeholder workshops (20+ sessions across 13+ stakeholders), managing backlogs in JIRA and Azure DevOps, and prioritizing scope with MoSCoW.</p>
  </div>
  <div class="what-card magic-card">
    <div class="what-head"><span class="wid-ico indigo" aria-hidden="true">{ICO_PHASE2}</span><b>Requirements &amp; Specs</b></div>
    <p>Writing BRDs, FRDs, SRS documents, use cases, BDD/Gherkin acceptance criteria, Swagger/OpenAPI contract reviews, and JSON/XML data mappings.</p>
  </div>
  <div class="what-card magic-card">
    <div class="what-head"><span class="wid-ico teal" aria-hidden="true">{ICO_PHASE3}</span><b>Data &amp; Process Analysis</b></div>
    <p>SQL validation and Python (Pandas) reconciliation on 100K+ records on Azure, Power BI reporting, and AS-IS / TO-BE process modelling (Visio, Lucidchart, BPMN/UML).</p>
  </div>
  <div class="what-card magic-card">
    <div class="what-head"><span class="wid-ico green" aria-hidden="true">{ICO_PHASE4}</span><b>Testing &amp; UAT Delivery</b></div>
    <p>Requirements Traceability Matrix (RTM), SIT, UAT and regression testing across 350+ test cases, JIRA defect triage, and SAFe release change management.</p>
  </div>
</div>
</div>
<div class="actions {rv(4)}"><a class="btn btn-primary" href="resume.html">View resume</a><a class="btn btn-ghost" href="{LI}" target="_blank" rel="noopener noreferrer">Connect on LinkedIn <span class="sr-only">(opens in new tab)</span></a></div></div>
<div class="about-hero-card-col {rv(2)}">
{about_3d_console()}
</div>
</div></section>

<section class="sec band has-flow">{F.pipeline("ab")}<div class="wrap">
{sh(1, "Principles", "Working principles", "The habits behind the documents.")}
<div class="grid g3">
<div class="card principle-card magic-card {rv(0)}"><div class="p-ico-tile" aria-hidden="true"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#2563eb" fill-opacity="0.12"/><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" fill="#2563eb"/><polyline points="14 2 14 8 20 8" fill="#93c5fd"/><circle cx="15" cy="15" r="5" fill="#ffffff" stroke="#f59e0b" stroke-width="2"/><polyline points="13.5 15 14.5 16 16.5 14" stroke="#10b981" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></div><h3>Evidence before opinion</h3><p>Findings, assumptions and limitations are kept separate, so guesses are never presented as facts.</p><div class="principle-link-foot"><a class="principle-link" href="samples/index.html#discovery">View Discovery MoM sample &rarr;</a></div></div>
<div class="card principle-card magic-card {rv(1)}"><div class="p-ico-tile" aria-hidden="true"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#ef4444" fill-opacity="0.12"/><circle cx="12" cy="12" r="9" stroke="#ef4444" stroke-width="2" fill="#fee2e2"/><circle cx="12" cy="12" r="5" fill="#ef4444"/><circle cx="12" cy="12" r="2" fill="#ffffff"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3" stroke="#f59e0b" stroke-width="2" stroke-linecap="round"/></svg></div><h3>Scope you can point at</h3><p>Agreed deliverables and acceptance criteria define what &ldquo;done&rdquo; means before work begins.</p><div class="principle-link-foot"><a class="principle-link" href="samples/index.html#brd">View BRD specification &rarr;</a></div></div>
<div class="card principle-card magic-card {rv(2)}"><div class="p-ico-tile" aria-hidden="true"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#8b5cf6" fill-opacity="0.12"/><circle cx="6" cy="18" r="3.5" fill="#8b5cf6"/><circle cx="18" cy="18" r="3.5" fill="#10b981"/><circle cx="12" cy="6" r="3.5" fill="#3b82f6"/><line x1="8" y1="15.5" x2="10.5" y2="9" stroke="#f59e0b" stroke-width="2" stroke-linecap="round"/><line x1="16" y1="15.5" x2="13.5" y2="9" stroke="#f59e0b" stroke-width="2" stroke-linecap="round"/><line x1="9.5" y1="18" x2="14.5" y2="18" stroke="#38bdf8" stroke-width="2" stroke-linecap="round"/></svg></div><h3>Traceable by design</h3><p>Requirements connect to stories, tests and decisions, so any change shows its impact.</p><div class="principle-link-foot"><a class="principle-link" href="samples/index.html#rtm">View Requirements Traceability Matrix &rarr;</a></div></div>
</div></div></section>

<section class="sec has-flow">{F.swim("ab2")}<div class="wrap">
{sh(2, "Career path", "Career path &amp; promotions")}
<div class="roles">
<div class="role {rv(0)}"><div class="node" aria-hidden="true"></div><div class="rbody"><h3>Business Analyst &ndash; Marolix Technology Solutions</h3><div class="org">Marolix Technology Solutions Pvt Ltd &bull; Hyderabad, India</div><p class="muted">Aligned 13+ stakeholders across Business, Operations, Product, Compliance and PMO on scope through 20+ requirements workshops, wrote requirements for 2 payment gateway integrations (REST API requirements, API documentation, UML workflows, data models and field mappings in Visio/Lucidchart, Postman testing), surfaced 3 recurring SLA breach patterns in 100,000+ records with SQL and Python on Azure with Power BI reporting, prioritized requirements across 4 modules with MoSCoW, handled 12+ change requests across 2 SAFe releases, and coordinated UAT across 350+ test cases with zero critical defects.</p></div></div>
<div class="role {rv(1)}"><div class="node" aria-hidden="true"></div><div class="rbody"><h3>Business Analyst &ndash; Vmoksha Technologies</h3><div class="org">Vmoksha Technologies Pvt. Ltd &bull; Bengaluru, India</div><p class="muted">Cut error recurrence and rework, saving 2 weeks per cycle by analyzing AS-IS and TO-BE processes with SQL, fishbone and 5-Why root-cause analysis on recurring SLA shortfalls, and applying Lean and Six Sigma methods.</p></div></div>
<div class="role {rv(2)}"><div class="node" aria-hidden="true"></div><div class="rbody"><h3>Business Analyst &ndash; Iinfocomm IT Services</h3><div class="org">Iinfocomm IT Services Private Limited &bull; Bengaluru, India</div><p class="muted">Delivered 3 concurrent modules on time by running Three Amigos sessions, converting stakeholder needs into functional requirements and BDD criteria, ran gap analysis across 4 business units, documented functional requirements (SRS) and maintained RTM and RACI, and coordinated UAT across 50+ JIRA-tracked test cases with zero reported post-launch incidents.</p></div></div>
<div class="role {rv(3)}"><div class="node" aria-hidden="true"></div><div class="rbody"><h3>Associate Software Engineer &ndash; Iinfocomm IT Services <span class="rank-up-badge"><span aria-hidden="true">&#8679;</span> Promoted 6 mos early</span></h3><div class="org">Iinfocomm IT Services Private Limited &bull; Bengaluru, India</div><p class="muted"><strong>Promoted to Business Analyst after 17 months (six months ahead of the expected timeline)</strong> by taking 3 reporting features from elicitation through stakeholder acceptance, defining Power BI reporting requirements, data models and BDD user stories from 15+ Finance and Operations stakeholders, and winning executive approval for a reporting automation business case projecting 3+ hours of weekly manual-effort savings.</p></div></div>
</div></div></section>
''' + cta()

# ---------------------------------------------------------------- services
SERV = [
    ("Business analysis and requirements",
     "Requirements Scoping",
     "Turn fragmented requests into an agreed problem statement, requirements and an actionable backlog.",
     "Engineering is stalled on contradictory stakeholder requests or legacy system gaps.",
     ["BRD / FRD", "Non-Functional Requirements (NFRs)", "User stories & BDD", "Process maps (BPMN / UML)", "Traceability (RTM)"]),
    ("Data analysis and BI reporting",
     "Data Intelligence",
     "Translate operational data and reporting needs into clear Power BI requirements and findings that support decisions.",
     "Leadership needs KPI visibility but source data is scattered across databases and spreadsheets.",
     ["SQL data profiling", "Power BI requirements", "DAX measures", "Reporting user stories", "KPI definition reports"]),
    ("SQL, data quality and reporting",
     "Data Quality",
     "Investigate recurring SLA and error patterns with SQL analysis and root cause analysis, and document the findings.",
     "Recurring reconciliation mismatches or SLA drops are costing team hours each week.",
     ["Data quality profiling", "Root cause analysis (fishbone / 5-Why)", "Business rules & data dictionaries", "Confluence & Excel documentation", "Findings and recommendations"]),
    ("API and integration analysis",
     "System Integration",
     "Make integration expectations explicit for business, engineering and QA teams before implementation and testing.",
     "Connecting external payment gateways, ERPs, or internal microservices without unexpected edge cases.",
     ["REST API requirements", "Source-to-Target Mapping (STTM)", "JSON payload schemas", "API contract review", "UML system flows"]),
    ("UAT, testing and release support",
     "Testing & Verification",
     "Help teams check that a solution meets the agreed requirement and make defects, risks and decisions visible.",
     "Pre-release testing lacks traceability or business users need guidance validating acceptance criteria.",
     ["UAT coordination", "Agile / Scrum delivery", "Functional, regression and integration test cases", "RTM", "JIRA defect triage"]),
    ("Custom BA scope & advisory",
     "Advisory & Discovery",
     "Tailored requirements elicitation, workflow audit, or backlog definition when your team's needs span multiple domains.",
     "You have an ambiguous problem, rapid pilot release, or need cross-functional discovery before committing to sprint delivery.",
     ["Discovery workshop MoM", "Scope definition", "Backlog refinement", "Process gap audit", "Custom deliverables"])
]

DELIV_LINKS = {
    "BRD / FRD": "samples/index.html#brd",
    "Non-Functional Requirements (NFRs)": "samples/index.html#frd",
    "User stories & BDD": "samples/index.html#user-stories",
    "Process maps (BPMN / UML)": "samples/index.html#process-flow",
    "Traceability (RTM)": "samples/index.html#rtm",
    "SQL data profiling": "samples/index.html#sql",
    "Power BI requirements": "samples/index.html#power-bi",
    "DAX measures": "samples/index.html#power-bi",
    "Reporting user stories": "samples/index.html#user-stories-csv",
    "KPI definition reports": "samples/index.html#power-bi",
    "Data quality profiling": "samples/index.html#sql",
    "Root cause analysis (fishbone / 5-Why)": "samples/index.html#discovery",
    "Business rules & data dictionaries": "samples/index.html#frd",
    "Confluence & Excel documentation": "samples/index.html#rtm",
    "Findings and recommendations": "samples/index.html#discovery",
    "REST API requirements": "samples/index.html#rest-api",
    "Source-to-Target Mapping (STTM)": "samples/index.html#rest-api",
    "JSON payload schemas": "samples/index.html#rest-api",
    "API contract review": "samples/index.html#rest-api",
    "UML system flows": "samples/index.html#process-flow",
    "UAT coordination": "samples/index.html#uat",
    "Agile / Scrum delivery": "samples/index.html#user-stories",
    "Functional, regression and integration test cases": "samples/index.html#test-cases",
    "RTM": "samples/index.html#rtm",
    "JIRA defect triage": "samples/index.html#test-cases",
    "Discovery workshop MoM": "samples/index.html#discovery",
    "Scope definition": "samples/index.html#brd",
    "Backlog refinement": "samples/index.html#user-stories",
    "Process gap audit": "samples/index.html#process-flow",
    "Custom deliverables": "samples/index.html#bundle"
}

FAQ = [("How do fees and timelines work?", "Fees and timelines depend on complexity, the required deliverables, dependencies and stakeholder review cycles. I can agree a discovery phase or a defined scope after clarifying your goals. For a formal discussion, please use the contact form."),
("Can I start with a small task?", "Yes. A requirements review, data-quality check, process walkthrough or feasibility prototype can be a focused first phase when goals and deliverables are well-defined."),
("Can you work with my existing team?", "Yes. My background includes working directly alongside Product, Engineering, QA and executive business stakeholders. Working cadence and repository access can be agreed before kickoff."),
("Can you work with confidential data?", "Yes. We can establish an NDA and secure handling procedures before sharing proprietary materials. Please avoid transmitting credentials or sensitive personal data in the initial enquiry form.")]

def services():
    cat_colors = ["var(--c-brd)", "var(--c-frd)", "var(--c-sql)", "var(--c-api)", "var(--c-test)", "var(--accent)"]
    cards = ""
    for i, (t, cat_name, d, ideal, tg) in enumerate(SERV):
        c = cat_colors[i % len(cat_colors)]
        def make_deliv_li(x):
            link = DELIV_LINKS.get(x)
            if link:
                return f'<li><a class="deliv-link" href="{link}">{esc(x)} &rarr;</a></li>'
            return f'<li>{esc(x)}</li>'
        toggle_btn = f'<button type="button" class="scard-deliv-toggle" aria-expanded="false" data-count="{len(tg)}">Show all {len(tg)} deliverables</button>' if len(tg) > 3 else ""
        cards += f'''<div class="card scard magic-card rv" style="--d:{(i % 3) * 0.07:.2f}s;--cat-c:{c}">
<div class="scard-head">
<span class="scard-cat-badge">{esc(cat_name)}</span>
<h3>{esc(t)}</h3>
</div>
<p class="scard-ideal"><strong>Ideal when:</strong> {ideal}</p>
<p class="scard-outcome"><strong>Outcome:</strong> {d}</p>
<div class="scard-deliverables">
<span class="scard-deliv-title">Typical deliverables:</span>
<ul class="scard-deliv-list">''' + "".join(make_deliv_li(x) for x in tg) + f'''</ul>
{toggle_btn}
</div>
<div class="actions"><a class="btn btn-ghost" href="contact.html?service={urllib.parse.quote_plus(t)}">Enquire about this &rarr;</a></div>
</div>'''
    faq = "".join(f'<details class="faq-item {rv(i, 0.0)}"><summary><span>{q}</span></summary><div class="faq-ans"><p>{a}</p></div></details>' for i, (q, a) in enumerate(FAQ))
    return head("Services", "Business analysis services with clear scope and useful deliverables.", "Business analysis, data and technology support shaped around the problem, the people who need the answer and the output your team can use.", F.seq("sv")) + f'''
<section class="sec sec--first has-flow" data-bg-anim="pipeline">{F.seq_services("sv1")}<div class="wrap">
{sh(1, "Services", "Business analysis services I offer")}
<div class="grid g3">{cards}</div>
</div></section>

<section class="sec band has-flow">{F.erd("sv2")}<div class="wrap">
{sh(2, "Process", "How an engagement runs", "Clear milestones and check-ins.")}
<ol class="steps service-stepper">{make_steps(SERVICE_STEPS)}</ol>
</div></section>

<section class="sec has-flow">{F.pipeline("sv3")}<div class="wrap">
{sh(3, "Evidence", "What you receive", "Tangible, reviewable artifacts. Review sample file summaries below.")}
<div class="grid g3">
<div class="card peek-card magic-card {rv(0)}">
  <div class="peek-badge">DELIVERABLE SPECIFICATION</div>
  <h3>Requirements packs</h3>
  <p>BRDs, FRDs, data dictionaries and Given/When/Then user stories ready for engineering estimation.</p>
  <div class="peek-drawer" id="peek-drawer-0">
    <button type="button" class="peek-handle" aria-expanded="false" aria-controls="peek-drawer-0"><span>Inspect sample extract</span><span class="peek-handle-arr" aria-hidden="true">&#8593;</span></button>
    <div class="peek-drawer-header">Sample artifact extract</div>
    <div class="peek-artifact-meta">
      <span class="peek-file-name">01_BRD_PayTrack_Sample.pdf</span>
      <span class="peek-file-desc">Fictional PayTrack sample BRD covering business need, objectives, scope, stakeholders and requirements.</span>
    </div>
    <a class="btn btn-ghost btn-sm" href="samples/index.html#brd">Open in samples &rarr;</a>
  </div>
</div>
<div class="card peek-card magic-card {rv(1)}">
  <div class="peek-badge">SYSTEM INTERFACE &amp; WORKFLOW</div>
  <h3>Process &amp; API models</h3>
  <p>BPMN workflows, swimlanes, ERDs and REST API sequence flows that bridge business rules and system design.</p>
  <div class="peek-drawer" id="peek-drawer-1">
    <button type="button" class="peek-handle" aria-expanded="false" aria-controls="peek-drawer-1"><span>Inspect sample extract</span><span class="peek-handle-arr" aria-hidden="true">&#8593;</span></button>
    <div class="peek-drawer-header">Sample artifact extract</div>
    <div class="peek-artifact-meta">
      <span class="peek-file-name">Payment_API_Sequence.svg</span>
      <span class="peek-file-desc">OpenAPI 3.0 message flows, HMAC verification, webhook callbacks, and settlement exception paths.</span>
    </div>
    <a class="btn btn-ghost btn-sm" href="samples/index.html#rest-api">Open in samples &rarr;</a>
  </div>
</div>
<div class="card peek-card magic-card {rv(2)}">
  <div class="peek-badge">QUALITY &amp; VERIFICATION</div>
  <h3>Traceability &amp; UAT plans</h3>
  <p>Requirements Traceability Matrix (RTM) linking requirements to test cases with acceptance criteria and sign-off tracking.</p>
  <div class="peek-drawer" id="peek-drawer-2">
    <button type="button" class="peek-handle" aria-expanded="false" aria-controls="peek-drawer-2"><span>Inspect sample extract</span><span class="peek-handle-arr" aria-hidden="true">&#8593;</span></button>
    <div class="peek-drawer-header">Sample artifact extract</div>
    <div class="peek-artifact-meta">
      <span class="peek-file-name">04_RTM_Test_Cases_UAT_Plan_Sample.pdf</span>
      <span class="peek-file-desc">Fictional sample: traceability matrix linking requirements to 15 test scenarios (not executed).</span>
    </div>
    <a class="btn btn-ghost btn-sm" href="samples/index.html#uat">Open in samples &rarr;</a>
  </div>
</div>
</div></div></section>

<section class="sec has-flow">{F.seq_faq("sv4")}<div class="wrap">
{sh(4, "FAQ", "Questions before starting")}
<div class="faq notfound-wrap" style="margin-top:28px">{faq}</div>
</div></section>
''' + cta(h="Not sure which service fits?", t="Describe the problem and the outcome you want. We can clarify the scope before deciding on next steps.")

# ---------------------------------------------------------------- projects
def projects():
    cat_counts = Counter(c[0] for c in PROJECTS)
    chips = f'<button class="chip is-active" id="all" type="button" data-f="all" aria-pressed="true">All ({len(PROJECTS)})</button>' + "".join(
        f'<button class="chip" id="{k}" type="button" data-f="{k}" aria-pressed="false">{n} ({cat_counts.get(k, 0)})</button>'
        for k, n in [
            ("case-study", "BA Case Study"),
            ("analytics", "Analytics"),
            ("bi", "Business intelligence"),
            ("data", "Data engineering"),
            ("ai", "AI prototype"),
            ("writing", "Writing")
        ]
    )
    lead_card = pcard(PROJECTS[0], 0, 0.0)
    repo_cards = "".join(pcard(c, i % 3, 0.0) for i, c in enumerate(PROJECTS[1:]))
    cards = lead_card + repo_cards
    return head("Projects", "Business analyst projects: practical analysis, visible work.", "Ten technical portfolio projects across data-driven BA case studies, SQL analytics, business intelligence, data pipelines, and the PayTrack case study demonstrating BRD, FRD, NFRs, STTM, and RTM traceability.", F.seq("pj")) + f'''
<section class="sec sec--first has-flow" data-bg-anim="dotmatrix">{F.seq_projects("pj1")}<div class="wrap">
<div class="sec-head {rv(0)}"><span class="eyebrow">01 &bull; Case Studies</span><h2>Featured case studies</h2></div>
{ddpg_feature_card("")}
<div class="feat-stage-wrap" style="margin-top:28px">
<div class="feature featured-paytrack rv" data-tilt>
<div>
  <span class="cat feat-badge">Featured Case Study &bull; Fictional Sample</span>
  <h3>PayTrack: payment reconciliation, from BRD to UAT</h3>
  <div class="feat-psr feat-psr-stacked">
    <div class="psr-cell"><span class="psr-lbl">Problem</span><p>Operations teams manually investigate mismatched payment records across 2 gateways, taking 48 hours to discover SLA breaches.</p></div>
    <div class="psr-cell"><span class="psr-lbl">Role</span><p>Lead BA: Authored BRD, FRD, NFRs, 10 BDD stories, STTM and REST API sequence flows; mapped 8 requirements to 15 test scenarios.</p></div>
    <div class="psr-cell"><span class="psr-lbl">Result</span><p>Specified automated 99.8% reconciliation matching target and 5-minute exception alerting NFR.</p></div>
  </div>
  <div class="mini-dash-stats">
    <div class="mini-stat"><b>99.8%</b><span>Target Match Rate*</span></div>
    <div class="mini-stat"><b>2</b><span>Exceptions Surfaced*</span></div>
    <div class="mini-stat"><b>15</b><span>Traceable Test Cases</span></div>
  </div>
  <div class="disclaimer"><b>Fictional sample.</b> * Illustrative targets and metrics from sample scenario. No executed-test evidence is claimed.</div>
  <div class="actions"><a class="btn btn-primary" href="samples/index.html">Open all artifacts &rarr;</a></div>
</div>
<div class="feat-side">
  <div class="thumb browser-frame">
    <div class="bf-bar" aria-hidden="true"><span class="bf-dot red"></span><span class="bf-dot yellow"></span><span class="bf-dot green"></span><span class="bf-url">ops.paytrack.internal/data-model</span></div>
    <div class="bf-viewport">
      <a class="feat-img" href="samples/diagrams/Payment_Data_Model_ERD.png" data-full="samples/diagrams/Payment_Data_Model_ERD.png" data-caption="Entity Relationship Diagram with foreign keys and index constraints" aria-label="Open the data model diagram in high-resolution lightbox" title="Click to inspect high-resolution diagram"><img src="samples/diagrams/Payment_Data_Model_ERD.svg" alt="Logical data model (ERD) diagram from the PayTrack payment reconciliation sample" width="1400" height="880" loading="eager"><span class="feat-zoom-hint" aria-hidden="true">{ZOOM_ICO} Click or tap to expand ERD</span></a>
    </div>
  </div>
  <ul class="feat-links">
    <li><a href="samples/docs/01_BRD_PayTrack_Sample.pdf" target="_blank" rel="noopener noreferrer">Business Requirements Document (BRD) <span class="sr-only">(opens in new tab)</span><span>PDF</span></a></li>
    <li><a href="samples/docs/02_FRD_PayTrack_Sample.pdf" target="_blank" rel="noopener noreferrer">Functional Requirements Document (FRD) <span class="sr-only">(opens in new tab)</span><span>PDF</span></a></li>
    <li><a href="samples/docs/04_RTM_Test_Cases_UAT_Plan_Sample.pdf" target="_blank" rel="noopener noreferrer">RTM, test cases and UAT plan <span class="sr-only">(opens in new tab)</span><span>PDF</span></a></li>
  </ul>
</div>
</div>
</div>

<div class="sec-head rv" style="--d:0.07s;margin-top:56px"><span class="eyebrow">02 &bull; Repositories</span><h2>Project portfolio</h2><p>All {len(PROJECTS)} portfolio repositories and executed case studies across requirements engineering, SQL analytics, dashboards, and data workflows.</p></div>
{agent_inline_bar("projAgentInput", "Find Matching Demo Projects by AI Agent", "Type a role (Data Analyst, Business Analyst, BI) or tool (SQL, DuckDB, Power BI, OpenAPI) to pull instant project cards and downloads.")}
<div class="filter-wrapper rv">
  <div class="filters" role="group" aria-label="Filter projects">
    <span class="filter-pill" id="filterPill" aria-hidden="true"></span>
    {chips}
  </div>
</div>
<p class="muted small" id="count" aria-live="polite">Showing {len(PROJECTS)} of {len(PROJECTS)} projects</p>
<div class="grid g3" id="pgrid">{cards}</div>
<div class="disclaimer rv" style="margin-top:32px"><b>Portfolio transparency.</b> These are personal portfolio repositories and prototypes, not paid client engagements. Each repository&rsquo;s README contains the exact specifications and source files.</div>
</div></section>
''' + cta(h="Need a similar output?", t="Tell me the question, process or workflow that needs attention and the report, requirements pack or analysis you need.")

# ---------------------------------------------------------------- resume
def resume():
    def role_tagged(t, o, tagged_bullets, i):
        lis = "".join(f'<li data-skills="{skills}">{text}</li>' for skills, text in tagged_bullets)
        return f'''<div class="role {rv(i)}"><div class="node" aria-hidden="true"></div><div class="rbody"><h3>{t}</h3><div class="org">{o}</div><ul>{lis}</ul></div></div>'''

    roles = role_tagged("Business Analyst", "Marolix Technology Solutions Pvt Ltd &bull; Hyderabad, India", [
        ("requirements", "Aligned <strong>13+ stakeholders</strong> across Business, Operations, Product, Compliance and PMO on scope through <strong>20+ requirements workshops</strong>, and documented the outcome as BRDs, FRDs, SRS, use cases and BDD acceptance criteria."),
        ("api requirements", "Wrote requirements for <strong>2 payment gateway integrations</strong> that Engineering and QA could build and test from: REST API requirements, API documentation, UML workflow diagrams, data models and field-level data mappings (Visio, Lucidchart). Reviewed the API contracts and JSON payloads and tested the APIs in Postman."),
        ("requirements", "Documented the compliance requirements for both payment integrations with Compliance."),
        ("sql bi", "Found <strong>3 recurring SLA breach patterns</strong> in <strong>100,000+ transaction records</strong> using SQL and Python on Azure, and reported them in Power BI. The findings fed process-improvement actions."),
        ("requirements uat", "Prioritized requirements across <strong>4 modules</strong> with MoSCoW and refined the JIRA and Azure DevOps backlog with the Product Owner and Scrum Master. Joined sprint planning and daily stand-ups, and pushed back on 3 feature requests that had no business justification."),
        ("requirements uat", "Handled <strong>12+ change requests</strong> across <strong>2 SAFe releases</strong> using fit-gap and impact analysis, and kept the RTM current."),
        ("uat", "Coordinated UAT and functional, regression and integration testing across <strong>350+ test cases</strong> with QA and Engineering. Logged and triaged defects in JIRA and supported go-live and user training. No critical defects were reported."),
        ("requirements api", "Answered developers&rsquo; questions during build, validated features against the specifications, and checked Figma wireframes with the UX/UI team. Kept business rules, data dictionaries and field mappings current in Confluence and Excel.")
    ], 0)

    roles += role_tagged("Business Analyst", "Vmoksha Technologies Pvt. Ltd &bull; Bengaluru, India", [
        ("sql requirements", "Cut error recurrence and rework, saving <strong>2 weeks per cycle</strong>. Analyzed AS-IS and TO-BE processes with SQL, fishbone and 5-Why root-cause analysis on recurring SLA shortfalls, and applied Lean and Six Sigma methods.")
    ], 1)

    roles += role_tagged("Business Analyst", "Iinfocomm IT Services Private Limited &bull; Bengaluru, India", [
        ("requirements uat", "Delivered <strong>3 concurrent modules</strong> on time. Ran Three Amigos sessions with Product, Engineering and QA and converted stakeholder needs into functional requirements and BDD acceptance criteria."),
        ("requirements api", "Ran gap analysis across <strong>4 business units</strong> and documented functional requirements (SRS), business rules and control requirements in Confluence. Reviewed API contracts against them and maintained the RTM and RACI."),
        ("uat", "Coordinated UAT, smoke, sanity and regression testing across <strong>50+ JIRA-tracked test cases</strong> with QA and Engineering. The delivered modules had no reported post-launch incidents.")
    ], 2)

    roles += role_tagged('Associate Software Engineer &ndash; Promoted to BA', "Iinfocomm IT Services Private Limited &bull; Bengaluru, India", [
        ("bi requirements", "Took 3 reporting features from elicitation through stakeholder acceptance. Promoted to Business Analyst after 17 months, <strong>six months ahead of the expected timeline</strong>."),
        ("bi requirements", "Defined Power BI reporting requirements, data models and BDD user stories from the input of <strong>15+ Finance and Operations stakeholders</strong>."),
        ("bi requirements", "Won executive approval for a reporting automation business case projecting <strong>3+ hours of weekly manual-effort savings</strong>.")
    ], 3)

    skills_filter = '''<div class="skills-filter-wrap rv" role="group" aria-label="Filter experience by skill focus">
  <span class="sf-label">Filter bullets by focus:</span>
  <div class="sf-chips">
    <button type="button" class="skill-filter-chip is-active" data-skill="all" aria-pressed="true">All experience</button>
    <button type="button" class="skill-filter-chip" data-skill="requirements" aria-pressed="false">Requirements &amp; BRD</button>
    <button type="button" class="skill-filter-chip" data-skill="sql" aria-pressed="false">SQL &amp; Data Analysis</button>
    <button type="button" class="skill-filter-chip" data-skill="api" aria-pressed="false">REST APIs &amp; Specs</button>
    <button type="button" class="skill-filter-chip" data-skill="bi" aria-pressed="false">BI &amp; Reporting</button>
    <button type="button" class="skill-filter-chip" data-skill="uat" aria-pressed="false">SIT / UAT &amp; Agile</button>
    <button type="button" class="skill-filter-chip sf-clear" id="sfClear" hidden aria-label="Clear active filter">&times; Clear</button>
  </div>
  <span class="sf-count" id="sfCount" aria-live="polite">Showing 15 of 15 bullets</span>
  <div id="skillFilterLive" class="sr-only" role="status"></div>
</div>'''

    return head("Resume", "Gautam Reddy &mdash; Business Analyst", "Business Analyst with 4+ years in requirements and reporting analysis, including payment gateway and REST API integration projects. Writes the BRDs, FRDs, API requirements, data mappings and acceptance criteria that Engineering and QA build and test from, and follows each release through UAT and go-live.", F.seq_resume("rs")) + f'''
<section class="sec sec--first has-flow" data-bg-anim="horizon">{F.seq_resume_sql("rs1")}<div class="wrap">
<div class="actions rv" style="margin:0 0 36px">
  <a class="btn btn-primary" href="{LI}" target="_blank" rel="noopener noreferrer">View LinkedIn profile <span class="sr-only">(opens in new tab)</span></a>
  <a class="btn btn-ghost" href="{HR}" target="_blank" rel="noopener noreferrer">HackerRank profile <span class="sr-only">(opens in new tab)</span></a>
  <a class="btn btn-ghost" href="contact.html">Contact me</a>
</div>
<div class="proof">
<div class="proof-card {rv(0)}"><b data-count="100" data-suf="K+">100K+</b><span class="source-tag">Marolix &bull; SQL &amp; Azure</span><span>transaction records validated</span></div>
<div class="proof-card {rv(1)}"><b data-count="350" data-suf="+">350+</b><span class="source-tag">SIT, UAT &amp; Regression</span><span>test cases cleared (0 critical defects)</span></div>
<div class="proof-card {rv(2)}"><b data-count="20" data-suf="+">20+</b><span class="source-tag">Requirements Elicitation</span><span>workshops facilitated across 13+ stakeholders</span></div>
<div class="proof-card {rv(3)}"><b data-count="12" data-suf="+">12+</b><span class="source-tag">Marolix &bull; Scope &amp; CRs</span><span>change requests managed across 2 SAFe releases</span></div>
</div>
<p class="note">Metrics from resume and past project delivery records.</p>
</div></section>

<section class="sec band has-flow">{F.seq_resume_uat("rs2")}<div class="wrap">
<div class="resume-layout">
  <div class="resume-main">
    {sh(1, "Experience", "Professional experience")}
    {skills_filter}
    <div class="roles">{roles}</div>
    <div style="margin-top:56px">
      {sh(2, "Education", "Education &amp; certifications")}
      <dl class="facts card rv"><dt>Education</dt><dd><strong>B.Tech, Mechanical Engineering (Minor: Computer Science)</strong>, Biju Patnaik University of Technology &bull; 2016 to 2020.</dd>
      <dt>Certification</dt><dd><strong>Google Data Analytics Professional Certificate</strong> (Coursera), 2023.</dd></dl>
    </div>
  </div>
  <aside class="resume-sidebar" aria-label="Skills &amp; Expertise sidebar">
    <div class="card resume-side-card rv">
      <h3>Core Competencies &amp; Technical Skills</h3>
      <p class="small muted">Domain depth and practical tools across past roles:</p>
      <div class="skill-meter-list">
        <div class="skill-meter-row">
          <div class="sm-head"><b>Business Analysis</b><span>4+ yrs</span></div>
          <div class="sm-desc">Requirements Gathering, Requirements Analysis, BRD/FRD, SRS, User Stories, Acceptance Criteria (BDD), Use Cases, Fit-Gap Analysis, Functional Specifications, Business Process Analysis, Stakeholder Management</div>
        </div>
        <div class="skill-meter-row">
          <div class="sm-head"><b>Technical Analysis &amp; Integration</b><span>4+ yrs</span></div>
          <div class="sm-desc">Technical Requirements, REST APIs, API Documentation, API Contract Review, JSON, API Testing (Postman), System Integration, Payment Gateways, Data Mapping, Data Modeling, Process Mapping (BPMN/UML), Wireframes, RTM</div>
        </div>
        <div class="skill-meter-row">
          <div class="sm-head"><b>Data &amp; Reporting</b><span>4+ yrs</span></div>
          <div class="sm-desc">SQL, Python, Power BI, Excel, Data Analysis, Root Cause Analysis</div>
        </div>
        <div class="skill-meter-row">
          <div class="sm-head"><b>Agile &amp; Testing</b><span>4+ yrs</span></div>
          <div class="sm-desc">Agile, Scrum, SAFe, SDLC, Sprint Planning, Backlog Refinement, Change Management, UAT, Test Cases, Defect Triage</div>
        </div>
      </div>
      <h4 class="sidebar-skills-heading" style="margin:20px 0 8px;font-size:.9rem;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)">Tools</h4>
      <div class="side-tags">{tags(["JIRA", "Confluence", "Azure DevOps", "Postman", "Visio", "Lucidchart", "Figma"])}</div>
    </div>
  </aside>
</div>
</div></section>
''' + cta(h="Need a BA who connects requirements, data and delivery?", t="Tell me about the role or scope and the outcome your team is aiming for.")

# ---------------------------------------------------------------- contact
def contact():
    opts = lambda l: "".join(f"<option>{esc(o)}</option>" for o in l)
    return head("Contact", "Contact a Business Analyst: tell me what you&rsquo;re trying to solve.", "For a full-time, hybrid or remote role, reach out directly. For systems analysis or technical specifications, describe the problem and the outcome.", F.seq("ct")) + f'''
<section class="sec sec--first has-flow" data-bg-anim="radar">{F.seq_contact("ct1")}<div class="wrap contact-two-col">
<div class="rv contact-rail">
  <h2>Reach me directly</h2>
  <div class="reply-status"><span class="reply-dot-static" aria-hidden="true"></span> Direct email enquiry &bull; Typically replies within 1&ndash;2 business days</div>
  <div class="tz-badge" style="margin-top:14px">
    <span class="tz-globe" aria-hidden="true"><svg class="tz-globe-ico" viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#0284c7"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z" fill="#10b981"/><circle cx="12" cy="12" r="10" stroke="#fbbf24" stroke-width="1.5"/><line x1="2" y1="12" x2="22" y2="12" stroke="#fde047" stroke-width="1.5"/></svg></span>
    <span><b>Time zone:</b> IST (UTC+5:30) &bull; Overlap with EMEA / US morning hours</span>
  </div>

  <div class="globe-card" id="globeCard" data-globe>
    <div class="globe-card-head">
      <div class="globe-badge-wrap">
        <span class="globe-pulse-dot" aria-hidden="true"></span>
        <span class="globe-badge-title">Interactive 3D Globe</span>
      </div>
      <button type="button" class="globe-btn-reset" id="globeResetBtn" title="Reset view to Bengaluru (UTC+5:30)" aria-label="Reset globe to Bengaluru">
        <svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true">
          <circle cx="12" cy="12" r="10" fill="#2563eb" fill-opacity="0.15"/>
          <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8" stroke="#2563eb" stroke-width="2.2" stroke-linecap="round"/>
          <polygon points="3 3 8 8 3 8" fill="#f59e0b"/>
        </svg>
      </button>
    </div>
    <div class="globe-canvas-wrap">
      <canvas id="globeCanvas" class="globe-canvas" role="img" aria-label="Interactive 3D globe highlighting Bengaluru, India and global remote availability"></canvas>
    </div>
    <div class="globe-card-foot">
      <div class="globe-location-info">
        <span aria-hidden="true">&#128205; </span><strong>Bengaluru, India</strong> &bull; Open to Global Remote
      </div>
      <div class="globe-hint-pill" aria-hidden="true">
        <span class="globe-hint-icon">&#128161;</span>
        <span>Scroll to zoom &bull; Drag to rotate</span>
      </div>
    </div>
  </div>

  <ul class="contact-list" style="margin-top:20px">
    <li><span>{ICO_MAIL}Email</span><div><a href="mailto:{EMAIL}">{EMAIL}</a> <button class="chip copy" id="copyEmailBtn" type="button" data-copy="{EMAIL}" aria-label="Copy email address">Copy</button><span id="copyStatusLive" role="status" class="sr-only"></span></div></li>
    <li><span>{ICO_LI}LinkedIn</span><div>{ext(LI, "gautam-reddy-analyst")}</div></li>
    <li><span>{ICO_GH}GitHub</span><div>{ext(GH, "reddygautam98")}</div></li>
    <li><span>{ICO_HR}HackerRank</span><div>{ext(HR, "reddygautam98")}</div></li>
    <li><span>{ICO_LOC}Location</span><div>Bengaluru, India (Open to global remote)</div></li>
  </ul>
  <h3 style="margin:32px 0 10px">Useful details to include</h3>
  <ul class="muted" style="padding-left:1.1em;margin:0">
    <li>The problem and who it affects</li>
    <li>The output you need and how it will be used</li>
    <li>Relevant tools, systems, data types and deadlines</li>
    <li>Any constraints or acceptance criteria</li>
  </ul>
  <p class="disclaimer"><b>Please don&rsquo;t include</b> passwords, confidential source files, regulated records or sensitive customer data in a first message.</p>
</div>

<div class="form-card rv">
  <h2 class="h2-md">Project enquiry</h2>
  <p class="muted small" style="margin:8px 0 16px">This site stores nothing. The button opens a draft in your email app and nothing is sent until you press Send.</p>
  <p class="small" style="margin:0 0 16px;color:var(--muted)">* Required fields</p>
  <form id="enquiry" data-email="{EMAIL}" novalidate>
    <div id="form-errors" class="form-errors" role="alert" aria-live="assertive" hidden></div>
    <div class="row2">
      <div class="form-group"><label for="enquiry-name">Your name <span class="req" aria-hidden="true">*</span></label><input id="enquiry-name" name="name" autocomplete="name" required aria-describedby="err-name"><span class="err" id="err-name"></span></div>
      <div class="form-group"><label for="enquiry-email">Email <span class="req" aria-hidden="true">*</span></label><input id="enquiry-email" name="email" type="email" autocomplete="email" inputmode="email" required aria-describedby="err-email"><span class="err" id="err-email"></span></div>
    </div>
    <div class="form-group"><label for="enquiry-company">Company <span class="opt">(optional)</span></label><input id="enquiry-company" name="company" autocomplete="organization"></div>
    <div class="form-group"><label for="enquiry-service">What do you need help with? <span class="req" aria-hidden="true">*</span></label><select id="enquiry-service" name="service" required aria-describedby="err-service"><option value="" disabled selected>Select a service...</option>{opts(["Business analysis and requirements", "Data analysis and BI reporting", "SQL, data quality and reporting", "API and integration analysis", "UAT, testing and release support", "Custom BA scope & advisory", "A role at my company", "Not sure yet"])}</select><span class="err" id="err-service"></span></div>
    <div class="row2">
      <div class="form-group"><label for="enquiry-type">Engagement type</label><select id="enquiry-type" name="type"><option value="" disabled selected>Select engagement type...</option>{opts(["Full-time role", "Discovery or review", "Defined deliverable", "Ongoing support", "Prototype or feasibility", "Not sure yet"])}</select></div>
      <div class="form-group"><label for="enquiry-timeline">Target timeline</label><select id="enquiry-timeline" name="timeline"><option value="" disabled selected>Select timeline...</option>{opts(["Flexible", "As soon as practical", "Within 2 to 4 weeks", "Within 1 to 3 months", "Specific deadline"])}</select></div>
    </div>
    <div class="form-group"><label for="enquiry-msg">Describe the problem and the outcome you want <span class="req" aria-hidden="true">*</span></label><textarea id="enquiry-msg" name="msg" required aria-describedby="err-msg"></textarea><span class="err" id="err-msg"></span></div>
    <div class="form-group"><label for="enquiry-ref">Reference link <span class="opt">(optional)</span></label><input id="enquiry-ref" name="ref" type="url" aria-describedby="err-ref"><span class="err" id="err-ref"></span></div>
    <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap"><button class="btn btn-primary" type="submit">Prepare email draft</button><button class="btn btn-ghost" type="button" id="copyEnquiryBtn">Copy message</button><span class="muted small">Or email directly: <a href="mailto:{EMAIL}">{EMAIL}</a></span></div>
    <p id="sent" class="muted small" hidden role="status" tabindex="-1">Preparing your email draft. If your email application does not open automatically, please send your enquiry directly to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  </form>

  <div class="contact-fallback-card" id="fallbackCard" hidden style="margin-top:24px">
    <div class="cf-head">
      <span class="cf-title">Email client didn&rsquo;t open?</span>
      <span class="cf-sub">Copy this prepared message into your email client:</span>
    </div>
    <textarea class="cf-textarea" id="fallbackTextarea" readonly rows="4" aria-label="Pre-formatted enquiry text to copy"></textarea>
    <div class="cf-actions">
      <button type="button" class="btn btn-sm btn-ghost" id="copyFallbackBtn">Copy to clipboard</button>
      <a class="btn btn-sm btn-ghost" id="openGmailBtn" href="https://mail.google.com/mail/?view=cm&amp;fs=1&amp;to={EMAIL}" target="_blank" rel="noopener noreferrer">Open in Gmail <span class="sr-only">(opens in new tab)</span></a>
      <span class="muted small">Direct recipient: <code>{EMAIL}</code></span>
    </div>
  </div>
</div>
</div></section>
'''

# ---------------------------------------------------------------- sample item icons
ICO_SEC_DOCS = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" fill="#2563eb"/><polyline points="14 2 14 8 20 8" fill="#93c5fd"/><rect x="7" y="12" width="10" height="2" rx="1" fill="#ffffff"/><rect x="7" y="16" width="6" height="2" rx="1" fill="#fbbf24"/></svg>'
ICO_SEC_DIAG = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="1.5" fill="#f43f5e"/><rect x="14" y="3" width="7" height="7" rx="1.5" fill="#8b5cf6"/><rect x="14" y="14" width="7" height="7" rx="1.5" fill="#06b6d4"/><path d="M10 6.5h4M17.5 10v4" stroke="#fbbf24" stroke-width="2.2" stroke-linecap="round"/></svg>'
ICO_SEC_DATA = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" aria-hidden="true"><ellipse cx="12" cy="5" rx="9" ry="3" fill="#10b981"/><path d="M21 5v7c0 1.66-4 3-9 3s-9-1.34-9-3V5" fill="#059669"/><path d="M21 12v7c0 1.66-4 3-9 3s-9-1.34-9-3v-7" fill="#047857"/><circle cx="12" cy="12" r="1.5" fill="#fde047"/></svg>'

ICO_DOC_BRD = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#185abd"/><path d="M6 4h8l5 5v11a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1z" fill="#2b579a"/><polyline points="14 4 14 9 19 9" fill="#93c5fd"/><rect x="8" y="13" width="8" height="1.8" rx="0.9" fill="#ffffff"/><rect x="8" y="16.5" width="5" height="1.8" rx="0.9" fill="#facc15"/></svg>'
ICO_DOC_FRD = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#2563eb"/><path d="M6 4h8l5 5v11a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1z" fill="#1d4ed8"/><polyline points="14 4 14 9 19 9" fill="#60a5fa"/><path d="m9 15-2 2 2 2M15 15l2 2-2 2" stroke="#fde047" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ICO_DOC_STORIES = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#7c3aed"/><rect x="5" y="5" width="14" height="14" rx="2" fill="#6d28d9"/><path d="m8.5 12 2.5 2.5 5-5" stroke="#34d399" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><circle cx="16" cy="7" r="1.5" fill="#facc15"/></svg>'
ICO_DOC_RTM = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#059669"/><rect x="4" y="4" width="16" height="16" rx="2" fill="#047857" stroke="#34d399" stroke-width="1.5"/><path d="M4 10h16M4 15h16M10 4v16M15 4v16" stroke="#10b981" stroke-width="1.2"/><circle cx="7" cy="7" r="1.5" fill="#fde047"/><circle cx="12.5" cy="12.5" r="1.5" fill="#38bdf8"/></svg>'
ICO_DOC_DISCOVERY = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#d97706"/><circle cx="11" cy="11" r="5" stroke="#ffffff" stroke-width="2" fill="#f59e0b"/><path d="m15 15 4 4" stroke="#fde047" stroke-width="2.5" stroke-linecap="round"/><circle cx="11" cy="11" r="2" fill="#ffffff"/></svg>'
ICO_DOC_BUNDLE = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#4f46e5"/><polygon points="12 4 20 8 12 12 4 8" fill="#818cf8"/><polygon points="12 9 20 13 12 17 4 13" fill="#6366f1"/><polygon points="12 14 20 18 12 22 4 18" fill="#4338ca"/></svg>'

ICO_DIAG_PROCESS = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#e11d48"/><circle cx="7" cy="7" r="3" fill="#ffffff"/><polygon points="17 4 21 7 17 10 13 7" fill="#facc15"/><rect x="13" y="13" width="7" height="6" rx="1.5" fill="#34d399"/><path d="M7 10v4a2 2 0 0 0 2 2h4" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round"/></svg>'
ICO_DIAG_ARCH = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#0891b2"/><rect x="4" y="4" width="16" height="5" rx="1.5" fill="#22d3ee"/><rect x="4" y="15" width="16" height="5" rx="1.5" fill="#06b6d4"/><path d="M12 9v6" stroke="#ffffff" stroke-width="2.5"/><circle cx="12" cy="12" r="2" fill="#facc15"/></svg>'
ICO_DIAG_ERD = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#0284c7"/><ellipse cx="12" cy="7" rx="6.5" ry="2.5" fill="#38bdf8"/><path d="M5.5 7v5c0 1.4 2.9 2.5 6.5 2.5s6.5-1.1 6.5-2.5V7M5.5 12v5c0 1.4 2.9 2.5 6.5 2.5s6.5-1.1 6.5-2.5v-5" stroke="#ffffff" stroke-width="1.8"/><circle cx="17" cy="12" r="1.5" fill="#fde047"/></svg>'
ICO_DIAG_API = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#0d9488"/><rect x="4" y="6" width="16" height="12" rx="2" fill="#115e59" stroke="#2dd4bf" stroke-width="1.5"/><rect x="6" y="9" width="4" height="2.5" rx="0.8" fill="#10b981"/><rect x="11" y="9" width="6" height="2.5" rx="0.8" fill="#38bdf8"/><circle cx="16" cy="14" r="1.5" fill="#facc15"/></svg>'
ICO_DIAG_BI = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#d97706"/><rect x="5" y="13" width="3.5" height="7" rx="1" fill="#fde047"/><rect x="10.2" y="9" width="3.5" height="11" rx="1" fill="#fbbf24"/><rect x="15.5" y="4" width="3.5" height="16" rx="1" fill="#ffffff"/><circle cx="17" cy="4" r="1.5" fill="#22c55e"/></svg>'
ICO_DIAG_FIGMA = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#18181b"/><path d="M12 12a3 3 0 1 1 6 0 3 3 0 0 1-6 0z" fill="#1abcfe"/><path d="M6 18a3 3 0 0 1 3-3h3v3a3 3 0 1 1-6 0z" fill="#0acf83"/><path d="M12 3v6h3a3 3 0 1 0 0-6h-3z" fill="#ff7262"/><path d="M6 6a3 3 0 0 0 3 3h3V3H9a3 3 0 0 0-3 3z" fill="#f24e1e"/><path d="M6 12a3 3 0 0 0 3 3h3V9H9a3 3 0 0 0-3 3z" fill="#a259ff"/></svg>'
ICO_DIAG_FIGJAM = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#ea580c"/><rect x="5" y="5" width="6" height="6" rx="1.5" fill="#f43f5e"/><rect x="13" y="5" width="6" height="6" rx="1.5" fill="#facc15"/><rect x="5" y="13" width="6" height="6" rx="1.5" fill="#06b6d4"/><rect x="13" y="13" width="6" height="6" rx="1.5" fill="#a855f7"/></svg>'

ICO_DATA_RTM = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#059669"/><rect x="4" y="4" width="16" height="16" rx="2" fill="#047857" stroke="#ffffff" stroke-width="1.5"/><path d="M4 10h16M4 15h16M10 4v16M15 4v16" stroke="#34d399" stroke-width="1.5"/><circle cx="7" cy="7" r="1.5" fill="#fde047"/></svg>'
ICO_DATA_TESTS = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#10b981"/><path d="m7 12 3.5 3.5 6.5-6.5" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="18" cy="6" r="2" fill="#facc15"/></svg>'
ICO_DATA_STORIES = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#8b5cf6"/><rect x="5" y="4" width="14" height="16" rx="2" fill="#7c3aed"/><path d="M8 8h8M8 12h8M8 16h5" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round"/><circle cx="15" cy="16" r="1.5" fill="#facc15"/></svg>'
ICO_DATA_SQL = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#336791"/><ellipse cx="12" cy="7" rx="6" ry="2.2" fill="#60a5fa"/><path d="M6 7v5c0 1.2 2.7 2.2 6 2.2s6-1 6-2.2V7M6 12v5c0 1.2 2.7 2.2 6 2.2s6-1 6-2.2v-5" stroke="#ffffff" stroke-width="1.8"/><polygon points="12 14 15 17 9 17" fill="#fde047"/></svg>'
ICO_EYE = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="#2563eb" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3" fill="#38bdf8" stroke="#1d4ed8"/></svg>'

def flink(href, text, ico_type="", download=False, target_blank=True, doc_title=""):
    dl = " download" if download else ""
    tgt = ' target="_blank" rel="noopener noreferrer"' if target_blank else ""
    ico_svg = ""
    cls_extra = ""
    sr_title = f'<span class="sr-only">: {doc_title}</span>' if doc_title else ''
    sr_newtab = '<span class="sr-only"> (opens in new tab)</span>' if target_blank else ''
    hint_title = ' title="Plain text Mermaid source file"' if ico_type == "mmd" else ''

    if ico_type == "pdf":
        cls_extra = " link-btn-pdf"
        ico_svg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#dc2626"/><path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z" fill="#ef4444"/><polyline points="14 3 14 9 20 9" fill="#fca5a5"/><path d="M9 13v4M9 15h2a1 1 0 0 0 0-2H9" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round"/></svg>'
    elif ico_type == "word":
        cls_extra = " link-btn-word"
        ico_svg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#185abd"/><path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z" fill="#2b579a"/><polyline points="14 3 14 9 20 9" fill="#93c5fd"/><path d="m8 13 1.5 5 1.5-5 1.5 5 1.5-5" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    elif ico_type == "csv":
        cls_extra = " link-btn-csv"
        ico_svg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#107c41"/><rect x="4" y="4" width="16" height="16" rx="2" fill="#0e6b37"/><path d="M4 10h16M4 15h16M10 4v16M15 4v16" stroke="#34d399" stroke-width="1.2"/><path d="m7.5 12 2 3-2 3M9.5 12l-2 3 2 3" stroke="#ffffff" stroke-width="1.5"/></svg>'
    elif ico_type == "sql":
        cls_extra = " link-btn-sql"
        ico_svg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#0284c7"/><ellipse cx="12" cy="6" rx="7" ry="2.2" fill="#38bdf8"/><path d="M5 6v6c0 1.2 3.1 2.2 7 2.2s7-1 7-2.2V6" stroke="#ffffff" stroke-width="1.5"/><polygon points="12 11 15 14 9 14" fill="#fde047"/></svg>'
    elif ico_type == "img":
        cls_extra = " link-btn-img"
        ico_svg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#8b5cf6"/><circle cx="8" cy="8" r="2.5" fill="#fde047"/><polygon points="4 20 10 13 14 17 20 10 20 20" fill="#34d399"/></svg>'
    elif ico_type == "mmd":
        cls_extra = " link-btn-mmd"
        ico_svg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#06b6d4"/><polygon points="12 4 4 8 12 12 20 8" fill="#22d3ee"/><polygon points="4 14 12 18 20 14" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/></svg>'
    elif ico_type == "figma":
        cls_extra = " link-btn-figma"
        ico_svg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#18181b"/><path d="M12 12a3 3 0 1 1 6 0 3 3 0 0 1-6 0z" fill="#1abcfe"/><path d="M6 18a3 3 0 0 1 3-3h3v3a3 3 0 1 1-6 0z" fill="#0acf83"/><path d="M12 3v6h3a3 3 0 1 0 0-6h-3z" fill="#ff7262"/><path d="M6 6a3 3 0 0 0 3 3h3V3H9a3 3 0 0 0-3 3z" fill="#f24e1e"/><path d="M6 12a3 3 0 0 0 3 3h3V9H9a3 3 0 0 0-3 3z" fill="#a259ff"/></svg>'
    elif ico_type == "figjam":
        cls_extra = " link-btn-figjam"
        ico_svg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#ea580c"/><rect x="5" y="5" width="6" height="6" rx="1.5" fill="#f43f5e"/><rect x="13" y="5" width="6" height="6" rx="1.5" fill="#facc15"/><rect x="5" y="13" width="6" height="6" rx="1.5" fill="#06b6d4"/><rect x="13" y="13" width="6" height="6" rx="1.5" fill="#a855f7"/></svg>'
    elif ico_type == "gh":
        cls_extra = " link-btn-gh"
        ico_svg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="#ffffff" aria-hidden="true"><rect width="24" height="24" rx="12" fill="#24292f"/><circle cx="18" cy="6" r="2.5" fill="#a855f7"/><path d="M12 4C7.58 4 4 7.58 4 12c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0020 12c0-4.42-3.58-8-8-8z"/></svg>'
    elif ico_type == "bi":
        cls_extra = " link-btn-bi"
        ico_svg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#d97706"/><rect x="5" y="13" width="3.5" height="7" rx="1" fill="#fde047"/><rect x="10.2" y="9" width="3.5" height="11" rx="1" fill="#fbbf24"/><rect x="15.5" y="4" width="3.5" height="16" rx="1" fill="#ffffff"/></svg>'
    elif ico_type == "xlsx":
        cls_extra = " link-btn-csv"
        ico_svg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#107c41"/><rect x="4" y="4" width="16" height="16" rx="2" fill="#0e6b37"/><path d="M4 10h16M4 15h16M10 4v16" stroke="#34d399" stroke-width="1.2"/><path d="m12.5 11.5 3.5 5m0-5-3.5 5" stroke="#ffffff" stroke-width="1.7" stroke-linecap="round"/></svg>'
    elif ico_type == "api":
        cls_extra = " link-btn-mmd"
        ico_svg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#0284c7"/><path d="M9 7c-1.5 0-2 1-2 2v1.5c0 1-1 1.5-1.5 1.5.5 0 1.5.5 1.5 1.5V15c0 1 .5 2 2 2M15 7c1.5 0 2 1 2 2v1.5c0 1 1 1.5 1.5 1.5-.5 0-1.5.5-1.5 1.5V15c0 1-.5 2-2 2" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round"/></svg>'
    elif ico_type == "zip":
        cls_extra = " link-btn-pdf"
        ico_svg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#7c3aed"/><path d="M6 4h12a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z" fill="#6d28d9"/><path d="M11 5h2v2h-2zm0 3h2v2h-2zm0 3h2v2h-2zm-1 3h4v4h-4z" fill="#fde047"/></svg>'
    return f'<a href="{href}"{tgt}{dl}{hint_title} class="file-link-btn{cls_extra}">{ico_svg}<span>{text}</span>{sr_title}{sr_newtab}</a>'

# ---------------------------------------------------------------- samples
def sitem(t, d, links, item_id="", ico="", featured=False, status="", phase="all"):
    id_attr = f' id="{item_id}"' if item_id else ''
    feat_cls = ' file-item-featured' if (featured or item_id == 'bundle') else ''
    item_cls = f' file-item-ico-{item_id}' if item_id else ''
    ico_box = f'<div class="file-item-ico{item_cls}" aria-hidden="true">{ico}</div>' if ico else ''
    if status in ["Approved", "Signed Off", "Validated", "Consolidated"]:
        status_cls = "approved"
        display_status = f"{status} (Sample)"
    elif status in ["In Review"]:
        status_cls = "review"
        display_status = "In Review (Sample)"
    elif status in ["Sprint Ready"]:
        status_cls = "sprint"
        display_status = "Sprint Ready (Sample)"
    elif status in ["Not Run"]:
        status_cls = "notrun"
        display_status = "Not Run (Mock)"
    elif status in ["Sample"]:
        status_cls = "draft"
        display_status = "Sample Reference"
    else:
        status_cls = "draft"
        display_status = "Draft / Sample"
    status_badge = f'<span class="status-badge badge {status_cls}">{display_status}</span>' if status else ''
    return f'''<li class="rv file-item{feat_cls}"{id_attr} data-phase="{phase}">
  <div class="file-item-main">
    {ico_box}
    <div class="file-item-body">
      <div class="file-item-title-row"><h3>{t}</h3>{status_badge}</div>
      <div class="file-item-desc">{d}</div>
    </div>
  </div>
  <div class="links">{"".join(links)}</div>
</li>'''

def samples():
    docs_base = "samples/docs"
    def doc_sz(fn, folder="docs"):
        p = os.path.join("samples", folder, fn)
        if os.path.exists(p):
            return round(os.path.getsize(p) / 1024)
        p2 = os.path.join("docs", "samples", folder, fn)
        if os.path.exists(p2):
            return round(os.path.getsize(p2) / 1024)
        return 100

    ddpg_repo = GH + "Data-Driven-Payment-Gateway-Requirements"
    sz_ddpg_pdf = doc_sz("W5-3_Executive_Summary.pdf", "ddpg")
    sz_ddpg_xlsx = doc_sz("Week3_Payment_Gateway_Dashboard_and_ROI.xlsx", "ddpg")
    sz_ddpg_zip = doc_sz("DDPG_Complete_Case_Study_Pack.zip", "ddpg")
    sz_ddpg_w1 = doc_sz("W1_Scope_Hypotheses_and_Governance.pdf", "ddpg")
    sz_ddpg_w2 = doc_sz("W2_Data_Validation_and_Hypotheses_Report.pdf", "ddpg")
    sz_ddpg_w3 = doc_sz("W3_ROI_Cost_Benefit_and_Dashboard_Guide.pdf", "ddpg")
    sz_ddpg_brd = doc_sz("W4-1_BRD_FRD_and_Hero_Traceability.pdf", "ddpg")
    sz_ddpg_api = doc_sz("W4-2_API_Spec_and_Field_Mapping.pdf", "ddpg")
    sz_ddpg_uat = doc_sz("W4-4_UAT_Plan_24_Test_Cases.pdf", "ddpg")
    sz_ddpg_gov = doc_sz("W5-5_Senior_BA_Audit_and_Decision_Log.pdf", "ddpg")

    sz_pack = doc_sz("BA_Document_Pack_Payment_Reconciliation.pdf")
    sz_pack_docx = doc_sz("BA_Document_Pack_Payment_Reconciliation.docx")
    sz_bundle = doc_sz("PayTrack_Sample_BA_Documentation_Bundle.pdf")
    sz_brd_pdf = doc_sz("01_BRD_PayTrack_Sample.pdf")
    sz_frd_pdf = doc_sz("02_FRD_PayTrack_Sample.pdf")
    sz_stories_pdf = doc_sz("03_User_Stories_Acceptance_Criteria_Sample.pdf")
    sz_rtm_pdf = doc_sz("04_RTM_Test_Cases_UAT_Plan_Sample.pdf")
    sz_mom_pdf = doc_sz("05_Discovery_Workshop_MoM_Decision_Log_Sample.pdf")
    sz_rtm_matrix = doc_sz("06_Requirements_Traceability_Matrix_Sample.pdf")
    sz_tc_cat = doc_sz("07_Sample_Test_Cases_Catalogue.pdf")
    sz_us_back = doc_sz("08_Sample_User_Stories_Backlog.pdf")
    sz_sql_spec = doc_sz("09_SQL_Reconciliation_Validation_Spec.pdf")
    sz_pbi_spec = doc_sz("10_PowerBI_Operations_Dashboard_Spec.pdf")
    sz_ux_spec = doc_sz("11_PayTrack_UI_Wireframes_Spec.pdf")
    sz_cut_spec = doc_sz("12_PayTrack_Cutover_and_GoLive_Readiness.pdf")
    sz_sttm_spec = doc_sz("13_PayTrack_Source_to_Target_Mapping_STTM.pdf")
    sz_api_spec = doc_sz("14_PayTrack_REST_API_Contract_Spec.pdf")

    timeline = '''<div class="phase-timeline-bar rv" role="group" aria-label="Filter deliverables by phase">
  <button type="button" class="pt-step is-active" data-phase="all" aria-pressed="true" title="Show all deliverables"><span class="pt-num">&#10038;</span><span class="pt-name">All Deliverables</span></button>
  <div class="pt-sep" aria-hidden="true">&rarr;</div>
  <button type="button" class="pt-step" data-phase="1" aria-pressed="false" title="Filter to Phase 1: Discovery &amp; MoM"><span class="pt-num">01</span><span class="pt-name">Discovery &amp; MoM</span></button>
  <div class="pt-sep" aria-hidden="true">&rarr;</div>
  <button type="button" class="pt-step" data-phase="2" aria-pressed="false" title="Filter to Phase 2: BRD &amp; FRD Specs"><span class="pt-num">02</span><span class="pt-name">BRD &amp; FRD Specs</span></button>
  <div class="pt-sep" aria-hidden="true">&rarr;</div>
  <button type="button" class="pt-step" data-phase="3" aria-pressed="false" title="Filter to Phase 3: Stories &amp; BDD"><span class="pt-num">03</span><span class="pt-name">Stories &amp; BDD</span></button>
  <div class="pt-sep" aria-hidden="true">&rarr;</div>
  <button type="button" class="pt-step" data-phase="4" aria-pressed="false" title="Filter to Phase 4: RTM &amp; UAT"><span class="pt-num">04</span><span class="pt-name">RTM &amp; UAT</span></button>
</div>'''

    legend = '''<div class="status-legend-bar" aria-label="Document status legend">
  <span class="legend-title">Status Legend (Illustrative):</span>
  <span class="status-badge badge approved">Approved (Sample)</span>
  <span class="status-badge badge review">In Review (Sample)</span>
  <span class="status-badge badge sprint">Sprint Ready (Sample)</span>
  <span class="status-badge badge draft">Draft / Sample</span>
  <span class="status-badge badge notrun">Not Run (Mock)</span>
</div>'''

    view_toggle = '''<div class="samples-view-bar">
  <button type="button" class="phase-reset-btn" id="phaseResetBtn" hidden>Show all phases &times;</button>
  <span class="svb-label">Layout:</span>
  <div class="svb-toggles" role="group" aria-label="Choose layout view">
    <button type="button" class="svb-btn is-active" id="viewList" aria-pressed="true" title="List View"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect x="7" y="5" width="14" height="2.5" rx="1.25" fill="#3b82f6"/><rect x="7" y="11" width="14" height="2.5" rx="1.25" fill="#8b5cf6"/><rect x="7" y="17" width="14" height="2.5" rx="1.25" fill="#10b981"/><circle cx="4" cy="6.25" r="1.5" fill="#ef4444"/><circle cx="4" cy="12.25" r="1.5" fill="#f59e0b"/><circle cx="4" cy="18.25" r="1.5" fill="#10b981"/></svg> List</button>
    <button type="button" class="svb-btn" id="viewGrid" aria-pressed="false" title="Grid View"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="1.5" fill="#3b82f6"/><rect x="14" y="3" width="7" height="7" rx="1.5" fill="#10b981"/><rect x="3" y="14" width="7" height="7" rx="1.5" fill="#f59e0b"/><rect x="14" y="14" width="7" height="7" rx="1.5" fill="#8b5cf6"/></svg> Grid</button>
  </div>
</div>'''

    docs = "".join([
     sitem("Complete BA Document Pack — Payment Reconciliation Engine (Featured)", f"""35 pages &bull; {sz_pack} KB &bull; Comprehensive 17-deliverable Business Analysis Document Pack (PRE-2026): Problem Brief, Elicitation Plan, Gap Analysis, RACI Matrix, Scope Statement, BRD (BRD-PRE-001), FRD (FRD-PRE-001), Process Flow, System Architecture, Sequence Flow, Agile User Stories, RTM (RTM-PRE-001), Test Plan &amp; Cases (TST-PRE-001), UAT Plan (UAT-PRE-001), Cutover Checklist, and Benefits Realization.
<div class="bundle-fan" role="group" aria-label="Key document specifications (click to preview)">
  <button type="button" class="fan-doc" data-preview="brd" title="Preview BRD specifications"><span class="fan-doc-badge pdf">PDF</span><b>01 BRD</b><span>Scope &amp; RACI</span></button>
  <button type="button" class="fan-doc" data-preview="frd" title="Preview FRD specifications"><span class="fan-doc-badge pdf">PDF</span><b>02 FRD</b><span>System Specs</span></button>
  <button type="button" class="fan-doc" data-preview="stories" title="Preview User Stories &amp; Acceptance Criteria"><span class="fan-doc-badge pdf">PDF</span><b>03 Stories</b><span>BDD Criteria</span></button>
  <button type="button" class="fan-doc" data-preview="rtm" title="Preview Requirements Traceability Matrix &amp; Test Cases"><span class="fan-doc-badge pdf">PDF</span><b>04 RTM</b><span>UAT &amp; Tests</span></button>
  <button type="button" class="fan-doc" data-preview="mom" title="Preview Discovery Workshop MoM &amp; Decision Log"><span class="fan-doc-badge pdf">PDF</span><b>05 MoM</b><span>RAID Log</span></button>
</div>""", [flink("docs/BA_Document_Pack_Payment_Reconciliation.pdf", f"Download BA Pack ({sz_pack} KB)", "pdf", download=True, target_blank=False, doc_title="Complete BA Document Pack PDF"), flink("docs/BA_Document_Pack_Payment_Reconciliation.docx", f"Download Word Pack ({sz_pack_docx} KB)", "word", download=True, target_blank=False, doc_title="Complete BA Document Pack Word"), f'<button class="file-link-btn link-btn-preview" type="button" data-preview="bundle">{ICO_EYE}<span>Preview Excerpts</span></button>'], "bundle", ICO_DOC_BUNDLE, featured=True, status="Consolidated", phase="all"),
     sitem("Discovery Workshop MoM &amp; Decision Log", f"Phase 1 &bull; 6 pages ({sz_mom_pdf} KB) &bull; Workshop summary, discussion themes, open decisions, action tracker and RAID log.", [flink("docs/05_Discovery_Workshop_MoM_Decision_Log_Sample.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="Discovery Workshop MoM PDF"), flink("docs/05_Discovery_Workshop_MoM_Decision_Log_Sample.docx", "Word", "word", download=True, target_blank=False, doc_title="Discovery Workshop MoM Word")], "discovery", ICO_DOC_DISCOVERY, status="Signed Off", phase="1"),
     sitem("Business Requirements Document (BRD)", f"Phase 2 &bull; 12 pages ({sz_brd_pdf} KB) &bull; Business need, objectives, scope, stakeholders, assumptions, requirements and sign-off template.", [flink("docs/01_BRD_PayTrack_Sample.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="Business Requirements Document PDF"), flink("docs/01_BRD_PayTrack_Sample.docx", "Word", "word", download=True, target_blank=False, doc_title="Business Requirements Document Word")], "brd", ICO_DOC_BRD, status="Approved", phase="2"),
     sitem("Functional Requirements Document (FRD)", f"Phase 2 &bull; 16 pages ({sz_frd_pdf} KB) &bull; Functional behaviour, business rules, data entities, screen requirements, NFRs, error states and decisions to confirm.", [flink("docs/02_FRD_PayTrack_Sample.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="Functional Requirements Document PDF"), flink("docs/02_FRD_PayTrack_Sample.docx", "Word", "word", download=True, target_blank=False, doc_title="Functional Requirements Document Word")], "frd", ICO_DOC_FRD, status="In Review", phase="2"),
     sitem("User Stories and Acceptance Criteria", f"Phase 3 &bull; 8 pages ({sz_stories_pdf} KB) &bull; Prioritised stories with testable Given / When / Then criteria across operational personas.", [flink("docs/03_User_Stories_Acceptance_Criteria_Sample.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="User Stories and Acceptance Criteria PDF"), flink("docs/03_User_Stories_Acceptance_Criteria_Sample.docx", "Word", "word", download=True, target_blank=False, doc_title="User Stories and Acceptance Criteria Word")], "user-stories", ICO_DOC_STORIES, status="Sprint Ready", phase="3"),
     sitem("RTM, Test Cases and UAT Plan", f"Phase 4 &bull; 10 pages ({sz_rtm_pdf} KB) &bull; Traceability from requirement to test, test-case catalogue, UAT entry and exit criteria, sign-off record.", [flink("docs/04_RTM_Test_Cases_UAT_Plan_Sample.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="RTM and UAT Plan PDF"), flink("docs/04_RTM_Test_Cases_UAT_Plan_Sample.docx", "Word", "word", download=True, target_blank=False, doc_title="RTM and UAT Plan Word")], "uat", ICO_DOC_RTM, status="Draft", phase="4"),
     sitem("Cutover Plan &amp; Go-Live Readiness Checklist", f"Phase 4 &bull; ({sz_cut_spec} KB) &bull; T-72h to T+72h rollout timeline, 10 mandatory production gates, canary cutover &amp; rollback protocol.", [flink("docs/12_PayTrack_Cutover_and_GoLive_Readiness.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="PayTrack Cutover Plan PDF"), flink("docs/12_PayTrack_Cutover_and_GoLive_Readiness.docx", "Word", "word", download=True, target_blank=False, doc_title="PayTrack Cutover Plan Word")], "cutover", ICO_DOC_RTM, status="Approved", phase="4")])

    dg = "".join([
     sitem("Payment reconciliation process flow", "Phase 2 &bull; Matched path, validation failure, exception creation, review, resolution or escalation, and audit trail.", [flink("diagrams/Payment_Reconciliation_Process.svg", "SVG", "img", doc_title="Process Flow SVG"), flink("diagrams/Payment_Reconciliation_Process.png", "PNG", "img", download=True, target_blank=False, doc_title="Process Flow PNG"), flink("diagrams/Payment_Reconciliation_Process.mmd", "Mermaid", "mmd", download=True, target_blank=False, doc_title="Process Flow Mermaid")], "process-flow", ICO_DIAG_PROCESS, status="Validated", phase="2"),
     sitem("Conceptual solution architecture", "Phase 2 &bull; Portal, API, reconciliation service, data store, gateway adapter, audit and access control.", [flink("diagrams/Payment_Conceptual_Architecture.svg", "SVG", "img", doc_title="Architecture SVG"), flink("diagrams/Payment_Conceptual_Architecture.png", "PNG", "img", download=True, target_blank=False, doc_title="Architecture PNG"), flink("diagrams/Payment_Conceptual_Architecture.mmd", "Mermaid", "mmd", download=True, target_blank=False, doc_title="Architecture Mermaid")], "architecture", ICO_DIAG_ARCH, status="Draft", phase="2"),
     sitem("Logical data model (ERD)", "Phase 2 &bull; Entities and relationships for transactions, gateway events, reconciliation results, exceptions and audit events.", [flink("diagrams/Payment_Data_Model_ERD.svg", "SVG", "img", doc_title="ERD SVG"), flink("diagrams/Payment_Data_Model_ERD.png", "PNG", "img", download=True, target_blank=False, doc_title="ERD PNG"), flink("diagrams/Payment_Data_Model_ERD.mmd", "Mermaid", "mmd", download=True, target_blank=False, doc_title="ERD Mermaid")], "erd", ICO_DIAG_ERD, status="Approved", phase="2"),
     sitem("API sequence diagram", "Phase 2 &bull; Message flow for payment submission, gateway event, reconciliation and status query.", [flink("diagrams/Payment_API_Sequence.svg", "SVG", "img", doc_title="Sequence Diagram SVG"), flink("diagrams/Payment_API_Sequence.png", "PNG", "img", download=True, target_blank=False, doc_title="Sequence Diagram PNG"), flink("diagrams/Payment_API_Sequence.mmd", "Mermaid", "mmd", download=True, target_blank=False, doc_title="Sequence Diagram Mermaid")], "rest-api", ICO_DIAG_API, status="Validated", phase="2"),
     sitem("Exception lifecycle state machine", "Phase 2 &bull; Deterministic state transitions (PENDING_MATCH &rarr; MISMATCH &rarr; ESCALATED &rarr; RESOLVED) and audit trail guard.", [flink("diagrams/Payment_State_Transition_Flow.svg", "SVG", "img", doc_title="State Machine SVG"), flink("diagrams/Payment_State_Transition_Flow.png", "PNG", "img", download=True, target_blank=False, doc_title="State Machine PNG"), flink("diagrams/Payment_State_Transition_Flow.mmd", "Mermaid", "mmd", download=True, target_blank=False, doc_title="State Machine Mermaid")], "state-flow", ICO_DIAG_API, status="Validated", phase="2"),
     sitem("Dual-Gateway AS-IS, TO-BE &amp; State Diagrams (DDPG)", "Phase 2 &bull; Executed payment gateway architecture boards covering AS-IS pain points, TO-BE failover routing, and split-pay compensation.", [flink("ddpg/W1-4_AS-IS_Payment_Flow.png", "AS-IS PNG", "img", download=True, target_blank=False, doc_title="AS-IS Flow PNG"), flink("ddpg/W4-3_TO-BE_Payment_Flow_Figma.png", "TO-BE PNG", "img", download=True, target_blank=False, doc_title="TO-BE Flow PNG"), flink("ddpg/W4-5_Payment_State_Machine.png", "State PNG", "img", download=True, target_blank=False, doc_title="State Machine PNG")], "ddpg-diagrams", ICO_DIAG_PROCESS, status="Approved", phase="2"),
     sitem("Power BI operations dashboard (Related project)", f"Phase 3 &bull; 3 pages ({sz_pbi_spec} KB) &bull; Operational KPI tracking, reconciliation exception metrics, DAX measures and executive dashboard views.", [flink("docs/10_PowerBI_Operations_Dashboard_Spec.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="Power BI Dashboard Spec PDF"), flink("docs/10_PowerBI_Operations_Dashboard_Spec.docx", "Word", "word", download=True, target_blank=False, doc_title="Power BI Dashboard Spec Word"), flink("diagrams/Payment_PowerBI_Operations_Dashboard.png", "PNG", "img", download=True, target_blank=False, doc_title="Power BI Dashboard PNG"), flink("https://github.com/reddygautam98/Hr-data-analysis", "GitHub Repo &#8599;", "gh", doc_title="GitHub HR Repository")], "power-bi", ICO_DIAG_BI, status="Sample", phase="3"),
     sitem("Figma UI wireframes", f"Phase 1 &bull; 2 pages ({sz_ux_spec} KB) &bull; Editable overview dashboard and exception case-detail screen specs and offline wireframe board.", [flink("docs/11_PayTrack_UI_Wireframes_Spec.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="UI Wireframes Spec PDF"), flink("docs/11_PayTrack_UI_Wireframes_Spec.docx", "Word", "word", download=True, target_blank=False, doc_title="UI Wireframes Spec Word"), flink("diagrams/Payment_UI_Wireframes.png", "PNG", "img", download=True, target_blank=False, doc_title="UI Wireframes PNG"), flink("https://www.figma.com/design/qt1PFmcQNvtaJnLnrWxPKD", "Figma &#8599;", "figma", doc_title="Figma Wireframes")], "figma", ICO_DIAG_FIGMA, status="Draft", phase="1"),
     sitem("FigJam BA diagrams", "Phase 1 &bull; Editable process, API sequence and ERD diagrams on one collaborative board with local visual board export.", [flink("diagrams/Payment_FigJam_Architecture_Board.svg", "SVG", "img", doc_title="FigJam Board SVG"), flink("diagrams/Payment_FigJam_Architecture_Board.png", "PNG", "img", download=True, target_blank=False, doc_title="FigJam Board PNG"), flink("https://www.figma.com/board/N90uAbHaqe4OkCOUkNfNxX", "FigJam &#8599;", "figjam", doc_title="FigJam Board")], "figjam", ICO_DIAG_FIGJAM, status="Draft", phase="1")])

    sp = "".join([
     sitem("Source-to-Target Data Mapping (STTM)", f"Phase 2 &bull; ({sz_sttm_spec} KB) &bull; 8-field STTM transformation spec across Stripe, Razorpay &amp; internal ledger with null-safe 'Unavailable' guards.", [flink("docs/13_PayTrack_Source_to_Target_Mapping_STTM.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="PayTrack STTM Spec PDF"), flink("docs/13_PayTrack_Source_to_Target_Mapping_STTM.docx", "Word", "word", download=True, target_blank=False, doc_title="PayTrack STTM Spec Word"), flink("specs/source_to_target_mapping_sttm.csv", "STTM CSV", "csv", download=True, target_blank=False, doc_title="Source-to-Target Mapping CSV")], "sttm", ICO_DATA_RTM, status="Approved", phase="2"),
     sitem("REST API Contract &amp; Webhook Payloads", f"Phase 2 &bull; ({sz_api_spec} KB) &bull; OpenAPI 3.0.3 schema, RBAC 403/409 guards, and normalized gateway webhook JSON payloads.", [flink("docs/14_PayTrack_REST_API_Contract_Spec.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="PayTrack REST API Spec PDF"), flink("docs/14_PayTrack_REST_API_Contract_Spec.docx", "Word", "word", download=True, target_blank=False, doc_title="PayTrack REST API Spec Word"), flink("specs/paytrack_gateway_openapi.yaml", "OpenAPI YAML", "api", download=True, target_blank=False, doc_title="PayTrack OpenAPI YAML"), flink("specs/sample_webhook_payloads.json", "Payload JSON", "api", download=True, target_blank=False, doc_title="Webhook Payload JSON")], "api-contract", ICO_DIAG_API, status="Validated", phase="2"),
     sitem("Sample user stories backlog", f"Phase 3 &bull; 3 pages ({sz_us_back} KB) &bull; JIRA and Confluence backlog starter with Agile / Scrum priority, acceptance criteria and traceability.", [flink("docs/08_Sample_User_Stories_Backlog.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="Sample User Stories Backlog PDF"), flink("docs/08_Sample_User_Stories_Backlog.docx", "Word", "word", download=True, target_blank=False, doc_title="Sample User Stories Backlog Word"), flink("specs/sample_user_stories.csv", "CSV", "csv", download=True, target_blank=False, doc_title="User Stories CSV")], "user-stories-csv", ICO_DATA_STORIES, status="Sprint Ready", phase="3"),
     sitem("SQL reconciliation and validation queries", f"Phase 3 &bull; 4 pages ({sz_sql_spec} KB) &bull; Analytical SQL queries to detect amount mismatches, orphan gateway events and 4-hour SLA breach exceptions.", [flink("docs/09_SQL_Reconciliation_Validation_Spec.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="SQL Reconciliation Validation Spec PDF"), flink("docs/09_SQL_Reconciliation_Validation_Spec.docx", "Word", "word", download=True, target_blank=False, doc_title="SQL Reconciliation Validation Spec Word"), flink("specs/sample_reconciliation_queries.sql", "SQL", "sql", download=True, target_blank=False, doc_title="Reconciliation Queries SQL"), flink("../projects.html#analytics", "SQL Projects &#8599;", "sql", target_blank=False, doc_title="SQL Projects Portfolio")], "sql", ICO_DATA_SQL, status="Validated", phase="3"),
     sitem("Requirements traceability matrix", f"Phase 4 &bull; 2 pages ({sz_rtm_matrix} KB) &bull; Maps business requirements to functional requirements, stories and test cases.", [flink("docs/06_Requirements_Traceability_Matrix_Sample.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="Requirements Traceability Matrix PDF"), flink("docs/06_Requirements_Traceability_Matrix_Sample.docx", "Word", "word", download=True, target_blank=False, doc_title="Requirements Traceability Matrix Word"), flink("specs/requirements_traceability.csv", "CSV", "csv", download=True, target_blank=False, doc_title="Traceability CSV")], "rtm", ICO_DATA_RTM, status="Approved", phase="4"),
     sitem("Sample test cases catalogue", f"Phase 4 &bull; 3 pages ({sz_tc_cat} KB) &bull; Scenarios, preconditions, steps, expected results, traceability and Not Run status.", [flink("docs/07_Sample_Test_Cases_Catalogue.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="Sample Test Cases Catalogue PDF"), flink("docs/07_Sample_Test_Cases_Catalogue.docx", "Word", "word", download=True, target_blank=False, doc_title="Sample Test Cases Catalogue Word"), flink("specs/sample_test_cases.csv", "CSV", "csv", download=True, target_blank=False, doc_title="Test Cases CSV")], "test-cases", ICO_DATA_TESTS, status="Not Run", phase="4")])

    ddpg_items = "".join([
     sitem("Data-Driven Payment Gateway Requirements &amp; Integration (GitHub Case Study)", f"""Executed 5-Week Case Study &bull; <b>9.6 / 10 Senior BA Audit Rating</b> &bull; Analyzed <b>99,441 orders</b> (605 days; R$ 14.94M GMV) pairing real Kaggle Olist customer keys with simulated companion order &amp; settlement layers (<b>Gate 2 PASSED 8/8</b>, DuckDB 100% Pandas parity, 6/6 pytest passed). Quantified Boleto 14.11% SLA breach (85.57x vs. card), top-decile P90 lag (&gt;= R$ 302.80, 1.40x), and split-payment +4.07 pp breach &mdash; delivering BR-01..BR-06, FR-01..FR-10, OpenAPI 3.0.3 YAML, PostgreSQL 15+ DDL, 24 UAT cases, and modeled Net Year-1 ROI <b>R$ 53,271</b> (5.29-mo payback).
<div class="ddpg-metrics-row" role="group" aria-label="Executed case study key metrics">
  <div class="ddpg-kpi"><b>99,441</b><span>Orders &bull; R$ 14.94M GMV</span></div>
  <div class="ddpg-kpi"><b>9.6 / 10</b><span>Gate 5 Build-Ready Audit</span></div>
  <div class="ddpg-kpi"><b>14.11%</b><span>Boleto SLA Breach (H1)</span></div>
  <div class="ddpg-kpi"><b>R$ 53.3K</b><span>Modeled Net Y1 ROI (5.29m)</span></div>
  <div class="ddpg-kpi"><b>24 UAT</b><span>OpenAPI 3.0 + PG DDL</span></div>
</div>""", [flink("ddpg/DDPG_Complete_Case_Study_Pack.zip", f"Complete Pack (.zip, {sz_ddpg_zip} KB)", "zip", download=True, target_blank=False, doc_title="Data-Driven Payment Gateway Complete Case Study ZIP"), flink("ddpg/W5-3_Executive_Summary.pdf", f"Exec Summary PDF ({sz_ddpg_pdf} KB)", "pdf", download=True, target_blank=False, doc_title="Data-Driven Payment Gateway Executive Summary PDF"), flink("ddpg/Week3_Payment_Gateway_Dashboard_and_ROI.xlsx", f"ROI Excel ({sz_ddpg_xlsx} KB)", "xlsx", download=True, target_blank=False, doc_title="Week 3 Excel ROI Workbook"), flink("ddpg/W4-2_openapi.yaml", "OpenAPI YAML", "api", download=True, target_blank=False, doc_title="OpenAPI 3.0 Specification"), flink("ddpg/W4-2_Database_Schema.sql", "PostgreSQL DDL", "sql", download=True, target_blank=False, doc_title="PostgreSQL Schema DDL"), flink(ddpg_repo, "GitHub Repo &#8599;", "gh", doc_title="Data-Driven Payment Gateway Requirements Repository")], "ddpg", ICO_DOC_BUNDLE, featured=True, status="Validated", phase="all"),
     sitem("Scope, Hypotheses &amp; AS-IS Flow (Week 1)", f"Phase 1 &bull; ({sz_ddpg_w1} KB) &bull; KPI-1..KPI-6, locked H1&ndash;H5 rules, pain points P1&ndash;P7 across 4 raw tables, Gate 1 sign-off &amp; AS-IS BPMN.", [flink("ddpg/W1_Scope_Hypotheses_and_Governance.pdf", "PDF", "pdf", download=True, target_blank=False, doc_title="Week 1 Scope and Hypotheses PDF"), flink("ddpg/W1_Scope_Hypotheses_and_Governance.docx", "Word", "word", download=True, target_blank=False, doc_title="Week 1 Scope and Hypotheses Word"), flink("ddpg/W1-4_AS-IS_Payment_Flow.png", "AS-IS PNG", "img", download=True, target_blank=False, doc_title="AS-IS Payment Flow PNG"), flink("ddpg/W1-4_AS-IS_Payment_Flow.svg", "SVG", "img", doc_title="AS-IS Payment Flow SVG")], "ddpg-w1", ICO_DOC_DISCOVERY, status="Signed Off", phase="1"),
     sitem("DuckDB / Snowflake SQL &amp; Validation Report (Week 2)", f"Phase 3 &bull; ({sz_ddpg_w2} KB) &bull; Gate 2 PASSED 8/8, 100% Pandas parity across 99,441 orders &amp; 100,853 simulated txns, 6/6 pytest passed.", [flink("ddpg/W2_Data_Validation_and_Hypotheses_Report.pdf", "Report PDF", "pdf", download=True, target_blank=False, doc_title="Week 2 Data Validation Report PDF"), flink("ddpg/W2_Data_Validation_and_Hypotheses_Report.docx", "Word", "word", download=True, target_blank=False, doc_title="Week 2 Data Validation Report Word"), flink("ddpg/DDPG_Week2_SQL_and_Validation_Suite.zip", "SQL Suite (.zip)", "zip", download=True, target_blank=False, doc_title="Week 2 SQL and Validation Suite ZIP"), flink("ddpg/W2_Hypothesis_Results.csv", "Results CSV", "csv", download=True, target_blank=False, doc_title="Hypothesis Results CSV")], "ddpg-w2", ICO_DATA_SQL, status="Validated", phase="3"),
     sitem("Financial Model &amp; Cost-Benefit ROI (Week 3)", f"Phase 3 &bull; ({sz_ddpg_w3} KB) &bull; 5-tab interactive workbook, sensitivity matrix &amp; modeled R$ 53,271 Net Year-1 ROI (5.29-mo payback).", [flink("ddpg/W3_ROI_Cost_Benefit_and_Dashboard_Guide.pdf", "ROI Guide PDF", "pdf", download=True, target_blank=False, doc_title="Week 3 ROI Guide PDF"), flink("ddpg/W3_ROI_Cost_Benefit_and_Dashboard_Guide.docx", "Word", "word", download=True, target_blank=False, doc_title="Week 3 ROI Guide Word"), flink("ddpg/Week3_Payment_Gateway_Dashboard_and_ROI.xlsx", "Excel (.xlsx)", "xlsx", download=True, target_blank=False, doc_title="Week 3 Excel Dashboard and ROI")], "ddpg-w3", ICO_DIAG_BI, status="Validated", phase="3"),
     sitem("Dual-Gateway BRD, FRD &amp; Traceability (Week 4)", f"Phase 2 &bull; ({sz_ddpg_brd} KB) &bull; BR-01..BR-06, FR-01..FR-10, NFR-01..NFR-04, Gateway A/B failover rules &amp; atomic split compensation.", [flink("ddpg/W4-1_BRD_FRD_and_Hero_Traceability.pdf", "BRD / FRD PDF", "pdf", download=True, target_blank=False, doc_title="Week 4 BRD and FRD PDF"), flink("ddpg/W4-1_BRD_FRD_and_Hero_Traceability.docx", "Word", "word", download=True, target_blank=False, doc_title="Week 4 BRD and FRD Word"), flink("ddpg/W4-1_BRD_FRD_and_Hero_Traceability.md", "Source (.md)", "word", download=True, target_blank=False, doc_title="Week 4 BRD FRD Markdown")], "ddpg-w4-brd", ICO_DOC_BRD, status="Approved", phase="2"),
     sitem("OpenAPI 3.0, PG DDL &amp; TO-BE Architecture (Week 4)", f"Phase 2 &bull; ({sz_ddpg_api} KB) &bull; HMAC-SHA256 webhooks, PostgreSQL DDL, field mapping, TO-BE BPMN &amp; canonical State Machine runbook.", [flink("ddpg/W4-2_API_Spec_and_Field_Mapping.pdf", "API Spec PDF", "pdf", download=True, target_blank=False, doc_title="Week 4 API Spec PDF"), flink("ddpg/W4-5_State_Machine_and_Engineering_Runbook.pdf", "Runbook PDF", "pdf", download=True, target_blank=False, doc_title="State Machine Runbook PDF"), flink("ddpg/W4-2_openapi.yaml", "OpenAPI YAML", "api", download=True, target_blank=False, doc_title="OpenAPI YAML"), flink("ddpg/W4-2_Database_Schema.sql", "SQL DDL", "sql", download=True, target_blank=False, doc_title="PostgreSQL Schema SQL")], "ddpg-w4-arch", ICO_DIAG_ARCH, status="Approved", phase="2"),
     sitem("24-Case UAT Plan, Postman &amp; Gate 5 Audit (Weeks 4&ndash;5)", f"Phase 4 &bull; ({sz_ddpg_uat} / {sz_ddpg_gov} KB) &bull; 24 trace-linked UAT cases, 7 Postman contract tests, Decision Log D-01..D-09 &amp; 9.6/10 readiness review.", [flink("ddpg/W4-4_UAT_Plan_24_Test_Cases.pdf", "UAT Plan PDF", "pdf", download=True, target_blank=False, doc_title="24-Case UAT Plan PDF"), flink("ddpg/W4-4_UAT_Plan_24_Test_Cases.csv", "UAT CSV", "csv", download=True, target_blank=False, doc_title="24-Case UAT Plan CSV"), flink("ddpg/W4-2_Payment_Gateway_Postman_Collection.json", "Postman JSON", "api", download=True, target_blank=False, doc_title="Postman Test Collection"), flink("ddpg/W5-5_Senior_BA_Audit_and_Decision_Log.pdf", "Audit 9.6/10 PDF", "pdf", download=True, target_blank=False, doc_title="Senior BA Audit and Decision Log PDF"), flink("ddpg/W5-5_Senior_BA_Audit_and_Decision_Log.docx", "Audit Word", "word", download=True, target_blank=False, doc_title="Senior BA Audit Word")], "ddpg-w4-uat", ICO_DATA_TESTS, status="Sprint Ready", phase="4")])

    jump_bar = '''<div class="samples-jump-bar rv" role="navigation" aria-label="Jump to sample sections">
  <span class="samples-jump-lbl">Sections:</span>
  <a class="samples-jump-link" href="#sec-ddpg">01 &bull; DDPG Case Study (7)</a>
  <a class="samples-jump-link" href="#sec-docs">02 &bull; PayTrack Documents (7)</a>
  <a class="samples-jump-link" href="#sec-diag">03 &bull; Diagrams &amp; Flows (9)</a>
  <a class="samples-jump-link" href="#sec-data">04 &bull; Data, STTM, API &amp; SQL (6)</a>
</div>'''

    return head("BA samples", "Business analyst sample documents: requirements, models and test evidence.", "PayTrack fictional case study and executed Data-Driven Payment Gateway Requirements case study showing BRDs, FRDs, NFRs, STTM, OpenAPI 3.0, SQL, RTM, and BPMN models.", F.seq("sm"), "../") + f'''
<section class="sec sec--first has-flow" data-bg-anim="rtm">{F.seq_samples("sm1")}<div class="wrap">
<div class="disclaimer rv" style="margin:0 0 24px"><b>Sample work &amp; transparency.</b> This page includes both the fictional <b>PayTrack</b> BA deliverable suite and the executed <b>Data-Driven Payment Gateway Requirements</b> case study (real Kaggle Olist customer keys paired with simulated order &amp; settlement layers; ROI figures are modeled estimates).</div>
{timeline}
{jump_bar}
{agent_inline_bar("samplesAgentInput", "Locate Deliverables &amp; Templates by AI Agent", "Ask for BRD, FRD, STTM mapping, SQL validation queries, OpenAPI 3.0 contracts, Excel ROI, or 24-case UAT plans.")}
<div class="samples-ctrl-row rv">{legend}{view_toggle}</div>

<div class="file-sec" id="sec-ddpg">
  <h2 class="rv sec-title-with-ico sec-title-docs" style="margin-bottom:20px"><span class="sec-hdr-ico sec-hdr-docs">{ICO_SEC_DOCS}</span><span class="sec-title-text">01 &bull; Executed Case Study: Data-Driven Payment Gateway Requirements</span></h2>
  <ul class="file-list">{ddpg_items}</ul>
</div>

<div class="file-sec" id="sec-docs">
  <h2 class="rv sec-title-with-ico sec-title-docs" style="margin:56px 0 20px"><span class="sec-hdr-ico sec-hdr-docs">{ICO_SEC_DOCS}</span><span class="sec-title-text">02 &bull; Documents (PayTrack Sample Suite)</span></h2>
  <ul class="file-list">{docs}</ul>
</div>

<div class="file-sec" id="sec-diag">
  <h2 class="rv sec-title-with-ico sec-title-diag" style="margin:56px 0 20px"><span class="sec-hdr-ico sec-hdr-diag">{ICO_SEC_DIAG}</span><span class="sec-title-text">03 &bull; Diagrams, Flows &amp; Visual Boards</span></h2>
  <ul class="file-list">{dg}</ul>
</div>

<div class="file-sec" id="sec-data">
  <h2 class="rv sec-title-with-ico sec-title-data" style="margin:56px 0 20px"><span class="sec-hdr-ico sec-hdr-data">{ICO_SEC_DATA}</span><span class="sec-title-text">04 &bull; Structured Data, STTM, API Contracts &amp; SQL</span></h2>
  <ul class="file-list">{sp}</ul>
</div>

<div id="samplesLive" class="sr-only" role="status"></div>
<p class="note rv" style="margin-top:32px">Scenario: PayTrack compares internal payment records with gateway events, helps operations staff investigate unmatched transactions, assigns ownership of exceptions and keeps an audit trail. Everything here is an illustrative artifact designed to demonstrate business analysis rigor.</p>
</div></section>
''' + cta("../")

DESC = "Business Analyst with 4+ years in requirements and reporting analysis, including payment gateway and REST API integration projects. Writes BRDs, FRDs, API requirements, data mappings and acceptance criteria, and follows releases through UAT and go-live."
PERSON_ID = SITE + "#person"
PERSON = {"@type": "Person", "@id": PERSON_ID, "name": "Gautam Reddy", "jobTitle": "Business Analyst",
    "description": DESC, "url": SITE, "sameAs": [LI, GH, HR],
    "address": {"@type": "PostalAddress", "addressLocality": "Bengaluru", "addressCountry": "IN"},
    "alumniOf": {"@type": "CollegeOrUniversity", "name": "Biju Patnaik University of Technology"},
    "hasCredential": {"@type": "EducationalOccupationalCredential", "name": "Google Data Analytics Professional Certificate", "credentialCategory": "certificate"},
    "knowsAbout": ["Business Analysis", "Requirements Gathering", "Requirements Analysis", "BRD/FRD", "SRS", "User Stories", "Acceptance Criteria (BDD)", "Use Cases", "Fit-Gap Analysis", "Functional Specifications", "Business Process Analysis", "Stakeholder Management", "Technical Requirements", "REST APIs", "API Documentation", "API Contract Review", "JSON", "API Testing (Postman)", "System Integration", "Payment Gateways", "Data Mapping", "Data Modeling", "Process Mapping (BPMN/UML)", "Wireframes", "Requirements Traceability Matrix (RTM)", "SQL", "Python", "Power BI", "Excel", "Data Analysis", "Root Cause Analysis", "Agile", "Scrum", "SAFe", "SDLC", "Sprint Planning", "Backlog Refinement", "Change Management", "UAT", "Test Cases", "Defect Triage", "JIRA", "Confluence", "Azure DevOps", "Postman", "Visio", "Lucidchart", "Figma"]}

def ldscript(*objs):
    return f'<script type="application/ld+json">\n{json.dumps({"@context": "https://schema.org", "@graph": list(objs)}, ensure_ascii=False, indent=2)}\n</script>\n'

def crumbs(name, path):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
        {"@type": "ListItem", "position": 2, "name": name, "item": SITE + path}]}

WEBSITE = {"@type": "WebSite", "@id": SITE + "#website", "name": "Gautam Reddy - Business Analyst Portfolio", "url": SITE, "inLanguage": "en-IN", "publisher": {"@id": PERSON_ID}}
LD_HOME = ldscript(WEBSITE, PERSON)
LD_ABOUT = ldscript({"@type": "ProfilePage", "url": SITE + "about.html", "name": "About Gautam Reddy", "mainEntity": {"@id": PERSON_ID}}, PERSON, crumbs("About", "about.html"))
LD_SERVICES = ldscript({"@type": "ProfessionalService", "name": "Gautam Reddy - Business Analysis Services", "url": SITE + "services.html", "provider": {"@id": PERSON_ID},
    "areaServed": "Worldwide (remote) and Bengaluru, India", "serviceType": [item[0] for item in SERV]}, crumbs("Services", "services.html"))
LD_PROJECTS = ldscript({"@type": "CollectionPage", "url": SITE + "projects.html", "name": "Business analyst projects", "mainEntity": {"@type": "ItemList", "itemListElement": [
    {"@type": "ListItem", "position": i + 1, "name": c[2], "url": c[5]} for i, c in enumerate(PROJECTS)]}}, crumbs("Projects", "projects.html"))
LD_RESUME = ldscript({"@type": "ProfilePage", "url": SITE + "resume.html", "name": "Gautam Reddy resume", "mainEntity": {"@id": PERSON_ID}}, crumbs("Resume", "resume.html"))
LD_CONTACT = ldscript({"@type": "ContactPage", "url": SITE + "contact.html", "name": "Contact Gautam Reddy", "mainEntity": {"@id": PERSON_ID}}, crumbs("Contact", "contact.html"))
LD_SAMPLES = ldscript({"@type": "CollectionPage", "url": SITE + "samples/index.html", "name": "PayTrack BA sample documents (fictional)", "author": {"@id": PERSON_ID}},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
        {"@type": "ListItem", "position": 2, "name": "BA samples", "item": SITE + "samples/index.html"}]})

def write_agent_index():
    """Compile a grounded client-side Knowledge Base (docs/assets/agent-index.js) directly from repo data."""
    kb = []
    intent_by_cat = {
        "case-study": ["api_payments", "business_analyst", "data_analyst", "qa_testing"],
        "analytics": ["data_analyst", "bi_reporting"],
        "bi": ["bi_reporting", "data_analyst"],
        "data": ["data_eng_ai", "data_analyst"],
        "ai": ["data_eng_ai"],
        "writing": ["business_analyst", "data_analyst"],
    }
    kw_extra = {
        "Data-Driven-Payment-Gateway-Requirements": ["duckdb", "snowflake", "pytest", "boleto", "split payment", "hmac", "webhook", "openapi", "postgresql", "roi", "99441", "olist", "gate 5", "data analyst"],
        "Sales-data-analysis": ["data analyst", "sql queries", "postgresql", "cte", "window functions", "region", "product sales", "cost per box", "timezone", "zip"],
        "Loan-data-analytics": ["data analyst", "sql queries", "financial analytics", "loan grade", "interest rate", "default rate", "statewise", "risk"],
        "Sales-Forecasting-Report": ["data analyst", "excel", "power bi", "pbix", "sales forecasting", "profit margin", "shipment", "csv dataset"],
        "Hr-data-analysis": ["data analyst", "power bi", "pbix", "dax", "hr analytics", "turnover", "retention", "workforce", "star schema"],
        "Business_Insights_Report": ["data analyst", "power bi", "sql", "python", "kpi", "profit margin", "typescript"],
        "gamezone-business-intelligence": ["data analyst", "sql", "business intelligence", "player retention", "21670 orders", "monetization", "star schema"],
        "MetaLayer": ["airflow", "etl", "medallion", "bronze", "silver", "gold", "scd type 2", "python", "grafana", "data pipeline"],
        "ClinChat-style-RAG-app": ["rag", "ai prototype", "fastapi", "faiss", "vector search", "llm", "python", "react"],
        "daily_post": ["data analyst", "excel dashboard", "python eda", "ba field guide", "templates", "correlation heatmap"],
    }
    for cat, cat_lbl, title, desc, tg, url in PROJECTS:
        repo = repo_of(url)
        did, tls, outc = PROJECT_META.get(repo, ("", "", ""))
        files = [
            {"href": h, "label": lbl, "download": bool(dl)}
            for h, lbl, _ico, dl in PROJECT_FILES.get(repo, [])
        ]
        target_hash = "case-study" if cat == "case-study" else cat
        summary_txt = desc if repo == "Data-Driven-Payment-Gateway-Requirements" else f"{desc} Outcome: {outc}"
        kb.append({
            "id": f"proj-{repo}",
            "kind": "project",
            "featured": repo in {"Data-Driven-Payment-Gateway-Requirements", "Sales-data-analysis", "Loan-data-analytics", "Hr-data-analysis", "gamezone-business-intelligence"},
            "category": cat_lbl,
            "title": title,
            "summary": summary_txt.replace("&amp;", "&").replace("&gt;=", ">="),
            "metrics": f"Tools: {tls}".replace("&amp;", "&"),
            "statusNote": "Executed GitHub Case Study" if cat == "case-study" else "Portfolio Repo + Downloads",
            "tags": tg,
            "keywords": kw_extra.get(repo, []),
            "intents": intent_by_cat.get(cat, ["data_analyst"]),
            "url": f"projects.html#{target_hash}",
            "repoUrl": url,
            "thumb": LOCAL_PROJECT_IMAGES.get(repo, ""),
            "files": files,
        })

    ddpg_repo = GH + "Data-Driven-Payment-Gateway-Requirements"
    ddpg_modules = [
        ("ddpg-w1", "DDPG Week 1 • Phase 1 Discovery", "Scope, Locked Hypotheses & AS-IS Flow (Week 1)",
         "Defines KPI-1..KPI-6, pre-registered hypotheses H1-H5, AS-IS pain points P1-P7 across 4 raw tables, RACI matrix, Gate 1 sign-off, and AS-IS 5-swimlane BPMN.",
         "6 KPIs | H1-H5 Lock | Gate 1 Signed Off", ["Discovery", "H1-H5", "AS-IS BPMN", "RACI"], ["business_analyst", "api_payments", "data_analyst"],
         ddpg_repo + "/tree/main/01_Scope_and_Hypotheses",
         [{"href": "samples/ddpg/W1_Scope_Hypotheses_and_Governance.pdf", "label": "PDF", "download": True},
          {"href": "samples/ddpg/W1_Scope_Hypotheses_and_Governance.docx", "label": "Word", "download": True},
          {"href": "samples/ddpg/W1-4_AS-IS_Payment_Flow.png", "label": "AS-IS PNG", "download": True}]),
        ("ddpg-w2", "DDPG Week 2 • Data & SQL Validation", "DuckDB / Snowflake SQL & Gate 2 Validation Report (Week 2)",
         "Executed Python + DuckDB & Snowflake parity queries across 99,441 orders and 100,853 simulated transactions: 14.11% Boleto SLA breach (85.57x), top-decile lag 1.40x, and split-pay +4.07 pp breach.",
         "Gate 2 8/8 PASS | 6/6 pytest | 100% Parity", ["DuckDB", "Snowflake SQL", "Python Pandas", "Hypotheses"], ["data_analyst", "api_payments", "qa_testing"],
         ddpg_repo + "/tree/main/02_Data_and_SLA_Analysis",
         [{"href": "samples/ddpg/W2_Data_Validation_and_Hypotheses_Report.pdf", "label": "Report PDF", "download": True},
          {"href": "samples/ddpg/DDPG_Week2_SQL_and_Validation_Suite.zip", "label": "SQL Suite (.zip)", "download": True},
          {"href": "samples/ddpg/W2_Hypothesis_Results.csv", "label": "Results CSV", "download": True}]),
        ("ddpg-w3", "DDPG Week 3 • Financial & ROI Model", "Financial Model & Cost-Benefit ROI Guide (Week 3)",
         "5-tab Excel analytical dashboard (Orders, SLA buckets, Gateway A/B late rates, Sensitivity matrix & Payback model) demonstrating modeled R$ 53,271 Net Year-1 ROI (5.29 mo payback).",
         "Modeled Net Y1 ROI R$ 53.3K | 5.29 mo Payback", ["Excel (.xlsx)", "ROI Model", "Sensitivity", "KPIs"], ["data_analyst", "bi_reporting", "business_analyst"],
         ddpg_repo + "/tree/main/03_Dashboard_and_ROI",
         [{"href": "samples/ddpg/W3_ROI_Cost_Benefit_and_Dashboard_Guide.pdf", "label": "ROI Guide PDF", "download": True},
          {"href": "samples/ddpg/Week3_Payment_Gateway_Dashboard_and_ROI.xlsx", "label": "Excel (.xlsx)", "download": True}]),
        ("ddpg-w4-brd", "DDPG Week 4 • Requirements Spec", "Dual-Gateway BRD, FRD & Traceability (Week 4)",
         "Specifies BR-01..BR-06, FR-01..FR-10, NFR-01..NFR-04, Gateway A/B failover rules (>= R$ 302.80), atomic split compensation, and hypothesis-to-requirement traceability.",
         "6 BRs | 10 FRs | 4 NFRs", ["BRD", "FRD", "Traceability", "Failover"], ["business_analyst", "api_payments"],
         ddpg_repo + "/tree/main/04_BA_Deliverables",
         [{"href": "samples/ddpg/W4-1_BRD_FRD_and_Hero_Traceability.pdf", "label": "BRD/FRD PDF", "download": True},
          {"href": "samples/ddpg/W4-1_BRD_FRD_and_Hero_Traceability.docx", "label": "Word", "download": True}]),
        ("ddpg-w4-arch", "DDPG Week 4 • APIs & State Architecture", "OpenAPI 3.0, PostgreSQL DDL & TO-BE Architecture (Week 4)",
         "REST endpoint specs, HMAC-SHA256 webhook verification, PostgreSQL 15+ schema DDL, field-level mapping, TO-BE dual-gateway flow, and canonical payment state machine.",
         "OpenAPI 3.0.3 | PG 15+ DDL | TO-BE BPMN", ["OpenAPI", "PostgreSQL DDL", "HMAC Webhooks", "State Machine"], ["api_payments", "business_analyst", "data_analyst"],
         ddpg_repo + "/blob/main/04_BA_Deliverables/W4-2_API_Spec_and_Field_Mapping.md",
         [{"href": "samples/ddpg/W4-2_API_Spec_and_Field_Mapping.pdf", "label": "API Spec PDF", "download": True},
          {"href": "samples/ddpg/W4-2_openapi.yaml", "label": "OpenAPI YAML", "download": True},
          {"href": "samples/ddpg/W4-2_Database_Schema.sql", "label": "SQL DDL", "download": True}]),
        ("ddpg-w4-uat", "DDPG Weeks 4-5 • UAT & Audit", "24-Case UAT Plan, Postman & Gate 5 Audit (Weeks 4-5)",
         "24 trace-linked UAT scenarios, 7 automated Postman negative/contract tests (400/401/402/409), Decision Log D-01..D-09, and 9.6/10 Senior BA build-readiness review.",
         "24 UAT Cases | 7 Postman Tests | 9.6/10 Audit", ["UAT", "Postman", "Decision Log", "Audit"], ["qa_testing", "api_payments", "business_analyst"],
         ddpg_repo + "/tree/main/05_Executive_and_Governance",
         [{"href": "samples/ddpg/W4-4_UAT_Plan_24_Test_Cases.pdf", "label": "UAT PDF", "download": True},
          {"href": "samples/ddpg/W4-4_UAT_Plan_24_Test_Cases.csv", "label": "UAT CSV", "download": True},
          {"href": "samples/ddpg/W5-5_Senior_BA_Audit_and_Decision_Log.pdf", "label": "Audit 9.6/10 PDF", "download": True}]),
    ]
    for item_id, cat_lbl, title, summary, metrics, tg, ints, repo_u, fls in ddpg_modules:
        kb.append({
            "id": item_id,
            "kind": "sample",
            "featured": False,
            "category": cat_lbl,
            "title": title,
            "summary": summary,
            "metrics": metrics,
            "statusNote": "Executed DDPG Artifact",
            "tags": tg,
            "keywords": ["ddpg", "payment gateway", "olist", "99441"],
            "intents": ints,
            "url": f"samples/index.html#{item_id}",
            "repoUrl": repo_u,
            "thumb": "",
            "files": fls,
        })

    paytrack_docs = [
        ("bundle", "PayTrack Sample Suite • Complete Pack", "Complete BA Document Pack (35 Pages — PayTrack Sample)",
         "17-deliverable PayTrack BA pack covering Problem Brief, Elicitation Plan, Gap Analysis, RACI, BRD, FRD, Process Flows, Architecture, User Stories, RTM, UAT Plan & Cutover Checklist.",
         "35 Pages | PDF + Word Editable", ["BA Pack", "BRD", "FRD", "RTM", "UAT"], ["business_analyst", "qa_testing"],
         [{"href": "samples/docs/BA_Document_Pack_Payment_Reconciliation.pdf", "label": "35-Page PDF", "download": True},
          {"href": "samples/docs/BA_Document_Pack_Payment_Reconciliation.docx", "label": "Word Pack", "download": True}]),
        ("sttm", "PayTrack Structured Data • STTM", "Source-to-Target Data Mapping (STTM)",
         "8-field transformation mapping across Stripe webhooks, Razorpay settlement, and internal orders into PAYMENT_TRANSACTION, GATEWAY_EVENT, RECON_RESULT & EXCEPTION_CASE.",
         "CSV + PDF + Word | Null-safe rules", ["STTM", "Data Mapping", "SQL Schema", "CSV"], ["data_analyst", "business_analyst", "api_payments"],
         [{"href": "samples/docs/13_PayTrack_Source_to_Target_Mapping_STTM.pdf", "label": "STTM PDF", "download": True},
          {"href": "samples/specs/source_to_target_mapping_sttm.csv", "label": "STTM CSV", "download": True},
          {"href": "samples/docs/13_PayTrack_Source_to_Target_Mapping_STTM.docx", "label": "Word", "download": True}]),
        ("api-contract", "PayTrack Structured Data • OpenAPI", "PayTrack REST API Contract & Webhook Payloads",
         "OpenAPI 3.0.3 YAML contract, RBAC HTTP 403/409 error rules, and sample normalized payment_intent gateway webhook JSON payloads.",
         "OpenAPI YAML + Webhook JSON + PDF", ["REST API", "OpenAPI", "JSON Payload", "RBAC"], ["api_payments", "business_analyst"],
         [{"href": "samples/docs/14_PayTrack_REST_API_Contract_Spec.pdf", "label": "API Spec PDF", "download": True},
          {"href": "samples/specs/paytrack_gateway_openapi.yaml", "label": "OpenAPI YAML", "download": True},
          {"href": "samples/specs/sample_webhook_payloads.json", "label": "Webhook JSON", "download": True}]),
        ("sql", "PayTrack Structured Data • SQL", "SQL Reconciliation & Data Validation Queries",
         "Analytical PostgreSQL validation queries detecting amount mismatches, orphan gateway settlement feeds, and 4-hour SLA breach exceptions.",
         "SQL Validation Queries + Spec PDF", ["SQL", "PostgreSQL", "Data Quality", "Reconciliation"], ["data_analyst", "business_analyst"],
         [{"href": "samples/docs/09_SQL_Reconciliation_Validation_Spec.pdf", "label": "SQL Spec PDF", "download": True},
          {"href": "samples/specs/sample_reconciliation_queries.sql", "label": "Queries (.sql)", "download": True}]),
        ("cutover", "PayTrack Documents • Release", "Cutover Plan & Go-Live Readiness Checklist",
         "T-72h to T+72h deployment timeline, 10 mandatory go-live readiness gates, canary rollout (5% -> 25% -> 100%), and automated rollback protocol.",
         "10 Gates | PDF + Word", ["Cutover", "Go-Live", "Release", "Rollback"], ["business_analyst", "qa_testing"],
         [{"href": "samples/docs/12_PayTrack_Cutover_and_GoLive_Readiness.pdf", "label": "Cutover PDF", "download": True},
          {"href": "samples/docs/12_PayTrack_Cutover_and_GoLive_Readiness.docx", "label": "Word", "download": True}]),
        ("rtm", "PayTrack Structured Data • QA & Trace", "Requirements Traceability Matrix & Test Cases Catalogue",
         "Bidirectional BR -> FR -> User Story -> Test Case mapping CSVs paired with printable UAT test catalogue and backlog exports.",
         "RTM + Test Cases + User Stories CSVs", ["RTM", "UAT", "Test Cases", "CSV"], ["qa_testing", "business_analyst", "data_analyst"],
         [{"href": "samples/specs/requirements_traceability.csv", "label": "RTM CSV", "download": True},
          {"href": "samples/specs/sample_test_cases.csv", "label": "Test Cases CSV", "download": True},
          {"href": "samples/docs/06_Requirements_Traceability_Matrix_Sample.pdf", "label": "RTM PDF", "download": True}]),
    ]
    for item_id, cat_lbl, title, summary, metrics, tg, ints, fls in paytrack_docs:
        kb.append({
            "id": f"pt-{item_id}",
            "kind": "sample",
            "featured": item_id == "bundle",
            "category": cat_lbl,
            "title": title,
            "summary": summary,
            "metrics": metrics,
            "statusNote": "Fictional Sample Artifact",
            "tags": tg,
            "keywords": ["paytrack", "sample", "reconciliation"],
            "intents": ints,
            "url": f"samples/index.html#{item_id}",
            "repoUrl": "",
            "thumb": "",
            "files": fls,
        })

    kb.extend([
        {
            "id": "profile-overview",
            "kind": "career",
            "featured": False,
            "category": "Candidate Profile • Overview",
            "title": "Gautam Reddy — Business Analyst Profile & Background",
            "summary": "Business Analyst based in Bengaluru, India (IST / UTC+5:30, overlapping EMEA & US morning hours) with 4+ years of experience connecting stakeholder requirements, payment gateway REST APIs, SQL/Python validation, and UAT delivery. Open to full-time, hybrid, and remote Business Analyst & Technical/Data-focused BA roles.",
            "metrics": "4+ Years | Bengaluru IST | Full-Time / Hybrid / Remote | 2 Payment Gateways | 100K+ Records",
            "statusNote": "Open to BA Roles",
            "tags": ["Gautam Reddy", "Business Analyst", "Bengaluru", "4+ Years"],
            "keywords": ["who is", "profile", "bio", "introduce", "background", "about", "candidate", "summary", "overview", "gautam"],
            "intents": ["profile_about", "experience_companies"],
            "url": "about.html",
            "repoUrl": "",
            "thumb": "",
            "files": [
                {"href": "resume.html", "label": "View Resume", "download": False},
                {"href": f"mailto:{EMAIL}", "label": f"Email ({EMAIL})", "download": False},
                {"href": LI, "label": "LinkedIn ↗", "download": False},
            ],
        },
        {
            "id": "profile-marolix",
            "kind": "career",
            "featured": False,
            "category": "Experience • Role 1",
            "title": "Business Analyst — Marolix Technology Solutions Pvt Ltd (Hyderabad)",
            "summary": "Aligned 13+ stakeholders across Business, Operations, Product, Compliance & PMO via 20+ workshops (BRDs, FRDs, SRS, BDD). Specified 2 payment gateway integrations (REST APIs, Swagger/OpenAPI, JSON/XML mappings, Postman, Visio/Lucidchart), analyzed 100,000+ transaction records with SQL & Python on Azure (Power BI SLA findings), handled 12+ CRs across 2 SAFe releases, and coordinated 350+ SIT/UAT cases with zero critical defects.",
            "metrics": "20+ Workshops | 2 Payment Gateways | 100K+ Txns (SQL/Azure) | 350+ UAT Cases (0 Critical Bugs)",
            "statusNote": "Hyderabad • Role 1",
            "tags": ["Marolix", "Payment Gateways", "REST APIs", "SQL & Azure", "350+ UAT"],
            "keywords": ["marolix", "hyderabad", "experience", "employer", "company", "safe", "workshops", "moscow", "postman"],
            "intents": ["experience_companies", "api_payments", "business_analyst", "qa_testing"],
            "url": "resume.html",
            "repoUrl": "",
            "thumb": "",
            "files": [
                {"href": "resume.html", "label": "Full Role Details", "download": False},
                {"href": "projects.html#case-study", "label": "Related Gateway Study", "download": False},
            ],
        },
        {
            "id": "profile-vmoksha-iinfocomm",
            "kind": "career",
            "featured": False,
            "category": "Experience • Roles 2–4",
            "title": "BA & Associate Software Engineer — Vmoksha & Iinfocomm (Bengaluru)",
            "summary": "Vmoksha Technologies Pvt. Ltd (Bengaluru): Business Analyst — applied SQL, fishbone & 5-Why root-cause analysis + Lean/Six Sigma to save 2 weeks per cycle. Iinfocomm IT Services Private Limited (Bengaluru): Business Analyst (3 concurrent modules, Three Amigos BDD, SRS/RTM/RACI across 4 business units, 50+ JIRA test cases, 0 post-launch incidents) after promotion from Associate Software Engineer in 17 months (6 months ahead of schedule) delivering Power BI models for 15+ stakeholders.",
            "metrics": "Vmoksha (2 wks/cycle saved) | Iinfocomm BA & ASE (Promoted 6 mos early in 17 mos)",
            "statusNote": "Bengaluru • Roles 2–4",
            "tags": ["Vmoksha", "Iinfocomm", "Lean / Six Sigma", "Three Amigos", "Promoted Early"],
            "keywords": ["vmoksha", "iinfocomm", "infocomm", "bengaluru", "associate software engineer", "ase", "promotion", "promoted", "six sigma", "three amigos"],
            "intents": ["experience_companies", "business_analyst", "bi_reporting"],
            "url": "resume.html",
            "repoUrl": "",
            "thumb": "",
            "files": [
                {"href": "resume.html", "label": "View Full Timeline", "download": False},
                {"href": "about.html", "label": "Career Path Page", "download": False},
            ],
        },
        {
            "id": "profile-skills-tools",
            "kind": "career",
            "featured": False,
            "category": "Skills & Tooling Stack",
            "title": "Core Competencies, BA Artifacts & Technical Tools (4+ Years)",
            "summary": "Business Analysis: BRD/FRD/SRS, User Stories, BDD, Fit-Gap, BPMN/UML. Technical & API: REST APIs, Swagger/OpenAPI contract review, JSON/XML data mapping, STTM, Postman, Payment Gateways. Data & BI: SQL (PostgreSQL/DuckDB/Snowflake), Python (Pandas), Power BI & DAX, Excel. Agile & QA: JIRA, Confluence, Azure DevOps, Visio, Lucidchart, Figma, UAT/SIT/RTM & defect triage.",
            "metrics": "BA Specs | OpenAPI & Postman | SQL, Python, Power BI, Excel | JIRA, Confluence, Azure DevOps, Figma",
            "statusNote": "4 Competency Pillars",
            "tags": ["SQL & Python", "Power BI", "JIRA / Confluence", "OpenAPI / Postman", "Figma / Visio"],
            "keywords": ["skills", "tools", "tech stack", "stack", "competencies", "jira", "confluence", "azure devops", "visio", "lucidchart", "figma", "postman", "excel"],
            "intents": ["skills_tools", "business_analyst", "data_analyst", "bi_reporting"],
            "url": "resume.html",
            "repoUrl": "",
            "thumb": "",
            "files": [
                {"href": "resume.html", "label": "Skills Filter on Resume", "download": False},
                {"href": HR, "label": "HackerRank ↗", "download": False},
            ],
        },
        {
            "id": "profile-education-certs",
            "kind": "career",
            "featured": False,
            "category": "Education & Credentials",
            "title": "Education & Certifications — B.Tech (CS Minor) & Google Data Analytics",
            "summary": "Degree: B.Tech, Mechanical Engineering (Minor: Computer Science) from Biju Patnaik University of Technology (2016 to 2020). Certification: Google Data Analytics Professional Certificate (Coursera, 2023).",
            "metrics": "B.Tech Mech Engg (Minor: CS) 2016–2020 | Google Data Analytics Cert (2023)",
            "statusNote": "Verified Credentials",
            "tags": ["B.Tech (CS Minor)", "BPUT 2016–2020", "Google Data Analytics", "Coursera 2023"],
            "keywords": ["education", "degree", "btech", "b.tech", "biju", "bput", "mechanical", "computer science", "minor", "college", "university", "certification", "certificate", "coursera", "google data analytics"],
            "intents": ["education_certs", "profile_about"],
            "url": "resume.html",
            "repoUrl": "",
            "thumb": "",
            "files": [
                {"href": "resume.html", "label": "View on Resume", "download": False},
                {"href": LI, "label": "LinkedIn Profile ↗", "download": False},
            ],
        },
        {
            "id": "profile-contact-hiring",
            "kind": "career",
            "featured": False,
            "category": "Contact & Role Enquiries",
            "title": f"Contact Gautam Reddy Directly ({EMAIL})",
            "summary": f"Direct Email: {EMAIL} (typically replies within 1–2 business days). Location: Bengaluru, India (IST / UTC+5:30 with overlap for EMEA and US morning hours). LinkedIn: gautam-reddy-analyst • GitHub: reddygautam98 • HackerRank: reddygautam98. Open to full-time, hybrid, remote BA roles, or scoped consulting.",
            "metrics": f"{EMAIL} | Bengaluru IST (EMEA/US overlap) | LinkedIn & GitHub",
            "statusNote": "Open to Roles & Scoping",
            "tags": ["Email", "LinkedIn", "GitHub", "HackerRank", "Bengaluru IST"],
            "keywords": ["contact", "email", "mail", "gmail", "linkedin", "github", "hackerrank", "hire", "hiring", "availability", "remote", "hybrid", "timezone", "ist", "consulting"],
            "intents": ["contact_hiring", "profile_about"],
            "url": "contact.html",
            "repoUrl": "",
            "thumb": "",
            "files": [
                {"href": f"mailto:{EMAIL}", "label": "Send Email", "download": False},
                {"href": LI, "label": "LinkedIn ↗", "download": False},
                {"href": GH.rstrip("/"), "label": "GitHub ↗", "download": False},
            ],
        },
        {
            "id": "profile-resume-access",
            "kind": "career",
            "featured": False,
            "category": "Resume Access & Privacy Policy",
            "title": "Resume Viewing, Print / Save PDF & Contact Boundaries",
            "summary": f"There is no separate downloadable resume PDF/Word file hosted on this site—view the complete ATS-friendly interactive resume (with skill-focus filters and browser Print / Save PDF) at resume.html. Phone number and compensation expectations are intentionally omitted from the public site; contact {EMAIL} directly.",
            "metrics": "View/Print on resume.html | No direct file download | No public phone/CTC listed",
            "statusNote": "Site Policy Disclosure",
            "tags": ["Resume View", "Print/PDF", "Privacy Policy", "Direct Email"],
            "keywords": ["resume", "cv", "download resume", "pdf resume", "phone", "mobile", "number", "call", "salary", "ctc", "compensation", "pay", "privacy"],
            "intents": ["resume_cv", "privacy_boundary", "contact_hiring"],
            "url": "resume.html",
            "repoUrl": "",
            "thumb": "",
            "files": [
                {"href": "resume.html", "label": "Open Interactive Resume", "download": False},
                {"href": "contact.html", "label": "Prepare Email Draft", "download": False},
            ],
        },
    ])

    profile_summary = {
        "name": "Gautam Reddy",
        "role": "Business Analyst",
        "experience": "4+ years across requirements engineering, payment gateway & REST API integrations, SQL/Python data analysis, Power BI reporting, and Agile UAT",
        "location": "Bengaluru, India (IST / UTC+5:30; overlaps EMEA & US morning hours)",
        "availability": "Open to full-time, hybrid, and remote Business Analyst / Data-focused BA roles, plus defined BA scoping",
        "email": EMAIL,
        "links": {
            "linkedin": LI,
            "github": GH.rstrip("/"),
            "hackerrank": HR,
            "portfolio_pages": ["index.html", "about.html", "resume.html", "projects.html", "samples/index.html", "services.html", "contact.html"],
        },
        "metrics": [
            "100,000+ transaction records validated (SQL & Python on Azure)",
            "350+ SIT, UAT & regression test cases cleared (0 critical defects) at Marolix + 50+ JIRA test cases at Iinfocomm",
            "20+ requirements workshops across 13+ stakeholders",
            "12+ change requests managed across 2 SAFe releases",
            "2 payment gateway integrations specified (REST APIs, Swagger/OpenAPI, Postman, UML/data mapping)",
            "Promoted from Associate Software Engineer to Business Analyst in 17 months (6 months ahead of timeline) at Iinfocomm",
            "Saved 2 weeks per improvement cycle using SQL, Lean & Six Sigma at Vmoksha",
        ],
        "roles": [
            "Business Analyst — Marolix Technology Solutions Pvt Ltd (Hyderabad, India)",
            "Business Analyst — Vmoksha Technologies Pvt. Ltd (Bengaluru, India)",
            "Business Analyst — Iinfocomm IT Services Private Limited (Bengaluru, India)",
            "Associate Software Engineer (Promoted to BA after 17 months) — Iinfocomm IT Services Private Limited (Bengaluru, India)",
        ],
        "education": "B.Tech, Mechanical Engineering (Minor: Computer Science), Biju Patnaik University of Technology (2016 to 2020)",
        "certification": "Google Data Analytics Professional Certificate (Coursera, 2023)",
        "tools": ["SQL", "PostgreSQL", "DuckDB", "Snowflake", "Python (Pandas)", "Power BI & DAX", "Excel", "Azure", "Swagger / OpenAPI", "Postman", "JIRA", "Confluence", "Azure DevOps", "Visio", "Lucidchart", "Figma"],
        "disclosures_and_boundaries": [
            "No downloadable resume file (PDF/DOCX) is hosted; resume is viewable and browser-printable on resume.html.",
            "Phone number and salary/CTC expectations are intentionally not published; inquiries go via email (gautamreddy098@gmail.com) or contact.html.",
            "PayTrack BA samples are illustrative fictional artifacts; Data-Driven Payment Gateway Requirements uses public Kaggle Olist order keys paired with simulated gateway/settlement telemetry layers.",
        ],
    }

    js_out = (
        "/* Auto-generated by docs/build.py — Grounded Portfolio & Profile Agent Knowledge Base */\n"
        + "window.GR_PROFILE = " + json.dumps(profile_summary, ensure_ascii=False, indent=2) + ";\n"
        + "window.GR_AGENT_KB = " + json.dumps(kb, ensure_ascii=False, indent=2) + ";\n"
    )
    open("assets/agent-index.js", "w", encoding="utf-8", newline="\n").write(js_out)

write_agent_index()

pages = [
("index.html", "Gautam Reddy | Business Analyst: Requirements, APIs, SQL, UAT", DESC, index(), "", "", LD_HOME),
("about.html", "About Gautam Reddy | Business Analyst", "About Gautam Reddy, a Bengaluru Business Analyst with 4+ years of experience in requirements engineering, NFRs, REST APIs, STTM, SQL analysis and UAT.", about(), "", "about.html", LD_ABOUT),
("services.html", "BA Services: BRD, APIs, SQL & UAT | Gautam Reddy", "Business analysis services: BRD/FRD, NFRs, SQL and Python data analysis, STTM, Power BI dashboards, REST API specs and Agile UAT coordination.", services(), "", "services.html", LD_SERVICES),
("projects.html", "BA Projects: SQL, Power BI & Case Studies | Gautam Reddy", "Portfolio projects by Business Analyst Gautam Reddy: SQL and Power BI analytics, data pipelines, RAG prototypes, and the PayTrack case study.", projects(), "", "projects.html", LD_PROJECTS),
("resume.html", "Resume | Gautam Reddy, Business Analyst", "Resume of Gautam Reddy, Business Analyst with 4+ years of experience: 2 payment gateway integrations, REST APIs, Swagger/OpenAPI, SQL, 100,000+ transactions validated, and 350+ SIT/UAT test cases.", resume(), "", "resume.html", LD_RESUME),
("contact.html", "Contact Gautam Reddy | Hire a Business Analyst, Bengaluru", "Contact Gautam Reddy, a Business Analyst in Bengaluru, about full-time, hybrid or remote roles, or requirements, systems integration, and reporting projects.", contact(), "", "contact.html", LD_CONTACT),
("samples/index.html", "BA Sample Documents: BRD, FRD, Stories & RTM | Gautam Reddy", "Business Analyst case study artifacts: BRD, FRD, NFRs, user stories, STTM, RTM, UAT plan, BPMN and UML diagrams, SQL queries and CSV templates.", samples(), "../", "samples/index.html", LD_SAMPLES),
]
for path, t, d, b, p, cur, ld in pages:
    open(path, "w", encoding="utf-8", newline="\n").write(page(path, t, d, b, p, cur, ld))

NOT_FOUND = f'''<section class="sec notfound-sec has-flow">{F.seq_404("nf")}<div class="wrap notfound-wrap">
<div class="notfound-badge">404 &bull; MISSING REQUIREMENT</div>
<h1>Path not found in specification</h1>
<p class="lead" style="margin-top:16px">Page not found. The requested URL does not match any route or documented artifact in this portfolio.</p>

<div class="notfound-flow" aria-hidden="true">
  <div class="nf-node"><span class="nf-step">01</span><span>Incoming Route</span></div>
  <div class="nf-arrow broken">&dash;&dash;&times;&dash;&dash;</div>
  <div class="nf-node dead"><span class="nf-step">404</span><span>Unmapped Endpoint</span></div>
</div>

<div class="actions" style="margin-top:28px">
<a class="btn btn-primary" href="index.html"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true" style="vertical-align:text-bottom;margin-right:4px"><path d="M3 10.5L12 3l9 7.5" stroke="#fde047" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/><path d="M5 9v11a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9" fill="#1d4ed8" stroke="#60a5fa" stroke-width="1.8"/><rect x="9.5" y="13" width="5" height="8" rx="1" fill="#34d399"/></svg>Return to homepage <span class="arr" aria-hidden="true">&rarr;</span></a>
<a class="btn btn-ghost" href="samples/index.html">View BA samples</a>
<a class="btn btn-ghost" href="projects.html">Browse projects</a>
</div>

<div class="notfound-links-card card" style="margin-top:36px">
  <h2>Popular destinations</h2>
  <ul class="notfound-links-list">
    <li><a href="samples/index.html#brd"><b>Business Requirements Document (BRD)</b> &bull; PayTrack payment reconciliation sample</a></li>
    <li><a href="resume.html"><b>Resume &amp; Experience</b> &bull; 4+ years BA experience, REST APIs, Swagger/OpenAPI, SQL, SIT/UAT</a></li>
    <li><a href="services.html"><b>BA Services &amp; Deliverables</b> &bull; Scoping, process mapping, test planning</a></li>
    <li><a href="contact.html"><b>Contact Gautam Reddy</b> &bull; Role enquiries &amp; direct email</a></li>
  </ul>
</div>
</div></section>'''
open("404.html", "w", encoding="utf-8", newline="\n").write(page("404.html", "Page not found | Gautam Reddy, Business Analyst", "This page could not be found.", NOT_FOUND, "", "", "", "noindex, follow"))

today = "2026-11-07"
if os.path.exists("sitemap.xml"):
    m = re.search(r"<lastmod>([^<]+)</lastmod>", open("sitemap.xml", "r", encoding="utf-8").read())
    if m:
        today = m.group(1)
urls = [SITE if p_ == "index.html" else SITE + p_ for p_, *_ in pages]
open("sitemap.xml", "w", encoding="utf-8", newline="\n").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
open("robots.txt", "w", encoding="utf-8", newline="\n").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
print("built", len(pages) + 1)
