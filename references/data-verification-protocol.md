# Data Verification Protocol (Anti-Roast Checklist)

Viral benchmark charts live or die in the X/Twitter quote-tweets. Every chart must pass all five gates before rendering:

## 1. Live Rate-Card Verification
- Pull current public API pricing via web search for every competitor included. Never rely on training-data memory.
- Pull internal pricing directly from source-of-truth code (`plans.ts`, billing ledgers).
- If a product line does **not** clearly win on verified math (e.g., when an official API undercuts a standalone reseller tier), drop that chart or reframe around an axis where the advantage is factual.

## 2. Exact Workload Parity
- Define one explicit monthly workload in the subtitle (e.g., `8,000 × 8-second clips (64,000s)` or `20,000 × 1K images`).
- Compute every provider's X-axis value from that **exact** workload:
  - `x = workload_units / exact_monthly_bill * scale`
- Never plot a capped plan on a workload larger than its cap.
- Never compute unit cost at 100% cap utilization while titling the chart with a smaller workload.

## 3. Exact Model & Resolution Labeling
- Print the exact model tier and resolution next to every provider name (`Veo 3.1 Lite 720p`, `Veo 3.1 Fast`, `Nano Banana Pro 1K`, `FLUX Pro 1K`).
- Include same-model comparisons (e.g., Vertex AI Veo 3.1 Lite vs. Avatarity Veo 3.1 Lite) so critics cannot dismiss the gap as apples-to-oranges.

## 4. Objective, Verifiable Y-Axis Only
- Use Y-axis bands that any reader can check on each provider's documentation in 30 seconds:
  - Billing structure (`flat monthly quota + bundled APIs` vs. `pay-per-second` vs. `credit router`)
  - Model family & capability count
  - Documented retry / failed-render billing policy
  - Stack integration count (single flat plan vs. multi-vendor metered APIs)
- **Never invent uptime/stability percentages** (`97.5%`, `90–95%`) unless you ran and published a real multi-provider live benchmark log.

## 5. Directional Clarity
- For 2D comparison charts: orient X so **further right = better value** (more output per `$10` / `$100` / `$1,000`) and Y so **higher = stronger structure/capability**, placing the winning tier naturally at the **top right**.
- For 3D risk/safety graphs: orient Y so **higher & green = safer (low risk)** and **lower & red = riskier (high risk)**, matching natural human intuition ("up + right + green = best").
