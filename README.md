# Marketing Graphics Forge

[![License: Apache-2.0 + CC BY 4.0](https://img.shields.io/badge/License-Apache--2.0%20%2B%20CC%20BY%204.0-4F6782.svg)](LICENSE)
[![Sponsor / Donate](https://img.shields.io/badge/Donate-Buy%20Me%20GPU%20Credits-22303F.svg?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/konradschrein-star)
[![Built by Avatarity](https://img.shields.io/badge/Built%20by-Avatarity.dev-EEF2F6.svg?labelColor=22303F)](https://avatarity.dev)
[![TubeAPI.io](https://img.shields.io/badge/Also-TubeAPI.io-F4F4F5.svg?labelColor=4F6782)](https://tubeapi.io)

> **Wait — why do clean charts go mega-viral on X for literally no reason?**
> Because people love arguing about clear numbers in the replies. So we weaponized it: live API data collection (OpenRouter, pricing rate cards), an automated **Normie Jargon Linter** (so nothing reads like a PhD thesis), **9 zero-overlap 2K/4K visualization engines**, and **100% data-driven live Three.js animated editorial explainers** where Frame 0 is the complete static chart so people click it and get hit with a real 3D breakdown instead of a pixelated PNG zoom.

Built by Konrad ([Avatarity.dev](https://avatarity.dev) · [TubeAPI.io](https://tubeapi.io)) — and packaged as a drop-in AI agent skill (`SKILL.md`) so your coding agent can stop generating hideous Canva-tier charts with overlapping text and hallucinated numbers.

---

## Support / Donate

If this repo just saved you 4 hours in Figma or got your thread 200K impressions, feel free to throw a couple bucks at my GPU bill:

- **[Donate via GitHub Sponsors](https://github.com/sponsors/konradschrein-star)** *(yes, this funds actual coffee & Veo renders, not a Lamborghini)*
- Or even better, go try **[Avatarity.dev](https://avatarity.dev)** (flat-rate Veo 3.1 + Nano Banana API from $30/mo) or **[TubeAPI.io](https://tubeapi.io)** — that's literally the best tip you can leave.

---

## Attribution Required (Read Before Yoinking)

This repo is licensed under **Apache 2.0** (code) + **CC BY 4.0** (visual templates & frameworks) — see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).

**Translation in plain English:**
- Fork it, remix it, rank YouTube gurus, rank LLMs, rank SaaS tools, print money with it — totally fine.
- **You MUST credit me (`Konrad / TubeAPI.io / Avatarity.dev`)** when you use or redistribute it. Don't strip attribution and pretend you hand-coded a Three.js isometric collision solver in 10 minutes. I *will* notice.

---

## What's Inside (10 Engines, Zero Scientific Slop)

| Engine | Template | Output | Best For |
| --- | --- | --- | --- |
| **1. Unit Counting Matrix (`matrix`)** | [`templates/unit-matrix.html`](templates/unit-matrix.html) | 2K PNG (`overlaps=0`) | Physical counting grid where 1 square = 1 full video (e.g. `0.4` vs `1.7` vs **33 Slate Blue squares** + 5,000-dot stipple). |
| **2. 2×2 Editorial Quadrant (`quadrant`)** | [`templates/quadrant-2x2.html`](templates/quadrant-2x2.html) | 2K PNG (`overlaps=0`) | Architectural 4-zone matrix with witty corner stamps + log-scale X + deterministic zero-overlap repulsion solver. |
| **3. 12-Month Cost Snowball (`snowball`)** | [`templates/snowball-curve.html`](templates/snowball-curve.html) | 2K PNG (`overlaps=0`) | Smooth 12-month bill divergence showing daily-poster bills skyrocketing vs. flat pricing + shaded "Money You Keep" gap. |
| **4. What $X Buys You (`budget`)** | [`templates/what-budget-buys.html`](templates/what-budget-buys.html) | 2K PNG (`overlaps=0`) | Proportional horizontal scale with plain-English translations (`"500 books"`, `"33 full videos"`). Zero log-axis confusion. |
| **5. Editorial Tier Board (`tier`)** | [`templates/tier-board.html`](templates/tier-board.html) | 2K PNG (`overlaps=0`) | Clean `S / A / B / RIP` ranking board with spicy 4-word verdicts. Built to farm replies without neon TierMaker slop. |
| **6. Beveled 3D Towers (`towers`)** | [`templates/3d-towers.html`](templates/3d-towers.html) | True 4K PNG (`3840 × 2400`) | Chamfered `ExtrudeGeometry` Three.js pillars on a white studio floor with recessed plinths, specular rim light & shadows. |
| **7. Use-Case Cost Receipts (`receipt`)** | [`templates/use-case-receipt.html`](templates/use-case-receipt.html) | 2K PNG (`overlaps=0`) | Plain-English "what you actually build for $0.54" cards with real outputs. |
| **8. 2D Editorial Benchmark (`2d`)** | [`templates/editorial-2d-benchmark.html`](templates/editorial-2d-benchmark.html) | 2K / 4K PNG (`overlaps=0`) | Log-scale cost efficiency vs. objective verifiable Y-axis tier bands for 10+ competitors. |
| **9. True Isometric 3D XYZ Cube (`3d`)** | [`templates/isometric-3d-cube.html`](templates/isometric-3d-cube.html) | True 4K PNG (`3840 × 2400`) | Upgrading viral 2D charts with a continuous 3rd axis (Green ↑ Safe → Red ↓ Risky) + automatic zero-overlap label solver. |
| **10. Live Three.js 3D Explainers (`build_explainer.py`)** | [`templates/explainer-3d-towers.html`](templates/explainer-3d-towers.html) & [`templates/explainer-3d-cube.html`](templates/explainer-3d-cube.html) | 1080p MP4 via HyperFrames | **100% data-driven from JSON!** Frame 0 = full 3D chart (click bait). On play, pillars/nodes retract and rebuild chapter-by-chapter in **live WebGL** with rolling counters, dynamic shadows, calm big-black editorial commentary, tactile marimba/glide SFX & pure-white end card. |

### Supporting Tools
- **`SKILL.md`** — Drop-in AI agent skill with strict fact-checking & normie copy gates.
- **`scripts/collect_data.py`** — Live data collection & translation CLI: pulls real LLM pricing straight from OpenRouter (`collect-llms`), fetches public pricing/JSON with provenance timestamps (`fetch`), derives normie metrics (`derive`), and **lints specs for overly scientific / corporate jargon** (`lint --strict`).
- **`scripts/forge.py`** — Single CLI that serves templates locally, drives headless Chrome via Playwright, fails loudly if `overlaps > 0`, and exports crisp 2K/4K PNGs across all 9 static engines.
- **`scripts/build_explainer.py`** — One-command HyperFrames builder that scaffolds either `towers` or `cube` live Three.js explainers from any JSON spec, copies `three.module.js` + `three.core.js`, synthesizes tactile 48kHz SFX, checks, and renders delivery MP4s.
- **`scripts/make_editorial_sfx.py`** — Synthesizes clean, tactile 48kHz stereo editorial SFX (warm marimba pops, airy camera glides, cascades, soft chord resolve — zero obnoxious EDM).
- **`data/` & `specs/`** — Live-verified December 2026 OpenRouter LLM pricing, AI Video pricing, and ready-to-render specs.

---

## Quickstart

### 1. Prerequisites
```bash
pip install -r requirements.txt
npm install          # installs Three.js for 3D charts & explainers
```
*(You also need Google Chrome installed locally, or run `playwright install chromium`.)*

### 2. Pull Live OpenRouter LLM Pricing & Lint Specs
```bash
python scripts/collect_data.py collect-llms --out data/openrouter-models-live.json --budget 10
python scripts/collect_data.py lint --specs specs/ --strict
```

### 3. Render Any Static 2K / 4K Graphic
```bash
python scripts/forge.py matrix   --spec specs/30-dollars-video-matrix.json    --out out/matrix.png   --scale 2
python scripts/forge.py snowball --spec specs/12-month-bill-snowball.json     --out out/snowball.png --scale 2
python scripts/forge.py quadrant --spec specs/llm-hype-vs-value-quadrant.json --out out/quadrant.png --scale 2
python scripts/forge.py towers   --spec specs/what-30-buys-3d-towers.json     --out out/towers.png   --scale 2.4
python scripts/forge.py 3d       --spec specs/faceless-niches-3d.json         --out out/cube-4k.png  --scale 2.4
```

### 4. Build & Render a Live Three.js Animated Explainer MP4 from a Single JSON Spec
```bash
python scripts/build_explainer.py \
  --engine towers \
  --spec specs/what-30-buys-3d-towers.json \
  --project-dir out/explainer-towers \
  --check --render --out-mp4 out/explainer-towers.mp4
```

---

## Install as an AI Agent Skill

```bash
# Antigravity / Gemini CLI
ln -s /path/to/marketing-graphics-forge ~/.gemini/skills/marketing-graphics-forge
```

Now your agent pulls real live pricing before drawing, lints out nerdy corporate slop, enforces `overlaps=0`, and renders live Three.js 3D explainers without zooming a blurry PNG like a caveman.
