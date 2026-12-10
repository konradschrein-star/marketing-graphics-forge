#!/usr/bin/env python3
"""
Marketing Graphics Forge CLI (v3.0 — Autonomous Swarm Edition)

Renders JSON chart specs into crisp 2K/4K PNGs using headless Chrome (Playwright),
pre-validates against strict JSON Schemas, supports composable brand Theme Packs
(`--theme`), serves bundled local fonts + Three.js offline, and runs hard DOM
runtime guards (zero overlaps, zero `undefined`/`NaN`, zero text clipping).

Examples:
  python scripts/forge.py matrix   --spec specs/30-dollars-video-matrix.json --out out/matrix.png --scale 2
  python scripts/forge.py towers   --spec specs/what-30-buys-3d-towers.json  --out out/towers-dark.png --scale 2.4 --theme avatarity-dark
  python scripts/forge.py quadrant --spec specs/llm-hype-vs-value-quadrant.json --out out/quadrant.png --theme editorial-print
  python scripts/forge.py batch    --out-dir out --scale 2 --theme avatarity-light
"""

from __future__ import annotations

import argparse
import base64
import http.server
import json
import os
import shutil
import socketserver
import sys
import tempfile
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

from PIL import Image
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = REPO_ROOT / "templates"
SPECS_DIR = REPO_ROOT / "specs"
THEMES_DIR = REPO_ROOT / "themes"
VENDOR_DIR = REPO_ROOT / "vendor"

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from validate_spec import validate_spec_file  # noqa: E402

ALL_MODES = (
    "2d",
    "3d",
    "receipt",
    "budget",
    "tier",
    "towers",
    "matrix",
    "quadrant",
    "snowball",
    "sankey",
    "treemap",
    "bubbles",
    "dumbbell",
    "bump",
    "funnel",
    "waterfall",
    "slope",
    "tutorial",
)

DOM_GUARD_JS = r"""
() => {
  const badRe = /(?:^|\b)(undefined|NaN|\[object Object\])(?:\b|$)/;
  const badLiterals = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let node;
  while ((node = walker.nextNode())) {
    const raw = (node.nodeValue || "").trim();
    if (!raw) continue;
    const parent = node.parentElement;
    if (!parent) continue;
    const tag = parent.tagName;
    if (tag === "SCRIPT" || tag === "STYLE" || tag === "NOSCRIPT") continue;
    const cs = window.getComputedStyle(parent);
    if (cs.display === "none" || cs.visibility === "hidden" || parseFloat(cs.opacity) < 0.05) continue;
    if (badRe.test(raw)) {
      badLiterals.push({
        selector: parent.id ? `#${parent.id}` : `${tag.toLowerCase()}.${String(parent.className || "").trim().replace(/\s+/g, ".")}`,
        text: raw.slice(0, 90),
      });
    }
  }

  const clipped = [];
  const outOfBounds = [];
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  const els = document.querySelectorAll("div, span, p, h1, h2, h3");
  for (const el of els) {
    if (el.id === "canvas" || el.id === "stage" || el.id === "root" || el.classList.contains("corner-ref")) continue;
    const cs = window.getComputedStyle(el);
    if (cs.display === "none" || cs.visibility === "hidden" || parseFloat(cs.opacity) < 0.05) continue;
    const hasDirectText = Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.nodeValue.trim().length > 0);
    if (!hasDirectText) continue;
    const rect = el.getBoundingClientRect();
    if (rect.width < 2 || rect.height < 2) continue;
    if ((cs.overflowX === "hidden" || cs.overflow === "hidden") && el.scrollWidth > el.clientWidth + 6) {
      clipped.push({
        text: el.textContent.trim().slice(0, 60),
        scrollWidth: el.scrollWidth,
        clientWidth: el.clientWidth,
      });
    }
    if (rect.left < -6 || rect.top < -6 || rect.right > vw + 6 || rect.bottom > vh + 6) {
      outOfBounds.push({
        text: el.textContent.trim().slice(0, 60),
        rect: { l: Math.round(rect.left), t: Math.round(rect.top), r: Math.round(rect.right), b: Math.round(rect.bottom) },
      });
    }
  }

  return {
    badLiterals,
    clipped,
    outOfBounds,
  };
}
"""

APPLY_THEME_CSS_JS = r"""
(theme) => {
  if (!theme) return;
  const root = document.documentElement;
  if (theme.cssVars) {
    for (const [k, v] of Object.entries(theme.cssVars)) {
      root.style.setProperty(k, v);
    }
  }
  if (theme.styleOverridesCss) {
    let st = document.getElementById("forge-theme-overrides");
    if (!st) {
      st = document.createElement("style");
      st.id = "forge-theme-overrides";
      document.head.appendChild(st);
    }
    st.textContent = theme.styleOverridesCss;
  }
  if (theme.watermark) {
    const wm = document.getElementById("watermark-text");
    if (wm) wm.textContent = theme.watermark;
    const urlEl = document.getElementById("brand-url");
    if (urlEl) urlEl.textContent = theme.watermark;
  }
  if (theme.logoMarkSvg) {
    for (const box of document.querySelectorAll(".logo-box, .brand-icon-pill")) {
      box.innerHTML = theme.logoMarkSvg;
    }
  }
}
"""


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


def load_theme(theme_ref: Optional[str]) -> Optional[Dict[str, Any]]:
    if not theme_ref:
        return None
    direct = Path(theme_ref)
    if direct.is_file():
        return json.loads(direct.read_text(encoding="utf-8"))
    by_name = THEMES_DIR / f"{theme_ref}.json"
    if by_name.is_file():
        return json.loads(by_name.read_text(encoding="utf-8"))
    available = sorted(p.stem for p in THEMES_DIR.glob("*.json")) if THEMES_DIR.exists() else []
    raise FileNotFoundError(f"Theme '{theme_ref}' not found. Available themes: {', '.join(available)}")


def resolve_local_asset(asset_ref: Optional[str], spec_path: Path) -> Optional[Path]:
    if not asset_ref or asset_ref.startswith(("http://", "https://", "data:", "/")):
        return None
    cand = Path(asset_ref)
    if cand.is_absolute() and cand.is_file():
        return cand
    for base in (spec_path.parent, REPO_ROOT):
        p = (base / cand).resolve()
        if p.is_file():
            return p
    return None


def make_handler(spec_path: Path, three_dir: Optional[Path], hero_asset_path: Optional[Path] = None):
    class ForgeHandler(http.server.SimpleHTTPRequestHandler):
        def translate_path(self, path: str) -> str:
            clean = path.split("?", 1)[0].split("#", 1)[0]
            if clean == "/spec.json":
                return str(spec_path)
            if clean == "/hero-asset" and hero_asset_path is not None:
                return str(hero_asset_path)
            if clean.startswith("/three/") and three_dir is not None:
                rel = clean[len("/three/"):].lstrip("/")
                return str(three_dir / rel.replace("/", os.sep))
            if clean.startswith("/vendor/"):
                rel = clean[len("/vendor/"):].lstrip("/")
                return str(VENDOR_DIR / rel.replace("/", os.sep))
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
    theme_ref: Optional[str] = None,
    strict_zero_overlaps: bool = True,
    skip_validate: bool = False,
) -> Dict[str, Any]:
    if not skip_validate:
        val_res = validate_spec_file(spec_path)
        if not val_res["ok"]:
            payload = {
                "ok": False,
                "stage": "schema_validation",
                "mode": mode,
                "spec": str(spec_path),
                "errors": val_res["errors"],
                "fix_hints": val_res["fix_hints"],
            }
            print(json.dumps(payload, indent=2))
            sys.exit(2)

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
    elif mode == "sankey":
        template = "sankey-flow.html"
        viewport = {"width": 1400, "height": 920}
    elif mode == "treemap":
        template = "treemap-bento.html"
        viewport = {"width": 1400, "height": 920}
    elif mode == "bubbles":
        template = "scale-bubbles.html"
        viewport = {"width": 1400, "height": 900}
    elif mode == "dumbbell":
        template = "dumbbell-gap.html"
        viewport = {"width": 1400, "height": 900}
    elif mode == "bump":
        template = "bump-rank.html"
        viewport = {"width": 1400, "height": 920}
    elif mode == "funnel":
        template = "leak-funnel.html"
        viewport = {"width": 1400, "height": 900}
    elif mode == "waterfall":
        template = "waterfall-bridge.html"
        viewport = {"width": 1400, "height": 900}
    elif mode == "slope":
        template = "slope-shift.html"
        viewport = {"width": 1400, "height": 920}
    elif mode == "tutorial":
        template = "tutorial-cheatsheet.html"
        spec_peek = json.loads(spec_path.read_text(encoding="utf-8"))
        viewport = {"width": 1140, "height": int(spec_peek.get("height") or 1510)}
    elif mode in ("3d", "towers"):
        template = "isometric-3d-cube.html" if mode == "3d" else "3d-towers.html"
        viewport = {"width": 1600, "height": 1000}
        if three_dir is None:
            raise RuntimeError(
                "Three.js directory not found. Pass --three-dir, run `npm i`, or populate vendor/three."
            )
    else:
        raise ValueError(f"Unsupported mode: {mode}")

    spec_raw = json.loads(spec_path.read_text(encoding="utf-8"))
    hero_asset_path = resolve_local_asset(spec_raw.get("heroImage"), spec_path) if isinstance(spec_raw, dict) else None

    theme_data = load_theme(theme_ref)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), make_handler(spec_path, three_dir, hero_asset_path))
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    chrome = find_chrome()
    launch_kwargs: Dict[str, Any] = {
        "headless": True,
        "args": ["--enable-webgl", "--ignore-gpu-blocklist", "--no-sandbox"],
    }
    if chrome:
        launch_kwargs["executable_path"] = chrome

    local_fonts_css = VENDOR_DIR / "fonts" / "fonts.css"
    has_local_fonts = local_fonts_css.exists()

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**launch_kwargs)
            context = browser.new_context(viewport=viewport, device_scale_factor=scale)
            page = context.new_page()

            if theme_data is not None:
                page.add_init_script(f"window.__FORGE_THEME = {json.dumps(theme_data)};")
            if hero_asset_path is not None:
                page.add_init_script('window.__FORGE_HERO_URL = "/hero-asset";')

            if has_local_fonts:
                local_css_text = local_fonts_css.read_text(encoding="utf-8")

                def handle_google_fonts(route):
                    route.fulfill(status=200, content_type="text/css; charset=utf-8", body=local_css_text)

                page.route("https://fonts.googleapis.com/**", handle_google_fonts)
                page.route("https://fonts.gstatic.com/**", lambda r: r.abort())

            page.goto(f"http://127.0.0.1:{port}/{template}?spec=/spec.json", wait_until="domcontentloaded")
            page.wait_for_function("window.__READY === true", timeout=30000)

            if theme_data is not None:
                page.evaluate(APPLY_THEME_CSS_JS, theme_data)
                page.wait_for_timeout(120)
            else:
                page.wait_for_timeout(150)

            overlaps = int(page.evaluate("window.__OVERLAPS ?? 0"))
            covers = int(page.evaluate("window.__COVERS ?? 0"))
            pairs = page.evaluate("window.__OVERLAP_PAIRS ?? []")
            dom_audit = page.evaluate(DOM_GUARD_JS)
            page.screenshot(path=str(out_path), full_page=False)
            browser.close()
    finally:
        httpd.shutdown()

    with Image.open(out_path) as im:
        width, height = im.size

    bad_literals: List[Dict[str, str]] = dom_audit.get("badLiterals", [])
    clipped: List[Dict[str, Any]] = dom_audit.get("clipped", [])
    out_of_bounds: List[Dict[str, Any]] = dom_audit.get("outOfBounds", [])

    fix_hints: List[str] = []
    if overlaps > 0:
        fix_hints.append(f"Resolve {overlaps} label overlap(s): {pairs}. Adjust `dx`/`dy` offsets or shorten labels.")
    if covers > 0:
        fix_hints.append(f"Resolve {covers} card-over-dot collision(s). Offset card `dx`/`dy` away from data points.")
    for bl in bad_literals:
        fix_hints.append(f"DOM rendered forbidden literal `{bl['text']}` inside `{bl['selector']}` — check spec field names.")
    for cl in clipped:
        fix_hints.append(f"Text clipped horizontally (`{cl['text']}`: {cl['scrollWidth']}px > {cl['clientWidth']}px) — shorten copy.")
    for ob in out_of_bounds:
        fix_hints.append(f"Element escaped canvas bounds (`{ob['text']}`, rect={ob['rect']}) — pull inward or shorten.")

    ok = (overlaps == 0 and covers == 0 and len(bad_literals) == 0 and len(clipped) == 0 and len(out_of_bounds) == 0)
    result = {
        "ok": ok,
        "mode": mode,
        "theme": theme_ref or "default",
        "spec": str(spec_path),
        "out": str(out_path),
        "resolution": f"{width}x{height}",
        "overlaps": overlaps,
        "covers": covers,
        "overlap_pairs": pairs,
        "bad_literals": bad_literals,
        "clipped_nodes": clipped,
        "out_of_bounds": out_of_bounds,
        "fix_hints": fix_hints,
    }
    print(json.dumps(result))
    if strict_zero_overlaps and not ok:
        sys.exit(2)
    return result


def render_carousel(
    spec_path: Path,
    out_dir: Path,
    scale: float,
    three_dir: Optional[Path],
    theme_ref: Optional[str] = None,
    skip_validate: bool = False,
) -> Dict[str, Any]:
    """Render a multi-slide carousel deck (4:5 LinkedIn/IG, 16:10 X Grid, or 1:1) from one brief."""
    if not skip_validate:
        val_res = validate_spec_file(spec_path)
        if not val_res["ok"]:
            payload = {"ok": False, "stage": "schema_validation", "mode": "carousel", "errors": val_res["errors"], "fix_hints": val_res["fix_hints"]}
            print(json.dumps(payload, indent=2))
            sys.exit(2)

    spec_data = json.loads(spec_path.read_text(encoding="utf-8"))
    aspect = spec_data.get("aspect", "4:5")
    if aspect == "16:10":
        viewport = {"width": 1400, "height": 920}
    elif aspect == "1:1":
        viewport = {"width": 1080, "height": 1080}
    else:
        viewport = {"width": 1080, "height": 1350}

    theme_data = load_theme(theme_ref)
    out_dir.mkdir(parents=True, exist_ok=True)
    slides = spec_data.get("slides", [])
    resolved_slides: List[Dict[str, Any]] = []

    with tempfile.TemporaryDirectory(prefix="forge_carousel_") as tmpdir:
        tmp_path = Path(tmpdir)
        for idx, sl in enumerate(slides):
            sl_copy = dict(sl)
            if sl_copy.get("kind") == "chart" and sl_copy.get("chartSpec") and not sl_copy.get("chartImageDataUrl"):
                raw_ref = Path(str(sl_copy["chartSpec"]))
                chart_spec_path = raw_ref if raw_ref.is_absolute() else (REPO_ROOT / raw_ref).resolve()
                chart_spec_data = json.loads(chart_spec_path.read_text(encoding="utf-8"))
                chart_mode = str(sl_copy.get("chartMode") or chart_spec_data.get("mode", "towers"))
                chart_png = tmp_path / f"embedded_{idx}.png"
                render_chart(
                    mode=chart_mode,
                    spec_path=chart_spec_path,
                    out_path=chart_png,
                    scale=2.0,
                    three_dir=three_dir,
                    theme_ref=theme_ref,
                    strict_zero_overlaps=True,
                    skip_validate=skip_validate,
                )
                b64 = base64.b64encode(chart_png.read_bytes()).decode("ascii")
                sl_copy["chartImageDataUrl"] = f"data:image/png;base64,{b64}"
            resolved_slides.append(sl_copy)

        resolved_spec_path = tmp_path / "carousel-resolved.json"
        resolved_doc = {**spec_data, "slides": resolved_slides}
        resolved_spec_path.write_text(json.dumps(resolved_doc, ensure_ascii=False), encoding="utf-8")

        socketserver.TCPServer.allow_reuse_address = True
        httpd = socketserver.TCPServer(("127.0.0.1", 0), make_handler(resolved_spec_path, three_dir))
        port = httpd.server_address[1]
        threading.Thread(target=httpd.serve_forever, daemon=True).start()

        chrome = find_chrome()
        launch_kwargs: Dict[str, Any] = {"headless": True, "args": ["--no-sandbox"]}
        if chrome:
            launch_kwargs["executable_path"] = chrome

        local_fonts_css = VENDOR_DIR / "fonts" / "fonts.css"
        has_local_fonts = local_fonts_css.exists()
        slide_outputs: List[Dict[str, Any]] = []
        all_ok = True

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(**launch_kwargs)
                context = browser.new_context(viewport=viewport, device_scale_factor=scale)
                page = context.new_page()
                if theme_data is not None:
                    page.add_init_script(f"window.__FORGE_THEME = {json.dumps(theme_data)};")
                if has_local_fonts:
                    local_css_text = local_fonts_css.read_text(encoding="utf-8")
                    page.route("https://fonts.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="text/css; charset=utf-8", body=local_css_text))
                    page.route("https://fonts.gstatic.com/**", lambda r: r.abort())

                for idx in range(len(resolved_slides)):
                    out_png = out_dir / f"slide-{idx + 1:02d}.png"
                    page.goto(f"http://127.0.0.1:{port}/carousel-slide.html?spec=/spec.json&slide={idx}", wait_until="domcontentloaded")
                    page.wait_for_function("window.__READY === true", timeout=30000)
                    if theme_data is not None:
                        page.evaluate(APPLY_THEME_CSS_JS, theme_data)
                    page.wait_for_timeout(120)
                    dom_audit = page.evaluate(DOM_GUARD_JS)
                    page.screenshot(path=str(out_png), full_page=False)
                    ok_slide = (
                        len(dom_audit.get("badLiterals", [])) == 0
                        and len(dom_audit.get("clipped", [])) == 0
                        and len(dom_audit.get("outOfBounds", [])) == 0
                    )
                    if not ok_slide:
                        all_ok = False
                    slide_outputs.append({"slide": idx + 1, "kind": resolved_slides[idx].get("kind"), "path": str(out_png), "ok": ok_slide, "domAudit": dom_audit})
                browser.close()
        finally:
            httpd.shutdown()

    manifest = {
        "ok": all_ok,
        "mode": "carousel",
        "title": spec_data.get("title", ""),
        "aspect": aspect,
        "theme": theme_ref or "default",
        "slideCount": len(slide_outputs),
        "slides": slide_outputs,
    }
    (out_dir / "carousel-manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(manifest))
    if not all_ok:
        sys.exit(2)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Marketing Graphics Forge Renderer (v4.0)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    for mode in ALL_MODES:
        p_mode = sub.add_parser(mode, help=f"Render a {mode.upper()} graphic from a JSON spec")
        p_mode.add_argument("--spec", required=True, help="Path to JSON chart spec")
        p_mode.add_argument("--out", required=True, help="Output PNG path")
        p_mode.add_argument("--scale", type=float, default=2.0, help="Device scale factor (2.0=2K, 2.4=4K for 3D)")
        p_mode.add_argument("--theme", default=None, help="Theme pack name (e.g. avatarity-dark, tubeapi, editorial-print) or JSON path")
        p_mode.add_argument("--three-dir", default=None, help="Path to node_modules/three or vendor/three")
        p_mode.add_argument("--allow-overlaps", action="store_true", help="Do not exit non-zero on layout/DOM guard issues")
        p_mode.add_argument("--skip-validate", action="store_true", help="Skip pre-flight JSON Schema check")

    p_car = sub.add_parser("carousel", help="Render a matched multi-slide carousel deck (slide-01.png .. slide-0N.png)")
    p_car.add_argument("--spec", required=True, help="Path to carousel JSON brief")
    p_car.add_argument("--out-dir", required=True, help="Output directory for slide PNGs + manifest")
    p_car.add_argument("--scale", type=float, default=2.0)
    p_car.add_argument("--theme", default=None)
    p_car.add_argument("--three-dir", default=None)
    p_car.add_argument("--skip-validate", action="store_true")

    p_batch = sub.add_parser("batch", help="Render all JSON specs in specs/")
    p_batch.add_argument("--out-dir", required=True, help="Directory for output PNGs")
    p_batch.add_argument("--scale", type=float, default=2.0)
    p_batch.add_argument("--theme", default=None)
    p_batch.add_argument("--three-dir", default=None)

    args = parser.parse_args()
    three_dir = find_three_dir(getattr(args, "three_dir", None))

    if args.cmd in ALL_MODES:
        render_chart(
            mode=args.cmd,
            spec_path=Path(args.spec).resolve(),
            out_path=Path(args.out).resolve(),
            scale=args.scale,
            three_dir=three_dir,
            theme_ref=args.theme,
            strict_zero_overlaps=not args.allow_overlaps,
            skip_validate=args.skip_validate,
        )
    elif args.cmd == "carousel":
        render_carousel(
            spec_path=Path(args.spec).resolve(),
            out_dir=Path(args.out_dir).resolve(),
            scale=args.scale,
            three_dir=three_dir,
            theme_ref=args.theme,
            skip_validate=args.skip_validate,
        )
    elif args.cmd == "batch":
        out_dir = Path(args.out_dir).resolve()
        for spec_file in sorted(SPECS_DIR.glob("*.json")):
            data = json.loads(spec_file.read_text(encoding="utf-8"))
            mode = data.get("mode", "2d")
            if mode == "carousel":
                render_carousel(
                    spec_path=spec_file,
                    out_dir=out_dir / spec_file.stem,
                    scale=args.scale,
                    three_dir=three_dir,
                    theme_ref=args.theme,
                )
            else:
                render_chart(
                    mode=mode,
                    spec_path=spec_file,
                    out_path=out_dir / f"{spec_file.stem}.png",
                    scale=args.scale,
                    three_dir=three_dir,
                    theme_ref=args.theme,
                    strict_zero_overlaps=True,
                )


if __name__ == "__main__":
    main()
