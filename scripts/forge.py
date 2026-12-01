#!/usr/bin/env python3
"""
Marketing Graphics Forge CLI

Renders JSON chart specs into crisp 2K/4K PNGs using headless Chrome (Playwright)
and verifies zero label overlaps before succeeding.

Examples:
  python scripts/forge.py 2d --spec specs/ai-video-apis-8k.json --out out/video.png --scale 2
  python scripts/forge.py 3d --spec specs/faceless-niches-3d.json --out out/3d-4k.png --scale 2.4
  python scripts/forge.py batch --out-dir out --scale 2
"""

import argparse
import http.server
import json
import os
import shutil
import socketserver
import sys
import threading
from pathlib import Path
from typing import Optional

from PIL import Image
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = REPO_ROOT / "templates"
SPECS_DIR = REPO_ROOT / "specs"


def find_chrome() -> Optional[str]:
    candidates = [
        os.environ.get("CHROME_PATH"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    for path in candidates:
        if path and os.path.exists(path):
            return path
    return None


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


def make_handler(spec_path: Path, three_dir: Optional[Path]):
    class ForgeHandler(http.server.SimpleHTTPRequestHandler):
        def translate_path(self, path: str) -> str:
            clean = path.split("?", 1)[0].split("#", 1)[0]
            if clean == "/spec.json":
                return str(spec_path)
            if clean.startswith("/three/") and three_dir is not None:
                rel = clean[len("/three/"):].lstrip("/")
                return str(three_dir / rel.replace("/", os.sep))
            rel = clean.lstrip("/")
            return str(TEMPLATES_DIR / rel.replace("/", os.sep))

        def log_message(self, format: str, *args) -> None:
            pass

    return ForgeHandler


def render_chart(
    mode: str,
    spec_path: Path,
    out_path: Path,
    scale: float,
    three_dir: Optional[Path],
    strict_zero_overlaps: bool = True,
) -> dict:
    if mode == "2d":
        template = "editorial-2d-benchmark.html"
        viewport = {"width": 1400, "height": 1120}
    elif mode == "receipt":
        template = "use-case-receipt.html"
        viewport = {"width": 1400, "height": 920}
    elif mode == "budget":
        template = "what-budget-buys.html"
        viewport = {"width": 1400, "height": 860}
    elif mode == "tier":
        template = "tier-board.html"
        viewport = {"width": 1400, "height": 940}
    elif mode == "matrix":
        template = "unit-matrix.html"
        viewport = {"width": 1400, "height": 900}
    elif mode == "quadrant":
        template = "quadrant-2x2.html"
        viewport = {"width": 1400, "height": 1040}
    elif mode == "snowball":
        template = "snowball-curve.html"
        viewport = {"width": 1400, "height": 920}
    elif mode in ("3d", "towers"):
        template = "isometric-3d-cube.html" if mode == "3d" else "3d-towers.html"
        viewport = {"width": 1600, "height": 1000}
        if three_dir is None:
            raise RuntimeError(
                "Three.js directory not found. Pass --three-dir or install `npm i three`."
            )
    else:
        raise ValueError(f"Unsupported mode: {mode}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), make_handler(spec_path, three_dir))
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    chrome = find_chrome()
    launch_kwargs = {
        "headless": True,
        "args": ["--enable-webgl", "--ignore-gpu-blocklist", "--no-sandbox"],
    }
    if chrome:
        launch_kwargs["executable_path"] = chrome

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**launch_kwargs)
            context = browser.new_context(viewport=viewport, device_scale_factor=scale)
            page = context.new_page()
            page.goto(f"http://127.0.0.1:{port}/{template}?spec=/spec.json", wait_until="networkidle")
            page.wait_for_function("window.__READY === true", timeout=30000)
            page.wait_for_timeout(250)

            overlaps = int(page.evaluate("window.__OVERLAPS ?? 0"))
            covers = int(page.evaluate("window.__COVERS ?? 0"))
            pairs = page.evaluate("window.__OVERLAP_PAIRS ?? []")
            page.screenshot(path=str(out_path), full_page=False)
            browser.close()
    finally:
        httpd.shutdown()

    with Image.open(out_path) as im:
        width, height = im.size

    result = {
        "mode": mode,
        "spec": str(spec_path),
        "out": str(out_path),
        "resolution": f"{width}x{height}",
        "overlaps": overlaps,
        "covers": covers,
        "overlap_pairs": pairs,
    }
    print(json.dumps(result))
    if strict_zero_overlaps and (overlaps > 0 or covers > 0):
        sys.exit(2)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Marketing Graphics Forge Renderer")
    sub = parser.add_subparsers(dest="cmd", required=True)

    for mode in ("2d", "3d", "receipt", "budget", "tier", "towers", "matrix", "quadrant", "snowball"):
        p_mode = sub.add_parser(mode, help=f"Render a {mode.upper()} graphic from a JSON spec")
        p_mode.add_argument("--spec", required=True, help="Path to JSON chart spec")
        p_mode.add_argument("--out", required=True, help="Output PNG path")
        p_mode.add_argument("--scale", type=float, default=2.0, help="Device scale factor (2.0=2K, 2.4=4K for 3D, 2.8=4K for 2D)")
        p_mode.add_argument("--three-dir", default=None, help="Path to node_modules/three")
        p_mode.add_argument("--allow-overlaps", action="store_true", help="Do not exit non-zero on overlaps")

    p_batch = sub.add_parser("batch", help="Render all JSON specs in specs/")
    p_batch.add_argument("--out-dir", required=True, help="Directory for output PNGs")
    p_batch.add_argument("--scale", type=float, default=2.0)
    p_batch.add_argument("--three-dir", default=None)

    args = parser.parse_args()
    three_dir = find_three_dir(getattr(args, "three_dir", None))

    if args.cmd in ("2d", "3d", "receipt", "budget", "tier", "towers", "matrix", "quadrant", "snowball"):
        render_chart(
            mode=args.cmd,
            spec_path=Path(args.spec).resolve(),
            out_path=Path(args.out).resolve(),
            scale=args.scale,
            three_dir=three_dir,
            strict_zero_overlaps=not args.allow_overlaps,
        )
    elif args.cmd == "batch":
        out_dir = Path(args.out_dir).resolve()
        for spec_file in sorted(SPECS_DIR.glob("*.json")):
            data = json.loads(spec_file.read_text(encoding="utf-8"))
            mode = data.get("mode", "2d")
            render_chart(
                mode=mode,
                spec_path=spec_file,
                out_path=out_dir / f"{spec_file.stem}.png",
                scale=args.scale,
                three_dir=three_dir,
                strict_zero_overlaps=True,
            )


if __name__ == "__main__":
    main()
