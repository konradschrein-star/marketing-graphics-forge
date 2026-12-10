# Marketing Graphics Forge

[![License: Apache-2.0 + CC BY 4.0](https://img.shields.io/badge/License-Apache--2.0%20%2B%20CC%20BY%204.0-4F6782.svg)](LICENSE)
[![Sponsor / Donate](https://img.shields.io/badge/Donate-Buy%20Me%20GPU%20Credits-22303F.svg?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/konradschrein-star)
[![TubeAPI.io](https://img.shields.io/badge/Built%20with-TubeAPI.io-EEF2F6.svg?labelColor=22303F)](https://tubeapi.io)

**Turn JSON specs into crisp, agency-grade 2K/4K infographics, tutorial cheatsheets, carousels, and animated explainers — from the CLI or directly via Claude Code / Cursor / Antigravity MCP.**

Built to eliminate ugly charts, broken text overlaps, walls of academic jargon, and hours of Figma nudging. Every render runs through strict JSON Schema validation, a readability/minimalism linter, headless Chrome DOM overlap guards, and automated pixel QC.

> **New here?** Jump straight into the **[Infographics Cookbook](docs/INFOGRAPHICS-GUIDE.md)** to pick a layout, swap in your own brand theme, and render your first 2K/4K graphic in 60 seconds.

---

## Infographic Gallery (18 Static Engines + Carousels + 7 Animated Explainers)

All previews below were rendered deterministically straight from JSON specs in [`specs/`](specs/) using `scripts/forge.py`:

<table>
  <tr>
    <td width="50%" align="center">
      <a href="specs/sleep-video-workflow-tutorial.json"><img src="examples/01-tutorial-cheatsheet.png" alt="Tutorial Cheatsheet" /></a><br/>
      <b><code>tutorial</code> — Editorial Step-by-Step Cheatsheet</b><br/>
      <sub>Vertical 3:4 workflow guide with code pills, Settings card & floating hero graphic</sub>
    </td>
    <td width="50%" align="center">
      <a href="specs/where-100-goes-sankey.json"><img src="examples/02-sankey-flow.png" alt="Sankey Flow" /></a><br/>
      <b><code>sankey</code> — Money / Budget Flow</b><br/>
      <sub>Curved allocation ribbons exposing hidden waste (+ animated explainer)</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="specs/what-30-buys-treemap.json"><img src="examples/03-treemap-dark.png" alt="Treemap Bento Dark" /></a><br/>
      <b><code>treemap</code> — Squarified Area Bento (Dark Theme)</b><br/>
      <sub>One dominant slab swallowing tiny rivals (+ animated explainer)</sub>
    </td>
    <td width="50%" align="center">
      <a href="specs/real-cost-waterfall.json"><img src="examples/04-waterfall-bridge.png" alt="Waterfall Cost Bridge" /></a><br/>
      <b><code>waterfall</code> — Additive Cost / Fee Bridge</b><br/>
      <sub>Floating steps exposing hidden add-ons stacked onto a base price</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="specs/ai-video-cost-slope.json"><img src="examples/05-slope-dark.png" alt="Slopegraph Dark" /></a><br/>
      <b><code>slope</code> — Then vs Now Slopegraph (Dark Theme)</b><br/>
      <sub>Two-period linear/log shifts with collision-relaxed labels</sub>
    </td>
    <td width="50%" align="center">
      <a href="specs/video-clips-nested-bubbles.json"><img src="examples/06-nested-bubbles.png" alt="Nested Scale Bubbles" /></a><br/>
      <b><code>bubbles</code> — Concentric Nested &amp; Row Scale Bubbles</b><br/>
      <sub>True area-proportional spheres with dogleg callouts</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="specs/ai-video-rank-race-bump.json"><img src="examples/07-bump-rank-editorial.png" alt="Bump Rank Race Editorial" /></a><br/>
      <b><code>bump</code> — Woven Rank Race (Editorial Paper Theme)</b><br/>
      <sub>Leaderboard crossovers over time (+ live animated explainer)</sub>
    </td>
    <td width="50%" align="center">
      <a href="specs/advertised-vs-usable-gap.json"><img src="examples/08-dumbbell-gap.png" alt="Before After Dumbbell" /></a><br/>
      <b><code>dumbbell</code> — Advertised vs Reality / Price Drops</b><br/>
      <sub>Connected gap bars highlighting exact drops or wins</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="specs/what-30-buys-3d-towers.json"><img src="examples/09-3d-towers.png" alt="3D Architectural Towers" /></a><br/>
      <b><code>towers</code> — 4K Three.js Architectural Monoliths</b><br/>
      <sub>True-scale 3D studio-lit pillars (+ 16:9 &amp; 9:16 animated explainer)</sub>
    </td>
    <td width="50%" align="center">
      <a href="specs/llm-hype-vs-value-quadrant.json"><img src="examples/10-quadrant-2x2.png" alt="2x2 Quadrant" /></a><br/>
      <b><code>quadrant</code> — Strategic 2×2 Map</b><br/>
      <sub>Zero-overlap solver + clean corner labels (+ animated explainer)</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="specs/credit-pack-leak-funnel.json"><img src="examples/11-leak-funnel.png" alt="Credit Leak Funnel" /></a><br/>
      <b><code>funnel</code> — Tapered Attrition Funnel</b><br/>
      <sub>Step-by-step shrinkage from headline promise to real output</sub>
    </td>
    <td width="50%" align="center">
      <a href="specs/30-dollars-video-matrix.json"><img src="examples/12-unit-matrix.png" alt="Unit Counting Matrix" /></a><br/>
      <b><code>matrix</code> — Tangible Unit-Counting Grid</b><br/>
      <sub>Countable squares (`1 square = 1 finished unit`) for instant comprehension</sub>
    </td>
  </tr>
</table>

Plus: **`snowball`** (12-month compounding curve + animated), **`tier`** (`S / A / B / RIP` board), **`budget`** (clean proportional bars), **`carousel`** (`4:5`, `16:10`, `1:1` multi-slide decks embedding live charts), and archive layouts (`receipt`, `2d`, `3d`).

---

## 60-Second Quickstart

### 1. Install
```bash
git clone https://github.com/konradschrein-star/marketing-graphics-forge.git
cd marketing-graphics-forge

pip install -r requirements.txt
playwright install chromium         # ensures headless Chromium works on Mac / Linux / Windows
npm install                         # only needed for 3D Three.js modes (`towers`, `3d`)
python scripts/sync_local_assets.py # optional: cache fonts offline for ~3s renders
```

Verify everything works:
```bash
python scripts/agent_forge.py doctor
python scripts/test_forge.py
```

### 2. Render Any Infographic
```bash
# Step-by-step editorial tutorial cheatsheet (light or dark)
python scripts/agent_forge.py produce --spec specs/sleep-video-workflow-tutorial.json --out out/tutorial.png --scale 2 --strict
python scripts/agent_forge.py produce --spec specs/sleep-video-workflow-tutorial.json --out out/tutorial-dark.png --scale 2 --theme avatarity-dark --strict

# Data infographics with your own brand theme (start from themes/minimal-neutral.json)
python scripts/agent_forge.py produce --spec specs/real-cost-waterfall.json --out out/waterfall.png --theme minimal-neutral --scale 2 --strict
python scripts/agent_forge.py produce --spec specs/ai-video-cost-slope.json --out out/slope.png --theme avatarity-dark --scale 2 --strict
python scripts/agent_forge.py produce --spec specs/where-100-goes-sankey.json --out out/sankey.png --theme editorial-print --scale 2 --strict

# Multi-slide swipe carousel (4:5 LinkedIn/IG, 16:10 X 4-grid, or 1:1)
python scripts/forge.py carousel --spec specs/avatarity-carousel-example.json --out-dir out/carousel --theme minimal-neutral
```

### 3. Pick the Best Chart Type Automatically
```bash
python scripts/agent_forge.py recommend --goal "expose hidden add-on fees stacking on top of a $35 plan" --items 4
```

### 4. Customize for Your Own Brand
Copy [`themes/minimal-neutral.json`](themes/minimal-neutral.json) → `themes/your-brand.json`, change 3 hex colors + `watermark` + `logoMarkSvg`, and pass `--theme your-brand`.

Installed themes in [`themes/`](themes/):
- `minimal-neutral` — Clean brand-agnostic starter theme (`YOURBRAND.COM`)
- `avatarity-light` / `avatarity-dark` — Gallery white & obsidian `#09090B` dark zinc
- `tubeapi-slate` / `tubeapi` — Disciplined slate blue (`#FCFCFC`) & crimson creator accent
- `editorial-print` — Warm archival cream paper (`#FAF7F2`) + deep navy
- `swiss-mono` — Stark `#FFFFFF` + `#000000` + Signal Orange

---

## Use With Claude Code, Cursor, or Antigravity (Zero-Dependency MCP Server)

This repo doubles as both an **AI agent skill** ([`SKILL.md`](SKILL.md)) and a **12-tool stdio MCP server** ([`mcp_server/server.py`](mcp_server/server.py)) requiring zero external MCP SDK packages.

1. Add [`mcp_server/mcp-config.example.json`](mcp_server/mcp-config.example.json) to your MCP client settings.
2. Ask your AI agent in plain English:
   - *"Recommend an infographic format for comparing 5 tools across 2024 vs 2026 and render it in dark mode"*
   - *"Create a tutorial cheatsheet PNG for setting up a local RAG pipeline"*
   - *"Turn `specs/where-100-goes-sankey.json` into a 16:9 animated explainer video"*

Tools exposed: `doctor`, `recommend_engine`, `list_engines_and_themes`, `collect_live_llms`, `watch_price_diffs`, `validate_and_lint_spec`, `auto_produce`, `render_graphic`, `render_carousel`, `render_explainer`, `qc_asset`, `run_campaign`.

---

## Optional: Live Animated Explainers (`16:9` & `9:16`) & Swarm Campaigns

- **7 Live Animated Explainers** (`towers`, `snowball`, `quadrant`, `sankey`, `treemap`, `bump`, `cube`) rendered via HyperFrames with synthesized editorial SFX:
  ```bash
  python scripts/build_explainer.py --engine bump   --aspect 16:9 --spec specs/ai-video-rank-race-bump.json --project-dir out/bump   --render --out-mp4 out/bump.mp4
  python scripts/build_explainer.py --engine towers --aspect 9:16 --theme avatarity-dark --spec specs/what-30-buys-3d-towers.json --project-dir out/shorts --render --out-mp4 out/shorts.mp4
  ```
- **Live OpenRouter Price-Drop Auto-Forge:** `python scripts/watch_prices.py --min-pct-change 5 --auto-forge --out-dir out/price-updates`
- **Multi-Asset Campaigns + Visual Diversity Audit:** `python scripts/run_campaign.py --brief campaigns/avatarity-swarm-example.json --out-dir out/campaign --strict`

---

## Built-In Quality & Taste Guardrails

- **Draft-07 Schema Validation ([`schemas/spec-schemas.json`](schemas/spec-schemas.json)):** Catches malformed specs + literal `undefined`/`NaN` traps and emits actionable `fix_hints[]`.
- **DOM Runtime Guards ([`scripts/forge.py`](scripts/forge.py)):** Checks live rendered bounding boxes in headless Chrome before screenshotting — blocks overlaps, card-over-dot covers, text clipping, and out-of-bounds elements.
- **Billboard Minimalism & Copy Linter ([`scripts/collect_data.py`](scripts/collect_data.py)):** Enforces per-mode word budgets, blocks trailing periods on headings, strips enterprise jargon, and hides source math inside `spec.provenance`.
- **Automated Pixel, Audio & Freshness QC ([`scripts/qc.py`](scripts/qc.py)):** Verifies resolution, blank-frame variance, outer-edge bleed, video/audio levels, dataset age, and optional VLM visual review (`--vision-qc`).

---

## Attribution & License

Built by Konrad ([TubeAPI.io](https://tubeapi.io) · [Avatarity.dev](https://avatarity.dev)). Licensed under **Apache 2.0** (code) + **CC BY 4.0** (visual templates & frameworks) — see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).

- Fork it, customize it with your own brand theme, wire it into your agents, and ship infographics — totally fine.
- **Credit `Konrad / TubeAPI.io / Avatarity.dev`** when using or redistributing the templates or framework.
- If it saves you hours in Figma: **[Buy Me GPU Credits via GitHub Sponsors](https://github.com/sponsors/konradschrein-star)**.
