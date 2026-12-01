#!/usr/bin/env python3
"""
Marketing Graphics Forge — Live Three.js Animated Explainer Builder CLI.

Scaffolds a complete, render-ready HyperFrames live Three.js editorial explainer
project from a single JSON spec, copies Three.js (both three.module.js and
three.core.js), generates tactile 48kHz editorial SFX WAVs, and optionally runs
`hyperframes check` and `hyperframes render`.

Examples:
  python scripts/build_explainer.py \
    --engine towers \
    --spec specs/what-30-buys-3d-towers.json \
    --project-dir out/explainer-3d-towers \
    --three-dir path/to/node_modules/three \
    --check --render --out-mp4 out/explainer.mp4
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = REPO_ROOT / "templates"
SFX_SCRIPT = REPO_ROOT / "scripts" / "make_editorial_sfx.py"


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


def scaffold_project(
    engine: str,
    spec_path: Path,
    project_dir: Path,
    three_dir: Path,
) -> Path:
    template_map = {
        "cube": ("explainer-3d-cube.html", 27.6),
        "towers": ("explainer-3d-towers.html", 24.0),
    }
    if engine not in template_map:
        raise ValueError(f"Unsupported engine '{engine}'. Choose from: {', '.join(template_map)}")

    tpl_name, duration = template_map[engine]
    tpl_path = TEMPLATES_DIR / tpl_name
    if not tpl_path.exists():
        raise FileNotFoundError(f"Template not found: {tpl_path}")

    project_dir.mkdir(parents=True, exist_ok=True)
    vendor_dir = project_dir / "assets" / "vendor"
    data_dir = project_dir / "assets" / "data"
    sfx_dir = project_dir / "assets" / "sfx"
    vendor_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)
    sfx_dir.mkdir(parents=True, exist_ok=True)

    # Copy index.html template + spec.json
    shutil.copy2(tpl_path, project_dir / "index.html")
    shutil.copy2(spec_path, data_dir / "spec.json")

    # Copy BOTH three.module.js AND three.core.js (Three.js 0.170+ requires core alongside module)
    three_build = three_dir / "build"
    shutil.copy2(three_build / "three.module.js", vendor_dir / "three.module.js")
    core_js = three_build / "three.core.js"
    if core_js.exists():
        shutil.copy2(core_js, vendor_dir / "three.core.js")

    # Write hyperframes.json & package.json
    hf_cfg = {
        "name": project_dir.name,
        "entry": "index.html",
        "width": 1920,
        "height": 1080,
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

    # Generate clean tactile 48kHz SFX kit
    subprocess.run([sys.executable, str(SFX_SCRIPT), "--out", str(sfx_dir)], check=True)
    return project_dir


def run_hyperframes(cmd_args: list[str], cwd: Path) -> None:
    npx_bin = shutil.which("npx.cmd") or shutil.which("npx") or "npx"
    full_cmd = [npx_bin, "-y", "hyperframes", *cmd_args]
    subprocess.run(full_cmd, cwd=str(cwd), check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build & render a live Three.js HyperFrames explainer video from a JSON spec")
    parser.add_argument("--engine", choices=("cube", "towers"), required=True, help="Explainer engine (cube or towers)")
    parser.add_argument("--spec", required=True, help="Path to JSON spec")
    parser.add_argument("--project-dir", required=True, help="Directory to scaffold the HyperFrames project")
    parser.add_argument("--three-dir", default=None, help="Path to node_modules/three")
    parser.add_argument("--check", action="store_true", help="Run `hyperframes check` after scaffolding")
    parser.add_argument("--render", action="store_true", help="Run `hyperframes render --quality delivery`")
    parser.add_argument("--out-mp4", default=None, help="Optional final MP4 path to copy rendered output to")
    args = parser.parse_args()

    three_dir = find_three_dir(args.three_dir)
    if three_dir is None:
        raise RuntimeError("Three.js directory not found. Pass --three-dir or set THREE_DIR.")

    spec_path = Path(args.spec).resolve()
    project_dir = Path(args.project_dir).resolve()
    scaffold_project(args.engine, spec_path, project_dir, three_dir)
    print(json.dumps({"ok": True, "action": "scaffolded", "engine": args.engine, "projectDir": str(project_dir)}))

    if args.check:
        run_hyperframes(["check"], cwd=project_dir)

    if args.render:
        out_target = Path(args.out_mp4).resolve() if args.out_mp4 else (project_dir / "renders" / f"{project_dir.name}.mp4")
        out_target.parent.mkdir(parents=True, exist_ok=True)
        run_hyperframes(["render", "--quality", "delivery", "--output", str(out_target)], cwd=project_dir)
        print(json.dumps({"ok": True, "action": "rendered", "outMp4": str(out_target)}))


if __name__ == "__main__":
    main()
