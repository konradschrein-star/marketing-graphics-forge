# Agent Taste Playbook — Autonomous Production Guide (v4.2)

This playbook teaches autonomous agents how to consistently produce **tasteful, high-curiosity, 0.5-second viral marketing graphics** without human babysitting.

## 1. Pick the Right Visual Shape (Never Default to Boring Bars/Lines!)

Call MCP tool `recommend_engine` or `python scripts/agent_forge.py recommend --goal "..."` (backed by [`catalog/engines.json`](../catalog/engines.json)) **before** writing any JSON spec:

| What the story actually is | Best Engine | Why people stop scrolling |
|---|---|---|
| Where money / credits leak or go | **`sankey`** (+ animated) | Curved ribbons act like X-ray vision into hidden waste |
| One giant winner vs tiny rivals | **`treemap`** or **`towers`** (+ animated) | 1 giant block swallowing tiny slivers tells the story with zero text |
| Dramatic size contrast (`2.5` vs `500` or `2,000` vs `23`) | **`bubbles`** (`row` or `nested`) | 2D circle area or concentric circles make huge-vs-tiny visceral at a glance |
| Old vs New / Advertised vs Reality / Price Drops | **`dumbbell`** | Connected gap bar shows the exact drop or win immediately |
| Hidden fees / add-ons stacking onto a base price | **`waterfall`** | Floating additive steps expose the real total behind a cheap sticker price |
| Two-period shift (`2024 vs 2026`) across 3–5 tools | **`slope`** | Crossing left-to-right lines show who dropped dramatically vs who stayed stuck |
| Who overtook whom over 3+ periods | **`bump`** (+ animated) | Woven rank ribbons show rise & fall (`#1` vs `RIP`) cleanly |
| Step-by-step shrinkage / credit burn | **`funnel`** | Tapered stages show a big promise melting away step by step |
| Small daily cost compounding all year | **`snowball`** (+ animated) | Divergence curve + big open-space savings callout |
| Price vs Quality tradeoff | **`quadrant`** (+ animated) | `hideTicks: true` + 4 crisp corner labels (`Sweet Spot` vs `Overpriced`) |
| Visceral count of finished things | **`matrix`** | Counting 33 physical squares vs `<1` hits harder than raw numbers |
| Opinion / debate ranking (no hard numbers) | **`tier`** | Bold `S / A / B / RIP` names without fake decimal precision |
| High-bookmark operator tutorial / native tool drop | **`tutorial`** | Clean `3:4` gallery white sheet, 12-17 numbered steps + Settings card + floating studio object — zero ad feel |
| LinkedIn / X 4-image swipe story | **`carousel`** (optional) | Matched 4-slide deck embedding any live forge chart |

## 2. Campaign Rotation Rule (Enforced by `campaignTasteAudit`)
When an agent swarm generates a multi-post week (e.g., 5 posts), **never repeat the same engine twice in a row**. `run_campaign.py` automatically scores visual diversity (`campaignTasteAudit.diversityScorePct`) and flags back-to-back repeats or repeated static formats:
- Post 1: `sankey` (expose hidden waste)
- Post 2: `treemap` dark (scale dominance)
- Post 3: `waterfall` or `dumbbell` (hidden fees / advertised vs reality)
- Post 4: `bump` editorial or `slope` (2024–2026 rank race or cost shift)
- Post 5: `bubbles` (`row` or `nested`) or `funnel` (+ optional 4-slide `carousel`)

## 3. Five Hard Taste Laws (Enforced by `validate_and_lint_spec` & `agent_forge.py`)
1. **No Walls of Text:** Keep visible words strictly inside the mode budget (`20–45 words` typical). Leave `subtitle`, `pill`, `date`, `footnote`, `planNote`, and `subTag` empty unless they are strictly necessary.
2. **Never Put a Period at the End of a Heading:** `"Half a video"` (PASS), `"Half a video."` (FAIL — blocked by `heading_trailing_period`; auto-fixed if you pass `--auto-trim`).
3. **Never Show the Same Fact Twice:** If a quadrant dot's position already shows price & smarts, do not print `"Score 60 · $10/1M"` on the card.
4. **Never Invent Fake Precision:** If you don't have verified numbers for a tier list or niche chart, leave numbers out completely and show bold names only.
5. **Hide Provenance in JSON, Not 11px Footnotes:** Put `collectedAtUtc`, `sourceUrls`, and calculation notes inside `spec.provenance` (invisible metadata verified by `qc.py`) and put citations in the X reply.

## 4. Standard Autonomous Agent Loop (One-Shot via `agent_forge.py` or MCP `auto_produce`)
```
1. doctor()                                      -> verify Chrome, offline fonts, ffmpeg, catalog
2. recommend_engine(goal="...", item_count=4)    -> pick engine + minimal JSON skeleton
3. Write minimal JSON spec                       -> store math/URLs in spec.provenance
4. auto_produce(spec_path, out_path, auto_trim=True, animate=False)
   (validates schema -> trims trailing dots -> lints minimalism -> renders PNG/MP4 -> runs strict QC)
5. Hand QC-approved PNG/MP4 to distribution queue
```
