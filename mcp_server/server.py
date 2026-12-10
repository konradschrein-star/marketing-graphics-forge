#!/usr/bin/env python3
"""
Marketing Graphics Forge — Zero-Dependency MCP Server (v4.1, stdio JSON-RPC 2.0).

Exposes the complete tasteful autonomous marketing graphics, carousel, price-drop
auto-forge, and live animated explainer pipeline natively to Claude Code,
Antigravity, Cursor, and AI OS agent swarms without requiring any external MCP SDK.

Tools exposed (12):
  - doctor
  - recommend_engine
  - list_engines_and_themes
  - collect_live_llms
  - watch_price_diffs
  - validate_and_lint_spec
  - auto_produce
  - render_graphic
  - render_carousel
  - render_explainer
  - qc_asset
  - run_campaign

Run via stdio:
  python mcp_server/server.py
"""

from __future__ import annotations

import json
import subprocess
import sys
import traceback
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
THEMES_DIR = REPO_ROOT / "themes"
CATALOG_PATH = REPO_ROOT / "catalog" / "engines.json"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from agent_forge import produce_asset, recommend_engine, run_doctor  # noqa: E402
from collect_data import lint_spec_file  # noqa: E402
from qc import qc_image, qc_video  # noqa: E402
from run_campaign import execute_campaign  # noqa: E402
from validate_spec import validate_spec_file  # noqa: E402
from watch_prices import diff_prices  # noqa: E402

SERVER_INFO = {
    "name": "marketing-graphics-forge",
    "version": "4.2.0",
}

STATIC_MODES = [
    "sankey",
    "treemap",
    "bubbles",
    "dumbbell",
    "waterfall",
    "slope",
    "bump",
    "funnel",
    "tutorial",
    "towers",
    "matrix",
    "snowball",
    "quadrant",
    "tier",
    "budget",
    "receipt",
    "2d",
    "3d",
]

EXPLAINER_ENGINES = ["towers", "snowball", "quadrant", "sankey", "treemap", "bump", "cube"]

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "doctor",
        "description": "Verify local headless Chrome, Three.js bundle, offline fonts, ffmpeg/ffprobe, npx, and Engine Taste Catalog readiness.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "recommend_engine",
        "description": (
            "ALWAYS call this first when deciding which visual representation fits a marketing story. "
            "Returns top 2 tasteful engine choices, why they fit, anti-patterns to avoid, strict word budget, "
            "and a ready-to-fill minimal JSON template."
        ),
        "inputSchema": {
            "type": "object",
            "required": ["goal"],
            "properties": {
                "goal": {
                    "type": "string",
                    "description": "Plain-English description of the data story (e.g., 'expose hidden add-on fees on a $35 plan', '2024 vs 2026 cost drop across 4 video tools', 'show where $100 goes').",
                },
                "item_count": {"type": "integer", "default": 5, "description": "Approximate number of items/series/stages."},
                "prefer_animated": {"type": "boolean", "default": False, "description": "If true, prioritize engines that also have a live animated explainer."},
            },
        },
    },
    {
        "name": "list_engines_and_themes",
        "description": "List all 18 static graphic engines (including editorial tutorial cheatsheets), optional carousel mode, 7 live animated explainer engines, design rules, and installed brand theme packs.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "collect_live_llms",
        "description": "Fetch live LLM pricing from OpenRouter's public API and translate token rates into 300-page books per budget.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "budget": {"type": "number", "default": 10.0},
                "out": {"type": "string", "default": "data/openrouter-models-live.json"},
                "summary_out": {"type": "string", "default": "data/openrouter-top-summary.json"},
            },
        },
    },
    {
        "name": "watch_price_diffs",
        "description": "Compare live OpenRouter pricing against cached baseline to detect price drops/hikes or newly released models. Set auto_forge=true to automatically generate and QC minimalist announcement graphics.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "min_pct_change": {"type": "number", "default": 5.0},
                "update_baseline": {"type": "boolean", "default": False},
                "auto_forge": {"type": "boolean", "default": False},
                "out_dir": {"type": "string", "default": "out/price-updates"},
                "theme": {"type": "string", "default": "avatarity-light"},
                "scale": {"type": "number", "default": 2.0},
            },
        },
    },
    {
        "name": "validate_and_lint_spec",
        "description": "Validate a chart/carousel spec JSON against strict Draft-07 schemas and run the Billboard Minimalism & Normie Copy Linter (word caps, no trailing heading periods, no duplicate coordinates), returning actionable fix_hints[].",
        "inputSchema": {
            "type": "object",
            "required": ["spec_path"],
            "properties": {"spec_path": {"type": "string"}},
        },
    },
    {
        "name": "auto_produce",
        "description": (
            "One-shot autonomous production tool: optionally auto-trims trailing heading periods & duplicate quadrant coords, "
            "validates schema + minimalism lint, renders the static PNG (or carousel deck) and optional live animated MP4, "
            "and runs strict pixel/audio/freshness QC in a single call."
        ),
        "inputSchema": {
            "type": "object",
            "required": ["spec_path"],
            "properties": {
                "spec_path": {"type": "string"},
                "out_path": {"type": "string", "description": "Output PNG path (for static modes)."},
                "out_dir": {"type": "string", "description": "Output directory (for carousel mode)."},
                "theme": {"type": "string", "default": "avatarity-light"},
                "scale": {"type": "number", "default": 2.0},
                "auto_trim": {"type": "boolean", "default": True},
                "animate": {"type": "boolean", "default": False},
                "aspect": {"type": "string", "enum": ["16:9", "9:16"], "default": "16:9"},
                "project_dir": {"type": "string"},
                "out_mp4": {"type": "string"},
                "dataset_path": {"type": "string"},
                "vision_qc": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "render_graphic",
        "description": "Validate and render any of the 18 static 2K/4K graphic engines (including `tutorial` cheatsheets) with zero-overlap & DOM runtime guards and optional brand Theme Pack.",
        "inputSchema": {
            "type": "object",
            "required": ["mode", "spec_path", "out_path"],
            "properties": {
                "mode": {"type": "string", "enum": STATIC_MODES},
                "spec_path": {"type": "string"},
                "out_path": {"type": "string"},
                "scale": {"type": "number", "default": 2.0},
                "theme": {"type": "string", "default": "avatarity-light"},
            },
        },
    },
    {
        "name": "render_carousel",
        "description": "Render an optional matched multi-slide carousel deck (4:5 LinkedIn/IG, 16:10 X 4-grid, or 1:1) with embedded live charts and DOM runtime guards.",
        "inputSchema": {
            "type": "object",
            "required": ["spec_path", "out_dir"],
            "properties": {
                "spec_path": {"type": "string"},
                "out_dir": {"type": "string"},
                "scale": {"type": "number", "default": 2.0},
                "theme": {"type": "string", "default": "avatarity-light"},
            },
        },
    },
    {
        "name": "render_explainer",
        "description": "Scaffold, validate, and render a live 16:9 or 9:16 animated HyperFrames explainer MP4 from a single JSON spec (7 engines: towers, snowball, quadrant, sankey, treemap, bump, cube).",
        "inputSchema": {
            "type": "object",
            "required": ["engine", "spec_path", "project_dir", "out_mp4"],
            "properties": {
                "engine": {"type": "string", "enum": EXPLAINER_ENGINES},
                "spec_path": {"type": "string"},
                "project_dir": {"type": "string"},
                "out_mp4": {"type": "string"},
                "aspect": {"type": "string", "enum": ["16:9", "9:16"], "default": "16:9"},
                "theme": {"type": "string", "default": "avatarity-light"},
            },
        },
    },
    {
        "name": "qc_asset",
        "description": "Run autonomous deterministic visual/audio/freshness QC (and optional VLM vision critic) on a PNG or MP4.",
        "inputSchema": {
            "type": "object",
            "required": ["asset_type", "path"],
            "properties": {
                "asset_type": {"type": "string", "enum": ["image", "video"]},
                "path": {"type": "string"},
                "spec_path": {"type": "string"},
                "dataset_path": {"type": "string"},
                "max_age_days": {"type": "integer", "default": 30},
                "vision_qc": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "run_campaign",
        "description": "Execute a full autonomous campaign.json brief (collect, validate, lint, render static, carousel & animated assets, run visual diversity taste audit & QC, emit manifest.json).",
        "inputSchema": {
            "type": "object",
            "required": ["brief_path", "out_dir"],
            "properties": {
                "brief_path": {"type": "string"},
                "out_dir": {"type": "string"},
                "skip_videos": {"type": "boolean", "default": False},
                "vision_qc": {"type": "boolean", "default": False},
            },
        },
    },
]


def resolve_path(p: str) -> Path:
    cand = Path(p)
    return cand if cand.is_absolute() else (REPO_ROOT / cand).resolve()


def run_cli_json(cmd: List[str]) -> Dict[str, Any]:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    out = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()
    for line in reversed(out.splitlines()):
        s = line.strip()
        if s.startswith("{") and s.endswith("}"):
            try:
                data = json.loads(s)
                data.setdefault("ok", proc.returncode == 0)
                return data
            except json.JSONDecodeError:
                pass
    return {"ok": proc.returncode == 0, "returncode": proc.returncode, "stdout": out[-1000:], "stderr": err[-1000:]}


def handle_tool_call(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    if name == "doctor":
        return run_doctor()

    if name == "recommend_engine":
        return recommend_engine(
            goal=str(args.get("goal", "")),
            item_count=int(args.get("item_count", 5)),
            prefer_animated=bool(args.get("prefer_animated", False)),
        )

    if name == "list_engines_and_themes":
        themes = []
        if THEMES_DIR.exists():
            for tf in sorted(THEMES_DIR.glob("*.json")):
                td = json.loads(tf.read_text(encoding="utf-8"))
                themes.append({"name": tf.stem, "description": td.get("description", ""), "watermark": td.get("watermark", "")})
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8")) if CATALOG_PATH.is_file() else {}
        return {
            "ok": True,
            "staticModes": STATIC_MODES,
            "carouselMode": "carousel",
            "explainerEngines": EXPLAINER_ENGINES,
            "supportedAspects": ["16:9", "9:16"],
            "carouselAspects": ["4:5", "16:10", "1:1"],
            "designPrinciples": catalog.get("designPrinciples", []),
            "themes": themes,
        }

    if name == "collect_live_llms":
        return run_cli_json(
            [
                sys.executable,
                str(SCRIPTS_DIR / "collect_data.py"),
                "collect-llms",
                "--budget",
                str(args.get("budget", 10.0)),
                "--out",
                str(resolve_path(args.get("out", "data/openrouter-models-live.json"))),
                "--summary-out",
                str(resolve_path(args.get("summary_out", "data/openrouter-top-summary.json"))),
            ]
        )

    if name == "watch_price_diffs":
        auto_dir = resolve_path(args.get("out_dir", "out/price-updates")) if args.get("auto_forge") else None
        return diff_prices(
            baseline_path=REPO_ROOT / "data" / "openrouter-top-summary.json",
            min_pct_change=float(args.get("min_pct_change", 5.0)),
            update_baseline=bool(args.get("update_baseline", False)),
            auto_forge_dir=auto_dir,
            theme=str(args.get("theme", "avatarity-light")),
            scale=float(args.get("scale", 2.0)),
        )

    if name == "validate_and_lint_spec":
        sp = resolve_path(args["spec_path"])
        val = validate_spec_file(sp)
        jargon = lint_spec_file(sp)
        hints = list(val["fix_hints"]) + [f"{j['field']}: {j['suggestion']}" for j in jargon]
        return {
            "ok": val["ok"] and len(jargon) == 0,
            "schema": val,
            "lintIssueCount": len(jargon),
            "lintIssues": jargon,
            "fix_hints": list(dict.fromkeys(hints)),
        }

    if name == "auto_produce":
        return produce_asset(
            spec_path=resolve_path(args["spec_path"]),
            out_path=resolve_path(args["out_path"]) if args.get("out_path") else None,
            out_dir=resolve_path(args["out_dir"]) if args.get("out_dir") else None,
            theme=str(args.get("theme", "avatarity-light")),
            scale=float(args.get("scale", 2.0)),
            auto_trim=bool(args.get("auto_trim", True)),
            animate=bool(args.get("animate", False)),
            aspect=str(args.get("aspect", "16:9")),
            project_dir=resolve_path(args["project_dir"]) if args.get("project_dir") else None,
            out_mp4=resolve_path(args["out_mp4"]) if args.get("out_mp4") else None,
            dataset_path=resolve_path(args["dataset_path"]) if args.get("dataset_path") else None,
            vision_qc=bool(args.get("vision_qc", False)),
        )

    if name == "render_graphic":
        cmd = [
            sys.executable,
            str(SCRIPTS_DIR / "forge.py"),
            str(args["mode"]),
            "--spec",
            str(resolve_path(args["spec_path"])),
            "--out",
            str(resolve_path(args["out_path"])),
            "--scale",
            str(args.get("scale", 2.0)),
        ]
        if args.get("theme"):
            cmd.extend(["--theme", str(args["theme"])])
        return run_cli_json(cmd)

    if name == "render_carousel":
        cmd = [
            sys.executable,
            str(SCRIPTS_DIR / "forge.py"),
            "carousel",
            "--spec",
            str(resolve_path(args["spec_path"])),
            "--out-dir",
            str(resolve_path(args["out_dir"])),
            "--scale",
            str(args.get("scale", 2.0)),
        ]
        if args.get("theme"):
            cmd.extend(["--theme", str(args["theme"])])
        return run_cli_json(cmd)

    if name == "render_explainer":
        cmd = [
            sys.executable,
            str(SCRIPTS_DIR / "build_explainer.py"),
            "--engine",
            str(args["engine"]),
            "--spec",
            str(resolve_path(args["spec_path"])),
            "--project-dir",
            str(resolve_path(args["project_dir"])),
            "--aspect",
            str(args.get("aspect", "16:9")),
            "--render",
            "--out-mp4",
            str(resolve_path(args["out_mp4"])),
        ]
        if args.get("theme"):
            cmd.extend(["--theme", str(args["theme"])])
        return run_cli_json(cmd)

    if name == "qc_asset":
        asset_type = args["asset_type"]
        p = resolve_path(args["path"])
        sp = resolve_path(args["spec_path"]) if args.get("spec_path") else None
        dp = resolve_path(args["dataset_path"]) if args.get("dataset_path") else None
        if asset_type == "image":
            return qc_image(p, sp, dp, max_age_days=int(args.get("max_age_days", 30)), vision_qc=bool(args.get("vision_qc", False)))
        return qc_video(p, sp, vision_qc=bool(args.get("vision_qc", False)))

    if name == "run_campaign":
        return execute_campaign(
            brief_path=resolve_path(args["brief_path"]),
            out_dir=resolve_path(args["out_dir"]),
            skip_videos=bool(args.get("skip_videos", False)),
            vision_qc=bool(args.get("vision_qc", False)),
        )

    raise ValueError(f"Unknown tool: {name}")


def send_response(msg: Dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle_request(req: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": params.get("protocolVersion", "2024-11-05"),
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        tool_name = params.get("name", "")
        tool_args = params.get("arguments") or {}
        try:
            payload = handle_tool_call(tool_name, tool_args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload, indent=2, ensure_ascii=False)}],
                    "isError": not bool(payload.get("ok", True)),
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"ok": False, "error": str(exc), "trace": traceback.format_exc()[-600:]})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> None:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_request(req)
        if resp is not None:
            send_response(resp)


if __name__ == "__main__":
    main()
