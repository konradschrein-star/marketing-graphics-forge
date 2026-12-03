# Marketing Graphics Forge (v4.0 — Tasteful Autonomous Production)

[![License: Apache-2.0 + CC BY 4.0](https://img.shields.io/badge/License-Apache--2.0%20%2B%20CC%20BY%204.0-4F6782.svg)](LICENSE)
[![Sponsor / Donate](https://img.shields.io/badge/Donate-Buy%20Me%20GPU%20Credits-22303F.svg?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/konradschrein-star)
[![Built by Avatarity](https://img.shields.io/badge/Built%20by-Avatarity.dev-EEF2F6.svg?labelColor=22303F)](https://avatarity.dev)
[![TubeAPI.io](https://img.shields.io/badge/Also-TubeAPI.io-F4F4F5.svg?labelColor=4F6782)](https://tubeapi.io)

> **Built for tasteful autonomous agent swarms — not fragile Figma babysitting or walls of academic text.**
> Gives agents an **Engine Taste Catalog (`recommend_engine`)** so they choose the right visual shape instead of defaulting to boring bar/line charts, enforces strict JSON Schemas & a **Billboard Minimalism Gate** (tight word budgets, zero trailing heading periods, zero duplicate coordinates), renders **15 static 2K/4K visual engines** (including **Sankey flows**, **Treemap bentos**, **Scale bubbles**, **Before/After dumbbells**, **Bump rank races**, **Leak funnels**, and **3D towers**) + **optional multi-slide Carousels** + **6 live animated explainers (`16:9` & `9:16` Shorts/Reels/TikTok)** across **5 brand Theme Packs**, auto-forges live OpenRouter price-drop & new-release graphics (`watch_prices.py --auto-forge`), enforces hard DOM & pixel/audio/freshness/VLM QC (`qc.py`), and exposes all 10 tools via a **zero-dependency stdio MCP server** (`mcp_server/server.py`).

Built by Konrad ([Avatarity.dev](https://avatarity.dev) · [TubeAPI.io](https://tubeapi.io)) — packaged as both a drop-in AI agent skill (`SKILL.md`) and a standalone MCP server.

---

## Support / Donate

If this repo just saved you 4 hours in Figma or powered your autonomous growth swarm:

- **[Donate via GitHub Sponsors](https://github.com/sponsors/konradschrein-star)** *(funds real coffee & Veo renders, not a Lamborghini)*
- Or try **[Avatarity.dev](https://avatarity.dev)** (flat-rate Veo 3.1 + Nano Banana API from $30/mo) or **[TubeAPI.io](https://tubeapi.io)**.

---

## Attribution Required (Read Before Yoinking)

Licensed under **Apache 2.0** (code) + **CC BY 4.0** (visual templates & frameworks) — see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).

- Fork it, wire it into your agent swarm, rank LLMs, rank SaaS pricing, print impressions — totally fine.
- **You MUST credit `Konrad / TubeAPI.io / Avatarity.dev`** when using or redistributing it.

---

## Architecture: 4 Autonomous Swarm Pillars

### Pillar 1 — Stability & Self-Healing Validation
- **[`schemas/spec-schemas.json`](schemas/spec-schemas.json)** + **[`scripts/validate_spec.py`](scripts/validate_spec.py)** — Strict Draft-07 JSON Schema validation for every mode + literal `undefined`/`NaN` trap detection + structured `fix_hints[]` so agents self-heal in 1 turn.
- **DOM Runtime Guards inside [`scripts/forge.py`](scripts/forge.py)** — Automatically checks rendered DOM before screenshotting for overlaps, card-over-dot covers, visible `undefined`/`NaN`/`[object Object]`, text clipping, and out-of-bounds elements.
- **Billboard Minimalism & Anti-Wall-of-Text Gate ([`scripts/collect_data.py`](scripts/collect_data.py) + [`references/copywriting-rules.md`](references/copywriting-rules.md))** — Enforces strict per-mode visible word-count caps (`towers <= 35`, `snowball <= 40`, `matrix <= 50`, `budget <= 55`, `tier/quadrant <= 65`), flags duplicate axis/card numbers, and collapses empty subtitles/pills/dates/footnotes automatically so every graphic reads like a 0.5-second viral billboard.
- **Offline Local Asset Bundling ([`scripts/sync_local_assets.py`](scripts/sync_local_assets.py))** — Serves local WOFF2 fonts & Three.js from `vendor/` so headless Chrome renders in ~3.5s/chart with zero CDN flakiness.

### Pillar 2 — Zero-Human Autonomous QC Gate
- **[`scripts/qc.py`](scripts/qc.py)** — Runs hard automated checks on both PNGs (`qc.py image`) and MP4s (`qc.py video`):
  - High-DPI resolution, blank/flat-frame luminance variance, outer-edge bleed ratio.
  - `ffprobe` codec/fps/duration check + `ffmpeg volumedetect` silence & digital clipping check + 5-keyframe audit.
  - Spec schema + normie-jargon + dataset freshness (`--max-age-days`) verification.
  - Optional multimodal VLM visual critic (`--vision-qc` via `google-genai`).

### Pillar 3 — Multi-Brand Styles, `9:16` Vertical Shorts & 22 Visual Engines
- **Agent Taste Catalog ([`catalog/engines.json`](catalog/engines.json) + [`references/agent-taste-playbook.md`](references/agent-taste-playbook.md))** — Guides autonomous agents to pick the most engaging visual representation (`sankey`, `treemap`, `bubbles`, `dumbbell`, `bump`, `funnel`, `towers`, `matrix`, `snowball`, `quadrant`, `tier`, `budget`, `carousel`) and rotate visual shapes across campaigns.
- **5 Composable Brand Theme Packs ([`themes/`](themes/))** — `--theme avatarity-light | avatarity-dark | tubeapi | editorial-print | swiss-mono` (styles CSS variables, logo SVG, watermark, AND Three.js WebGL lighting/floor/monolith materials!).
- **15 Static Engines + Optional Multi-Slide `carousel` (`forge.py`)**:
  - New in v4.0: `sankey` (money/credit flow), `treemap` (squarified area bento), `bubbles` (planet-scale `row`/`nested` circles), `dumbbell` (before/after gap), `bump` (woven rank race), `funnel` (tapered attrition), `carousel` (matched `4:5` / `16:10` / `1:1` swipe deck embedding live charts).
  - Core & Archive: `towers` (4K beveled 3D), `matrix` (unit square grid), `snowball` (12-month divergence), `quadrant` (2x2 map), `tier` (`S/A/B/RIP`), `budget`, `receipt`, `2d`, `3d`.
- **6 Live Animated Explainers (`build_explainer.py`)** supporting BOTH **`16:9` (`1920×1080`)** AND **`9:16` (`1080×1920` Shorts/Reels/TikTok)** + `--theme`:
  - `sankey`, `treemap`, `towers`, `snowball`, `quadrant`, `cube`.

### Pillar 4 — Swarm Campaign Orchestrator, Price-Drop Auto-Forge & 10-Tool MCP Server
- **[`scripts/watch_prices.py`](scripts/watch_prices.py)** — Monitors live OpenRouter API pricing for price drops/hikes & new model releases; pass `--auto-forge --out-dir out/updates` to automatically generate, validate, lint, render, and QC minimalist announcement PNGs.
- **[`scripts/run_campaign.py`](scripts/run_campaign.py)** — Executes a single `campaign.json` brief ([example](campaigns/avatarity-swarm-example.json)) end-to-end → outputs verified `manifest.json` + `aiosDistributionItems[]`.
- **[`mcp_server/server.py`](mcp_server/server.py)** — Zero-dependency stdio JSON-RPC 2.0 MCP server exposing 10 native tools (`recommend_engine`, `list_engines_and_themes`, `collect_live_llms`, `watch_price_diffs`, `validate_and_lint_spec`, `render_graphic`, `render_carousel`, `render_explainer`, `qc_asset`, `run_campaign`). Drop [`mcp_server/mcp-config.example.json`](mcp_server/mcp-config.example.json) straight into Claude Code, Antigravity, Cursor, or AI OS.

---

## Quickstart

```bash
pip install -r requirements.txt
npm install
python scripts/sync_local_assets.py   # optional: bundle local offline WOFF2 fonts

# 1. Watch live OpenRouter price changes & validate specs
python scripts/watch_prices.py
python scripts/validate_spec.py --spec specs/ --strict

# 2. Render static graphics in any brand theme
python scripts/forge.py towers   --spec specs/what-30-buys-3d-towers.json     --out out/towers-dark.png --scale 2.4 --theme avatarity-dark
python scripts/forge.py quadrant --spec specs/llm-hype-vs-value-quadrant.json --out out/quadrant.png    --scale 2   --theme editorial-print

# 3. Render 16:9 X or 9:16 Vertical Shorts live explainers
python scripts/build_explainer.py --engine towers   --aspect 9:16 --theme avatarity-dark --spec specs/what-30-buys-3d-towers.json --project-dir out/shorts   --render --out-mp4 out/shorts.mp4
python scripts/build_explainer.py --engine snowball --aspect 16:9                        --spec specs/12-month-bill-snowball.json --project-dir out/snowball --render --out-mp4 out/snowball.mp4

# 4. Run full autonomous swarm campaign + QC gate
python scripts/run_campaign.py --brief campaigns/avatarity-swarm-example.json --out-dir out/campaign --strict
```
