---
name: marketing-graphics-forge
description: Autonomous swarm-grade engine for fact-checked, normie-friendly viral graphics and live animated explainers (16:9 & 9:16 Shorts/Reels) — with strict JSON Schemas, DOM runtime guards, autonomous pixel/audio/freshness/VLM QC, composable multi-brand Theme Packs, live OpenRouter price-diff watching, campaign orchestration, and a zero-dependency stdio MCP server.
---

# Marketing Graphics Forge (v3.1 — Autonomous Swarm + Billboard Minimalism)

Deterministic, self-verifying data-collection, rendering, and autonomous QC pipeline for turning live public APIs, rate cards, and benchmarks into crisp 2K/4K PNGs and live animated 16:9 & 9:16 explainer videos safe for unsupervised agent swarms.

## Engines (9 Static + 4 Live Animated Explainers)

Pick the format normal readers grasp in **0.5 seconds**:

1. **Unit Counting Matrix (`matrix`)** — Physical grid where 1 square = 1 real unit (`0.4` vs **33 Slate Blue squares** + 5,000-dot stipple). [`templates/unit-matrix.html`](templates/unit-matrix.html)
2. **2×2 Editorial Quadrant (`quadrant`)** — Clean 4-zone matrix with witty corner stamps, optional log-scale X, and deterministic zero-overlap repulsion solver. [`templates/quadrant-2x2.html`](templates/quadrant-2x2.html)
3. **12-Month Cost Snowball (`snowball`)** — Cumulative 12-month cost divergence with shaded savings callout and auto-stacked right tags. [`templates/snowball-curve.html`](templates/snowball-curve.html)
4. **What $X Buys You (`budget`)** — Proportional horizontal bars with everyday human translations. [`templates/what-budget-buys.html`](templates/what-budget-buys.html)
5. **Editorial Tier Board (`tier`)** — Anti-slop `S / A / B / RIP` board with short verdicts. [`templates/tier-board.html`](templates/tier-board.html)
6. **4K Beveled 3D Architectural Towers (`towers`)** — Isometric Three.js chamfered `ExtrudeGeometry` pillars with recessed plinths & studio shadows. [`templates/3d-towers.html`](templates/3d-towers.html)
7. **Use-Case Cost Receipts (`receipt`)** — 3 real generated outputs + exact plain-English receipts vs. metered APIs. [`templates/use-case-receipt.html`](templates/use-case-receipt.html)
8. **2D Editorial Benchmark (`2d`)** — Log-scale X-axis vs. plain-English Y-axis bands. [`templates/editorial-2d-benchmark.html`](templates/editorial-2d-benchmark.html)
9. **True Isometric 3D XYZ Cube (`3d`)** — Three.js 3-wall cube (`X × Z` floor + `Y` height + zero-overlap solver). [`templates/isometric-3d-cube.html`](templates/isometric-3d-cube.html)
10. **4 Live Animated Editorial Explainers (`build_explainer.py`)** — Data-driven HyperFrames engines supporting **`--aspect 16:9` (1920×1080)** AND **`--aspect 9:16` (1080×1920 Shorts/Reels/TikTok)** + **`--theme`**:
    - `--engine towers` → [`templates/explainer-3d-towers.html`](templates/explainer-3d-towers.html) (live native WebGL beveled pillars + rolling counters)
    - `--engine snowball` → [`templates/explainer-snowball.html`](templates/explainer-snowball.html) (live curve drawing + unfolding savings gap)
    - `--engine quadrant` → [`templates/explainer-quadrant.html`](templates/explainer-quadrant.html) (zone-by-zone zero-overlap drops)
    - `--engine cube` → [`templates/explainer-3d-cube.html`](templates/explainer-3d-cube.html) (live native WebGL 3D XYZ cube)

## Composable Multi-Brand Theme Packs (`themes/`)
Pass `--theme <name|path>` to `forge.py`, `build_explainer.py`, or `run_campaign.py`:
- `avatarity-light` (default Light Look B, `#FFFFFF` + Slate Blue)
- `avatarity-dark` (Architectural Dark Zinc `#09090B` + brushed Slate Blue 3D monoliths)
- `tubeapi` (TubeAPI.io gallery white + restrained crimson play mark)
- `editorial-print` (Financial Times / Economist warm archival paper `#FAF7F2` + deep navy)
- `swiss-mono` (Stark `#FFFFFF` + `#000000` + Signal Orange)

## Autonomous Swarm Procedure

### 1. Collect Live Data & Watch Price Diffs
```bash
python scripts/collect_data.py collect-llms --out data/openrouter-models-live.json --budget 10
python scripts/watch_prices.py --min-pct-change 5
```

### 2. Pre-Flight Schema Validation & Billboard Minimalism Linter (Self-Healing `fix_hints[]`)
```bash
python scripts/validate_spec.py --spec specs/your-spec.json --strict
python scripts/collect_data.py lint --specs specs/your-spec.json --strict
```
Enforces both **Plain-English Normie Copy** and the **Anti-Wall-of-Text Billboard Gate** (see [`references/copywriting-rules.md`](references/copywriting-rules.md)):
- Hard visible word-count caps (`towers <= 35`, `snowball <= 40`, `matrix <= 50`, `budget <= 55`, `tier <= 65`, `quadrant <= 65`).
- Blocks duplicate axis/card coordinate repetition (`Score X · $Y/1M` on quadrants), bloated subtitles (>12 words), bloated footnotes (>16 words), and wordy explainer captions (>16 words).
- Templates auto-collapse empty optional chrome (`subtitle`, `calloutPill`, `pill`, `date`, `footnote`, `planNote`, `subTag`, `verdict`, `meta`) and support `hideTicks: true`, `hideChips: true`, `sparseMonths: true`, and `numberTiles: false`. Store full citations & math inside `spec.provenance` (invisible JSON metadata) or the X reply instead of cramming 11px text onto the graphic.
- Any failure returns structured JSON `fix_hints[]` so worker agents repair bad keys, `undefined` literals, jargon, or clutter automatically.

### 3. Render with DOM Runtime Guards & Autonomous QC
`forge.py` automatically validates schemas, serves local offline fonts + Three.js (`vendor/`), and fails (`exit 2`) on overlaps, dot covers, `undefined`/`NaN` DOM text, clipping, or out-of-bounds elements:
```bash
python scripts/forge.py towers --spec specs/what-30-buys-3d-towers.json --out out/towers-dark.png --scale 2.4 --theme avatarity-dark
python scripts/qc.py image --path out/towers-dark.png --spec specs/what-30-buys-3d-towers.json --dataset data/ai-video-pricing-dec-2026.json --strict

python scripts/build_explainer.py --engine towers --aspect 9:16 --theme avatarity-dark \
  --spec specs/what-30-buys-3d-towers.json --project-dir out/shorts --render --out-mp4 out/shorts.mp4
python scripts/qc.py video --path out/shorts.mp4 --spec specs/what-30-buys-3d-towers.json --strict
```
Pass `--vision-qc` to `qc.py` (with `GEMINI_API_KEY` set) for an automated multimodal VLM quality rubric score.

### 4. Single-Brief Autonomous Campaign Execution & MCP Server
- **Campaign Orchestrator:** `python scripts/run_campaign.py --brief campaigns/avatarity-swarm-example.json --out-dir out/campaign --strict` → emits verified `manifest.json` + `aiosDistributionItems[]` ready for AI OS `distribution_batch`.
- **Zero-Dependency MCP Server:** `python mcp_server/server.py` (see [`mcp_server/mcp-config.example.json`](mcp_server/mcp-config.example.json)) exposes `list_engines_and_themes`, `collect_live_llms`, `watch_price_diffs`, `validate_and_lint_spec`, `render_graphic`, `render_explainer`, `qc_asset`, and `run_campaign` directly over stdio JSON-RPC 2.0.
