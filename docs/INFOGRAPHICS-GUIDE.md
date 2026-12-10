# Infographics Cookbook

Everything you need to turn raw ideas, workflows, or datasets into crisp 2K/4K infographics without touching Figma.

---

## 1. Pick the Right Infographic Shape

Instead of making another boring bar or line chart, match the visual shape to the story:

| What you want to show | Mode | Example Spec | Preview |
|---|---|---|---|
| Step-by-step workflow / viral bookmarkable guide | `tutorial` | [`sleep-video-workflow-tutorial.json`](../specs/sleep-video-workflow-tutorial.json) | [Preview](../examples/01-tutorial-cheatsheet.png) |
| Where money, time, or traffic goes / leaks | `sankey` | [`where-100-goes-sankey.json`](../specs/where-100-goes-sankey.json) | [Preview](../examples/02-sankey-flow.png) |
| One dominant winner vs tiny competitors | `treemap` | [`what-30-buys-treemap.json`](../specs/what-30-buys-treemap.json) | [Preview](../examples/03-treemap-dark.png) |
| Hidden fees / steps stacking up to a real total | `waterfall` | [`real-cost-waterfall.json`](../specs/real-cost-waterfall.json) | [Preview](../examples/04-waterfall-bridge.png) |
| Dramatic Before vs After across 2 time periods | `slope` | [`ai-video-cost-slope.json`](../specs/ai-video-cost-slope.json) | [Preview](../examples/05-slope-dark.png) |
| Visceral scale contrast (nested or side-by-side circles) | `bubbles` | [`video-clips-nested-bubbles.json`](../specs/video-clips-nested-bubbles.json) | [Preview](../examples/06-nested-bubbles.png) |
| Leaderboard / who overtook whom over time | `bump` | [`ai-video-rank-race-bump.json`](../specs/ai-video-rank-race-bump.json) | [Preview](../examples/07-bump-rank-editorial.png) |
| Advertised claim vs reality (or price drops) | `dumbbell` | [`advertised-vs-usable-gap.json`](../specs/advertised-vs-usable-gap.json) | [Preview](../examples/08-dumbbell-gap.png) |
| Architectural 3D monolith pillars (Three.js 4K) | `towers` | [`what-30-buys-3d-towers.json`](../specs/what-30-buys-3d-towers.json) | [Preview](../examples/09-3d-towers.png) |
| Price vs Quality 2x2 strategic map | `quadrant` | [`llm-hype-vs-value-quadrant.json`](../specs/llm-hype-vs-value-quadrant.json) | [Preview](../examples/10-quadrant-2x2.png) |
| Step-by-step drop-off or credit burn | `funnel` | [`credit-pack-leak-funnel.json`](../specs/credit-pack-leak-funnel.json) | [Preview](../examples/11-leak-funnel.png) |
| Counting physical units (`1 square = 1 item`) | `matrix` | [`30-dollars-video-matrix.json`](../specs/30-dollars-video-matrix.json) | [Preview](../examples/12-unit-matrix.png) |
| Small daily/monthly costs compounding over a year | `snowball` | [`12-month-bill-snowball.json`](../specs/12-month-bill-snowball.json) | — |
| Opinion / debate tier ranking (`S / A / B / RIP`) | `tier` | [`ai-video-tier-board.json`](../specs/ai-video-tier-board.json) | — |
| Clean 2-column horizontal bar comparison | `budget` | [`llm-what-10-buys.json`](../specs/llm-what-10-buys.json) | — |
| Multi-slide LinkedIn / IG / X swipe deck | `carousel` | [`avatarity-carousel-example.json`](../specs/avatarity-carousel-example.json) | — |

Not sure which engine fits? Ask the built-in taste recommender:

```bash
python scripts/agent_forge.py recommend --goal "show how a $29 plan secretly costs $140 after add-ons" --items 4
```

It returns the top 2 visual engines, why they fit, word budgets, and a copy-paste minimal JSON skeleton.

---

## 2. Make Your First Infographic in 60 Seconds

1. Copy any example JSON in [`specs/`](../specs/) (for example `specs/real-cost-waterfall.json` → `specs/my-chart.json`).
2. Edit the title and numbers in your JSON.
3. Run the one-shot production command (validates schema, checks readability & word caps, renders crisp 2× PNG, verifies zero text overlaps or clipping):

```bash
python scripts/agent_forge.py produce \
  --spec specs/my-chart.json \
  --out out/my-chart.png \
  --theme minimal-neutral \
  --scale 2 \
  --auto-trim \
  --strict
```

Want dark mode, editorial warm paper, or Swiss monochrome? Just swap `--theme`:

```bash
--theme minimal-neutral   # clean starter (customize with your own brand!)
--theme avatarity-dark    # dark obsidian zinc (#09090B)
--theme editorial-print   # warm archival cream paper (#FAF7F2)
--theme swiss-mono        # stark #FFFFFF + #000000 + Signal Orange
--theme tubeapi-slate     # #FCFCFC gallery ground + disciplined slate blue
```

---

## 3. Make an Editorial Tutorial Cheatsheet (`mode: "tutorial"`)

The `tutorial` engine builds vertical `3:4` bookmark-magnet guides (`1140×1510`, rendered at `2×` = `2280×3020`):
- Clean `FULL TUTORIAL` kicker + tight 2-line display title (`\n` inserts a clean line break).
- Optional floating top-right studio graphic (`heroImage`: point to any local transparent PNG or white-background product render).
- Two-column numbered steps (`topLeftSteps`, `topRightSteps`, `bottomLeftSteps`, `bottomRightSteps`):
  - Wrap words in backticks like `` `ffmpeg` `` or `` `WAV` `` to render crisp inline monospace code pills automatically.
  - Add `"aside": "(helpful side note)"` to render subtle muted gray parentheticals.
  - Add `"arrowDown": true` on the step pointing into the settings card.
- Optional rounded `settingsCard` with two columns of `ON` (green), `OFF` (muted gray), or numeric target values.

```bash
python scripts/agent_forge.py produce \
  --spec specs/sleep-video-workflow-tutorial.json \
  --out out/my-tutorial.png \
  --scale 2 \
  --strict
```

Works cleanly in both light mode and `--theme avatarity-dark` (use a transparent-background PNG for `heroImage` so it floats seamlessly over dark backgrounds too).

---

## 4. Brand It as Your Own (30-Second Theme Pack)

1. Duplicate [`themes/minimal-neutral.json`](../themes/minimal-neutral.json) → `themes/my-brand.json`.
2. Update:
   - `"watermark"`: `"YOURSITE.COM"`
   - `"logoMarkSvg"`: paste your own 24×24 SVG icon (or leave empty)
   - `"--slate-main"`, `"--slate-ink"`, `"--slate-darkest"`: your primary accent ramp
   - `"--bg"` & `"--text"`: your light or dark canvas ground
3. Pass `--theme my-brand` to `forge.py` or `agent_forge.py`.

---

## 5. Let Claude Code, Cursor, or Antigravity Build Infographics for You (MCP)

Drop [`mcp_server/mcp-config.example.json`](../mcp_server/mcp-config.example.json) into your AI coding agent's MCP config (point it to `mcp_server/server.py` — zero external MCP SDK needed, pure Python stdlib).

Once wired up, you can just tell your agent:
- *"Make a waterfall infographic showing why a $35 subscription actually costs $140/month"*
- *"Make a vertical tutorial cheatsheet for my newsletter growth workflow"*
- *"Turn this CSV into a dark-mode slopegraph comparing 2024 vs 2026"*

Your agent will call `recommend_engine` → write the JSON spec → run `auto_produce` (schema check + minimalism lint + overlap-free 2K/4K render + pixel QC) automatically.

---

## 6. Design Taste Rules (Why These Don't Look Like AI Slop)

Built directly into [`scripts/collect_data.py`](../scripts/collect_data.py) and enforced automatically on every render:
- **Zero trailing periods on headings:** `"Real Cost of a $35 Plan"` (pass), `"Real Cost of a $35 Plan."` (auto-trimmed / blocked).
- **Tight word budgets:** Data charts stay between 15–55 visible words so people grasp the point in 0.5 seconds.
- **No duplicate numbers:** Don't stamp coordinates onto cards when the chart position already shows them.
- **Zero overlap / clipping guard:** Headless Chrome inspects the live DOM bounding boxes before taking the screenshot and fails loudly if any text overlaps, clips, overflows, or prints `undefined`/`NaN`.
- **Keep receipts out of 11px footnotes:** Store `collectedAtUtc`, `sourceUrls`, and calculation notes inside `spec.provenance`.
