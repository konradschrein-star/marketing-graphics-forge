#!/usr/bin/env python3
"""
Extract circular icons from an existing 2D chart image as anti-aliased RGBA PNGs
and generate a verification contact sheet.
"""

import argparse
import base64
import json
import os
from io import BytesIO
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw


def crop_circle_rgba(img_rgb: np.ndarray, cx: int, cy: int, radius: int, out_size: int = 128) -> Image.Image:
    h, w = img_rgb.shape[:2]
    x0, x1 = max(0, cx - radius), min(w, cx + radius)
    y0, y1 = max(0, cy - radius), min(h, cy + radius)
    crop = img_rgb[y0:y1, x0:x1]
    pil_crop = Image.fromarray(crop).resize((out_size, out_size), Image.Resampling.LANCZOS)

    mask_hi = Image.new("L", (512, 512), 0)
    ImageDraw.Draw(mask_hi).ellipse((10, 10, 502, 502), fill=255)
    mask = mask_hi.resize((out_size, out_size), Image.Resampling.LANCZOS)

    rgba = Image.new("RGBA", (out_size, out_size), (255, 255, 255, 0))
    rgba.paste(pil_crop, (0, 0), mask)
    return rgba


def detect_circles(img_path: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    img_bgr = cv2.imread(str(img_path))
    if img_bgr is None:
        raise FileNotFoundError(f"Could not read image: {img_path}")
    h, w = img_bgr.shape[:2]
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 1.2)

    r_min = max(8, int(w * 0.0085))
    r_max = max(r_min + 6, int(w * 0.0155))
    circles = cv2.HoughCircles(
        blur, cv2.HOUGH_GRADIENT, dp=1.2, minDist=int(w * 0.025),
        param1=80, param2=22, minRadius=r_min, maxRadius=r_max,
    )

    vis = img_bgr.copy()
    found = []
    if circles is not None:
        for (cx, cy, r) in np.round(circles[0, :]).astype(int):
            if 0.04 * w <= cx <= 0.96 * w and 0.10 * h <= cy <= 0.94 * h:
                mask = np.zeros_like(gray)
                cv2.circle(mask, (cx, cy), max(1, r - 3), 255, -1)
                if cv2.mean(gray, mask=mask)[0] < 248 and np.std(gray[mask == 255]) > 5:
                    found.append({"cx": int(cx), "cy": int(cy), "r": int(r)})

    found.sort(key=lambda c: (round(c["cy"] / 60), c["cx"]))
    for idx, c in enumerate(found):
        cv2.circle(vis, (c["cx"], c["cy"]), c["r"], (0, 200, 0), 2)
        cv2.putText(vis, str(idx), (c["cx"] - 10, c["cy"] - c["r"] - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

    cv2.imwrite(str(out_dir / "debug_circles.jpg"), vis)
    (out_dir / "detected_circles.json").write_text(json.dumps({"width": w, "height": h, "circles": found}, indent=2))
    print(f"Detected {len(found)} circular icons -> {out_dir / 'debug_circles.jpg'}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract circular icons from 2D chart images")
    parser.add_argument("--image", required=True, help="Source chart image path")
    parser.add_argument("--out-dir", required=True, help="Output directory for debug preview & JSON")
    args = parser.parse_args()
    detect_circles(Path(args.image), Path(args.out_dir))


if __name__ == "__main__":
    main()
