---
name: marketing-graphics-forge
description: Build fact-checked, normie-friendly viral graphics and live Three.js 3D animated explainers for X/Twitter and articles — including "What $X Buys You" proportional bars, editorial Tier Boards, 4K Three.js sculptural 3D towers, 4K isometric 3D XYZ cubes, 2D editorial benchmarks, and plain-English use-case receipts with zero overlaps and automated jargon linting.
---

# Marketing Graphics Forge

Deterministic data-collection and visualization pipeline for turning verified public pricing, leaderboards, and creator metrics into crisp, normie-readable 2K/4K PNGs and live Three.js animated explainer videos.

## Branches (Pick by Story, Not Habit)

Don't force every dataset into a scientific scatter plot! Pick the format normal readers grasp in **0.5 seconds**:

1. **What $X Buys You (`budget`)** — Proportional horizontal scale with plain-English real-world translations (`"33 full YouTube videos"` vs. `"One-third of a video"`). Best for 10×–100× price gaps with zero log-axis confusion. Use [`templates/what-budget-buys.html`](templates/what-budget-buys.html).
2. **Editorial Tier Board (`tier`)** — Clean anti-slop `S / A / B / RIP` ranking board with short 3–6 word spicy verdicts. Maximum X reply-bait without ugly rainbow TierMaker styling. Use [`templates/tier-board.html`](templates/tier-board.html).
3. **3D Architectural Towers (`towers`)** — True isometric Three.js 3D extruded pillars rising from a crisp `#FFFFFF` studio floor with shadows and floating numbers. Instant visual shock in 4K (`3840 × 2400`). Use [`templates/3d-towers.html`](templates/3d-towers.html).
4. **Use-Case Cost Receipts (`receipt`)** — 3 real generated outputs + exact plain-English receipts vs. metered APIs. Use [`templates/use-case-receipt.html`](templates/use-case-receipt.html).
5. **2D Editorial Benchmark (`2d`)** — Log-scale X-axis vs. plain-English Y-axis bands when comparing 10+ tools on one canvas. Use [`templates/editorial-2d-benchmark.html`](templates/editorial-2d-benchmark.html).
6. **True Isometric 3D XYZ Graph (`3d`)** — Three.js 3-wall cube (`X × Z` floor + `Y` height with Green ↑ Safe → Red ↓ Risky colorbar + zero-overlap label solver) for 30–60 items with 3 competing variables. Use [`templates/isometric-3d-cube.html`](templates/isometric-3d-cube.html).
7. **Live Three.js Animated 3D Editorial Explainer (`explainer-3d`)** — [`templates/explainer-3d-cube.html`](templates/explainer-3d-cube.html) + [`scripts/make_editorial_sfx.py`](scripts/make_editorial_sfx.py) via `/hyperframes`. **NEVER zoom a flat raster PNG (pixelated) and NEVER add loud EDM.** Frame `0.00s` = complete 3D chart in native WebGL; retracts cleanly; builds chapter-by-chapter (`4.5s–5.2s` each) with live 3D camera orbits, big black 3D editorial interpretation, soft tactile marimba/glide SFX, and an understated white value-first end plug.

## Procedure

### 1. Collect & Fact-Check Real Data
Read [`references/data-collection-playbook.md`](references/data-collection-playbook.md) and [`references/data-verification-protocol.md`](references/data-verification-protocol.md):
- Fetch published pricing or public benchmarks via web search or `python scripts/collect_data.py fetch --url ... --out data/raw.json`.
- Translate raw nerdy rates (`$/sec`, credits) into everyday units (`clips for $30`, `full YouTube videos`, `cost for 40 thumbnails`) using `python scripts/collect_data.py derive`.
- Lock every item to the exact same budget or workload and label exact model names.

### 2. Pass the Normie Copy & Jargon Linter
Read [`references/copywriting-rules.md`](references/copywriting-rules.md), then run:

```bash
python scripts/collect_data.py lint --specs specs/your-spec.json --strict
```

Kill overly scientific or corporate words (`workload`, `pipeline`, `infrastructure`, `telemetry`, `orchestration`, `serverless`, `credit router`, `capabilities`, `throughput`, `amortized`). Keep subtitles under 16 words.

### 3. Apply Brand System
Read [`references/brand-tokens.md`](references/brand-tokens.md). Use **Light Look (B)** (`#FFFFFF` canvas, plain neutral grey base `#F4F4F5` / `#0A0A0B` / `#6C6C72`, **Slate Blue** `#22303F` / `#4F6782` / `#7A94B0` / `#EEF2F6` / `#C3D0DE` for featured brand accents, `Inter` + `Geist Mono`, zero neon/glow/purple).

### 4. Render via CLI & Visually Inspect
```bash
# Proportional "What $30 Buys You" bars (2800x1720)
python scripts/forge.py budget --spec specs/what-30-buys-ai-video.json --out out/what-30-buys.png --scale 2

# Editorial Tier Board (2800x1880)
python scripts/forge.py tier --spec specs/ai-video-tier-board.json --out out/tier-board.png --scale 2

# True 4K Three.js 3D Sculptural Towers (3840x2400)
python scripts/forge.py towers --spec specs/what-30-buys-3d-towers.json --out out/towers-4k.png --scale 2.4

# True 4K Three.js 3D Isometric Cube (3840x2400)
python scripts/forge.py 3d --spec specs/faceless-niches-3d.json --out out/niches-3d-4k.png --scale 2.4
```

Confirm `overlaps=0` and `covers=0`, then visually inspect every rendered PNG before delivering.
