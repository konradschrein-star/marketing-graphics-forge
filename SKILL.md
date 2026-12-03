---
name: marketing-graphics-forge
description: Autonomous swarm-grade engine for tasteful, billboard-minimalist viral marketing graphics (15 static engines + optional multi-slide carousels) and 6 live animated explainers (16:9 & 9:16 Shorts/Reels) — with an agent Engine Taste Catalog (`recommend_engine`), strict JSON Schemas, anti-wall-of-text & no-heading-period linting, DOM runtime guards, autonomous pixel/audio/freshness/VLM QC, composable brand Theme Packs, price-drop & release auto-forging, and a zero-dependency stdio MCP server.
---

# Marketing Graphics Forge (v4.0 — Tasteful Autonomous Production)

Deterministic, self-verifying data-collection, rendering, and autonomous QC pipeline for turning live public APIs, rate cards, and benchmarks into crisp 2K/4K PNGs, matched carousels, and live animated `16:9` & `9:16` explainer videos safe for unsupervised agent swarms.

> **Read First Before Designing:** Consult [`references/agent-taste-playbook.md`](references/agent-taste-playbook.md) and [`catalog/engines.json`](catalog/engines.json) (or call MCP tool `recommend_engine`) so you pick the right visual representation instead of defaulting to boring bar/line charts.

## Visual Engine Decision Table (15 Static + Carousel + 6 Live Animated)

| Story Shape | Static Engine | Animated (`16:9` / `9:16`) | Word Cap | Template |
|---|---|---|---|---|
| Where money or credits leak / go | **`sankey`** | `--engine sankey` | <= 45 | [`templates/sankey-flow.html`](templates/sankey-flow.html) |
| One giant winner swallows tiny rivals | **`treemap`** | `--engine treemap` | <= 35 | [`templates/treemap-bento.html`](templates/treemap-bento.html) |
| Planet-scale size contrast (`Area = Value`) | **`bubbles`** (`row` / `nested`) | — | <= 30 | [`templates/scale-bubbles.html`](templates/scale-bubbles.html) |
| Before vs After / Advertised vs Reality / Price Drop | **`dumbbell`** | — | <= 45 | [`templates/dumbbell-gap.html`](templates/dumbbell-gap.html) |
| Rank race / who overtook whom over time | **`bump`** | — | <= 45 | [`templates/bump-rank.html`](templates/bump-rank.html) |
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
Pass `--theme <name|path>` to `forge.py`, `build_explainer.py`, `watch_prices.py`, or `run_campaign.py`:
- `avatarity-light` (default Light Look B, `#FFFFFF` + Slate Blue)
- `avatarity-dark` (Architectural Dark Zinc `#09090B` + brushed Slate Blue monoliths)
- `tubeapi` (TubeAPI.io gallery white + restrained crimson play mark)
- `editorial-print` (Warm archival paper `#FAF7F2` + deep navy)
- `swiss-mono` (Stark `#FFFFFF` + `#000000` + Signal Orange)

## Autonomous Swarm Workflow

### 1. Pick Visual Form & Pull Live Data (or Auto-Forge Price Updates)
```bash
# Live OpenRouter pricing + normie translation
python scripts/collect_data.py collect-llms --out data/openrouter-models-live.json --budget 10

# Watch for price drops / new model releases & auto-forge QC-checked PNG announcements
python scripts/watch_prices.py --min-pct-change 5 --auto-forge --out-dir out/price-updates --theme avatarity-light
```

### 2. Validate Schema & Billboard Minimalism Gate (Self-Healing `fix_hints[]`)
```bash
python scripts/validate_spec.py --spec specs/your-spec.json --strict
python scripts/collect_data.py lint --specs specs/your-spec.json --strict
```
Hard-enforces [`references/copywriting-rules.md`](references/copywriting-rules.md):
- Per-mode visible word-count caps (`30–65` words max).
- Zero trailing periods on headings, chapter titles, or end-card headlines (`heading_trailing_period`).
- Blocks duplicate coordinate printing on quadrants (`Score X · $Y/1M`), bloated subtitles (>12 words), bloated footnotes (>16 words), and enterprise jargon.
- Templates auto-collapse empty optional chrome (`subtitle`, `pill`, `date`, `footnote`, `planNote`, `verdict`, `meta`). Store source URLs and math inside `spec.provenance`.

### 3. Render Static Graphics, Optional Carousels, or Live Animated Explainers + Strict QC
```bash
# Any of the 15 static engines
python scripts/forge.py sankey   --spec specs/where-100-goes-sankey.json    --out out/sankey.png   --scale 2 --theme avatarity-light
python scripts/forge.py treemap  --spec specs/what-30-buys-treemap.json     --out out/treemap.png  --scale 2 --theme avatarity-dark
python scripts/forge.py dumbbell --spec specs/advertised-vs-usable-gap.json --out out/dumbbell.png --scale 2

# Optional 4-slide swipe carousel (auto-renders & embeds chart slides!)
python scripts/forge.py carousel --spec specs/avatarity-carousel-example.json --out-dir out/carousel --theme avatarity-light

# Live 16:9 or 9:16 animated explainers (6 engines: towers, snowball, quadrant, sankey, treemap, cube)
python scripts/build_explainer.py --engine sankey  --aspect 16:9 --spec specs/where-100-goes-sankey.json --project-dir out/sankey-vid  --render --out-mp4 out/sankey.mp4
python scripts/build_explainer.py --engine treemap --aspect 16:9 --spec specs/what-30-buys-treemap.json  --project-dir out/treemap-vid --render --out-mp4 out/treemap.mp4

# Autonomous QC gate (pass --vision-qc for optional VLM critic)
python scripts/qc.py image --path out/sankey.png --spec specs/where-100-goes-sankey.json --strict
python scripts/qc.py video --path out/sankey.mp4 --spec specs/where-100-goes-sankey.json --strict
```

### 4. Zero-Dependency MCP Server (`mcp_server/server.py`)
Run `python mcp_server/server.py` (see [`mcp_server/mcp-config.example.json`](mcp_server/mcp-config.example.json)) to expose 10 tools over stdio JSON-RPC 2.0: `recommend_engine`, `list_engines_and_themes`, `collect_live_llms`, `watch_price_diffs`, `validate_and_lint_spec`, `render_graphic`, `render_carousel`, `render_explainer`, `qc_asset`, and `run_campaign`.
