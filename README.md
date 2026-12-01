# Marketing Graphics Forge

[![License: Apache-2.0 + CC BY 4.0](https://img.shields.io/badge/License-Apache--2.0%20%2B%20CC%20BY%204.0-4F6782.svg)](LICENSE)
[![Sponsor / Donate](https://img.shields.io/badge/Donate-Buy%20Me%20GPU%20Credits-22303F.svg?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/konradschrein-star)
[![Built by Avatarity](https://img.shields.io/badge/Built%20by-Avatarity.dev-EEF2F6.svg?labelColor=22303F)](https://avatarity.dev)
[![TubeAPI.io](https://img.shields.io/badge/Also-TubeAPI.io-F4F4F5.svg?labelColor=4F6782)](https://tubeapi.io)

> **Wait — why do random 2D scatter plots go mega-viral on X for literally no reason?**
> Because people love arguing about charts in the replies. So we weaponized it, added a **3rd axis in real Three.js**, wrote a **zero-overlap label solver**, and turned the static graphs into **live Three.js animated editorial explainer videos** where Frame 0 is the full chart so people click it and get hit with an actual 3D breakdown instead of a pixelated PNG zoom.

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

## What's Inside (7 Engines, Zero Scientific Slop)

| Engine | Template | Output | Best For |
| --- | --- | --- | --- |
| **1. What $X Buys You (`budget`)** | [`templates/what-budget-buys.html`](templates/what-budget-buys.html) | 2K PNG (`overlaps=0`) | Proportional bar scale with plain-English translations (`"33 full YouTube videos"` vs `"One-third of a video"`). Zero log-axis confusion. |
| **2. Editorial Tier Board (`tier`)** | [`templates/tier-board.html`](templates/tier-board.html) | 2K PNG (`overlaps=0`) | Clean `S / A / B / RIP` ranking board with spicy 4-word verdicts. Built to farm replies without looking like a neon TierMaker meme. |
| **3. 3D Architectural Towers (`towers`)** | [`templates/3d-towers.html`](templates/3d-towers.html) | True 4K PNG (`3840 × 2400`) | Real Three.js 3D extruded pillars with studio lighting & shadows. Instant visual scale shock for normies. |
| **4. Use-Case Cost Receipts (`receipt`)** | [`templates/use-case-receipt.html`](templates/use-case-receipt.html) | 2K PNG (`overlaps=0`) | Plain-English "what you actually build for $0.54" cards with real outputs. Zero corporate buzzwords. |
| **5. 2D Editorial Benchmark (`2d`)** | [`templates/editorial-2d-benchmark.html`](templates/editorial-2d-benchmark.html) | 2K / 4K PNG (`overlaps=0`) | Log-scale cost efficiency vs. objective verifiable Y-axis tier bands for 10+ competitors. |
| **6. True Isometric 3D XYZ Graph (`3d`)** | [`templates/isometric-3d-cube.html`](templates/isometric-3d-cube.html) | True 4K PNG (`3840 × 2400`) | Upgrading viral 2D charts with a continuous 3rd axis (Green ↑ Safe → Red ↓ Risky) + automatic zero-overlap label solver. |
| **7. Live Three.js 3D Explainer (`explainer-3d`)** | [`templates/explainer-3d-cube.html`](templates/explainer-3d-cube.html) | 1080p MP4 via HyperFrames | Frame 0 = full 3D chart (click bait). On play, nodes retract and rebuild group-by-group in **live WebGL** (zero pixelation!) with calm editorial commentary + tactile marimba/glide SFX. |

### Supporting Tools
- **`SKILL.md`** — Drop-in AI agent skill with strict fact-checking & normie copy gates.
- **`scripts/collect_data.py`** — Data collection & translation CLI: fetches public pricing/JSON with provenance timestamps (`fetch`), derives normie metrics like *"videos per $30"* (`derive`), and **lints specs for overly scientific / corporate jargon** (`lint --strict`).
- **`scripts/forge.py`** — Single CLI that serves templates locally, drives headless Chrome via Playwright, fails loudly if `overlaps > 0`, and exports crisp 2K/4K PNGs across all 6 static engines.
- **`scripts/extract_icons.py`** — OpenCV + Pillow extractor for cropping anti-aliased circular icons out of existing 2D charts + generating a verification contact sheet.
- **`scripts/make_editorial_sfx.py`** — Synthesizes clean, tactile 48kHz stereo editorial SFX (warm marimba pops, airy camera glides, ascending/descending cascades, soft chord resolve — zero obnoxious EDM airhorns).
- **`specs/`** — Verified JSON specs (What $30 Buys You, AI Video Tier Board, 3D Sculptural Towers, Use-Case Receipts, AI Video/Image API Benchmarks, and the 50-Niche 3D Risk Graph).
- **`references/`** — Data collection playbook (`data-collection-playbook.md`), plain-English marketing copy rules (`copywriting-rules.md`), brand tokens (`brand-tokens.md`), and the Anti-Roast Data Verification Protocol (`data-verification-protocol.md`).

---

## Quickstart

### 1. Prerequisites
```bash
pip install -r requirements.txt
npm install          # installs Three.js for 3D charts & explainers
```
*(You also need Google Chrome installed locally, or run `playwright install chromium`.)*

### 2. Render a 2D Editorial Benchmark Chart
```bash
python scripts/forge.py 2d --spec specs/ai-video-apis-8k.json --out out/ai-video-apis.png --scale 2
```

### 3. Render a Plain-English Use-Case Receipt Graphic
```bash
python scripts/forge.py receipt --spec specs/use-case-receipts.json --out out/use-case-receipts.png --scale 2
```

### 4. Render a True 4K 3D Isometric XYZ Graph (`3840 × 2400`)
```bash
python scripts/forge.py 3d --spec specs/faceless-niches-3d.json --out out/faceless-niches-3d-4k.png --scale 2.4
```

### 5. Render All Specs at Once
```bash
python scripts/forge.py batch --out-dir out --scale 2
```

### 6. Generate Tactile Editorial SFX for a Live Three.js Explainer
```bash
python scripts/make_editorial_sfx.py --out ./my-explainer/assets/sfx
```
Then drop `templates/explainer-3d-cube.html` into a [HyperFrames](https://hyperframes.dev) project as `index.html`, point `assets/data/spec.json` at your 3D spec, and run `npx hyperframes render --quality delivery`.

---

## Install as an AI Agent Skill

Drop or symlink this folder into your agent's skills directory:

```bash
# Antigravity / Gemini CLI
ln -s /path/to/marketing-graphics-forge ~/.gemini/skills/marketing-graphics-forge
```

Now your agent knows how to fact-check rate cards before drawing, enforce `overlaps=0`, avoid generic AI slop copy, and build live Three.js 3D explainers without zooming a blurry PNG like a caveman.
