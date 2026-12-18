# Senior UI/UX Developer Audit & Issue Tracker — `GautamTheAnalyst.io`

**Audit Scope:** All 8 rendered pages (`index.html`, `projects.html`, `samples/index.html`, `services.html`, `about.html`, `resume.html`, `contact.html`, `404.html`) + global CSS/JS architecture ([style.css](docs/assets/style.css), [site.js](docs/assets/site.js), [card-fx.js](docs/assets/card-fx.js), [bg-anim.js](docs/assets/bg-anim.js), [grid-trail.js](docs/assets/grid-trail.js), [ascii-wave.js](docs/assets/ascii-wave.js), [globe.js](docs/assets/globe.js)).  
**Test Matrix:** Headless Chromium across **Dark & Light themes**, **Desktop (`1440×900`)** & **Mobile (`390×844`)**, plus live DOM, WCAG contrast, layout geometry, animation state, and interactive widget checks.

---

## Executive Summary

| Severity | Count | Primary Themes |
| :--- | :---: | :--- |
| **Critical / High** | **12** | Light-mode hero gradient contrast (`~1.88:1`), keyboard-inaccessible `.peek-card` widgets on Services, sticky Resume sidebar bottom clipping, mobile contact dot distortion, `.bgflow` SVG label scaling up to `113px`, `.steps::after` chevron colliding with card borders, triple overlapping hover/tilt listeners, sticky click highlight locking non-interactive cards, `overflow: hidden` breaking `preserve-3d` on 30 cards, orphan 10th project card (`3×3+1`), sub-`12px` PayTrack wireframe text |
| **Medium** | **23** | Card `22px` radius pinching `3px` top/left accent borders, uneven row whitespace inside `#work`/`#pgrid`, Marquee pause button clipping scrolling text, Hero Slide 3 truncated endpoints, `#animToggle` incomplete pause behavior, `#theme` stale `aria-label`, generic GitHub OG preview cards on 2 projects, phase filter empty section collapse, console resting blur, Contact HUD inaccurate text |
| **Low / Polish** | **10** | Empty `#ilbImg` breaking `<img>` check on all 8 pages, Samples lead copy mismatch (`"One"` vs two case studies), hot-pink `.sec-title-diag` palette clash, dead JS hooks (`#printResumeBtn`, `has-card-focused-mode`), duplicate CSS transition rules, static `.role-expander` label, dual background engines on 404 |

---

## 1. Global & Cross-Page UI/UX Architecture Issues

### G-01 `[High]` `overflow: hidden` Nullifies `transform-style: preserve-3d` on 30 Cards
- **Files:** [docs/assets/style.css:6346-6352](docs/assets/style.css#L6346-L6352), [docs/assets/style.css:7604-7627](docs/assets/style.css#L7604-L7627)
- **Observed Behavior:** `.card, .scard, .pcard, .step-card, .peek-card, .what-card, .about-console` declare both `overflow: hidden` and `transform-style: preserve-3d`, while children use `translateZ(12px..24px)`. Per the CSS Transforms specification, `overflow: hidden` forces `transform-style` to compute to `flat`.
- **Audit Count:** `10` elements on `projects.html`, `9` on `services.html`, `8` on `about.html`, `3` on `index.html`.
- **Recommendation:** Move `overflow: hidden` to an inner visual wrapper (e.g., `.card-clip` or `.thumb`) for spotlight masks so `preserve-3d` actually functions cleanly, or remove redundant `translateZ()` declarations.

### G-02 `[High]` Triple Overlapping `pointermove` Listeners & Clashing `--mx`/`--my` Units
- **Files:** [docs/assets/card-fx.js:84-123](docs/assets/card-fx.js#L84-L123), [docs/assets/site.js:378-403](docs/assets/site.js#L378-L403), [docs/assets/site.js:1328-1342](docs/assets/site.js#L1328-L1342)
- **Observed Behavior:**
  - `card-fx.js` attaches `pointermove` to `.card, .scard, .pcard, .peek-card, .magic-card` writing `--mx/--my` in **`px`** and inline `card.style.transform`.
  - `site.js:378` attaches a second `pointermove` to `[data-tilt]` writing `--rx/--ry` and `--mx/--my` in **`%`**.
  - `site.js:1328` attaches a third `pointermove` to `.magic-card` writing `--mx/--my` in **`px`** again.
  - CSS also redeclares card hover/transition rules four separate times ([style.css:2575](docs/assets/style.css#L2575), [5475](docs/assets/style.css#L5475), [6353](docs/assets/style.css#L6353), [6458](docs/assets/style.css#L6458)) and runs `.card::before` spotlight over `.grid .card::before` rules.
- **Recommendation:** Consolidate card spotlight and 3D tilt into one unified module (`card-fx.js`), standardize `--mx/--my` to `px`, and remove the duplicate listeners from `site.js`.

### G-03 `[High]` Sticky `.is-focused-card` State Locks Non-Interactive Cards on Paragraph Click
- **Files:** [docs/assets/card-fx.js:57-67, 131-156](docs/assets/card-fx.js#L131-L156), [docs/assets/style.css:6553-6561](docs/assets/style.css#L6553-L6561)
- **Observed Behavior:** Clicking plain body copy (`<p>`, `<td>`, `<h3>`) inside static cards locks `.is-focused-card` (`box-shadow: 0 0 0 2px var(--accent)` + `transform: translateY(-4px) scale(1.015) !important`) until the user presses `Escape` or clicks blank backdrop space. Verified live (`clickOnParagraphTriggeredFocusedCard: 1`). Also contains dead cleanup code for `.has-card-focused` / `has-card-focused-mode` ([card-fx.js:63-66](docs/assets/card-fx.js#L63-L66), [style.css:6492](docs/assets/style.css#L6492)).
- **Recommendation:** Remove click-locking on non-interactive `<article>`/`<div>` informational cards (reserve focus rings for real keyboard `:focus-visible` and expandable interactive controls).

### G-04 `[Medium]` Pinched "Horn" Corners from `3px` Top/Left Borders on `22px` Rounded Cards
- **Files:** [docs/assets/style.css:1311-1314](docs/assets/style.css#L1311-L1314), [style.css:1925](docs/assets/style.css#L1925), [style.css:6350](docs/assets/style.css#L6350)
- **Observed Behavior:** Card radius was bumped to `--apple-card-radius: 22px` while `.card:not(.pcard):nth-child(4n+...)` keeps `border-top: 3px solid` with `1px` side borders. Across **Home (`Proof`, `Toolkit`)**, **Services (`Section 01`)**, **About (`Principles`)**, **Resume (`Proof`)**, and **Samples Grid (`file-item` `border-left: 4px`)**, unequal border widths pinch sharply at the `22px` corners.
- **Recommendation:** Replace asymmetric `border-top`/`border-left` rules with an inset hairline accent bar (`::after` or subtle inner top stripe clipped to radius) or standardize corner radius (`14px`–`16px`).

### G-05 `[Medium]` Header `#theme` Stale `aria-label` & Clobbered Branded Header SVGs
- **Files:** [docs/assets/site.js:10-25, 56-85](docs/assets/site.js#L10-L85), all `docs/*.html` `#theme` and `#menu` buttons
- **Observed Behavior:**
  - `#theme` keeps `aria-label="Toggle dark theme"` even when already active in Dark Mode (`aria-pressed="true"` + Sun icon rendered — verified: `"afterTheme": "light", "afterLabel": "Toggle dark theme"`).
  - Server-rendered multi-color SVG icons inside `#theme` (crescent + stars) and `#menu` (3-color stripes) are overwritten by single-color `SUN_ICO`/`MOON_ICO`/`MENU_ICO` JS strings (`paint()` on load, menu toggle on click).
- **Recommendation:** Update `aria-label` dynamically (`'Switch to light theme'` vs `'Switch to dark theme'`) and keep icon styling consistent between SSR HTML and JS updates.

### G-06 `[Medium]` Pause Motion (`#animToggle`) Only Pauses Keyframes — Ignores Transitions, FLIP & Lens
- **Files:** [docs/assets/site.js:411-442, 519, 1366](docs/assets/site.js#L411-L442), [docs/assets/style.css:2833](docs/assets/style.css#L2833)
- **Observed Behavior:** Clicking `#animToggle` pauses `@keyframes`, `<animateMotion>`, `bg-anim.js`, and Lenis, but does **not** suppress Projects FLIP card transitions (`if(!reduce)` skips checking `is-anim-paused`), CSS transitions during hover/slide switches, or `.lens-glass` zoom tracking (`site.js:1366` evaluates `!reduce` once at load).
- **Recommendation:** Include `html.is-anim-paused` in `transition-duration: .01ms` overrides and check `r.classList.contains('is-anim-paused')` before running FLIP/lens transforms.

### G-07 `[Low]` Empty `<img id="ilbImg">` Reported Broken on Every Page
- **Files:** All `docs/*.html` (`<aside id="imageLightbox" hidden>`), [docs/assets/site.js:1219-1240](docs/assets/site.js#L1219-L1240)
- **Observed Behavior:** Automated DOM audit flagged `brokenImgs: 1` (`naturalWidth: 0, src: None`) on all 32 page/viewport runs because `<img id="ilbImg" width="1600" height="1000">` sits in initial DOM with no `src`.
- **Recommendation:** Inject/create the `<img>` node dynamically in `openImgLightbox()` and remove it in `closeImgLightbox()`, or use a valid empty-state image placeholder/template.

---

## 2. Page-by-Page & Section-Wise UI/UX Issues

### Page 1: Home — [docs/index.html](docs/index.html)

#### Section: Hero (`<section class="hero has-flow">`)
- **H-01 `[High]` Light-Mode `.shiny-text` Fails WCAG 3.0:1 Large-Text Contrast Mid-Sweep:** [style.css:5436-5447](docs/assets/style.css#L5436-L5447) sweeps `#93c5fd` across `#f8fafc` (`~1.88:1` contrast) on `"testable specs."`, reducing readability in Light Mode. Also `-webkit-text-fill-color: transparent` + `color: transparent` triggers contrast failure checks (`1.1:1`) if gradient clip fails or under forced colors.
- **H-02 `[Medium]` Hero Slide 3 (`REST API`) Truncated Pipeline Step Headings:** In Slide 3 (`#heroSlider`), all 3 flow step titles truncate with ellipses (`01 POST /payments/v...`, `02 EVENT webhook.cap...`, `03 RECON Daily Batch...`), `PAYLOAD CONTRACT` wraps onto 2 lines, and `Copy JSON` forms a tall 2-line box.
- **H-03 `[Low]` Hero Slide 1 Diagonal Sheen & Pagination Dot Box Overflow:** Slide 1 (`PayTrack traceability extract`) shows uneven wrapping in code columns (`FR-005 FR-006` / `FR-007`), and `.s-dot` pagination buttons trigger `scrollWidth > clientWidth` (`20px > 16px`, `14px > 4px`) because inner indicator proportions exceed button boxes.

#### Section: Competency Marquee (`<section class="marq-wrap">`)
- **H-04 `[Medium]` Marquee Pause Button (`#marqToggle`) Clips Scrolling Text:** [style.css:1111, 2931-2949](docs/assets/style.css#L2931-L2949). On `1440px` desktop, `"Requirements Gathering"` visually collides directly under/behind the left `[||]` button (`...nts Gathering`) without a solid background separator or masked left gutter behind `#marqToggle`. Additionally, `site.js:449` keeps `aria-label="Toggle marquee animation"` static instead of updating `"Pause"`/`"Resume"`.

#### Section: `01 • Proof` (`#proof`)
- **H-05 `[Medium]` Slow `1400ms` Counter Ramp Shows Mid-Count Numbers During Fast Scroll & Misleading Pointer Cursor:** Fast scrolling reveals partial values (`82K+`, `252+`, `16+`) while `.proof-card` displays `cursor: pointer` ([style.css:2974](docs/assets/style.css#L2974)) suggesting interactivity that only replays counters or locks sticky focus borders. Top card borders also pinch at `22px` corners (**G-04**).

#### Section: `02 • Method` (`#method` / `.steps`)
- **H-06 `[High]` `.steps::before` & Traveling Arrow `.steps::after` Collide With Card Top Borders:** [style.css:3010-3037](docs/assets/style.css#L3010-L3037). The horizontal track (`top: 28px`) and animated chevron (`top: 22px`, `z-index: 2`) slice visually right across and sit *on top of* the card headers/borders (`Define` card in Dark/Light modes).

#### Section: `03 • Selected Work` (`#work`)
- **H-07 `[High]` Sub-12px Unreadable Text Inside Interactive PayTrack Wireframe Browser:** Audited `15` text elements below `12px` (`9.28px` mobile / `9.92px` desktop `.wf-kpi-lbl` and `th`, `10.88px` `.wf-btn`, `11.2px` `TXN_9841`), violating the site's own `12px` floor token rule ([style.css:281](docs/assets/style.css#L281)). URL bar also truncates (`...reconcilia...`).
- **H-08 `[Medium]` Dead Fake Controls Mixed With Real Interactive Control (`#wireframeTable`):** Next to working `Pause cycle`, `Resolve Case` and `Export CSV` have no click handlers or ARIA feedback, and Row 3 (`Stripe Webhook`, `Overdue (4h 10m)`) wraps to 2 lines creating uneven table row height.
- **H-09 `[Medium]` ~140px Vertical Whitespace Asymmetry in 3-Column Project Preview Cards:** Because Card 1 (`Data-Driven Payment Gateway Requirements`) has longer metadata + 5 download buttons, Cards 2 (`Sales Data Analysis`) and 3 (`Loan Data Analytics`) display ~140px of empty blank body space above `GitHub URL ↗`.

#### Section: `04 • Skills & Delivery Toolkit` (`#toolkit`)
- **H-10 `[Medium]` Awkward Word Wrapping in Monospace Headers & Skill Tiles:** Group subtitles wrap onto single trailing orphan words (`SIGN-OFF`, `SPECS`), and `"AS-IS / TO-BE"` wraps awkwardly as `AS-IS / TO-` / `BE`. Cards show pinched top corners (**G-04**).

#### Section: `05 • Experience` & `06 • Closing CTA / Footer`
- **H-11 `[Medium]` `ascii-wave` Noise Behind Home CTA Copy & Dark Shadow Halo on Light Mode:** [style.css:3237, 6106-6121](docs/assets/style.css#L3230-L3237). Dense monospace `###%%%***` wave characters run directly across `"Hiring a Business Analyst, or scoping a piece of work?"` subtext and ghost button; on Light Mode, the dark `rgba(13,18,40,0.7)` shadow (`home_light_low.png`) creates a muddy gray halo along the bottom-right card edge.
- **H-12 `[Low]` Static Button Label on `.role-expander` & Floating `Full resume ->`:** Clicking `Key accomplishments & metrics ▾` expands metrics (`site.js:1075`) without flipping the text/chevron (`Hide... ▴`).

---

### Page 2: Projects — [docs/projects.html](docs/projects.html)

#### Section: `01 • Case Studies`
- **P-01 `[Medium]` Narrow 3-Column Breakdown Inside Left Half of Featured `PayTrack` Card:** `PROBLEM | ROLE | RESULT` columns inside the half-width panel squeeze to `~165px` each, wrapping into dense `6+` line columns in Desktop view.

#### Section: Sticky Filter Bar & Project Grid (`#pgrid`)
- **P-02 `[High]` Orphan 10th Project Card (`3×3 + 1` Empty Void on Desktop):** Audited `GRIDS: {'cols': 3, 'items': 10, 'orphanCount': 1}`. Adding a 10th repo placed **Daily Posts & Notes** alone on Row 4 with ~760px of empty dark space on the right above the transparency banner (similarly, filtered `Writing (1)` / `Data engineering (1)` show `1` narrow 1/3-width card in a `3`-col grid).
- **P-03 `[Medium]` Two Generic GitHub OG Thumbnails Instead of Product Visuals:** Row 3 Cards 7 (`GameZone Business Intelligence`) and 8 (`MetaLayer`) display GitHub auto-generated OG social cards (`0 Stars • 0 Forks • 1 Contributor`, truncated `gamezone-business-...`) rather than dashboard/pipeline architecture visuals like the other 8 projects.
- **P-04 `[Medium]` Row 1 Height Imbalance & Hash/FLIP Motion Sync Gaps:** Matching **H-09**, Card 1 makes Row 1 tall leaving ~140px empty space inside Cards 2–3. Filtering runs FLIP animation (`site.js:519`) even when `html.is-anim-paused` is active (**G-06**).

---

### Page 3: BA Samples — [docs/samples/index.html](docs/samples/index.html)

#### Section: Hero & Phase Stepper
- **S-01 `[Low]` Hero Lead vs Transparency Notice Contradiction:** Hero subtitle states *"One connected, fictional case study..."* whereas the notice and Section 1 immediately present **two** case studies (`DDPG` executed Kaggle/simulated analysis + `PayTrack` fictional suite).
- **S-02 `[Medium]` Phase Filter Fails to Collapse Sections (`phase1HiddenSecs: 0` / `4`):** Selecting `01 Discovery & MoM` leaves all `4` category sections visible with sparse items; View switcher (`List` / `Grid`) persists only in `localStorage` without URL state.

#### Section: `Documents` / `Diagrams` / `Structured Data` Lists
- **S-03 `[High]` `.bgflow` SVG Diagram Labels Scale Up to `99px–113px` Behind Content:** Verified live (`SAMPLES_CSS_DIAG: scaledLargeSvgTexts h: 113, h: 99`, visibly crossing headings/cards in `samples_light_top.png` & `samples_light_mid.png`). Stretching `viewBox="0 0 1200 560"` via `preserveAspectRatio="xMidYMid slice"` across a ~4,500px section magnifies faint diagram labels ~10× into giant `«Models & Schemas»` and `3: derivePrioritizedB` text behind headings.
- **S-04 `[Medium]` Hot-Pink Heading Gradient Clash & Grid Left-Border Pinching:** `.sec-title-diag` (`style.css:1851`) colors *"Diagrams and design"* hot pink (`#ec4899` / `#f472b6`) contrasting inconsistently against the blue/cyan brand theme; `.file-list-grid` cards combine `border-left: 4px` with `border-radius: 22px` pinching corners (**G-04**).
- **S-05 `[Low]` Preview Drawer Excerpt Parity (`#previewDrawer`):** Drawer shows `5` sample tabs (`01 BRD`–`05 MoM`) beneath a button labeled `Download Full 35-Page BA Pack PDF ->` without indicating which remaining pack sections are downloadable-only.

---

### Page 4: Services — [docs/services.html](docs/services.html)

#### Section: `01 • Services`
- **SV-01 `[Medium]` Card Top Border Pinched Corners:** All 6 `.scard` service cards show `3px` colored top border horns clipping cleanly into `1px` side borders at `22px` radius (**G-04**).

#### Section: `02 • Process` (`How an engagement runs`)
- **SV-02 `[High]` `.steps::before` Track & Traveling Chevron Collide With Step Card Tops:** Identical to **H-06** (`style.css:3010-3037`): the gradient track & moving blue arrow collide directly with Card 3 (`Deliver`) top border on Light & Dark modes.
- **SV-03 `[Low]` Step Link Wrapping & Bottom Padding Gap:** `Inspect Discovery Workshop MoM & Decisions ->` wraps to 2 lines while `Inspect RTM & Test Scenarios ->` stays 1 line, causing slightly ragged link baseline alignment across the 4 cards.

#### Section: `03 • Evidence — What you receive` (`.peek-card`)
- **SV-04 `[High]` Expandable `.peek-card` Drawers Are Keyboard & Screen-Reader Inaccessible:** Audited live (`tag: "DIV", role: null, tabindex: null, ariaExp: null`). `site.js:1447` toggles `.is-expanded` on click, making interactive drawers unreachable via keyboard (`Tab`/`Enter`/`Space`) and invisible to assistive tech.
- **SV-05 `[Medium]` Unclear Expand Affordance & Empty Badge Border Box:** Faint rectangular border extends full card width around top badges (`DELIVERABLE SPECIFICATION`), bottom `SAMPLE ARTIFACT EXTRACT` bar lacks any arrow/expand cue on desktop/mobile, and clicking whitespace triggers both `.is-expanded` and sticky `.is-focused-card` (**G-03**).

#### Section: `04 • FAQ` & CTA
- **SV-06 `[Low]` Full-Width `<details>` Lift on Hover:** Wide FAQ accordion cards inherit full `translateY(-4px)` + border-beam spotlight hover animation across `~1160px` width, creating excessive motion for long accordion rows.

---

### Page 5: About — [docs/about.html](docs/about.html)

#### Section: `01 • Who I am` & Interactive Spec Console
- **AB-01 `[Medium]` Resting 3D Tilt Blurs Console Typography & Fights Scroll Updates:** [style.css:7637-7655](docs/assets/style.css#L7637-L7655) tilts `.about-console` at rest (`rotateX(2.2deg) rotateY(-2deg) scale(.99)`), softening monospace/body copy at `1×` DPR, while its `transition: transform 0.65s var(--apple-spring)` fights `requestAnimationFrame` `--scroll-rx/--scroll-ry` updates ([site.js:127](docs/assets/site.js#L127)) during scroll.
- **AB-02 `[Low]` Faint Inactive Console Tabs:** In Dark Mode (`about_dark_top.png`), inactive tabs (`02 Change Impact`, `03 Stakeholders`) blend subtly into the dark `#162036` header without crisp bottom border/divider affordance.

#### Section: `02 • Principles` & `03 • Career Path`
- **AB-03 `[Medium]` Pinched Corners on Principle Cards & Sub-12px Promotion Badge:** Principle cards share pinched corner issue (**G-04**). `.rank-up-badge` (`⇧ Promoted 6 mos early`) renders at **`11.2px`** (audited `SMALL_F`), violating the `12px` floor. Stretched `.bgflow` text also leaks softly across lower timeline cards.

---

### Page 6: Resume — [docs/resume.html](docs/resume.html)

#### Section: Hero & Proof Strip
- **RS-01 `[Medium]` Pinched Top Corners on Metric Cards & Color Mismatch:** All 4 `.proof-card` tiles (`100K+`, `350+`, `20+`, `12+`) show pinched `3px` indigo top borders (**G-04**) paired with green `--ok` metric digits; `#printResumeBtn` dead JS selector remains in [site.js:1087](docs/assets/site.js#L1087).

#### Section: `01 • Experience` & Sticky Sidebar
- **RS-02 `[High]` Sticky `.resume-sidebar` Clips `Tools` Tags Below Viewport Bottom:** [style.css:4147-4151](docs/assets/style.css#L4147-L4151). On `1440×900` screens, the sidebar (`top: 96px`, `~820px+` tall) exceeds `viewport - 96px` and has no `max-height: calc(100vh - 112px); overflow-y: auto;`, cutting off `TOOLS` (`JIRA`, `Confluence`, `Azure DevOps`, `Postman`, `Visio`, `Lucidchart`, `Figma`) while scrolling through roles (`resume_filter_sticky.png`).
- **RS-03 `[Medium]` Filter Chip Line Wrap & Stretched `.bgflow` Text Bleed:** `SIT / UAT & Agile` wraps onto a lone second line inside `.skills-filter-wrap`, leaving `Showing 15 of 15 bullets` right-aligned below; oversized faint `.bgflow` labels (`ThreeAmigos`) scale across tall `.roles` section; `.role li.is-dimmed` ([style.css:6079](docs/assets/style.css#L6079)) keeps `opacity: 1` with muted text, creating weak visual separation from active bullets when `<strong>` spans keep emphasis.

---

### Page 7: Contact — [docs/contact.html](docs/contact.html)

#### Section: Left Contact Rail
- **CT-01 `[High]` `.reply-dot-static` Squishes Into Vertical Oval on `390px` Mobile:** [style.css:6070](docs/assets/style.css#L6070). Inside `.reply-status` flex layout, the `8×8px` green status dot lacks `flex-shrink: 0`, squishing horizontally into a thin pill when the notice wraps to 3 lines on `390px` mobile (`contact_390_dark_top.png`).
- **CT-02 `[Medium]` Email `[Copy]` Button Wraps Below Email Address:** In desktop left rail (`contact_dark_mid.png`), `gautamreddy098@gmail.com` + `[Copy]` breaks onto two lines (`Location` also wraps to 2 lines), making row heights uneven across the 5 contact items.
- **CT-03 `[Low]` Light-Mode 3D Globe Contrast & Scroll Intercept:** `canvas#globeCanvas` blends white/grey landmass dots subtly on Light `#f8fafc`, and mouse-wheel zoom over the globe card can trap page scroll unless the user scrolls outside `.globe-canvas-wrap`.

#### Section: Right Enquiry Form
- **CT-04 `[Medium]` Hardcoded Inaccurate `.scoping-hud-pill` Claims:** [site.js:1467-1493](docs/assets/site.js#L1467-L1493) injects `Cadence: 2-3 weeks • NDA Aligned` for general consulting options and `Immediate / Notice period • NDA Aligned` even when `"A role at my company"` is selected (where `"NDA Aligned"` makes little sense for a job inquiry).

---

### Page 8: 404 Not Found — [docs/404.html](docs/404.html)

#### Section: Recovery Hero & Links Card
- **NF-01 `[Low]` Competing Dual Background Animations & Weak List Affordance:** Runs both SVG SMIL `<animateMotion>` sequence diagram (`height=500`) and full-bleed `ascii-wave.js` canvas concurrently on a utility error page, while `.notfound-links-list li a` (`Popular destinations`) lacks directional icons (`->`) or distinct hover rows.

---

## 3. Recommended Fix Priority Order

1. **Accessibility & Functional Bugs:** Add `role="button"`, `tabindex="0"`, keyboard `Enter`/`Space`, and `aria-expanded` to `.peek-card` (**SV-04**); fix `#theme` dynamic `aria-label` (**G-05**); add `flex-shrink: 0` on `.reply-dot-static` (**CT-01**); add `max-height: calc(100vh - 112px); overflow-y: auto` on `.resume-sidebar` (**RS-02**); raise wireframe/badge fonts to `>= 12px` (**H-07, AB-03**) and deepen `.shiny-text` light-mode gradient stops (**H-01**).
2. **Visual & Layout Cleanup:** Remove overlapping `.steps::after` chevron collision (**H-06, SV-02**); fix `.bgflow` aspect scaling (`preserveAspectRatio="none"` or repeat-contained SVG sizing) in tall sections (**S-03, RS-03**); fix card `border-top` pinched corners (**G-04**); isolate `#marqToggle` with opaque gutter (**H-04**); resolve Project Grid `3×3+1` orphan (`featured`/full-width span or balanced grid, **P-02**) and card row height mismatches (**H-09, P-04**); replace 2 GitHub OG social thumbnails with real project visuals (**P-03**).
3. **Motion & JS Consolidation:** Remove sticky `.is-focused-card` paragraph locking (**G-03**); deduplicate `pointermove` tilt/spotlight handlers (**G-02**); respect `html.is-anim-paused` across FLIP/lens transitions (**G-06**); replace `<img id="ilbImg">` empty placeholder (**G-07**); tone down CTA `ascii-wave` clutter & light shadow (**H-11**).


---

## Resolution & Verification Ledger

**Status:** Resolved across `docs/build.py`, `docs/assets/style.css`, `docs/assets/site.js`, `docs/assets/card-fx.js`, `docs/assets/globe.js`, `docs/assets/projects/gamezone-business-intelligence.png`, `docs/assets/projects/MetaLayer.png`, and the 8 regenerated HTML pages (`built 8`).

- **Global (`G-01` – `G-07`):**
  - `G-01` / `G-02` / `G-03`: Unified pointer spotlight coordinates to pixels (`px`) in `card-fx.js` / `site.js` / `style.css`; removed click-locking `.is-focused-card` on non-interactive paragraph clicks (`clickOnParagraphTriggeredFocusedCard: 0`) and cleaned dead `has-card-focused` / `has-card-focused-mode` rules.
  - `G-04`: Removed `transform-style: preserve-3d` and child `translateZ()` transforms inside `overflow: hidden` clipped cards (`preserve3dOnClipped: []` across all 8 pages).
  - `G-05`: Dynamic `#theme` `aria-label` (`Switch to dark theme` / `Switch to light theme`) and consistent `currentColor` stroke SVG icons between `build.py` and `site.js` for `#theme` and `#menu`.
  - `G-06`: Motion-pause (`html.is-anim-paused`) now disables Projects FLIP transitions, card tilt, `.lens-glass`, and `.cad-hud` overlays cleanly.
  - `G-07`: `#ilbImg` mounts dynamically on `openImgLightbox` and unmounts on `closeImgLightbox` (`brokenImgs: 0` across all 32 viewport/theme runs).
- **Home (`H-01` – `H-12`):**
  - `H-01`: `.s-dot` sized directly at `24x24px` interactive hit area with centered `::before` dot (`overflowX: False`, `clipped: 0`).
  - `H-02` / `H-03`: Hero Slide 3 `.api-pipeline` wraps node paths cleanly (`truncated: false` for `/payments/verify`, `webhook.captured`, `Daily Batch Recon`) and keeps `Copy JSON` single-line (`128x44px`).
  - `H-04` / `H-05`: Marquee toggle updates dynamic `aria-label` (`Pause/Resume marquee animation`) with solid surface gutter outside the fade mask.
  - `H-06` / `SV-02`: Removed `.steps::before` and `.steps::after` (`travel-packet`) geometry intersecting step card borders; kept inter-card directional arrows.
  - `H-07` / `H-08`: Raised PayTrack wireframe font floor to `>= 12px` (`smallsBelow12px: 0`) and converted non-functional `Resolve Case` / `Export CSV` `<button disabled>` controls into static mockup spans (`disabledBtns: 0`).
  - `H-09` – `H-12`: Added non-breaking hyphens (`AS&#8209;IS / TO&#8209;BE`), concise toolkit subtitles, `.exp-label` text toggling (`Key accomplishments & metrics` <-> `Hide accomplishments & metrics`), and restored concentric `.role .node` sizing/alignment.
- **Projects (`P-01` – `P-04`) & Samples (`S-01` – `S-05`):**
  - `P-02` / `S-01`: Already resolved by commit `9676f48` (`9` cards in `3x3` grid, PayTrack single sample case study).
  - `P-01` / `P-03`: Switched Projects `.feat-psr` to `feat-psr-stacked` and replaced GitHub OG thumbnails for `GameZone Business Intelligence` and `MetaLayer` with custom `1200x750` dashboard/architecture PNGs rendered from repo facts.
  - `S-02` / `S-03` / `S-04` / `S-05`: Fixed `.file-item-featured[hidden]` specificity so phase filtering hides `#bundle` and empty sections (`p1BundleHidden: true`, `p1DataSecHidden: true`), added `#phaseResetBtn`, capped non-hero `.bgflow` height (`min(100%, 720px)`) to stop 113px SVG text magnification, and updated `#sec-diag` heading gradient away from `#ec4899` / `#f472b6`.
- **Services (`SV-01` – `SV-06`), About (`AB-01` – `AB-03`), Resume (`RS-01` – `RS-03`), Contact (`CT-01` – `CT-04`), 404 (`NF-01`):**
  - Converted `.peek-handle` to an accessible `<button type="button" aria-expanded>` without nested links, faded underlying card `<p>` cleanly on drawer open, rotated `.peek-handle-arr`, refined light-mode 3D globe contrast (`globe.js`), removed `"NDA Aligned"` from `"A role at my company"` (`CT-04`), removed dead `#printResumeBtn` JS/CSS (`RS-01`), tightened mobile `.about-console` / `.contact-rail` / `.globe-card` padding (`overflowX: False` on `390x844`), and removed duplicate `.ascii-wave` behind `404.html` (`NF-01`).
- **Verification (Post-Final Edit):**
  - `unittest discover -s tests -v`: `Ran 5 tests in 0.490s -> OK`.
  - `verify_all_project_downloads.py`: `76 HTTP 200 OK`, `9` project cards, `0` clipped elements (`1440px` & `390px`).
  - `verify_fixes_live.py` (Headless Chrome CDP): Verified Slide 3 non-truncation, Wireframe `disabledBtns: 0` & `smallsBelow12px: 0`, `.peek-handle` ARIA/button expansion (`beforeExp: "false"`, `afterExp: "true"`, `nestedLinks: 0`), Samples Phase 1 filter + Grid `overlaps: []`, Contact role scoping pill (`hasNdaAligned: false`), and role expander label toggle.

### Post-Reintegration Addendum — Dual-Gateway Payment Requirements (`DDPG`)
- **Re-integrated Project Placement (Zero Grid Regression):**
  - Restored `https://github.com/reddygautam98/Data-Driven-Payment-Gateway-Requirements.git` (`9.6 / 10 Gate 5 Audit`) as a full-width featured case study (`ddpg_feature_card()` in `docs/build.py`) on **Home (`#work`)**, **Projects (`01 • Case Studies` + `LD_PROJECTS` JSON-LD)**, and **BA Samples (`#sec-ddpg`)**, keeping the `9`-card `3x3` `#pgrid` repository grid balanced with zero orphan row (`gridIssues: 0`).
  - Restored the `Data-Driven-Payment-Gateway-Requirements.png` preview artwork and all `13` deliverable downloads under `docs/samples/ddpg/`, plus `.ddpg-metrics-row` / `.ddpg-kpi` styling (`font-size: max(12px, .75rem)`) and `#ddpg*` icon accents in `docs/assets/style.css`.
- **Latest Verification Results:**
  - `uiux_senior_audit.py` across all `8` pages × `2` themes (`dark`, `light`) × `2` viewports (`1440x900`, `390x844`) (`32` checks): `overflowX=False`, `clipped=0`, `brokenImgs=0`, `distorted=0`, `rvStuck=0`, `gridIssues=0` across all `32/32` checks; `30/32` checks reported `contrastTotalFailures=0` (with only `span.grad.shiny-text` `"testable specs."` flagged by computed transparent text fill on `home` dark mode, verified legible in `home_390_dark_top.png`), and `0` small-font (`<12px`) or contrast findings on `projects` or `samples`.
  - Asset & download verification (`verify_ddpg_ui.py`, `verify_all_project_downloads.py`): `14/14` DDPG assets and `89` total project/sample download targets returned HTTP `200`, with `0` KPI text clips.

### Visibility & `#pgrid` Consolidation Update — `DDPG` Lead Placement
- **Front-and-Center Placement (`docs/build.py`, `docs/assets/style.css`):**
  - Promoted `Data-Driven Payment Gateway Requirements & Integration` to **Showcase #1 (first card)** inside **Home (`#work`)** and **above-the-fold #1** in **Projects (`01 • Case Studies`)**, with the full repository slug `github.com/reddygautam98/Data-Driven-Payment-Gateway-Requirements` in the preview frame bar.
  - Integrated DDPG directly into **Projects (`02 • Repositories`, `#pgrid`)** at index `0` (`case-study`) as a full-width horizontal lead card (`.pcard.pcard-lead` spanning `grid-column: 1 / -1` on `>= 721px`), restoring true `All (10)` / `BA Case Study (1)` filtering (`Showing 10 of 10 projects`) cleanly above the `3×3` symmetric repository grid (`gridIssues: 0`).
- **Post-Update Verification:**
  - `uiux_senior_audit.py` across all `8` pages × `2` themes × `2` viewports (`32` checks): `overflowX=False`, `clipped=0`, `brokenImgs=0`, `distorted=0`, `rvStuck=0`, and `gridIssues=0` (`slotsUsed % cols == 0`) across `32/32` checks; `projects` & `samples` returned `0` contrast, `0` small-font, `0` overflow, `0` clipping, and `0` grid warnings across all themes and viewports (`1440px` & `390px`).
  - `verify_all_project_downloads.py` (`89` downloadable files HTTP `200`, `projects.html`: `10` download groups & `10` GitHub URLs, `PROJECTS_1440_GEOM`: `cards: 10, clipped: [], horiz: False`, `PROJECTS_390_GEOM`: `clipped: [], horiz: False`) & `verify_ddpg_ui.py` (`14/14` DDPG assets HTTP `200`, `DDPG KPI TEXT CLIP: []`, `PROJECTS_CHIP_FILTER`: `caseStudyVisible: 1`, `Showing 1 of 10 projects` / `Showing 10 of 10 projects`).

### Final Reorganization, Missing Deliverables & Card UI Upgrade (`Projects` & `BA Samples`)
- **Missing Documents, Structured Data & Visuals Generated:**
  - **DDPG Deliverables (`docs/samples/ddpg/`):** Generated high-res PNG renders (`W1-4_AS-IS_Payment_Flow.png`, `W4-3_TO-BE_Payment_Flow_Figma.png`, `W4-5_Payment_State_Machine.png`), Week 2 SQL & validation archive (`DDPG_Week2_SQL_and_Validation_Suite.zip` + `W2_Hypothesis_Results.csv`), formatted PDF + editable Word (`.docx`) documents across all phases (`W1_Scope_Hypotheses_and_Governance`, `W2_Data_Validation_and_Hypotheses_Report`, `W3_ROI_Cost_Benefit_and_Dashboard_Guide`, `W4-1_BRD_FRD_and_Hero_Traceability`, `W4-2_API_Spec_and_Field_Mapping`, `W4-4_UAT_Plan_24_Test_Cases`, `W4-5_State_Machine_and_Engineering_Runbook`, `W5-5_Senior_BA_Audit_and_Decision_Log`), and refreshed `DDPG_Complete_Case_Study_Pack.zip`.
  - **PayTrack Deliverables (`docs/samples/`):** Generated `12_PayTrack_Cutover_and_GoLive_Readiness.{pdf,docx}`, `13_PayTrack_Source_to_Target_Mapping_STTM.{pdf,docx}` + `specs/source_to_target_mapping_sttm.csv`, `14_PayTrack_REST_API_Contract_Spec.{pdf,docx}` + `specs/paytrack_gateway_openapi.yaml` + `specs/sample_webhook_payloads.json`, and `diagrams/Payment_State_Transition_Flow.{svg,png,mmd}`.
  - **Projects Assets (`docs/assets/projects/` & `docs/samples/projects/`):** Upgraded `daily_post.png`, `Sales-data-analysis.png`, and `Loan-data-analytics.png` to crisp `1200×750` dashboard previews (eliminating skinny crops and the generic GitHub social card), and added missing direct repository deliverables (`Statewise_Loan_Performance_Sample.sql`, `Hr_Data_Analysis_Metrics_Guide.{pdf,docx,md}`, `01_bronze_layer_docker_sample.py`, `ClinChat_API_Roadmap.md`).
- **UI Organization & Card Design Fixes (`docs/build.py`, `docs/assets/style.css`):**
  - Eliminated **all** BA Samples Grid orphans across all 4 sections (`#sec-ddpg`: `1` full-span + `6` cards; `#sec-docs`: `1` full-span + `6` cards; `#sec-diag`: `9` cards; `#sec-data`: `6` cards -> `nonFeaturedModCols: 0` across all 4 sections in 3-col Grid view), added `.samples-jump-bar` section navigation, fixed pinched grid card left-borders (`border-top: 3px`, `border-radius: 14px`), and aligned List view button clusters (`max-width: 390px`).
  - Refined `.project-transparency-badge` (`align-self: flex-start`, rounded pill) across `Projects` cards (`#pgrid` `All (10)`).
- **Latest Verification:**
  - `verify_all_project_downloads.py` & `verify_samples_grid_all_sections.py`: `116/116` local assets and download targets HTTP `200` (`BROKEN: 0`), `SAMPLES_GRID_SYMMETRY` `0` orphan rows across all 4 sections, `PROJECTS_1440_GEOM`: `cards: 10, btns: 35, clipped: [], horiz: False`, `PROJECTS_390_GEOM`: `clipped: [], horiz: False`.
  - `uiux_senior_audit.py` across all `8` pages × `2` themes × `2` viewports (`32` checks): `projects` & `samples` scored `0` contrast failures, `0` small-font warnings, `0` grid issues, `0` broken/distorted images, `0` clipped text, and `overflowX=False` across all views.
