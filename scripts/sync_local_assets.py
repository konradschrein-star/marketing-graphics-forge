#!/usr/bin/env python3
"""
Bundle local offline WOFF2 fonts (Inter, Geist Mono, JetBrains Mono) and verify
local Three.js modules inside `vendor/` so worker containers render with zero
CDN latency or flakiness.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
from pathlib import Path
from typing import Dict, List

REPO_ROOT = Path(__file__).resolve().parent.parent
VENDOR_FONTS = REPO_ROOT / "vendor" / "fonts"
VENDOR_THREE = REPO_ROOT / "vendor" / "three" / "build"


def sync_fonts(cache_root: Path) -> Dict[str, int]:
    """Copy Inter, Geist Mono, and JetBrains Mono WOFF2 faces from local cache."""
    families = [
        ("inter", "Inter"),
        ("geist-mono", "Geist Mono"),
        ("jetbrains-mono", "JetBrains Mono"),
    ]
    VENDOR_FONTS.mkdir(parents=True, exist_ok=True)
    css_rules: List[str] = []
    counts: Dict[str, int] = {}

    for slug, family_name in families:
        src_dir = cache_root / slug
        if not src_dir.exists():
            counts[family_name] = 0
            continue
        dst_dir = VENDOR_FONTS / slug
        dst_dir.mkdir(parents=True, exist_ok=True)
        # Pick one crisp latin WOFF2 per weight (prefer largest file per weight — standard latin subset)
        by_weight: Dict[str, Path] = {}
        for f in sorted(src_dir.glob("*-normal-*.woff2")):
            m = re.match(r"^(\d+)-normal-", f.name)
            if not m:
                continue
            w = m.group(1)
            prev = by_weight.get(w)
            if prev is None or f.stat().st_size > prev.stat().st_size:
                by_weight[w] = f

        copied = 0
        for weight, src_file in sorted(by_weight.items(), key=lambda kv: int(kv[0])):
            dst_name = f"{weight}.woff2"
            shutil.copy2(src_file, dst_dir / dst_name)
            css_rules.append(
                f"@font-face {{\n"
                f"  font-family: '{family_name}';\n"
                f"  font-style: normal;\n"
                f"  font-weight: {weight};\n"
                f"  font-display: block;\n"
                f"  src: url('/vendor/fonts/{slug}/{dst_name}') format('woff2');\n"
                f"}}\n"
            )
            copied += 1
        counts[family_name] = copied

    if css_rules:
        (VENDOR_FONTS / "fonts.css").write_text("\n".join(css_rules), encoding="utf-8")
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync local offline fonts & verify Three.js bundle")
    parser.add_argument(
        "--font-cache",
        default=str(Path.home() / ".cache" / "hyperframes" / "fonts"),
        help="Path to local WOFF2 font cache",
    )
    args = parser.parse_args()
    counts = sync_fonts(Path(args.font_cache))
    three_ok = (VENDOR_THREE / "three.module.js").exists() and (VENDOR_THREE / "three.core.js").exists()
    print(json.dumps({"ok": True, "fontsBundled": counts, "threeBundled": three_ok}, indent=2))


if __name__ == "__main__":
    main()
