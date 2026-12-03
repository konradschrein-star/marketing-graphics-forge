#!/usr/bin/env python3
"""
Marketing Graphics Forge — Live Animated Explainer Builder CLI (v3.0).

Scaffolds complete, render-ready HyperFrames animated editorial explainers
from a single JSON spec across 4 live engines (`towers`, `cube`, `snowball`,
`quadrant`), supporting BOTH `16:9` (1920×1080) AND `9:16` (1080×1920)
vertical Shorts/Reels/TikTok formats plus composable Theme Packs (`--theme`)!

Examples:
  python scripts/build_explainer.py --engine towers --aspect 9:16 --theme avatarity-dark \
    --spec specs/what-30-buys-3d-towers.json --project-dir out/towers-9x16 --check --render --out-mp4 out/towers-9x16.mp4
  python scripts/build_explainer.py --engine snowball --aspect 16:9 \
    --spec specs/12-month-bill-snowball.json --project-dir out/snowball-vid --check --render --out-mp4 out/snowball.mp4
  python scripts/build_explainer.py --engine quadrant --aspect 16:9 \
    --spec specs/llm-hype-vs-value-quadrant.json --project-dir out/quadrant-vid --check --render --out-mp4 out/quadrant.mp4
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = REPO_ROOT / "templates"
THEMES_DIR = REPO_ROOT / "themes"
SFX_SCRIPT = REPO_ROOT / "scripts" / "make_editorial_sfx.py"

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from validate_spec import validate_spec_file  # noqa: E402

ENGINES: Dict[str, Tuple[str, float, bool]] = {
    "cube": ("explainer-3d-cube.html", 27.6, True),
    "towers": ("explainer-3d-towers.html", 24.0, True),
    "snowball": ("explainer-snowball.html", 22.0, False),
    "quadrant": ("explainer-quadrant.html", 22.0, False),
    "sankey": ("explainer-sankey.html", 20.0, False),
    "treemap": ("explainer-treemap.html", 20.0, False),
    "bump": ("explainer-bump.html", 20.0, False),
}


def find_three_dir(explicit: Optional[str]) -> Optional[Path]:
    env_dir = os.environ.get("THREE_DIR")
    candidates = [
        Path(explicit) if explicit else None,
        Path(env_dir) if env_dir else None,
        REPO_ROOT / "vendor" / "three",
        REPO_ROOT / "node_modules" / "three",
    ]
    for c in candidates:
        if c and (c / "build" / "three.module.js").exists():
            return c
    return None


def resolve_theme_path(theme_ref: Optional[str]) -> Optional[Path]:
    if not theme_ref:
        return None
    direct = Path(theme_ref)
    if direct.is_file():
        return direct
    by_name = THEMES_DIR / f"{theme_ref}.json"
    if by_name.is_file():
        return by_name
    available = sorted(p.stem for p in THEMES_DIR.glob("*.json")) if THEMES_DIR.exists() else []
    raise FileNotFoundError(f"Theme '{theme_ref}' not found. Available: {', '.join(available)}")


def scaffold_project(
    engine: str,
    spec_path: Path,
    project_dir: Path,
    three_dir: Optional[Path],
    aspect: str = "16:9",
    theme_ref: Optional[str] = None,
) -> Path:
    if engine not in ENGINES:
        raise ValueError(f"Unsupported engine '{engine}'. Choose from: {', '.join(ENGINES)}")

    tpl_name, duration, needs_three = ENGINES[engine]
    tpl_path = TEMPLATES_DIR / tpl_name
    if not tpl_path.exists():
        raise FileNotFoundError(f"Template not found: {tpl_path}")
    if needs_three and three_dir is None:
        raise RuntimeError("Three.js directory not found. Pass --three-dir, run `npm i`, or populate vendor/three.")

    width, height, res_label = (1080, 1920, "portrait") if aspect == "9:16" else (1920, 1080, "landscape")

    project_dir.mkdir(parents=True, exist_ok=True)
    vendor_dir = project_dir / "assets" / "vendor"
    data_dir = project_dir / "assets" / "data"
    sfx_dir = project_dir / "assets" / "sfx"
    vendor_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)
    sfx_dir.mkdir(parents=True, exist_ok=True)

    # Rewrite aspect ratio attributes cleanly in index.html
    html = tpl_path.read_text(encoding="utf-8")
    html = re.sub(r'data-resolution="(?:landscape|portrait)"', f'data-resolution="{res_label}"', html, count=1)
    html = re.sub(r'content="width=\d+,\s*height=\d+"', f'content="width={width}, height={height}"', html, count=1)
    html = re.sub(r'data-width="\d+"', f'data-width="{width}"', html, count=1)
    html = re.sub(r'data-height="\d+"', f'data-height="{height}"', html, count=1)
    (project_dir / "index.html").write_text(html, encoding="utf-8")

    # Copy spec.json + optional theme.json
    shutil.copy2(spec_path, data_dir / "spec.json")
    theme_path = resolve_theme_path(theme_ref)
    target_theme = data_dir / "theme.json"
    if theme_path is not None:
        shutil.copy2(theme_path, target_theme)
    elif target_theme.exists():
        target_theme.unlink()

    if needs_three and three_dir is not None:
        three_build = three_dir / "build"
        shutil.copy2(three_build / "three.module.js", vendor_dir / "three.module.js")
        core_js = three_build / "three.core.js"
        if core_js.exists():
            shutil.copy2(core_js, vendor_dir / "three.core.js")

    hf_cfg = {
        "name": project_dir.name,
        "entry": "index.html",
        "width": width,
        "height": height,
        "fps": 30,
        "duration": duration,
    }
    (project_dir / "hyperframes.json").write_text(json.dumps(hf_cfg, indent=2), encoding="utf-8")

    pkg_cfg = {
        "name": project_dir.name.lower().replace(" ", "-"),
        "private": True,
        "version": "1.0.0",
        "scripts": {
            "check": "npx -y hyperframes check",
            "render": "npx -y hyperframes render --quality delivery",
        },
    }
    (project_dir / "package.json").write_text(json.dumps(pkg_cfg, indent=2), encoding="utf-8")

    subprocess.run([sys.executable, str(SFX_SCRIPT), "--out", str(sfx_dir)], check=True)
    return project_dir


def run_hyperframes(cmd_args: list[str], cwd: Path) -> None:
    npx_bin = shutil.which("npx.cmd") or shutil.which("npx") or "npx"
    full_cmd = [npx_bin, "-y", "hyperframes", *cmd_args]
    subprocess.run(full_cmd, cwd=str(cwd), check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build & render a live HyperFrames animated explainer from a JSON spec")
    parser.add_argument("--engine", choices=tuple(ENGINES.keys()), required=True)
    parser.add_argument("--spec", required=True, help="Path to JSON spec")
    parser.add_argument("--project-dir", required=True, help="Directory to scaffold the HyperFrames project")
    parser.add_argument("--aspect", choices=("16:9", "9:16"), default="16:9", help="Output aspect ratio (16:9 landscape or 9:16 vertical Shorts/Reels)")
    parser.add_argument("--theme", default=None, help="Theme pack name (e.g. avatarity-dark, tubeapi, editorial-print) or JSON path")
    parser.add_argument("--three-dir", default=None, help="Path to node_modules/three or vendor/three")
    parser.add_argument("--skip-validate", action="store_true")
    parser.add_argument("--check", action="store_true", help="Run `hyperframes check` after scaffolding")
    parser.add_argument("--render", action="store_true", help="Run `hyperframes render --quality delivery`")
    parser.add_argument("--out-mp4", default=None, help="Final MP4 output path")
    args = parser.parse_args()

    spec_path = Path(args.spec).resolve()
    if not args.skip_validate:
        val = validate_spec_file(spec_path)
        if not val["ok"]:
            print(json.dumps({"ok": False, "stage": "schema_validation", "errors": val["errors"], "fix_hints": val["fix_hints"]}, indent=2))
            sys.exit(2)

    three_dir = find_three_dir(args.three_dir)
    project_dir = Path(args.project_dir).resolve()
    scaffold_project(args.engine, spec_path, project_dir, three_dir, aspect=args.aspect, theme_ref=args.theme)
    print(json.dumps({"ok": True, "action": "scaffolded", "engine": args.engine, "aspect": args.aspect, "theme": args.theme or "default", "projectDir": str(project_dir)}))

    if args.check:
        run_hyperframes(["check"], cwd=project_dir)

    if args.render:
        out_target = Path(args.out_mp4).resolve() if args.out_mp4 else (project_dir / "renders" / f"{project_dir.name}.mp4")
        out_target.parent.mkdir(parents=True, exist_ok=True)
        run_hyperframes(["render", "--quality", "delivery", "--output", str(out_target)], cwd=project_dir)
        print(json.dumps({"ok": True, "action": "rendered", "outMp4": str(out_target)}))


if __name__ == "__main__":
    main()
