---
name: marketing-graphics-forge
description: Autonomous swarm-grade engine for tasteful, billboard-minimalist viral infographics & marketing graphics (18 static engines including editorial tutorial cheatsheets + optional multi-slide carousels) and 7 live animated explainers (16:9 & 9:16 Shorts/Reels) — with an agent Engine Taste Catalog (`recommend_engine`), one-shot `agent_forge.py` / `auto_produce`, strict JSON Schemas, anti-wall-of-text & no-heading-period linting, DOM runtime guards, autonomous pixel/audio/freshness/VLM QC, campaign diversity auditing, composable brand Theme Packs, price-drop & release auto-forging, and a 12-tool zero-dependency stdio MCP server.
---

# Marketing Graphics Forge (v4.3 — Infographics & Autonomous Production)

Deterministic, self-verifying data-collection, rendering, and autonomous QC pipeline for turning raw workflows, public APIs, rate cards, and benchmarks into crisp 2K/4K infographics, editorial tutorial cheatsheets, matched carousels, and live animated `16:9` & `9:16` explainer videos.

> **Read First Before Designing:** Consult [`docs/INFOGRAPHICS-GUIDE.md`](docs/INFOGRAPHICS-GUIDE.md), [`references/agent-taste-playbook.md`](references/agent-taste-playbook.md), and [`catalog/engines.json`](catalog/engines.json) (or run `python scripts/agent_forge.py recommend --goal "..."`) so you pick the right visual representation instead of defaulting to boring bar/line charts.

## Visual Engine Decision Table (18 Static + Carousel + 7 Live Animated)

| Story Shape | Static Engine | Animated (`16:9` / `9:16`) | Word Cap | Template |
|---|---|---|---|---|
| High-bookmark vertical step-by-step workflow / tutorial | **`tutorial`** | — | <= 280 | [`templates/tutorial-cheatsheet.html`](templates/tutorial-cheatsheet.html) |
| Where money or credits leak / go | **`sankey`** | `--engine sankey` | <= 45 | [`templates/sankey-flow.html`](templates/sankey-flow.html) |
| One giant winner swallows tiny rivals | **`treemap`** | `--engine treemap` | <= 35 | [`templates/treemap-bento.html`](templates/treemap-bento.html) |
| Planet-scale or nested circle size contrast | **`bubbles`** (`row` / `nested`) | — | <= 30 | [`templates/scale-bubbles.html`](templates/scale-bubbles.html) |
| Before vs After / Advertised vs Reality / Price Drop | **`dumbbell`** | — | <= 45 | [`templates/dumbbell-gap.html`](templates/dumbbell-gap.html) |
| Hidden fees / add-ons stacking to real total | **`waterfall`** | — | <= 40 | [`templates/waterfall-bridge.html`](templates/waterfall-bridge.html) |
| Two-period shift (`2024 vs 2026`) across tools | **`slope`** | — | <= 45 | [`templates/slope-shift.html`](templates/slope-shift.html) |
| Rank race / who overtook whom over time | **`bump`** | `--engine bump` | <= 45 | [`templates/bump-rank.html`](templates/bump-rank.html) |
| Step-by-step credit burn / shrinkage | **`funnel`** | — | <= 35 | [`templates/leak-funnel.html`](templates/leak-funnel.html) |
| Iconic 3D architectural monolith contrast | **`towers`** | `--engine towers` | <= 35 | [`templates/3d-towers.html`](templates/3d-towers.html) |
| Counting physical units (`1 square = 1 video`) | **`matrix`** | — | <= 50 | [`templates/unit-matrix.html`](templates/unit-matrix.html) |
| Small monthly bill compounding over 12 months | **`snowball`** | `--engine snowball` | <= 40 | [`templates/snowball-curve.html`](templates/snowball-curve.html) |
| 2-axis Price vs Quality map (`hideTicks: true`) | **`quadrant`** | `--engine quadrant` | <= 65 | [`templates/quadrant-2x2.html`](templates/quadrant-2x2.html) |
| Opinion / debate ranking (`S / A / B / RIP`) | **`tier`** | — | <= 65 | [`templates/tier-board.html`](templates/tier-board.html) |
| Simple 2-column horizontal bar comparison | **`budget`** | — | <= 55 | [`templates/what-budget-buys.html`](templates/what-budget-buys.html) |
| Multi-slide swipe deck (`4:5`, `16:10`, `1:1`) | **`carousel`** (optional) | — | <= 60 | [`templates/carousel-slide.html`](templates/carousel-slide.html) |
| Legacy / Archive Engines | `receipt`, `2d`, `3d` | `--engine cube` | — | `templates/` |

## Composable Multi-Brand Theme Packs (`themes/`)
Pass `--theme <name|path>` to `agent_forge.py`, `forge.py`, `build_explainer.py`, `watch_prices.py`, or `run_campaign.py`:
- `minimal-neutral` (clean brand-agnostic starter — copy to customize your own colors & watermark)
- `avatarity-light` (default Light Look B, `#FFFFFF` + Slate Blue)
- `avatarity-dark` (Architectural Dark Zinc `#09090B` + brushed Slate Blue monoliths)
- `tubeapi-slate` (TubeAPI Look B `#FCFCFC` gallery ground + Slate Blue)
- `tubeapi` (TubeAPI.io gallery white + restrained crimson play mark)
- `editorial-print` (Warm archival paper `#FAF7F2` + deep navy)
- `swiss-mono` (Stark `#FFFFFF` + `#000000` + Signal Orange)

## Autonomous Swarm Workflow

### 1. Unified Agent CLI (`scripts/agent_forge.py`) — Fastest Path
```bash
# Verify local runtime, offline fonts, Three.js, ffmpeg, and catalog
python scripts/agent_forge.py doctor

# Get top 2 visual engine picks + minimal JSON skeleton for a story
python scripts/agent_forge.py recommend --goal "expose hidden fees on a $35 plan" --items 4

# One-shot validate -> auto-trim -> lint -> render -> strict QC (static, carousel, or animated!)
python scripts/agent_forge.py produce --spec specs/sleep-video-workflow-tutorial.json --out out/tutorial.png --auto-trim --strict
python scripts/agent_forge.py produce --spec specs/real-cost-waterfall.json --out out/waterfall.png --theme minimal-neutral --auto-trim --strict
python scripts/agent_forge.py produce --spec specs/ai-video-rank-race-bump.json --out out/bump.png --animate --out-mp4 out/bump.mp4 --strict
```

### 2. Live Price Drops & Release Auto-Forge (`scripts/watch_prices.py`)
```bash
# Live OpenRouter pricing + normie translation
python scripts/collect_data.py collect-llms --out data/openrouter-models-live.json --budget 10

# Watch for price drops / new model releases & auto-forge QC-checked PNG announcements
python scripts/watch_prices.py --min-pct-change 5 --auto-forge --out-dir out/price-updates --theme minimal-neutral
```

### 3. Direct Rendering, Campaigns & Regression Tests
```bash
# Any of the 18 static engines or optional multi-slide carousel
python scripts/forge.py tutorial  --spec specs/sleep-video-workflow-tutorial.json --out out/tutorial.png --scale 2
python scripts/forge.py waterfall --spec specs/real-cost-waterfall.json --out out/waterfall.png --scale 2
python scripts/forge.py slope     --spec specs/ai-video-cost-slope.json --out out/slope-dark.png --scale 2 --theme avatarity-dark
python scripts/forge.py carousel  --spec specs/avatarity-carousel-example.json --out-dir out/carousel

# Live 16:9 or 9:16 animated explainers (7 engines: towers, snowball, quadrant, sankey, treemap, bump, cube)
python scripts/build_explainer.py --engine bump --aspect 16:9 --spec specs/ai-video-rank-race-bump.json --project-dir out/bump-vid --render --out-mp4 out/bump.mp4

# Multi-asset campaign with carousel jobs, diversity taste audit & strict QC
python scripts/run_campaign.py --brief campaigns/avatarity-swarm-example.json --out-dir out/campaign --strict

# Zero-network regression suite (schemas, minimalism lint, auto-trim, recommender, doctor, MCP server)
python scripts/test_forge.py
```

### 4. Zero-Dependency MCP Server (`mcp_server/server.py`)
Run `python mcp_server/server.py` (see [`mcp_server/mcp-config.example.json`](mcp_server/mcp-config.example.json)) to expose **12 tools** over stdio JSON-RPC 2.0: `doctor`, `recommend_engine`, `list_engines_and_themes`, `collect_live_llms`, `watch_price_diffs`, `validate_and_lint_spec`, `auto_produce`, `render_graphic`, `render_carousel`, `render_explainer`, `qc_asset`, and `run_campaign`.
