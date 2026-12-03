# Copywriting & Billboard Minimalism Rules (v3.1)

This is **marketing**, not an academic paper. If a normal person scrolling X/Twitter has to zoom in or read paragraphs to understand a graphic, they think *"I'm not reading all of that"* and scroll past in 0.3 seconds.

## 1. The 4 Billboard Minimalism Laws (Enforced Automatically by `collect_data.py lint`)

1. **The 1-Second Billboard Test (Strict Word Budgets):**
   Every modern static graphic is hard-capped by `scripts/collect_data.py lint --strict`:
   - `towers` (3D Monoliths): **<= 35 visible words**
   - `snowball` (12-Month Cost Curve): **<= 40 visible words**
   - `matrix` (Unit Square Grid): **<= 50 visible words**
   - `budget` (What $X Buys Bar Chart): **<= 55 visible words**
   - `tier` (Tier List Board): **<= 65 visible words**
   - `quadrant` (2x2 Map): **<= 65 visible words**
2. **Never Display the Same Information Twice:**
   - On a 2x2 **Quadrant**, the dot's X/Y position already shows price and smarts. Do **NOT** also print `"Score 60 · $10/1M"` inside the card label, and set `"hideTicks": true` when approximate visual placement tells the story faster than axis math.
   - On a **Snowball** curve, if the big middle callout already says `"$25K saved"`, do **NOT** repeat `"Save up to $25,560/yr"` in a top-right pill.
   - If the **Title** is already clear (`"AI Video Clips for $30"`), leave `"subtitle": ""`, `"calloutPill": ""`, and `"date": ""` **empty** — templates automatically collapse empty chrome so the visual breathes!
3. **Leave Out Fake Precision & Tiny Disclaimers:**
   - When you don't have hard verified sub-numbers (like exact RPM decimals per YouTube niche), **leave them out** — show bold tier names only.
   - Never cram 11px methodology footnotes onto the bottom of an image. Keep `footnote: ""` on marketing graphics and store source URLs, dates, and exact math in `spec.provenance` (invisible JSON metadata) or put citations in the X post reply.
4. **Animated Explainer Captions Stay Ultra-Punchy (And Never End Headings With a Period):**
   - Chapter / beat headlines: **2–4 words**, **no trailing period** (`"Half a video"`, `"Not even close"`, NOT `"Half a video."`). Enforced automatically by `heading_trailing_period` in `collect_data.py lint`.
   - Chapter / beat body text: **<= 12–16 words** max (`"23 clips. Runs out mid-edit."`).

## 2. Before vs. After Examples

| Cluttered Academic Slide (FAIL) | Billboard Minimalist Marketing (PASS) |
|---|---|
| Title + 15-word subtitle + top-right pill + date + `"Runway Pro ($35/mo, 8s 720p)"` + `"0.4 videos (not even 1)"` + 22-word footnote | Title: `"AI Video Clips for $30"` · 5 clean 3D towers with just `23`, `33`, `75`, `100`, **`2,000`** and bold brand names |
| Quadrant with 14 models + 2-letter chips + `"Score 58 · $1.12/1M"` + 10 axis ticks + subtitle + pill + footnote | Title: `"Best AI Models"` · `"hideTicks": true` · 4 clean 2-word corner labels (`Sweet Spot`, `Luxury`, `Budget`, `Overpriced`) · bold model names next to dots |
| Tier list with 16 cards × (badge chip + niche title + `"$18–$30 RPM · Low risk · High retention"` sentence) | Title: `"Faceless YouTube Niches"` · 4 rows (`S` `Print Money`, `A` `Solid`, `B` `Grind`, `RIP` `Banned`) · 4 bold niche names per row |

## 3. Banned Jargon (Auto-Flagged by Linter)
Never use enterprise/infra/academic words on public marketing graphics:
- `"workload"`, `"pipeline"`, `"infrastructure"`, `"telemetry"`, `"orchestration"`, `"serverless"`, `"multi-model host"`, `"credit router"`, `"capabilities"`, `"throughput"`, `"deterministic"`, `"utilization"`, `"parameters"`, `"amortized"`, `"concurrency"`, `"per-unit"`, `"YPP"`, `"DMCA"`.

## 4. Graphic-to-Video Click Hook Pattern
For X/Twitter, Shorts, Reels, and TikTok explainers:
1. **Frame 0 (`0.00s`–`0.55s`):** Crisp, full-frame minimalist graphic — zero clutter, instantly readable thumbnail in the feed.
2. **`0.55s` onward:** Smooth camera/line reveals with 2–4 word headlines and short punchy captions.
3. **End card:** Clean canvas, brand emblem, one bold punchline (`"Same $30 — 20× more video"`), and URL (`avatarity.dev`).
