# Marketing Graphics Forge

Fact-checked, viral **2D editorial benchmark charts** and **Three.js true-isometric 3D XYZ graphs** rendered natively to crisp 2K/4K PNGs via headless Chrome (Playwright) with deterministic zero-overlap verification.

Built for Avatarity & Titan Media marketing — and packaged as a drop-in AI agent skill (`SKILL.md`).

## What's Inside

- **`SKILL.md`** — Agent skill defining the end-to-end workflow (live fact-checking → brand tokens → JSON spec → 2K/4K render → zero-overlap & visual gate).
- **`templates/editorial-2d-benchmark.html`** — Plain white `#FFFFFF` + Slate Blue (`#22303F` / `#4F6782` / `#EEF2F6` / `#C3D0DE`) editorial benchmark renderer with log-scale X-axis, dashed tier bands, icon-center anchoring, and automatic overlap auditing.
- **`templates/isometric-3d-cube.html`** — Three.js `OrthographicCamera` 3-wall isometric XYZ cube renderer with continuous Green (safe ↑) → Yellow → Red (risky ↓) colorbar, vertical drop-lines, circular icon medallions, and a deterministic zero-overlap label solver.
- **`scripts/forge.py`** — Single CLI that serves templates locally, drives headless Chrome via Playwright, asserts `overlaps == 0`, and exports crisp 2K (`--scale 2`) or 4K (`--scale 2.4` / `--scale 2.8`) PNGs.
- **`scripts/extract_icons.py`** — OpenCV + Pillow extractor for cropping anti-aliased circular icons out of existing viral 2D charts + generating a visual verification contact sheet.
- **`specs/`** — Verified November 2026 JSON benchmark specs (AI Video APIs, Nano Banana & 1K Image APIs, YouTube Automation Stacks, Video API Cost With 2× Retries, and the 50-Niche 3D Risk Graph).
- **`references/`** — Brand tokens (`brand-tokens.md`) and the Anti-Roast Data Verification Protocol (`data-verification-protocol.md`).

## Quickstart

### Prerequisites
- Python 3.10+ with `playwright`, `pillow` (and `opencv-python` + `numpy` only if running `extract_icons.py`)
- Google Chrome installed locally (or Playwright Chromium)
- For 3D charts: Three.js `three.module.js` (auto-detected from local `node_modules/three`, `vendor/three`, or `--three-dir`)

### Render a 2D Editorial Benchmark Chart
```bash
python scripts/forge.py 2d --spec specs/ai-video-apis-8k.json --out out/ai-video-apis.png --scale 2
```

### Render a 4K 3D Isometric XYZ Graph (`3840 × 2400`)
```bash
python scripts/forge.py 3d --spec specs/faceless-niches-3d.json --out out/faceless-niches-3d-4k.png --scale 2.4
```

### Render All Specs in `specs/`
```bash
python scripts/forge.py batch --out-dir out --scale 2
```

## Install as an Antigravity / Agent Skill

Copy or symlink this folder into your skills directory:

```bash
# Antigravity / Gemini CLI
ln -s /path/to/marketing-graphics-forge ~/.gemini/skills/marketing-graphics-forge
```
