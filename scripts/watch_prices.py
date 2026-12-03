#!/usr/bin/env python3
"""
Marketing Graphics Forge — Event-Triggered Live Price-Diff Watcher.

Fetches current OpenRouter live LLM pricing, compares against the previous
baseline snapshot (`data/openrouter-top-summary.json`), and flags:
  - Newly launched models from tracked flagship labs
  - Price drops or hikes exceeding `--min-pct-change` (default 5%)

Designed for cron / swarm triggers: when `alertCount > 0`, an autonomous agent
immediately knows a breaking pricing story just happened and can regenerate
fresh viral graphics & explainers the same hour.

Example:
  python scripts/watch_prices.py --baseline data/openrouter-top-summary.json --update-baseline
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BASELINE = REPO_ROOT / "data" / "openrouter-top-summary.json"
TRACKED_VENDORS = ("openai/", "anthropic/", "google/", "deepseek/", "x-ai/", "meta-llama/", "qwen/", "mistralai/")


def fetch_openrouter_models(timeout: int = 25) -> List[Dict[str, Any]]:
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/models",
        headers={"User-Agent": "MarketingGraphicsForge/3.0 (+https://github.com/konradschrein-star/marketing-graphics-forge)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8", errors="replace"))
            return payload.get("data", []) if isinstance(payload, dict) else []
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Failed to reach OpenRouter API: {exc}") from exc


def normalize_models(raw_models: List[Dict[str, Any]], budget: float = 10.0, tokens_per_book: int = 100000) -> Dict[str, Dict[str, Any]]:
    indexed: Dict[str, Dict[str, Any]] = {}
    for m in raw_models:
        mid = str(m.get("id", ""))
        if not mid.startswith(TRACKED_VENDORS):
            continue
        if any(s in mid for s in (":free", ":extended", ":nitro", ":floor", ":batch", "embed", "audio", "image", "whisper", "tts", "moderation", "guard", "realtime")):
            continue
        pricing = m.get("pricing") or {}
        try:
            p_in = float(pricing.get("prompt", 0) or 0) * 1_000_000.0
            p_out = float(pricing.get("completion", 0) or 0) * 1_000_000.0
        except (TypeError, ValueError):
            continue
        if p_out <= 0:
            continue
        indexed[mid] = {
            "id": mid,
            "name": str(m.get("name", mid)),
            "created": int(m.get("created", 0) or 0),
            "inputPer1M": round(p_in, 4),
            "outputPer1M": round(p_out, 4),
            "booksForBudget": round((budget / (p_out / 1_000_000.0)) / float(tokens_per_book), 2),
        }
    return indexed


def diff_prices(baseline_path: Path, min_pct_change: float = 5.0, update_baseline: bool = False) -> Dict[str, Any]:
    raw_live = fetch_openrouter_models()
    live_map = normalize_models(raw_live)

    prev_map: Dict[str, Dict[str, Any]] = {}
    prev_fetched = None
    if baseline_path.is_file():
        prev_doc = json.loads(baseline_path.read_text(encoding="utf-8"))
        prev_fetched = prev_doc.get("fetchedAtUtc")
        for row in prev_doc.get("newest60", []):
            mid = row.get("id", "")
            if mid and ":batch" not in mid:
                prev_map[mid] = row

    price_changes: List[Dict[str, Any]] = []
    new_launches: List[Dict[str, Any]] = []
    newest_prev_ts = max((int(r.get("created", 0) or 0) for r in prev_map.values()), default=0)

    for mid, cur in live_map.items():
        if mid in prev_map:
            old_out = float(prev_map[mid].get("outputPer1M", 0) or 0)
            new_out = float(cur["outputPer1M"])
            if old_out > 0:
                pct = ((new_out - old_out) / old_out) * 100.0
                if abs(pct) >= min_pct_change:
                    price_changes.append(
                        {
                            "id": mid,
                            "name": cur["name"],
                            "oldOutputPer1M": old_out,
                            "newOutputPer1M": new_out,
                            "pctChange": round(pct, 2),
                            "direction": "price_drop" if pct < 0 else "price_hike",
                            "booksFor10": cur["booksForBudget"],
                        }
                    )
        elif newest_prev_ts > 0 and cur["created"] > newest_prev_ts:
            new_launches.append(cur)

    price_changes.sort(key=lambda x: abs(x["pctChange"]), reverse=True)
    new_launches.sort(key=lambda x: x["created"], reverse=True)

    recommendations: List[str] = []
    if new_launches:
        names = ", ".join(m["name"] for m in new_launches[:3])
        recommendations.append(f"Breaking launches detected ({names}) — regenerate `llm-hype-vs-value-quadrant` & `llm-what-10-buys`!")
    if price_changes:
        top = price_changes[0]
        recommendations.append(f"Price move on {top['name']} ({top['pctChange']:+.1f}%) — trigger fresh 3D Towers explainer!")

    now_iso = dt.datetime.now(dt.timezone.utc).isoformat()
    if update_baseline:
        rows_sorted = sorted(live_map.values(), key=lambda r: r["created"], reverse=True)
        out_doc = {
            "fetchedAtUtc": now_iso,
            "sourceUrl": "https://openrouter.ai/api/v1/models",
            "totalModelsOnOpenRouter": len(raw_live),
            "filteredCount": len(rows_sorted),
            "budgetUsd": 10.0,
            "tokensPerBook": 100000,
            "newest60": rows_sorted[:60],
        }
        baseline_path.parent.mkdir(parents=True, exist_ok=True)
        baseline_path.write_text(json.dumps(out_doc, indent=2, ensure_ascii=False), encoding="utf-8")

    return {
        "ok": True,
        "checkedAtUtc": now_iso,
        "baselineFetchedAtUtc": prev_fetched,
        "trackedLiveModels": len(live_map),
        "alertCount": len(price_changes) + len(new_launches),
        "newLaunches": new_launches[:15],
        "priceChanges": price_changes[:15],
        "recommendations": recommendations,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Watch live OpenRouter LLM pricing for breaking drops or launches")
    parser.add_argument("--baseline", default=str(DEFAULT_BASELINE))
    parser.add_argument("--min-pct-change", type=float, default=5.0)
    parser.add_argument("--update-baseline", action="store_true")
    parser.add_argument("--fail-on-alerts", action="store_true", help="Exit with code 3 when alerts are detected (useful for CI/cron)")
    args = parser.parse_args()

    report = diff_prices(Path(args.baseline).resolve(), min_pct_change=args.min_pct_change, update_baseline=args.update_baseline)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if args.fail_on_alerts and report["alertCount"] > 0:
        sys.exit(3)


if __name__ == "__main__":
    main()
