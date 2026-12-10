#!/usr/bin/env python3
"""
Marketing Graphics Forge — Unified Autonomous Agent Entrypoint (v4.1).

Single zero-friction CLI designed for unsupervised agent swarms to produce
tasteful, billboard-minimalist graphics, carousels, and animated explainers
with built-in engine selection, optional auto-trimming, rendering, and strict QC.

Subcommands:
  recommend   Pick the top 2 visual engines + minimal JSON skeleton for a story goal.
  produce     Validate, lint (optional --auto-trim), render (static / carousel / animated),
              and run strict QC in a single self-verifying command.
  doctor      Verify Chrome/Playwright, ffmpeg/ffprobe, local offline fonts & Three.js,
              and schema registry health.

Examples:
  python scripts/agent_forge.py doctor
  python scripts/agent_forge.py recommend --goal "expose hidden fees on a $35 plan" --items 4
  python scripts/agent_forge.py produce --spec specs/real-cost-waterfall.json --out out/wf.png --auto-trim
  python scripts/agent_forge.py produce --spec specs/ai-video-rank-race-bump.json --out out/bump.png --animate --out-mp4 out/bump.mp4
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
CATALOG_PATH = REPO_ROOT / "catalog" / "engines.json"
VENDOR_DIR = REPO_ROOT / "vendor"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from collect_data import REDUNDANT_AXIS_RE, count_visible_words, lint_spec_file  # noqa: E402
from forge import find_chrome, find_three_dir  # noqa: E402
from qc import qc_image, qc_video  # noqa: E402
from validate_spec import validate_spec_file  # noqa: E402


def recommend_engine(goal: str, item_count: int = 5, prefer_animated: bool = False) -> Dict[str, Any]:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    q = goal.lower()
    q_tokens = set(re.sub(r"[^a-z0-9]+", " ", q).split())
    scored: List[tuple[float, Dict[str, Any]]] = []

    for eng in catalog.get("engines", []):
        score = 0.0
        for kw in eng.get("keywords", []):
            if kw.lower() in q:
                score += 4.5 if " " in kw else 2.5
        for cat in eng.get("categories", []):
            if set(cat.replace("_", " ").split()) & q_tokens:
                score += 2.0
        if eng["mode"] in q_tokens:
            score += 5.0
        lo, hi = eng.get("idealItemCount", [2, 8])
        score += 1.0 if lo <= item_count <= hi else -0.75
        if prefer_animated:
            score += 2.5 if eng.get("animatedEngine") else -1.5
        scored.append((score, eng))

    scored.sort(key=lambda x: x[0], reverse=True)
    return {
        "ok": True,
        "goal": goal,
        "itemCount": item_count,
        "preferAnimated": prefer_animated,
        "designPrinciples": catalog.get("designPrinciples", []),
        "recommendations": [eng for _, eng in scored[:2]],
    }


def _strip_heading_period(val: str) -> str:
    """Remove awkward trailing periods from headings (preserving domains & ellipses)."""
    parts = re.split(r"(<br\s*/?>)", val, flags=re.IGNORECASE)
    out: List[str] = []
    for part in parts:
        if re.match(r"(?i)^<br\s*/?>$", part):
            out.append(part)
            continue
        clean = re.sub(r"<[^>]+>", "", part).strip()
        if clean.endswith(".") and not clean.endswith("..."):
            # Strip trailing dot only at the end of visible text in this line
            part = re.sub(r"\.(\s*(?:</[^>]+>\s*)*)$", r"\1", part)
        out.append(part)
    return "".join(out)


def auto_trim_spec(spec_path: Path) -> List[str]:
    """Safely fix common agent taste slips (trailing heading dots, duplicate quadrant coords)."""
    data = json.loads(spec_path.read_text(encoding="utf-8"))
    changes: List[str] = []

    if isinstance(data.get("title"), str):
        fixed = _strip_heading_period(data["title"])
        if fixed != data["title"]:
            data["title"] = fixed
            changes.append("Stripped trailing period from title")

    exp = data.get("explainer")
    if isinstance(exp, dict):
        for i, ch in enumerate(exp.get("chapters") or []):
            if isinstance(ch, dict) and isinstance(ch.get("headline"), str):
                fixed = _strip_heading_period(ch["headline"])
                if fixed != ch["headline"]:
                    ch["headline"] = fixed
                    changes.append(f"Stripped trailing period from explainer.chapters[{i}].headline")
        for i, bt in enumerate(exp.get("beats") or []):
            if isinstance(bt, dict) and isinstance(bt.get("title"), str):
                fixed = _strip_heading_period(bt["title"])
                if fixed != bt["title"]:
                    bt["title"] = fixed
                    changes.append(f"Stripped trailing period from explainer.beats[{i}].title")
        ec = exp.get("endCard")
        if isinstance(ec, dict) and isinstance(ec.get("headlineHtml"), str):
            fixed = _strip_heading_period(ec["headlineHtml"])
            if fixed != ec["headlineHtml"]:
                ec["headlineHtml"] = fixed
                changes.append("Stripped trailing period from explainer.endCard.headlineHtml")

    if data.get("mode") == "quadrant":
        for i, it in enumerate(data.get("items") or []):
            if isinstance(it, dict) and isinstance(it.get("meta"), str) and REDUNDANT_AXIS_RE.search(it["meta"]):
                it["meta"] = ""
                changes.append(f"Removed duplicate axis coordinates from items[{i}].meta")

    if data.get("mode") == "tutorial":
        sc = data.get("settingsCard")
        if isinstance(sc, dict) and isinstance(sc.get("title"), str):
            fixed = _strip_heading_period(sc["title"])
            if fixed != sc["title"]:
                sc["title"] = fixed
                changes.append("Stripped trailing period from settingsCard.title")

    if data.get("mode") == "carousel":
        for i, sl in enumerate(data.get("slides") or []):
            if isinstance(sl, dict):
                for key in ("headline", "headlineHtml"):
                    if isinstance(sl.get(key), str):
                        fixed = _strip_heading_period(sl[key])
                        if fixed != sl[key]:
                            sl[key] = fixed
                            changes.append(f"Stripped trailing period from slides[{i}].{key}")

    if changes:
        spec_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return changes


def run_cli_json(cmd: List[str]) -> Dict[str, Any]:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    out = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()
    for line in reversed(out.splitlines()):
        s = line.strip()
        if s.startswith("{") and s.endswith("}"):
            try:
                parsed = json.loads(s)
                parsed.setdefault("ok", proc.returncode == 0)
                return parsed
            except json.JSONDecodeError:
                pass
    return {"ok": proc.returncode == 0, "returncode": proc.returncode, "stdoutTail": out[-800:], "stderrTail": err[-800:]}


def produce_asset(
    spec_path: Path,
    out_path: Optional[Path] = None,
    out_dir: Optional[Path] = None,
    theme: str = "avatarity-light",
    scale: float = 2.0,
    auto_trim: bool = False,
    animate: bool = False,
    aspect: str = "16:9",
    project_dir: Optional[Path] = None,
    out_mp4: Optional[Path] = None,
    dataset_path: Optional[Path] = None,
    vision_qc: bool = False,
) -> Dict[str, Any]:
    trimmed_notes = auto_trim_spec(spec_path) if auto_trim else []

    val = validate_spec_file(spec_path)
    lint_issues = lint_spec_file(spec_path)
    if not val["ok"] or lint_issues:
        hints = list(val["fix_hints"]) + [f"{j['field']}: {j['suggestion']}" for j in lint_issues]
        return {
            "ok": False,
            "stage": "preflight",
            "spec": str(spec_path),
            "autoTrimApplied": trimmed_notes,
            "schemaErrors": val["errors"],
            "lintIssues": lint_issues,
            "fix_hints": list(dict.fromkeys(hints)),
        }

    mode = str(val["mode"])
    spec_data = json.loads(spec_path.read_text(encoding="utf-8"))
    outputs: Dict[str, Any] = {}
    qc_reports: Dict[str, Any] = {}
    all_ok = True

    if mode == "carousel":
        target_dir = out_dir or (out_path.parent / spec_path.stem if out_path else REPO_ROOT / "out" / spec_path.stem)
        res = run_cli_json(
            [
                sys.executable,
                str(SCRIPTS_DIR / "forge.py"),
                "carousel",
                "--spec",
                str(spec_path),
                "--out-dir",
                str(target_dir),
                "--theme",
                theme,
                "--scale",
                str(scale),
            ]
        )
        outputs["carousel"] = res
        if not res.get("ok"):
            all_ok = False
        else:
            slide_qcs = []
            for sl in res.get("slides", []):
                sq = qc_image(Path(sl["path"]), max_age_days=30, vision_qc=vision_qc)
                slide_qcs.append({"slide": sl["slide"], "ok": sq["ok"], "resolution": f"{sq['pixels']['width']}x{sq['pixels']['height']}"})
                if not sq["ok"]:
                    all_ok = False
            qc_reports["carouselSlides"] = slide_qcs
    else:
        if out_path is not None:
            res = run_cli_json(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "forge.py"),
                    mode,
                    "--spec",
                    str(spec_path),
                    "--out",
                    str(out_path),
                    "--theme",
                    theme,
                    "--scale",
                    str(scale),
                ]
            )
            outputs["image"] = res
            if not res.get("ok"):
                all_ok = False
            else:
                iq = qc_image(out_path, spec_path=spec_path, dataset_path=dataset_path, vision_qc=vision_qc)
                qc_reports["image"] = iq
                if not iq["ok"]:
                    all_ok = False

        if animate:
            engine_map = {"towers": "towers", "snowball": "snowball", "quadrant": "quadrant", "sankey": "sankey", "treemap": "treemap", "bump": "bump", "3d": "cube"}
            eng = engine_map.get(mode)
            if not eng:
                return {
                    "ok": False,
                    "stage": "animate",
                    "error": f"Mode '{mode}' does not have an animated explainer engine. Animated engines: {sorted(engine_map.keys())}",
                    "fix_hints": ["Choose one of the 7 animated-capable modes or omit `--animate`."],
                }
            target_mp4 = out_mp4 or (out_path.with_suffix(".mp4") if out_path else REPO_ROOT / "out" / f"{spec_path.stem}.mp4")
            proj = project_dir or (target_mp4.parent / f"_hf_{spec_path.stem}")
            vres = run_cli_json(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "build_explainer.py"),
                    "--engine",
                    eng,
                    "--spec",
                    str(spec_path),
                    "--project-dir",
                    str(proj),
                    "--aspect",
                    aspect,
                    "--theme",
                    theme,
                    "--render",
                    "--out-mp4",
                    str(target_mp4),
                ]
            )
            outputs["video"] = vres
            if not vres.get("ok") or not target_mp4.is_file():
                all_ok = False
            else:
                vq = qc_video(target_mp4, spec_path=spec_path, vision_qc=vision_qc)
                qc_reports["video"] = vq
                if not vq["ok"]:
                    all_ok = False

    return {
        "ok": all_ok,
        "mode": mode,
        "theme": theme,
        "spec": str(spec_path),
        "visibleWordCount": count_visible_words(spec_data),
        "autoTrimApplied": trimmed_notes,
        "outputs": outputs,
        "qc": qc_reports,
    }


def run_doctor() -> Dict[str, Any]:
    chrome = find_chrome()
    three_dir = find_three_dir(None)
    local_fonts = (VENDOR_DIR / "fonts" / "fonts.css").is_file()
    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")
    npx_bin = shutil.which("npx.cmd") or shutil.which("npx")
    catalog_ok = CATALOG_PATH.is_file()

    checks = {
        "chrome": {"ok": bool(chrome), "path": chrome},
        "threeJs": {"ok": three_dir is not None, "path": str(three_dir) if three_dir else None},
        "localOfflineFonts": {"ok": local_fonts, "path": str(VENDOR_DIR / "fonts" / "fonts.css")},
        "ffmpeg": {"ok": bool(ffmpeg_bin), "path": ffmpeg_bin},
        "ffprobe": {"ok": bool(ffprobe_bin), "path": ffprobe_bin},
        "npxForHyperframes": {"ok": bool(npx_bin), "path": npx_bin},
        "tasteCatalog": {"ok": catalog_ok, "path": str(CATALOG_PATH)},
    }
    return {
        "ok": all(c["ok"] for c in checks.values()),
        "checks": checks,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Marketing Graphics Forge — Unified Agent Production CLI (v4.1)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="Check runtime environment, offline assets, and catalog health")

    p_rec = sub.add_parser("recommend", help="Recommend the best visual engine & minimal JSON template for a goal")
    p_rec.add_argument("--goal", required=True, help="Plain-English description of the marketing story")
    p_rec.add_argument("--items", type=int, default=5, help="Approximate item count")
    p_rec.add_argument("--animated", action="store_true", help="Prefer engines with live animated explainers")

    p_prod = sub.add_parser("produce", help="End-to-end validate -> lint -> render -> strict QC in one command")
    p_prod.add_argument("--spec", required=True, help="Path to JSON spec")
    p_prod.add_argument("--out", default=None, help="Output PNG path (for static modes)")
    p_prod.add_argument("--out-dir", default=None, help="Output directory (for carousel mode)")
    p_prod.add_argument("--theme", default="avatarity-light")
    p_prod.add_argument("--scale", type=float, default=2.0)
    p_prod.add_argument("--auto-trim", action="store_true", help="Automatically strip trailing heading dots & duplicate quadrant coords before linting")
    p_prod.add_argument("--animate", action="store_true", help="Also render a live animated explainer MP4")
    p_prod.add_argument("--aspect", choices=("16:9", "9:16"), default="16:9")
    p_prod.add_argument("--project-dir", default=None)
    p_prod.add_argument("--out-mp4", default=None)
    p_prod.add_argument("--dataset", default=None)
    p_prod.add_argument("--vision-qc", action="store_true")
    p_prod.add_argument("--strict", action="store_true")

    args = parser.parse_args()

    if args.cmd == "doctor":
        rep = run_doctor()
        print(json.dumps(rep, indent=2))
        if not rep["ok"]:
            sys.exit(2)
        return

    if args.cmd == "recommend":
        rep = recommend_engine(args.goal, item_count=args.items, prefer_animated=args.animated)
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return

    if args.cmd == "produce":
        rep = produce_asset(
            spec_path=Path(args.spec).resolve(),
            out_path=Path(args.out).resolve() if args.out else None,
            out_dir=Path(args.out_dir).resolve() if args.out_dir else None,
            theme=args.theme,
            scale=args.scale,
            auto_trim=args.auto_trim,
            animate=args.animate,
            aspect=args.aspect,
            project_dir=Path(args.project_dir).resolve() if args.project_dir else None,
            out_mp4=Path(args.out_mp4).resolve() if args.out_mp4 else None,
            dataset_path=Path(args.dataset).resolve() if args.dataset else None,
            vision_qc=args.vision_qc,
        )
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        if args.strict and not rep["ok"]:
            sys.exit(2)


if __name__ == "__main__":
    main()
