# Data Collection & Normie Translation Playbook

Most data charts flop on X/Twitter for two reasons:
1. The numbers are fake/outdated (so replies roast you into oblivion), OR
2. The numbers are real, but written like a university textbook (`"8s clips per $100 at 8,000/mo workload"`) so normal people scroll right past.

## Step 1: Where to Pull Fast, Un-Roastable Data

| Viral X Topic | Primary Public Sources to Check | Normie Hook That Prints Retweets |
| --- | --- | --- |
| **AI Video Tools** | Official pricing pages (Runway, Luma, Kling, Vertex AI, fal.ai, Avatarity `plans.ts`) | *"What $30 actually buys you in AI video"* (count in clips & full YouTube videos!) |
| **AI Image / Thumbnail Tools** | Gemini API pricing, fal.ai, Midjourney plans, Ideogram, Avatarity | *"Cost to test 40 YouTube thumbnails"* |
| **LLMs / Coding Models** | Artificial Analysis, Chatbot Arena / LMArena, OpenRouter live pricing, SWE-bench | *"Smartest vs. Cheapest AI models right now"* (or S-Tier to F-Tier board) |
| **Faceless YouTube Niches** | Public RPM studies, creator revenue screenshots, YouTube monetization policy | *"High RPM vs. How fast YouTube bans it"* |
| **Creator / SaaS Stacks** | Official monthly plan pages (n8n, ElevenLabs, CapCut, HeyGen, Descript) | *"True monthly bill to run 1 faceless channel"* |

Always store raw fetched pricing or CSV inputs with source URLs and date stamps (`scripts/collect_data.py fetch` or `derive`).

## Step 2: Translate Nerdy Numbers into Everyday Units

Never make a reader do division in their head on a phone screen:

| Weirdly Scientific (KILL THIS) | Normie-Friendly (USE THIS) |
| --- | --- |
| `8s clips per $100 at 8,000/mo workload` | `What $30 buys you` / `Clips per $30` |
| `billing model & bundled pipeline capabilities` | `How easy it is to use` / `Worth the price` |
| `$0.05/sec metered cloud inference` | `$0.40 per clip (charges every second)` |
| `$0.0088 amortized unit cost` | `Less than 1 cent per clip` |
| `R8.9 risk index` | `Risky (9/10) — banned fast` |
| `2× retry overhead factor` | `When half your clips fail` |
| `Prepaid credit router` | `Credit site` |

## Step 3: Pick the Right Visual Format (Don't Force Everything into a Scatter Plot!)

- **Massive 10×–50× cost gap?** → Use **`budget`** (`what-budget-buys.html`) or **`towers`** (`3d-towers.html`). Visual scale hits the brain in 0.3 seconds.
- **Spicy opinion + reply bait?** → Use **`tier`** (`tier-board.html`, S/A/B/RIP rows with 3-word verdicts). People love arguing in the replies.
- **Show concrete real-world outputs?** → Use **`receipt`** (`use-case-receipt.html`, 3 real output images + exact receipts).
- **3 competing variables (e.g. Pay vs. Effort vs. Ban Risk)?** → Use **`3d`** (`isometric-3d-cube.html`) + **`explainer-3d`** (live Three.js animated video).
- **10+ competitors on a fair cost spectrum?** → Use **`2d`** (`editorial-2d-benchmark.html`) — but keep axes in plain English!

## Step 4: Run the Normie Jargon Linter Before Rendering

```bash
python scripts/collect_data.py lint --specs specs/my-new-chart.json --strict
```
Fix every flagged word before exporting PNGs or videos.
