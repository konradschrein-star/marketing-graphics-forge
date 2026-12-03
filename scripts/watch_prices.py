#!/usr/bin/env python3
"""
Marketing Graphics Forge — Live Price-Drop & Release Announcement Watcher + Auto-Forge.

Fetches current OpenRouter live LLM pricing, compares against the previous
baseline snapshot (`data/openrouter-top-summary.json`), and flags:
  - Newly released models from tracked flagship labs
  - Price drops or hikes exceeding `--min-pct-change` (default 5%)

With `--auto-forge --out-dir <dir>`, automatically generates minimalist,
schema-validated, QC-checked PNG announcements (`dumbbell` for price changes,
`bubbles` for new model releases) ready for autonomous posting queues.

Examples:
  python scripts/watch_prices.py --min-pct-change 5
  python scripts/watch_prices.py --auto-forge --out-dir out/price-updates --theme avatarity-light
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
DEFAULT_BASELINE = REPO_ROOT / "data" / "openrouter-top-summary.json"
TRACKED_VENDORS = ("openai/", "anthropic/", "google/", "deepseek/", "x-ai/", "meta-llama/", "qwen/", "mistralai/")

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from collect_data import lint_spec_file  # noqa: E402
from qc import qc_image  # noqa: E402
from validate_spec import validate_spec_file  # noqa: E402


def short_model_name(raw_name: str) -> str:
    """Turn 'Anthropic: Claude 4.5 Sonnet (2026-11)' into crisp 'Claude 4.5 Sonnet'."""
    name = raw_name.split(":", 1)[-1].strip()
    name = re.sub(r"\s*\([^)]*\)\s*", " ", name).strip()
    words = name.split()
    return " ".join(words[:3]) if len(words) > 3 else name


def fmt_price(p: float) -> str:
    if p >= 10:
        return f"${p:g}"
    if p >= 1:
        return f"${p:.2f}".rstrip("0").rstrip(".")
    return f"${p:.2f}"


def fetch_openrouter_models(timeout: int = 25) -> List[Dict[str, Any]]:
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/models",
        headers={"User-Agent": "MarketingGraphicsForge/4.0 (+https://github.com/konradschrein-star/marketing-graphics-forge)"},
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


def forge_announcement_asset(
    mode: str,
    spec_obj: Dict[str, Any],
    out_dir: Path,
    stem: str,
    theme: str,
    scale: float,
) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    spec_path = out_dir / f"{stem}.json"
    png_path = out_dir / f"{stem}.png"
    spec_path.write_text(json.dumps(spec_obj, indent=2, ensure_ascii=False), encoding="utf-8")

    val = validate_spec_file(spec_path)
    lint_issues = lint_spec_file(spec_path)
    if not val["ok"] or lint_issues:
        return {
            "ok": False,
            "mode": mode,
            "specPath": str(spec_path),
            "schemaErrors": val["errors"],
            "lintIssues": lint_issues,
        }

    cmd = [
        sys.executable,
        str(SCRIPTS_DIR / "forge.py"),
        mode,
        "--spec",
        str(spec_path),
        "--out",
        str(png_path),
        "--theme",
        theme,
        "--scale",
        str(scale),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        return {"ok": False, "mode": mode, "specPath": str(spec_path), "error": (proc.stdout + proc.stderr)[-600:]}

    qc = qc_image(png_path, spec_path=spec_path, max_age_days=30)
    return {
        "ok": qc["ok"],
        "mode": mode,
        "specPath": str(spec_path),
        "pngPath": str(png_path),
        "qc": {"ok": qc["ok"], "resolution": f"{qc['pixels']['width']}x{qc['pixels']['height']}", "visibleWordCount": qc["spec"].get("visibleWordCount")},
    }


def auto_forge_updates(
    report: Dict[str, Any],
    live_map: Dict[str, Dict[str, Any]],
    out_dir: Path,
    theme: str = "avatarity-light",
    scale: float = 2.0,
) -> List[Dict[str, Any]]:
    """Build minimalist, QC-checked announcement graphics for live price changes & new releases."""
    forged: List[Dict[str, Any]] = []
    now_iso = report["checkedAtUtc"]
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d")

    # 1. Price-Change Announcement -> Dumbbell Before/After Gap Chart
    changes = report.get("priceChanges") or []
    if len(changes) >= 2:
        picked = changes[:5]
        items = []
        for c in picked:
            is_drop = c["pctChange"] < 0
            items.append(
                {
                    "name": short_model_name(c["name"]),
                    "fromValue": c["oldOutputPer1M"],
                    "fromLabel": fmt_price(c["oldOutputPer1M"]),
                    "toValue": c["newOutputPer1M"],
                    "toLabel": fmt_price(c["newOutputPer1M"]),
                    "deltaLabel": f"{c['pctChange']:+.0f}%",
                    "tone": "good" if is_drop else "warn",
                    "featured": is_drop and c == picked[0],
                }
            )
        all_prices = [v for c in picked for v in (c["oldOutputPer1M"], c["newOutputPer1M"]) if v > 0]
        use_log = len(all_prices) >= 2 and (max(all_prices) / min(all_prices) >= 8.0)
        spec_obj = {
            "mode": "dumbbell",
            "title": "AI Model Price Updates",
            "subtitle": "",
            "fromLegend": "Old / 1M",
            "toLegend": "New / 1M",
            **({"scale": "log", "xMin": round(min(all_prices) * 0.65, 4), "xMax": round(max(all_prices) * 1.35, 2)} if use_log else {}),
            "footnote": "",
            "watermark": "AVATARITY.DEV",
            "provenance": {
                "collectedAtUtc": now_iso,
                "sourceUrls": ["https://openrouter.ai/api/v1/models"],
                "notes": "Auto-generated from live OpenRouter output token price changes.",
            },
            "items": items,
        }
        forged.append(forge_announcement_asset("dumbbell", spec_obj, out_dir, f"price-updates-{stamp}", theme, scale))

    # 2. New Model Releases -> Scale Bubbles comparing Books Written for $10
    launches = report.get("newLaunches") or []
    if launches:
        # Compare newest launches (up to 3) + 2 anchor benchmarks (cheapest + flagship)
        chosen: List[Dict[str, Any]] = []
        seen_ids: set[str] = set()
        for m in launches[:3]:
            chosen.append({**m, "_isNew": True})
            seen_ids.add(m["id"])

        # Add flagship anchor (~$15-$40) and budget anchor if room
        anchors = sorted(live_map.values(), key=lambda x: x["outputPer1M"], reverse=True)
        for cand in anchors:
            if len(chosen) >= 5:
                break
            if cand["id"] not in seen_ids and cand["outputPer1M"] >= 10.0:
                chosen.append({**cand, "_isNew": False})
                seen_ids.add(cand["id"])
                break
        for cand in reversed(anchors):
            if len(chosen) >= 5:
                break
            if cand["id"] not in seen_ids and cand["outputPer1M"] <= 1.0:
                chosen.append({**cand, "_isNew": False})
                seen_ids.add(cand["id"])
                break

        if len(chosen) >= 2:
            chosen.sort(key=lambda x: x["booksForBudget"])
            max_books = max(x["booksForBudget"] for x in chosen)
            b_items = []
            for m in chosen:
                bk = m["booksForBudget"]
                lbl = f"{int(round(bk))}" if bk >= 10 else f"{bk:.1f}"
                b_items.append(
                    {
                        "name": short_model_name(m["name"]),
                        "value": max(0.5, bk),
                        "valueLabel": lbl,
                        "featured": bool(m["_isNew"] or bk == max_books),
                    }
                )
            spec_obj = {
                "mode": "bubbles",
                "title": "New AI Releases — Books for $10",
                "subtitle": "",
                "pill": "",
                "date": "",
                "footnote": "",
                "layout": "row",
                "watermark": "AVATARITY.DEV",
                "provenance": {
                    "collectedAtUtc": now_iso,
                    "sourceUrls": ["https://openrouter.ai/api/v1/models"],
                    "notes": "Auto-generated on new OpenRouter model release. 1 book = 100K output tokens.",
                },
                "items": b_items,
            }
            forged.append(forge_announcement_asset("bubbles", spec_obj, out_dir, f"new-releases-{stamp}", theme, scale))

    return forged


def diff_prices(
    baseline_path: Path,
    min_pct_change: float = 5.0,
    update_baseline: bool = False,
    auto_forge_dir: Optional[Path] = None,
    theme: str = "avatarity-light",
    scale: float = 2.0,
) -> Dict[str, Any]:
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
        names = ", ".join(short_model_name(m["name"]) for m in new_launches[:3])
        recommendations.append(f"New releases detected ({names}) — update quadrant or bubble comparison.")
    if price_changes:
        top = price_changes[0]
        recommendations.append(f"Price update on {short_model_name(top['name'])} ({top['pctChange']:+.1f}%) — render dumbbell price-change graphic.")

    now_iso = dt.datetime.now(dt.timezone.utc).isoformat()
    report: Dict[str, Any] = {
        "ok": True,
        "checkedAtUtc": now_iso,
        "baselineFetchedAtUtc": prev_fetched,
        "trackedLiveModels": len(live_map),
        "alertCount": len(price_changes) + len(new_launches),
        "newLaunches": new_launches[:15],
        "priceChanges": price_changes[:15],
        "recommendations": recommendations,
        "forgedAssets": [],
    }

    if auto_forge_dir is not None and report["alertCount"] > 0:
        report["forgedAssets"] = auto_forge_updates(report, live_map, auto_forge_dir, theme=theme, scale=scale)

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

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Watch live OpenRouter LLM pricing for price drops & new model releases")
    parser.add_argument("--baseline", default=str(DEFAULT_BASELINE))
    parser.add_argument("--min-pct-change", type=float, default=5.0)
    parser.add_argument("--update-baseline", action="store_true")
    parser.add_argument("--auto-forge", action="store_true", help="Automatically generate & QC minimalist announcement PNGs when updates are detected")
    parser.add_argument("--out-dir", default="out/price-updates", help="Output directory when --auto-forge is enabled")
    parser.add_argument("--theme", default="avatarity-light")
    parser.add_argument("--scale", type=float, default=2.0)
    parser.add_argument("--fail-on-alerts", action="store_true", help="Exit with code 3 when updates are detected (useful for CI/cron)")
    args = parser.parse_args()

    auto_dir = Path(args.out_dir).resolve() if args.auto_forge else None
    report = diff_prices(
        Path(args.baseline).resolve(),
        min_pct_change=args.min_pct_change,
        update_baseline=args.update_baseline,
        auto_forge_dir=auto_dir,
        theme=args.theme,
        scale=args.scale,
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if args.fail_on_alerts and report["alertCount"] > 0:
        sys.exit(3)


if __name__ == "__main__":
    main()
