#!/usr/bin/env python3
"""
Marketing Graphics Forge — Data Collection, Normie Translation & Jargon Linter CLI.

Commands:
  collect-llms  Fetch live LLM pricing directly from OpenRouter's public models API,
                save raw provenance JSON, and compute normie metrics (e.g. how many
                300-page books $10 buys you).
  derive        Convert a raw provider rate-card JSON/CSV into normie-friendly metrics
                (e.g., "What $30 buys you", "Full YouTube videos per budget") and emit
                a ready-to-render `budget` or `towers` JSON spec.
  fetch         Fetch a public JSON/CSV endpoint or pricing page with caching and
                provenance metadata (source URL + UTC timestamp).
  lint          Scan one or more chart spec JSON files for overly scientific, nerdy,
                or corporate jargon that loses normal X/Twitter readers.

Examples:
  python scripts/collect_data.py collect-llms --out data/openrouter-models-live.json
  python scripts/collect_data.py lint --specs specs/
  python scripts/collect_data.py derive --input data/video-rates.json --budget 30 --out specs/what-30-buys.json
  python scripts/collect_data.py fetch --url https://example.com/pricing.json --out data/raw.json
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Words/phrases that sound like an academic paper or enterprise SaaS PDF.
BANNED_JARGON: Dict[str, str] = {
    "workload": "how many videos you make (e.g. '30 Shorts' or '$30/mo')",
    "pipeline": "workflow or videos",
    "infrastructure": "platform or tool",
    "telemetry": "real numbers / stats",
    "orchestration": "automation",
    "serverless": "pay-per-clip API",
    "multi-model host": "API host",
    "credit router": "credit site",
    "capabilities": "what you get",
    "throughput": "speed",
    "deterministic": "exact / reliable",
    "utilization": "usage",
    "parameters": "settings",
    "amortized": "average",
    "concurrency": "videos at once",
    "per-unit": "per video / per image",
    "ypp": "YouTube monetization",
    "dmca": "copyright strikes",
}


def fetch_source(url: str, out_path: Path, timeout: int = 20) -> Dict[str, Any]:
    """Fetch a public URL safely and save raw payload + provenance metadata."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "MarketingGraphicsForge/1.2 (+https://github.com/konradschrein-star/marketing-graphics-forge)"
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw_bytes = resp.read()
            content_type = resp.headers.get("Content-Type", "")
            status = getattr(resp, "status", 200)
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Failed to fetch {url}: {exc}") from exc

    text = raw_bytes.decode("utf-8", errors="replace")
    parsed: Any = text
    if "json" in content_type.lower() or url.lower().endswith(".json"):
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            parsed = text

    envelope = {
        "fetchedAtUtc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "sourceUrl": url,
        "httpStatus": status,
        "contentType": content_type,
        "data": parsed,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(envelope, indent=2, ensure_ascii=False), encoding="utf-8")
    return envelope


def load_rate_rows(input_path: Path) -> List[Dict[str, Any]]:
    """Load provider pricing rows from CSV or JSON."""
    if input_path.suffix.lower() == ".csv":
        with input_path.open("r", encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return payload
    return payload.get("providers") or payload.get("rows") or []


def derive_budget_spec(
    rows: List[Dict[str, Any]],
    budget: float,
    clip_seconds: float,
    clips_per_video: int,
    title: str,
    subtitle: str,
) -> Dict[str, Any]:
    """Turn raw per-second / monthly plan rates into a normie 'What $X Buys You' spec."""
    items: List[Dict[str, Any]] = []
    for r in rows:
        name = str(r["name"])
        plan_note = str(r.get("planNote", ""))
        featured = bool(r.get("featured", False))
        badge = str(r.get("badge", name[:2].upper()))
        extras = str(r.get("extras", ""))

        if r.get("flatClips") is not None:
            clips = int(round(float(r["flatClips"])))
        elif r.get("costPerSecond") is not None:
            cps = float(r["costPerSecond"])
            cost_per_clip = cps * clip_seconds
            clips = int(round(budget / cost_per_clip)) if cost_per_clip > 0 else 0
        elif r.get("costPerClip") is not None:
            cpc = float(r["costPerClip"])
            clips = int(round(budget / cpc)) if cpc > 0 else 0
        else:
            continue

        yt_videos = clips / clips_per_video
        if yt_videos < 0.75:
            human = "Less than 1 YouTube video"
        elif yt_videos < 1.5:
            human = "~1 YouTube video"
        elif yt_videos < 10:
            human = f"~{yt_videos:.1f} YouTube videos"
        else:
            human = f"{int(round(yt_videos))} full YouTube videos"

        items.append(
            {
                "name": name,
                "badge": badge,
                "planNote": plan_note,
                "clips": clips,
                "valueLabel": f"{clips:,} clips",
                "humanTranslation": f"{human}{(' ' + extras) if extras else ''}".strip(),
                "featured": featured,
                "sourceUrl": str(r.get("sourceUrl", "")),
            }
        )

    items.sort(key=lambda x: x["clips"], reverse=True)
    return {
        "mode": "budget",
        "title": title,
        "subtitle": subtitle,
        "budgetLabel": f"${budget:g}/mo budget",
        "date": dt.datetime.now(dt.timezone.utc).strftime("%B %Y"),
        "footnote": f"Verified published rates · {int(clip_seconds)}s clips · {clips_per_video} clips = one 8-min YouTube video",
        "watermark": "AVATARITY.DEV",
        "items": items,
    }


def extract_strings(obj: Any, path: str = "") -> List[Tuple[str, str]]:
    """Collect user-visible text fields from a JSON spec."""
    out: List[Tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("iconDataUrl", "image", "sourceUrl", "color", "mode", "pos", "chip", "tier"):
                continue
            out.extend(extract_strings(v, f"{path}.{k}" if path else k))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            out.extend(extract_strings(item, f"{path}[{idx}]"))
    elif isinstance(obj, str):
        clean = re.sub(r"<[^>]+>", " ", obj).strip()
        if clean:
            out.append((path, clean))
    return out


def lint_spec_file(spec_path: Path) -> List[Dict[str, str]]:
    """Flag overly scientific, nerdy, or wordy text inside a chart spec."""
    data = json.loads(spec_path.read_text(encoding="utf-8"))
    issues: List[Dict[str, str]] = []

    for field_path, text in extract_strings(data):
        lower = text.lower()
        for bad, replacement in BANNED_JARGON.items():
            if re.search(rf"\b{re.escape(bad)}\b", lower):
                issues.append(
                    {
                        "file": spec_path.name,
                        "field": field_path,
                        "rule": "normie_jargon",
                        "found": bad,
                        "suggestion": f"Replace '{bad}' with plain English: {replacement}",
                        "text": text[:110],
                    }
                )

        if field_path in ("subtitle", "subtitleHtml") and len(text.split()) > 18:
            issues.append(
                {
                    "file": spec_path.name,
                    "field": field_path,
                    "rule": "subtitle_too_long",
                    "found": f"{len(text.split())} words",
                    "suggestion": "Keep chart subtitles under 16 words so people read them in 1 second.",
                    "text": text[:110],
                }
            )

        if field_path in ("xTitle", "yTitle", "xAxis.titleHtml") and len(text.split()) > 8:
            issues.append(
                {
                    "file": spec_path.name,
                    "field": field_path,
                    "rule": "axis_too_scientific",
                    "found": f"{len(text.split())} words",
                    "suggestion": "Keep axis labels short & normie-readable (<= 6 words).",
                    "text": text[:110],
                }
            )

    return issues


def main() -> None:
    parser = argparse.ArgumentParser(description="Marketing Graphics Forge — Data Collection & Normie Copy Linter")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_fetch = sub.add_parser("fetch", help="Fetch a public URL into data/ with timestamp & provenance")
    p_fetch.add_argument("--url", required=True)
    p_fetch.add_argument("--out", required=True)

    p_llms = sub.add_parser("collect-llms", help="Fetch live LLM pricing from OpenRouter and summarize top models")
    p_llms.add_argument("--out", default="data/openrouter-models-live.json", help="Path to save raw OpenRouter provenance JSON")
    p_llms.add_argument("--summary-out", default="data/openrouter-top-summary.json", help="Path to save filtered top-model pricing summary")
    p_llms.add_argument("--budget", type=float, default=10.0, help="Dollar budget for normie book translation (default $10)")
    p_llms.add_argument("--tokens-per-book", type=int, default=100000, help="Output tokens per 300-page book (default 100K)")

    p_derive = sub.add_parser("derive", help="Derive a normie-friendly 'What $X Buys You' spec from raw rate rows")
    p_derive.add_argument("--input", required=True, help="Input CSV or JSON file with raw provider rates")
    p_derive.add_argument("--out", required=True, help="Output JSON spec path")
    p_derive.add_argument("--budget", type=float, default=30.0)
    p_derive.add_argument("--clip-seconds", type=float, default=8.0)
    p_derive.add_argument("--clips-per-video", type=int, default=60)
    p_derive.add_argument("--title", default="What $30 Actually Buys You in AI Video")
    p_derive.add_argument("--subtitle", default="Same budget. Real published plans. Counted in full 8-second clips.")

    p_lint = sub.add_parser("lint", help="Check chart spec JSON files for scientific/corporate jargon")
    p_lint.add_argument("--specs", required=True, help="Path to a spec JSON file or directory of specs")
    p_lint.add_argument("--strict", action="store_true", help="Exit non-zero if any jargon issues are found")

    args = parser.parse_args()

    if args.cmd == "fetch":
        env = fetch_source(args.url, Path(args.out).resolve())
        print(json.dumps({"ok": True, "url": args.url, "status": env["httpStatus"], "out": args.out}))
        return

    if args.cmd == "collect-llms":
        out_path = Path(args.out).resolve()
        summary_path = Path(args.summary_out).resolve()
        env = fetch_source("https://openrouter.ai/api/v1/models", out_path, timeout=30)
        models = env.get("data", {}).get("data", []) if isinstance(env.get("data"), dict) else []

        target_vendors = ("openai/", "anthropic/", "google/", "deepseek/", "x-ai/", "meta-llama/", "qwen/", "mistralai/")
        rows: List[Dict[str, Any]] = []
        for m in models:
            mid = str(m.get("id", ""))
            if not mid.startswith(target_vendors):
                continue
            if any(skip in mid for skip in (":free", ":extended", ":nitro", ":floor", "embed", "audio", "image", "whisper", "tts", "moderation", "guard", "realtime", "search")):
                continue
            pricing = m.get("pricing") or {}
            try:
                p_in = float(pricing.get("prompt", 0) or 0) * 1_000_000.0
                p_out = float(pricing.get("completion", 0) or 0) * 1_000_000.0
            except (TypeError, ValueError):
                continue
            if p_out <= 0:
                continue
            # Blended price assuming typical 3:1 input-to-output chat ratio (or pure output for writing books)
            blended_per_m = (p_in * 0.75) + (p_out * 0.25)
            books_for_budget = (args.budget / (p_out / 1_000_000.0)) / float(args.tokens_per_book)
            rows.append(
                {
                    "id": mid,
                    "name": str(m.get("name", mid)),
                    "created": int(m.get("created", 0) or 0),
                    "contextLength": int(m.get("context_length", 0) or 0),
                    "inputPer1M": round(p_in, 4),
                    "outputPer1M": round(p_out, 4),
                    "blendedPer1M": round(blended_per_m, 4),
                    "booksForBudget": round(books_for_budget, 2),
                }
            )

        rows.sort(key=lambda r: r["created"], reverse=True)
        summary = {
            "fetchedAtUtc": env["fetchedAtUtc"],
            "sourceUrl": env["sourceUrl"],
            "totalModelsOnOpenRouter": len(models),
            "filteredCount": len(rows),
            "budgetUsd": args.budget,
            "tokensPerBook": args.tokens_per_book,
            "newest60": rows[:60],
        }
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
        print(
            json.dumps(
                {
                    "ok": True,
                    "totalModels": len(models),
                    "filteredCount": len(rows),
                    "rawOut": str(out_path),
                    "summaryOut": str(summary_path),
                }
            )
        )
        return

    if args.cmd == "derive":
        rows = load_rate_rows(Path(args.input).resolve())
        spec = derive_budget_spec(
            rows=rows,
            budget=args.budget,
            clip_seconds=args.clip_seconds,
            clips_per_video=args.clips_per_video,
            title=args.title,
            subtitle=args.subtitle,
        )
        out_path = Path(args.out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({"ok": True, "items": len(spec["items"]), "out": str(out_path)}))
        return

    if args.cmd == "lint":
        target = Path(args.specs).resolve()
        files = [target] if target.is_file() else sorted(target.glob("*.json"))
        all_issues: List[Dict[str, str]] = []
        for f in files:
            all_issues.extend(lint_spec_file(f))
        print(json.dumps({"filesChecked": len(files), "issueCount": len(all_issues), "issues": all_issues}, indent=2))
        if args.strict and all_issues:
            sys.exit(2)


if __name__ == "__main__":
    main()
