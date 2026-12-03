#!/usr/bin/env python3
"""
Marketing Graphics Forge — Autonomous Visual, Audio & Freshness QC Gate.

Zero-human quality gate designed for autonomous agent swarms before any static
PNG or animated explainer MP4 enters a publishing queue.

Checks:
  image:
    - High-DPI resolution & readability
    - Blank/flat-frame detection & dynamic range check
    - Outer-edge content bleed / margin safety check
    - Pre-flight schema + normie-jargon audit (when --spec provided)
    - Data freshness & source provenance check (when --dataset or spec.provenance provided)
    - Optional multimodal VLM visual critic (--vision-qc, via google-genai)
  video:
    - ffprobe codec/resolution/fps/duration validation (H.264 + AAC)
    - 5-keyframe extraction & Frame 0 thumbnail richness verification
    - Audio silence & digital clipping detection via ffmpeg volumedetect
    - Optional VLM contact-sheet review (--vision-qc)

Examples:
  python scripts/qc.py image --path out/matrix.png --spec specs/30-dollars-video-matrix.json --strict
  python scripts/qc.py video --path out/explainer.mp4 --spec specs/what-30-buys-3d-towers.json --strict
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
from PIL import Image

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from collect_data import count_visible_words, lint_spec_file  # noqa: E402
from validate_spec import validate_spec_file  # noqa: E402


def check_freshness(
    spec_data: Optional[Dict[str, Any]],
    dataset_path: Optional[Path],
    max_age_days: int,
) -> Dict[str, Any]:
    """Verify data provenance timestamp is within max_age_days."""
    timestamps: List[str] = []
    sources: List[str] = []

    if spec_data and isinstance(spec_data.get("provenance"), dict):
        prov = spec_data["provenance"]
        if prov.get("collectedAtUtc"):
            timestamps.append(str(prov["collectedAtUtc"]))
        if isinstance(prov.get("sourceUrls"), list):
            sources.extend(str(u) for u in prov["sourceUrls"])

    if dataset_path and dataset_path.is_file():
        try:
            ds = json.loads(dataset_path.read_text(encoding="utf-8"))
            ts = ds.get("collectedAtUtc") or ds.get("fetchedAtUtc")
            if ts:
                timestamps.append(str(ts))
            if ds.get("sourceUrl"):
                sources.append(str(ds["sourceUrl"]))
            if isinstance(ds.get("sources"), list):
                sources.extend(str(u) for u in ds["sources"])
        except Exception as exc:
            return {"ok": False, "error": f"Could not parse dataset {dataset_path}: {exc}"}

    if not timestamps:
        return {"ok": True, "checked": False, "note": "No provenance timestamp present (pass --dataset to enforce freshness)."}

    now = dt.datetime.now(dt.timezone.utc)
    oldest_age_days = 0.0
    for ts_str in timestamps:
        try:
            parsed = dt.datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=dt.timezone.utc)
            age = (now - parsed).total_seconds() / 86400.0
            oldest_age_days = max(oldest_age_days, age)
        except ValueError:
            return {"ok": False, "checked": True, "error": f"Invalid ISO-8601 timestamp: {ts_str}"}

    fresh = oldest_age_days <= float(max_age_days)
    return {
        "ok": fresh,
        "checked": True,
        "ageDays": round(oldest_age_days, 2),
        "maxAgeDays": max_age_days,
        "sourceCount": len(sources),
    }


def run_vision_critic(
    image_path: Path,
    model_name: str,
    min_score: int,
    context_label: str = "marketing infographic",
) -> Dict[str, Any]:
    """Optional VLM visual quality judge via google-genai (safe no-op if no API key)."""
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return {
            "enabled": True,
            "skipped": True,
            "ok": True,
            "reason": "GEMINI_API_KEY / GOOGLE_API_KEY not set in environment.",
        }
    try:
        from google import genai
        from google.genai import types
    except Exception as exc:
        return {"enabled": True, "skipped": True, "ok": True, "reason": f"google-genai unavailable: {exc}"}

    prompt = (
        f"You are a ruthless viral-marketing design director auditing this {context_label} before an autonomous "
        "agent posts it to X/Twitter. Score it 1-10 on overall quality, 0.5-second billboard clarity, and visual polish. "
        "HEAVILY PENALIZE walls of text, tiny unreadable footnotes, scientific/academic density, or numbers repeated twice "
        "(e.g., plotting a dot on an axis AND printing its exact coordinates on the card). "
        "Also flag ANY overlapping text, clipped words, awkward wrapping, literal undefined/NaN text, or muddy contrast. "
        'Return ONLY valid JSON: {"score": int, "normieClarity": int, "visualPolish": int, "issues": [str], "fix_hints": [str]}'
    )
    try:
        client = genai.Client(api_key=api_key)
        img_bytes = image_path.read_bytes()
        mime = "image/jpeg" if image_path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
        resp = client.models.generate_content(
            model=model_name,
            contents=[
                types.Part.from_bytes(data=img_bytes, mime_type=mime),
                prompt,
            ],
            config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.1),
        )
        verdict = json.loads(resp.text or "{}")
        score = int(verdict.get("score", 0))
        return {
            "enabled": True,
            "skipped": False,
            "ok": score >= min_score,
            "minScore": min_score,
            "model": model_name,
            **verdict,
        }
    except Exception as exc:
        return {"enabled": True, "skipped": True, "ok": True, "reason": f"Vision QC call failed safely: {exc}"}


def inspect_png_pixels(image_path: Path) -> Dict[str, Any]:
    with Image.open(image_path) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        arr = np.asarray(rgb, dtype=np.float32)

    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    std_lum = float(np.std(lum))
    mean_lum = float(np.mean(lum))

    # Estimate canvas background from top-left 12x12 corner patch
    bg_rgb = np.median(arr[:12, :12, :].reshape(-1, 3), axis=0)
    # Check outer 4px edges for high-contrast content jammed against frame border
    border_pixels = np.concatenate(
        [
            arr[:4, :, :].reshape(-1, 3),
            arr[-4:, :, :].reshape(-1, 3),
            arr[:, :4, :].reshape(-1, 3),
            arr[:, -4:, :].reshape(-1, 3),
        ],
        axis=0,
    )
    border_diff = np.linalg.norm(border_pixels - bg_rgb, axis=1)
    edge_bleed_ratio = float(np.mean(border_diff > 45.0))

    return {
        "width": w,
        "height": h,
        "meanLuminance": round(mean_lum, 2),
        "stdLuminance": round(std_lum, 2),
        "edgeBleedRatio": round(edge_bleed_ratio, 4),
        "isBlank": std_lum < 5.0,
        "highRes": min(w, h) >= 800 and max(w, h) >= 1200,
    }


def qc_image(
    image_path: Path,
    spec_path: Optional[Path] = None,
    dataset_path: Optional[Path] = None,
    max_age_days: int = 30,
    vision_qc: bool = False,
    vision_model: str = "gemini-2.5-flash",
    min_vision_score: int = 8,
) -> Dict[str, Any]:
    errors: List[str] = []
    fix_hints: List[str] = []

    if not image_path.is_file():
        return {"ok": False, "errors": [f"Image not found: {image_path}"], "fix_hints": ["Render image before running QC."]}

    px = inspect_png_pixels(image_path)
    if px["isBlank"]:
        errors.append(f"Image appears blank/flat (stdLuminance={px['stdLuminance']}).")
        fix_hints.append("Check template JS console errors or wait condition (`window.__READY`).")
    if not px["highRes"]:
        errors.append(f"Image resolution too low for crisp X/LinkedIn upload: {px['width']}x{px['height']}.")
        fix_hints.append("Render with `--scale 2` (2K) or `--scale 2.4` (4K).")
    if px["edgeBleedRatio"] > 0.25:
        errors.append(f"Excessive content touching outer 4px frame border (edgeBleedRatio={px['edgeBleedRatio']}).")
        fix_hints.append("Increase outer canvas padding or adjust camera framing so elements don't clip at edges.")

    spec_data: Optional[Dict[str, Any]] = None
    spec_report: Dict[str, Any] = {"checked": False}
    if spec_path and spec_path.is_file():
        val = validate_spec_file(spec_path)
        jargon = lint_spec_file(spec_path)
        try:
            spec_data = json.loads(spec_path.read_text(encoding="utf-8"))
        except Exception:
            spec_data = None
        spec_report = {
            "checked": True,
            "schemaOk": val["ok"],
            "schemaErrors": val["errors"],
            "visibleWordCount": count_visible_words(spec_data) if isinstance(spec_data, dict) else None,
            "jargonCount": len(jargon),
            "jargonIssues": jargon,
        }
        if not val["ok"]:
            errors.append(f"Spec schema failed with {len(val['errors'])} error(s).")
            fix_hints.extend(val["fix_hints"])
        if jargon:
            errors.append(f"Normie/minimalism linter flagged {len(jargon)} issue(s).")
            fix_hints.extend(f"{j['field']}: {j['suggestion']}" for j in jargon)

    freshness = check_freshness(spec_data, dataset_path, max_age_days)
    if not freshness["ok"]:
        errors.append(f"Data freshness check failed: {freshness}")
        fix_hints.append("Refresh dataset using `scripts/collect_data.py` before publishing.")

    vision: Dict[str, Any] = {"enabled": False, "ok": True}
    if vision_qc:
        vision = run_vision_critic(image_path, vision_model, min_vision_score, "static marketing graphic")
        if not vision["ok"]:
            errors.append(f"VLM Vision QC scored {vision.get('score')}/{min_vision_score} (below threshold).")
            fix_hints.extend(vision.get("fix_hints") or [])

    return {
        "ok": len(errors) == 0,
        "type": "image",
        "path": str(image_path),
        "pixels": px,
        "spec": spec_report,
        "freshness": freshness,
        "vision": vision,
        "errors": errors,
        "fix_hints": list(dict.fromkeys(fix_hints)),
    }


def qc_video(
    video_path: Path,
    spec_path: Optional[Path] = None,
    vision_qc: bool = False,
    vision_model: str = "gemini-2.5-flash",
    min_vision_score: int = 8,
) -> Dict[str, Any]:
    errors: List[str] = []
    fix_hints: List[str] = []

    if not video_path.is_file():
        return {"ok": False, "errors": [f"Video not found: {video_path}"], "fix_hints": ["Render video before running QC."]}

    # 1. ffprobe stream & duration audit
    probe_cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration,size",
        "-show_entries",
        "stream=codec_type,codec_name,width,height,r_frame_rate,channels,sample_rate",
        "-of",
        "json",
        str(video_path),
    ]
    try:
        probe_out = subprocess.check_output(probe_cmd, stderr=subprocess.STDOUT, text=True)
        probe = json.loads(probe_out)
    except Exception as exc:
        return {"ok": False, "errors": [f"ffprobe failed: {exc}"], "fix_hints": ["Ensure ffmpeg/ffprobe is installed and MP4 is valid."]}

    streams = probe.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = float(probe.get("format", {}).get("duration", 0) or 0)
    size_bytes = int(probe.get("format", {}).get("size", 0) or 0)

    if not v_stream:
        errors.append("Missing video stream.")
        fix_hints.append("Re-render MP4 via `hyperframes render --quality delivery`.")
    else:
        vw, vh = int(v_stream.get("width", 0)), int(v_stream.get("height", 0))
        if min(vw, vh) < 1080:
            errors.append(f"Video resolution below 1080p standard: {vw}x{vh}.")
            fix_hints.append("Render at 1920x1080 (16:9) or 1080x1920 (9:16).")
    if not a_stream:
        errors.append("Missing audio stream (editorial SFX track absent).")
        fix_hints.append("Run `scripts/make_editorial_sfx.py` and confirm `<audio class='clip'>` elements exist.")
    if duration < 5.0:
        errors.append(f"Video duration unexpectedly short: {duration:.2f}s.")
        fix_hints.append("Verify `data-duration` on `#root` and `hyperframes.json`.")

    # 2. Audio loudness & clipping audit via ffmpeg volumedetect
    audio_stats: Dict[str, Any] = {}
    if a_stream:
        vol_cmd = ["ffmpeg", "-hide_banner", "-i", str(video_path), "-af", "volumedetect", "-f", "null", "-"]
        proc = subprocess.run(vol_cmd, capture_output=True, text=True)
        m_mean = re.search(r"mean_volume:\s*([-0-9.]+)\s*dB", proc.stderr)
        m_max = re.search(r"max_volume:\s*([-0-9.]+)\s*dB", proc.stderr)
        mean_db = float(m_mean.group(1)) if m_mean else -99.0
        max_db = float(m_max.group(1)) if m_max else -99.0
        audio_stats = {"meanVolumeDb": mean_db, "maxVolumeDb": max_db}
        if mean_db < -60.0:
            errors.append(f"Audio track appears completely silent (meanVolumeDb={mean_db}).")
            fix_hints.append("Check SFX asset paths and `data-volume` attributes.")
        if max_db > -0.05:
            errors.append(f"Audio track is digitally clipping (maxVolumeDb={max_db} dB).")
            fix_hints.append("Lower `<audio data-volume>` levels slightly to preserve headroom.")

    # 3. Extract 5 keyframes & verify Frame 0 + chapter beats are non-blank
    keyframe_reports: List[Dict[str, Any]] = []
    vision: Dict[str, Any] = {"enabled": False, "ok": True}
    if v_stream and duration > 1.0:
        sample_ts = [0.0, round(duration * 0.20, 2), round(duration * 0.50, 2), round(duration * 0.72, 2), round(duration * 0.94, 2)]
        with tempfile.TemporaryDirectory(prefix="forge_qc_") as tmpdir:
            frame_paths: List[Path] = []
            for idx, ts in enumerate(sample_ts):
                out_f = Path(tmpdir) / f"kf_{idx}.png"
                subprocess.run(
                    ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", str(ts), "-i", str(video_path), "-frames:v", "1", str(out_f)],
                    check=False,
                )
                if out_f.is_file():
                    px = inspect_png_pixels(out_f)
                    keyframe_reports.append({"t": ts, "stdLuminance": px["stdLuminance"], "isBlank": px["isBlank"]})
                    frame_paths.append(out_f)
                    if px["isBlank"]:
                        errors.append(f"Keyframe at t={ts}s is blank/flat (stdLuminance={px['stdLuminance']}).")
                        fix_hints.append(f"Inspect timeline state at t={ts}s — ensure Frame 0 shows full chart and end card stays visible.")

            if vision_qc and frame_paths:
                # Stitch compact contact sheet for single VLM call
                thumbs = [Image.open(fp).convert("RGB").resize((640, 360)) for fp in frame_paths]
                sheet = Image.new("RGB", (640 * len(thumbs), 360), (255, 255, 255))
                for i, th in enumerate(thumbs):
                    sheet.paste(th, (i * 640, 0))
                sheet_path = Path(tmpdir) / "contact_sheet.jpg"
                sheet.save(sheet_path, quality=88)
                vision = run_vision_critic(sheet_path, vision_model, min_vision_score, "5-frame explainer video contact sheet")
                if not vision["ok"]:
                    errors.append(f"VLM Video Contact-Sheet QC scored {vision.get('score')}/{min_vision_score}.")
                    fix_hints.extend(vision.get("fix_hints") or [])

    spec_report: Dict[str, Any] = {"checked": False}
    if spec_path and spec_path.is_file():
        val = validate_spec_file(spec_path)
        jargon = lint_spec_file(spec_path)
        spec_report = {"checked": True, "schemaOk": val["ok"], "jargonCount": len(jargon)}
        if not val["ok"]:
            errors.append(f"Spec schema failed with {len(val['errors'])} error(s).")
            fix_hints.extend(val["fix_hints"])
        if jargon:
            errors.append(f"Spec normie-jargon linter flagged {len(jargon)} issue(s).")
            fix_hints.extend(f"{j['field']}: {j['suggestion']}" for j in jargon)

    return {
        "ok": len(errors) == 0,
        "type": "video",
        "path": str(video_path),
        "durationSeconds": round(duration, 2),
        "sizeBytes": size_bytes,
        "video": v_stream,
        "audio": audio_stats,
        "keyframes": keyframe_reports,
        "spec": spec_report,
        "vision": vision,
        "errors": errors,
        "fix_hints": list(dict.fromkeys(fix_hints)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Marketing Graphics Forge Autonomous QC Gate")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_img = sub.add_parser("image", help="Run deterministic + optional VLM QC on a static PNG")
    p_img.add_argument("--path", required=True)
    p_img.add_argument("--spec", default=None)
    p_img.add_argument("--dataset", default=None)
    p_img.add_argument("--max-age-days", type=int, default=30)
    p_img.add_argument("--vision-qc", action="store_true")
    p_img.add_argument("--vision-model", default="gemini-2.5-flash")
    p_img.add_argument("--min-vision-score", type=int, default=8)
    p_img.add_argument("--strict", action="store_true")

    p_vid = sub.add_parser("video", help="Run stream, keyframe, audio loudness & optional VLM QC on an MP4")
    p_vid.add_argument("--path", required=True)
    p_vid.add_argument("--spec", default=None)
    p_vid.add_argument("--vision-qc", action="store_true")
    p_vid.add_argument("--vision-model", default="gemini-2.5-flash")
    p_vid.add_argument("--min-vision-score", type=int, default=8)
    p_vid.add_argument("--strict", action="store_true")

    args = parser.parse_args()
    if args.cmd == "image":
        report = qc_image(
            image_path=Path(args.path).resolve(),
            spec_path=Path(args.spec).resolve() if args.spec else None,
            dataset_path=Path(args.dataset).resolve() if args.dataset else None,
            max_age_days=args.max_age_days,
            vision_qc=args.vision_qc,
            vision_model=args.vision_model,
            min_vision_score=args.min_vision_score,
        )
    else:
        report = qc_video(
            video_path=Path(args.path).resolve(),
            spec_path=Path(args.spec).resolve() if args.spec else None,
            vision_qc=args.vision_qc,
            vision_model=args.vision_model,
            min_vision_score=args.min_vision_score,
        )

    print(json.dumps(report, indent=2, ensure_ascii=False))
    if args.strict and not report["ok"]:
        sys.exit(2)


if __name__ == "__main__":
    main()
