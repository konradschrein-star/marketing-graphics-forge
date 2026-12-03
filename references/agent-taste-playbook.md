# Agent Taste Playbook — Autonomous Production Guide (v4.0)

This playbook teaches autonomous agents how to consistently produce **tasteful, high-curiosity, 0.5-second viral marketing graphics** without human babysitting.

## 1. Pick the Right Visual Shape (Never Default to Boring Bars/Lines!)

Call MCP tool `recommend_engine` (or consult [`catalog/engines.json`](../catalog/engines.json)) **before** writing any JSON spec:

| What the story actually is | Best Engine | Why people stop scrolling |
|---|---|---|
| Where money / credits leak or go | **`sankey`** (+ animated) | Curved ribbons act like X-ray vision into hidden waste |
| One giant winner vs tiny rivals | **`treemap`** or **`towers`** (+ animated) | 1 giant block swallowing tiny slivers tells the story with zero text |
| Dramatic size contrast (`2.5` vs `500`) | **`bubbles`** (`row` or `nested`) | 2D circle area makes huge-vs-tiny visceral at a glance |
| Old vs New / Advertised vs Reality | **`dumbbell`** | Connected gap bar shows the exact drop or win immediately |
| Who overtook whom over time | **`bump`** | Woven rank ribbons show rise & fall (`#1` vs `RIP`) cleanly |
| Step-by-step shrinkage / credit burn | **`funnel`** | Tapered stages show a big promise melting away step by step |
| Small daily cost compounding all year | **`snowball`** (+ animated) | Divergence curve + big open-space savings callout |
| Price vs Quality tradeoff | **`quadrant`** (+ animated) | `hideTicks: true` + 4 crisp corner labels (`Sweet Spot` vs `Overpriced`) |
| Visceral count of finished things | **`matrix`** | Counting 33 physical squares vs `<1` hits harder than raw numbers |
| Opinion / debate ranking (no hard numbers) | **`tier`** | Bold `S / A / B / RIP` names without fake decimal precision |
| LinkedIn / X 4-image swipe story | **`carousel`** (optional) | Matched 4-slide deck embedding any live forge chart |

## 2. Campaign Rotation Rule (Prevent Visual Fatigue)
When an agent swarm generates a multi-post week (e.g., 5 posts), **never repeat the same engine twice in a row**. Rotate shapes intentionally:
- Post 1: `sankey` (expose hidden waste)
- Post 2: `treemap` (scale dominance)
- Post 3: `dumbbell` (advertised vs reality / live price drop)
- Post 4: `bump` (2024–2026 rank race)
- Post 5: `funnel` or `bubbles` (or optional 4-slide `carousel`)

## 3. Five Hard Taste Laws (Enforced by `validate_and_lint_spec`)
1. **No Walls of Text:** Keep visible words strictly inside the mode budget (`20–45 words` typical). Leave `subtitle`, `pill`, `date`, `footnote`, `planNote`, and `subTag` empty unless they are strictly necessary.
2. **Never Put a Period at the End of a Heading:** `"Half a video"` (PASS), `"Half a video."` (FAIL — blocked by `heading_trailing_period`).
3. **Never Show the Same Fact Twice:** If a quadrant dot's position already shows price & smarts, do not print `"Score 60 · $10/1M"` on the card.
4. **Never Invent Fake Precision:** If you don't have verified numbers for a tier list or niche chart, leave numbers out completely and show bold names only.
5. **Hide Provenance in JSON, Not 11px Footnotes:** Put `collectedAtUtc`, `sourceUrls`, and calculation notes inside `spec.provenance` (invisible metadata verified by `qc.py`) and put citations in the X reply.

## 4. Standard Autonomous Agent Loop
```
1. recommend_engine(goal="...", item_count=5)   -> pick engine + minimal skeleton
2. Write minimal JSON spec                       -> store math/URLs in spec.provenance
3. validate_and_lint_spec(spec_path)             -> if errors, apply fix_hints[] and retry
4. render_graphic / render_explainer / render_carousel
5. qc_asset(strict=True)                         -> verify resolution, zero blank/clip, freshness
6. Hand verified PNG/MP4 to distribution queue
```
