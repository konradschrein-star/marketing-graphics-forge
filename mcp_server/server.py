#!/usr/bin/env python3
"""
Marketing Graphics Forge — Zero-Dependency MCP Server (stdio JSON-RPC 2.0).

Exposes the complete autonomous marketing graphics & live animated explainer
pipeline natively to Claude Code, Antigravity, Cursor, and AI OS agent swarms
without requiring any external MCP SDK package.

Tools exposed:
  - list_engines_and_themes
  - collect_live_llms
  - watch_price_diffs
  - validate_and_lint_spec
  - render_graphic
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

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from collect_data import lint_spec_file  # noqa: E402
from qc import qc_image, qc_video  # noqa: E402
from run_campaign import execute_campaign  # noqa: E402
from validate_spec import validate_spec_file  # noqa: E402
from watch_prices import diff_prices  # noqa: E402

SERVER_INFO = {
    "name": "marketing-graphics-forge",
    "version": "3.0.0",
}

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "list_engines_and_themes",
        "description": "List all 9 static graphic engines, 4 live animated explainer engines, and installed brand theme packs.",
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
        "description": "Compare live OpenRouter pricing against cached baseline to detect breaking price drops or newly launched frontier models.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "min_pct_change": {"type": "number", "default": 5.0},
                "update_baseline": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "validate_and_lint_spec",
        "description": "Validate a chart spec JSON against strict schemas and run the Normie Jargon Linter, returning actionable fix_hints[].",
        "inputSchema": {
            "type": "object",
            "required": ["spec_path"],
            "properties": {"spec_path": {"type": "string"}},
        },
    },
    {
        "name": "render_graphic",
        "description": "Validate and render a static 2K/4K PNG with zero-overlap & DOM runtime guards and optional brand Theme Pack.",
        "inputSchema": {
            "type": "object",
            "required": ["mode", "spec_path", "out_path"],
            "properties": {
                "mode": {"type": "string", "enum": ["2d", "3d", "receipt", "budget", "tier", "towers", "matrix", "quadrant", "snowball"]},
                "spec_path": {"type": "string"},
                "out_path": {"type": "string"},
                "scale": {"type": "number", "default": 2.0},
                "theme": {"type": "string", "default": "avatarity-light"},
            },
        },
    },
    {
        "name": "render_explainer",
        "description": "Scaffold, validate, and render a live 16:9 or 9:16 animated HyperFrames explainer MP4 from a single JSON spec.",
        "inputSchema": {
            "type": "object",
            "required": ["engine", "spec_path", "project_dir", "out_mp4"],
            "properties": {
                "engine": {"type": "string", "enum": ["towers", "cube", "snowball", "quadrant"]},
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
        "description": "Execute a full autonomous campaign.json brief (collect, validate, lint, render static & animated assets, QC, emit manifest.json).",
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
    if name == "list_engines_and_themes":
        themes = []
        if THEMES_DIR.exists():
            for tf in sorted(THEMES_DIR.glob("*.json")):
                td = json.loads(tf.read_text(encoding="utf-8"))
                themes.append({"name": tf.stem, "description": td.get("description", ""), "watermark": td.get("watermark", "")})
        return {
            "ok": True,
            "staticModes": ["matrix", "quadrant", "snowball", "budget", "tier", "towers", "receipt", "2d", "3d"],
            "explainerEngines": ["towers", "snowball", "quadrant", "cube"],
            "supportedAspects": ["16:9", "9:16"],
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
        return diff_prices(
            baseline_path=REPO_ROOT / "data" / "openrouter-top-summary.json",
            min_pct_change=float(args.get("min_pct_change", 5.0)),
            update_baseline=bool(args.get("update_baseline", False)),
        )

    if name == "validate_and_lint_spec":
        sp = resolve_path(args["spec_path"])
        val = validate_spec_file(sp)
        jargon = lint_spec_file(sp)
        hints = list(val["fix_hints"]) + [f"{j['field']}: {j['suggestion']}" for j in jargon]
        return {
            "ok": val["ok"] and len(jargon) == 0,
            "schema": val,
            "jargonCount": len(jargon),
            "jargonIssues": jargon,
            "fix_hints": list(dict.fromkeys(hints)),
        }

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
