#!/usr/bin/env python3
"""
Marketing Graphics Forge — Autonomous Swarm Campaign Runner.

Consumes a single `campaign.json` brief, executes:
  1. Optional live data collection / freshness refresh
  2. Strict schema validation + normie-jargon linting across all referenced specs
  3. Multi-theme static graphic rendering (`forge.py`) + autonomous image QC (`qc.py image`)
  4. Multi-aspect (`16:9` & `9:16`) animated explainer rendering (`build_explainer.py`) + video QC (`qc.py video`)
  5. Verified `manifest.json` emission (including an `aiosDistributionItems` array
     ready to pass straight into AI OS `distribution_batch` / `distribution_enqueue`)

Example:
  python scripts/run_campaign.py --brief campaigns/avatarity-swarm-example.json --out-dir out/campaign-run
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from collect_data import lint_spec_file  # noqa: E402
from qc import qc_image, qc_video  # noqa: E402
from validate_spec import validate_spec_file  # noqa: E402


def resolve_repo_path(p: str, base_dir: Path) -> Path:
    cand = Path(p)
    if cand.is_absolute():
        return cand
    if (base_dir / cand).exists():
        return (base_dir / cand).resolve()
    return (REPO_ROOT / cand).resolve()


def run_step(cmd: List[str]) -> Dict[str, Any]:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    stdout = (proc.stdout or "").strip()
    stderr = (proc.stderr or "").strip()
    parsed: Any = None
    if stdout:
        for line in reversed(stdout.splitlines()):
            line_s = line.strip()
            if line_s.startswith("{") and line_s.endswith("}"):
                try:
                    parsed = json.loads(line_s)
                    break
                except json.JSONDecodeError:
                    pass
    return {
        "returncode": proc.returncode,
        "parsed": parsed,
        "stdoutTail": stdout[-600:],
        "stderrTail": stderr[-600:],
    }


def execute_campaign(brief_path: Path, out_dir: Path, skip_videos: bool = False, vision_qc: bool = False) -> Dict[str, Any]:
    brief = json.loads(brief_path.read_text(encoding="utf-8"))
    base_dir = brief_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    campaign_name = str(brief.get("name", brief_path.stem))
    default_theme = brief.get("theme", "avatarity-light")
    max_age_days = int(brief.get("maxDataAgeDays", 30))

    assets: List[Dict[str, Any]] = []
    distribution_items: List[Dict[str, Any]] = []
    failures: List[Dict[str, Any]] = []

    # 1. Optional live collectors
    collector_results: List[Dict[str, Any]] = []
    for col in brief.get("collectors", []):
        if col == "collect-llms":
            res = run_step(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "collect_data.py"),
                    "collect-llms",
                    "--out",
                    str(REPO_ROOT / "data" / "openrouter-models-live.json"),
                    "--summary-out",
                    str(REPO_ROOT / "data" / "openrouter-top-summary.json"),
                ]
            )
            collector_results.append({"collector": col, "ok": res["returncode"] == 0, "result": res["parsed"]})
        elif col == "watch-prices":
            res = run_step([sys.executable, str(SCRIPTS_DIR / "watch_prices.py")])
            collector_results.append({"collector": col, "ok": res["returncode"] == 0, "result": res["parsed"]})
        elif col == "watch-prices-auto-forge":
            auto_dir = out_dir / "price-updates"
            res = run_step(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "watch_prices.py"),
                    "--auto-forge",
                    "--out-dir",
                    str(auto_dir),
                    "--theme",
                    str(default_theme),
                ]
            )
            collector_results.append({"collector": col, "ok": res["returncode"] == 0, "result": res["parsed"]})
            if isinstance(res["parsed"], dict):
                for fa in res["parsed"].get("forgedAssets", []):
                    if fa.get("ok") and fa.get("pngPath"):
                        assets.append({"id": f"auto-{Path(fa['pngPath']).stem}", "kind": "image", "mode": fa["mode"], "theme": default_theme, "path": fa["pngPath"], "spec": fa["specPath"], "qcOk": True, "qc": fa.get("qc", {}), "platforms": ["x", "linkedin"], "copy": "Live OpenRouter AI model pricing update."})
                        distribution_items.append({"id": f"auto-{Path(fa['pngPath']).stem}", "mediaType": "image", "mediaPath": fa["pngPath"], "platforms": ["x", "linkedin"], "caption": "Live OpenRouter AI model pricing update."})

    # 2. Static Graphics Jobs
    for idx, job in enumerate(brief.get("staticJobs", [])):
        spec_path = resolve_repo_path(job["spec"], base_dir)
        theme = job.get("theme", default_theme)
        scale = float(job.get("scale", 2.0))
        dataset_path = resolve_repo_path(job["dataset"], base_dir) if job.get("dataset") else None
        out_name = job.get("outputName") or f"{spec_path.stem}-{theme}.png"
        out_path = out_dir / "static" / out_name

        val = validate_spec_file(spec_path)
        jargon = lint_spec_file(spec_path)
        if not val["ok"] or jargon:
            fail = {
                "job": job.get("id", f"static-{idx}"),
                "stage": "preflight",
                "spec": str(spec_path),
                "schemaErrors": val["errors"],
                "jargonIssues": jargon,
                "fix_hints": val["fix_hints"] + [f"{j['field']}: {j['suggestion']}" for j in jargon],
            }
            failures.append(fail)
            continue

        mode = val["mode"]
        cmd = [
            sys.executable,
            str(SCRIPTS_DIR / "forge.py"),
            mode,
            "--spec",
            str(spec_path),
            "--out",
            str(out_path),
            "--scale",
            str(scale),
            "--theme",
            str(theme),
        ]
        render_res = run_step(cmd)
        if render_res["returncode"] != 0:
            failures.append(
                {
                    "job": job.get("id", f"static-{idx}"),
                    "stage": "render",
                    "spec": str(spec_path),
                    "details": render_res["parsed"] or render_res["stderrTail"],
                }
            )
            continue

        qc_res = qc_image(
            image_path=out_path,
            spec_path=spec_path,
            dataset_path=dataset_path,
            max_age_days=max_age_days,
            vision_qc=vision_qc,
        )
        entry = {
            "id": job.get("id", f"static-{idx}"),
            "kind": "image",
            "mode": mode,
            "theme": theme,
            "path": str(out_path),
            "spec": str(spec_path),
            "qcOk": qc_res["ok"],
            "qc": qc_res,
            "platforms": job.get("platforms", ["x", "linkedin"]),
            "copy": job.get("copy", ""),
        }
        assets.append(entry)
        if qc_res["ok"]:
            distribution_items.append(
                {
                    "id": entry["id"],
                    "mediaType": "image",
                    "mediaPath": str(out_path),
                    "platforms": entry["platforms"],
                    "caption": entry["copy"],
                }
            )
        else:
            failures.append({"job": entry["id"], "stage": "qc", "errors": qc_res["errors"], "fix_hints": qc_res["fix_hints"]})

    # 2b. Optional Carousel Jobs
    for idx, job in enumerate(brief.get("carouselJobs", [])):
        spec_path = resolve_repo_path(job["spec"], base_dir)
        theme = job.get("theme", default_theme)
        scale = float(job.get("scale", 2.0))
        job_id = job.get("id", f"carousel-{idx}")
        car_dir = out_dir / "carousels" / job_id

        val = validate_spec_file(spec_path)
        lint_issues = lint_spec_file(spec_path)
        if not val["ok"] or lint_issues:
            failures.append({"job": job_id, "stage": "carousel_preflight", "spec": str(spec_path), "schemaErrors": val["errors"], "lintIssues": lint_issues})
            continue

        render_res = run_step(
            [
                sys.executable,
                str(SCRIPTS_DIR / "forge.py"),
                "carousel",
                "--spec",
                str(spec_path),
                "--out-dir",
                str(car_dir),
                "--scale",
                str(scale),
                "--theme",
                str(theme),
            ]
        )
        if render_res["returncode"] != 0 or not isinstance(render_res["parsed"], dict):
            failures.append({"job": job_id, "stage": "carousel_render", "spec": str(spec_path), "details": render_res["stderrTail"] or render_res["stdoutTail"]})
            continue

        slide_paths = [s["path"] for s in render_res["parsed"].get("slides", [])]
        slide_qcs = [qc_image(Path(sp), max_age_days=max_age_days, vision_qc=vision_qc) for sp in slide_paths]
        car_ok = bool(slide_paths) and all(sq["ok"] for sq in slide_qcs)
        entry = {
            "id": job_id,
            "kind": "carousel",
            "mode": "carousel",
            "theme": theme,
            "dir": str(car_dir),
            "slidePaths": slide_paths,
            "spec": str(spec_path),
            "qcOk": car_ok,
            "platforms": job.get("platforms", ["linkedin", "x"]),
            "copy": job.get("copy", ""),
        }
        assets.append(entry)
        if car_ok:
            distribution_items.append(
                {
                    "id": job_id,
                    "mediaType": "carousel",
                    "mediaPaths": slide_paths,
                    "platforms": entry["platforms"],
                    "caption": entry["copy"],
                }
            )
        else:
            failures.append({"job": job_id, "stage": "carousel_qc", "errors": [e for sq in slide_qcs for e in sq["errors"]]})

    # 3. Animated Explainer Jobs
    if not skip_videos:
        for idx, job in enumerate(brief.get("videoJobs", [])):
            spec_path = resolve_repo_path(job["spec"], base_dir)
            engine = str(job["engine"])
            aspect = str(job.get("aspect", "16:9"))
            theme = job.get("theme", default_theme)
            job_id = job.get("id", f"video-{idx}")
            proj_dir = out_dir / "projects" / job_id
            out_name = job.get("outputName") or f"{job_id}.mp4"
            out_mp4 = out_dir / "videos" / out_name

            cmd = [
                sys.executable,
                str(SCRIPTS_DIR / "build_explainer.py"),
                "--engine",
                engine,
                "--spec",
                str(spec_path),
                "--project-dir",
                str(proj_dir),
                "--aspect",
                aspect,
                "--theme",
                str(theme),
                "--render",
                "--out-mp4",
                str(out_mp4),
            ]
            render_res = run_step(cmd)
            if render_res["returncode"] != 0 or not out_mp4.is_file():
                failures.append(
                    {
                        "job": job_id,
                        "stage": "video_render",
                        "spec": str(spec_path),
                        "details": render_res["stderrTail"] or render_res["stdoutTail"],
                    }
                )
                continue

            qc_res = qc_video(video_path=out_mp4, spec_path=spec_path, vision_qc=vision_qc)
            entry = {
                "id": job_id,
                "kind": "video",
                "engine": engine,
                "aspect": aspect,
                "theme": theme,
                "path": str(out_mp4),
                "spec": str(spec_path),
                "qcOk": qc_res["ok"],
                "qc": qc_res,
                "platforms": job.get("platforms", ["x", "youtube_shorts", "reels"] if aspect == "9:16" else ["x", "linkedin"]),
                "copy": job.get("copy", ""),
            }
            assets.append(entry)
            if qc_res["ok"]:
                distribution_items.append(
                    {
                        "id": entry["id"],
                        "mediaType": "video",
                        "mediaPath": str(out_mp4),
                        "aspect": aspect,
                        "platforms": entry["platforms"],
                        "caption": entry["copy"],
                    }
                )
            else:
                failures.append({"job": job_id, "stage": "video_qc", "errors": qc_res["errors"], "fix_hints": qc_res["fix_hints"]})

    # 4. Campaign Visual Diversity & Taste Audit (prevents monotonous bar/line-only feeds)
    static_modes = [a["mode"] for a in assets if a.get("kind") == "image" and a.get("mode")]
    unique_modes = len(set(static_modes))
    consecutive_dupes = sum(1 for i in range(1, len(static_modes)) if static_modes[i] == static_modes[i - 1])
    taste_warnings: List[str] = []
    if len(static_modes) >= 3 and unique_modes < 3:
        taste_warnings.append(f"Low visual variety: only {unique_modes} distinct format(s) across {len(static_modes)} static posts — rotate in sankey, treemap, bubbles, dumbbell, bump, funnel, waterfall, or slope.")
    if consecutive_dupes > 0:
        taste_warnings.append(f"Found {consecutive_dupes} back-to-back repeated static format(s) — reorder or vary visual shapes for stronger feed stop-rate.")
    diversity_score = round((unique_modes / max(1, len(static_modes))) * 100.0, 1) if static_modes else 100.0

    manifest = {
        "ok": len(failures) == 0,
        "campaign": campaign_name,
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "theme": default_theme,
        "collectors": collector_results,
        "totalAssets": len(assets),
        "approvedCount": len(distribution_items),
        "failureCount": len(failures),
        "campaignTasteAudit": {
            "staticModeSequence": static_modes,
            "uniqueStaticModes": unique_modes,
            "diversityScorePct": diversity_score,
            "warnings": taste_warnings,
        },
        "assets": assets,
        "failures": failures,
        "aiosDistributionItems": distribution_items,
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    manifest["manifestPath"] = str(manifest_path)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Execute an autonomous marketing graphics + explainer campaign brief")
    parser.add_argument("--brief", required=True, help="Path to campaign.json brief")
    parser.add_argument("--out-dir", required=True, help="Directory for rendered outputs and manifest.json")
    parser.add_argument("--skip-videos", action="store_true", help="Run only static jobs (fast verification mode)")
    parser.add_argument("--vision-qc", action="store_true", help="Enable VLM visual critic via Gemini API")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any job fails QC")
    args = parser.parse_args()

    manifest = execute_campaign(
        brief_path=Path(args.brief).resolve(),
        out_dir=Path(args.out_dir).resolve(),
        skip_videos=args.skip_videos,
        vision_qc=args.vision_qc,
    )
    print(
        json.dumps(
            {
                "ok": manifest["ok"],
                "campaign": manifest["campaign"],
                "approvedCount": manifest["approvedCount"],
                "failureCount": manifest["failureCount"],
                "manifestPath": manifest["manifestPath"],
            },
            indent=2,
        )
    )
    if args.strict and not manifest["ok"]:
        sys.exit(2)


if __name__ == "__main__":
    main()
