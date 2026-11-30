---
name: marketing-graphics-forge
description: Build fact-checked, viral 2D editorial benchmark charts and Three.js true-isometric 3D XYZ graphs for X/Twitter and articles, exported to 2K/4K PNG via Playwright Chrome with zero label overlaps. Use when turning a 2D graphic into a 3D chart, building cost/feature competitor comparison graphics, creating data-backed Twitter visuals, or producing branded Avatarity research charts.
---

# Marketing Graphics Forge

Deterministic pipeline for turning verified market data or viral 2D charts into crisp, un-roastable 2K/4K PNGs ready for X/Twitter, articles, and landing pages.

## Branches

Pick the chart engine by data shape:

1. **2D Editorial Benchmark (`2d`)** — Log-scale X-axis (cost efficiency, further right = cheaper) vs. objective, verifiable Y-axis tier bands (billing model, bundled features, retry policy, model family). Use [`templates/editorial-2d-benchmark.html`](templates/editorial-2d-benchmark.html).
2. **Use-Case Cost Receipt (`receipt`)** — Plain-English 3-card real-output cost breakdown (zero infra jargon; shows actual generated outputs + exact dollar receipts vs. metered APIs). Read [`references/copywriting-rules.md`](references/copywriting-rules.md) and use [`templates/use-case-receipt.html`](templates/use-case-receipt.html).
3. **True Isometric 3D XYZ Graph (`3d`)** — Three.js `OrthographicCamera` 3-wall coordinate cube (`X × Z` floor + `Y` elevation with continuous Green → Yellow → Red colorbar, vertical drop-lines, and a zero-overlap label solver). Use [`templates/isometric-3d-cube.html`](templates/isometric-3d-cube.html).
4. **Live Three.js Animated 3D Editorial Explainer (`explainer-3d`)** — Use [`templates/explainer-3d-cube.html`](templates/explainer-3d-cube.html) + [`scripts/make_editorial_sfx.py`](scripts/make_editorial_sfx.py) with `/hyperframes`. **NEVER zoom a flat raster PNG (causes pixelation) and NEVER add loud EDM / ad flashes.** Instead:
   - **Frame `0.00s`:** Render the full complete 3D graph natively in live Three.js (`THREE.WebGLRenderer`, 1920×1080, zero pixelation at any zoom) so the X feed thumbnail looks identical to the viral static infographic.
   - **Reset (`0.45s`–`1.40s`):** Nodes retract gracefully into the floor grid (soft tactile wooden cascade SFX).
   - **Editorial Chapters (`4.5s`–`5.2s` each):** Live Three.js camera smoothly orbits & zooms into each cluster while nodes grow up on their 3D stems with precomputed zero-overlap spotlight pills + SVG connector lines on the right two-thirds, and calm, informal, witty **big black 3D-animated editorial interpretation** on the pure `#FFFFFF` left column (`"Risky AF."`, `"All grind, tiny payout."`, `"The actual sweet spot."`).
   - **Full Build Finale:** Camera pulls back to the hero isometric angle while all remaining nodes ripple up to finish building the entire 3D chart.
   - **Value-First End Plug:** Plain `#FFFFFF` background, understated big black typography (`"All of them are supplied by Avatarity.dev"`), subtle warm chord resolve. Works for ANY Twitter ranking genre (faceless niches, YouTube gurus, LLMs, AI tools, SaaS benchmarks).

## Procedure

### 1. Fact-Check Before Drawing
Read [`references/data-verification-protocol.md`](references/data-verification-protocol.md) and complete every verification gate before writing a JSON spec:
- Fetch current published rate cards via web search for every external provider; read local pricing files (`plans.ts`, etc.) for internal products.
- Lock every point on a chart to the **exact same workload** (e.g., `8,000 × 8s clips` or `20,000 × 1K images`); never plot a plan on a workload above its cap or at a different utilization than the subtitle states.
- Label exact model & resolution on every point (`Veo 3.1 Lite 720p`, `Nano Banana Pro 1K`).
- Use an **objective, publicly verifiable Y-axis** (billing structure, bundled pipeline capabilities, retry rules, model count). Only plot uptime/latency percentages when backed by a real logged benchmark run.
- **Completion criterion:** Every X coordinate equals `workload / monthly_cost * scale` to the penny, and every Y tier is verifiable from public docs.

### 2. Apply Brand System
Read [`references/brand-tokens.md`](references/brand-tokens.md). Default to **Light Look (B)** (`#FFFFFF` / `#FCFCFC` plain white canvas, plain neutral grey base `#F4F4F5` / `#0A0A0B` / `#6C6C72`, **Slate Blue** `#22303F` / `#4F6782` / `#7A94B0` / `#EEF2F6` / `#C3D0DE` reserved exclusively for Avatarity and key accents, `Inter` + `Geist Mono`, zero neon/glow/purple). On 3D multi-risk graphs, keep continuous Green (safe, higher) → Yellow → Red (risky, lower) strictly on the 3rd-axis data channel while framing all UI chrome in Light Look (B) + Slate Blue.

### 3. Extract Original Icons (3D Upgrade Branch Only)
When upgrading an existing 2D chart image to 3D, run `scripts/extract_icons.py` to crop anti-aliased circular RGBA icons and generate a verification contact sheet. Visually inspect the contact sheet before rendering the 3D graph.

### 4. Author JSON Spec & Render via CLI
Write a spec under `specs/` (see existing examples in `specs/`) and render via `scripts/forge.py`:

```bash
# 2D editorial benchmark (2800x2240 @ 2x, or --scale 2.8 for 4K)
python scripts/forge.py 2d --spec specs/ai-video-apis-8k.json --out out.png --scale 2

# 3D isometric XYZ graph (3840x2400 true 4K @ 2.4x)
python scripts/forge.py 3d --spec specs/faceless-niches-3d.json --out out-4k.png --scale 2.4
```

### 5. Visual & Overlap Verification Gate
- Confirm CLI prints `overlaps=0` (and `covers=0` for 3D). If non-zero, adjust label placement (`pos: "left" | "right"` or minor Y-offset inside the same band) and re-render.
- **Inspect the rendered PNG visually** before delivering: check header clearance above the Y-axis arrow, zero clipped text, crisp contrast, and watermark placement.
- **Completion criterion:** `overlaps=0`, `covers=0`, visually verified PNG saved to target path (e.g., `Downloads/`).
