---
name: marketing-graphics-forge
description: Build fact-checked, normie-friendly viral graphics and live Three.js 3D animated explainers for X/Twitter and articles — including Unit Counting Matrices, 2x2 Quadrants, 12-Month Cost Snowball Curves, "What $X Buys You" proportional bars, editorial Tier Boards, 4K beveled Three.js 3D towers, 4K isometric 3D XYZ cubes, 2D editorial benchmarks, and data-driven live Three.js 3D animated explainers with zero overlaps and automated jargon linting.
---

# Marketing Graphics Forge

Deterministic data-collection and visualization pipeline for turning verified live APIs (like OpenRouter), published rate cards, and public benchmarks into crisp, normie-readable 2K/4K PNGs and live Three.js animated explainer videos.

## Branches (Pick by Story, Not Habit)

Don't force every dataset into a scientific scatter plot! Pick the format normal readers grasp in **0.5 seconds**:

1. **Unit Counting Matrix (`matrix`)** — Physical counting grid where 1 square = 1 real-world unit (`0.4` vs `1.7` vs **33 full Slate Blue squares** + 5,000-dot bonus stipple). Instant visual gut-punch. Use [`templates/unit-matrix.html`](templates/unit-matrix.html).
2. **2×2 Editorial Quadrant (`quadrant`)** — Clean architectural 4-zone matrix with witty normie corner stamps (`"Smart & Great Value"`, `"Paying Too Much"`) + log-scale X option + automatic zero-overlap repulsion solver. Use [`templates/quadrant-2x2.html`](templates/quadrant-2x2.html).
3. **12-Month Cost Snowball (`snowball`)** — Smooth SVG 12-month cumulative cost divergence showing daily bills skyrocketing vs. flat pricing, with shaded savings callout and auto-stacked right tags. Use [`templates/snowball-curve.html`](templates/snowball-curve.html).
4. **What $X Buys You (`budget`)** — Proportional horizontal scale with plain-English real-world translations (`"33 full YouTube videos"`, `"500 books"`). Zero log-axis confusion. Use [`templates/what-budget-buys.html`](templates/what-budget-buys.html).
5. **Editorial Tier Board (`tier`)** — Clean anti-slop `S / A / B / RIP` ranking board with short 3–6 word spicy verdicts. Use [`templates/tier-board.html`](templates/tier-board.html).
6. **4K Beveled 3D Architectural Towers (`towers`)** — True isometric Three.js chamfered `ExtrudeGeometry` pillars rising from a crisp `#FFFFFF` studio floor with recessed plinths, specular bevel rim highlights, and dynamic shadows (`3840 × 2400`). Use [`templates/3d-towers.html`](templates/3d-towers.html).
7. **Use-Case Cost Receipts (`receipt`)** — 3 real generated outputs + exact plain-English receipts vs. metered APIs. Use [`templates/use-case-receipt.html`](templates/use-case-receipt.html).
8. **2D Editorial Benchmark (`2d`)** — Log-scale X-axis vs. plain-English Y-axis bands when comparing 10+ tools on one canvas. Use [`templates/editorial-2d-benchmark.html`](templates/editorial-2d-benchmark.html).
9. **True Isometric 3D XYZ Graph (`3d`)** — Three.js 3-wall cube (`X × Z` floor + `Y` height with Green ↑ Safe → Red ↓ Risky colorbar + zero-overlap label solver) for 30–60 items with 3 competing variables. Use [`templates/isometric-3d-cube.html`](templates/isometric-3d-cube.html).
10. **Data-Driven Live Three.js 3D Animated Explainers (`build_explainer.py`)** — Two live native 1920×1080 WebGL HyperFrames engines (`--engine towers` → [`templates/explainer-3d-towers.html`](templates/explainer-3d-towers.html) and `--engine cube` → [`templates/explainer-3d-cube.html`](templates/explainer-3d-cube.html)) + [`scripts/make_editorial_sfx.py`](scripts/make_editorial_sfx.py). **NEVER zoom a flat raster PNG (pixelated) and NEVER add loud EDM.** Frame `0.00s` = full static graphic; retracts cleanly; extrudes/builds chapter-by-chapter with rolling `tabular-nums` counters, live 3D camera choreography, big black 3D editorial interpretation, soft tactile marimba/glide SFX, and an understated pure-white value-first end plug.

## Procedure

### 1. Collect & Fact-Check Real Data
Read [`references/data-collection-playbook.md`](references/data-collection-playbook.md) and [`references/data-verification-protocol.md`](references/data-verification-protocol.md):
- Pull live LLM API pricing directly from OpenRouter: `python scripts/collect_data.py collect-llms --out data/openrouter-models-live.json --budget 10`
- Or fetch any public JSON/CSV endpoint with provenance timestamps: `python scripts/collect_data.py fetch --url ... --out data/raw.json`
- Translate raw nerdy rates (`$/sec`, `$/1M tokens`) into everyday units (`full YouTube videos`, `300-page books`, `12-month bills`) via `python scripts/collect_data.py derive`.

### 2. Pass the Normie Copy & Jargon Linter
Read [`references/copywriting-rules.md`](references/copywriting-rules.md), then run:

```bash
python scripts/collect_data.py lint --specs specs/your-spec.json --strict
```

Kill overly scientific or corporate words (`workload`, `pipeline`, `infrastructure`, `telemetry`, `orchestration`, `serverless`, `credit router`, `capabilities`, `throughput`, `amortized`). Keep subtitles under 16 words.

### 3. Apply Brand System
Read [`references/brand-tokens.md`](references/brand-tokens.md). Use **Light Look (B)** (`#FFFFFF` canvas, plain neutral grey base `#F4F4F5` / `#0A0A0B` / `#6C6C72`, **Slate Blue** `#22303F` / `#4F6782` / `#7A94B0` / `#EEF2F6` / `#C3D0DE` for featured brand accents, `Inter` + `Geist Mono`, zero neon/glow/purple).

### 4. Render Static Graphics & Live Three.js Explainers
```bash
# Static 2K / 4K PNGs (fails loudly if overlaps > 0 or covers > 0)
python scripts/forge.py matrix   --spec specs/30-dollars-video-matrix.json      --out out/matrix.png   --scale 2
python scripts/forge.py snowball --spec specs/12-month-bill-snowball.json       --out out/snowball.png --scale 2
python scripts/forge.py quadrant --spec specs/llm-hype-vs-value-quadrant.json   --out out/quadrant.png --scale 2
python scripts/forge.py budget   --spec specs/llm-what-10-buys.json             --out out/budget.png   --scale 2
python scripts/forge.py tier     --spec specs/youtube-niches-tier-board.json    --out out/tier.png     --scale 2
python scripts/forge.py towers   --spec specs/what-30-buys-3d-towers.json       --out out/towers.png   --scale 2.4
python scripts/forge.py 3d       --spec specs/faceless-niches-3d.json           --out out/cube-4k.png  --scale 2.4

# Live 1920x1080 Three.js Animated Editorial Explainer MP4 from a single JSON spec
python scripts/build_explainer.py \
  --engine towers \
  --spec specs/what-30-buys-3d-towers.json \
  --project-dir out/explainer-towers \
  --check --render --out-mp4 out/explainer-towers.mp4
```

Confirm `overlaps=0` and `covers=0`, then visually inspect every rendered PNG and explainer snapshot before delivering.
