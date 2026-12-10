#!/usr/bin/env python3
"""
Marketing Graphics Forge — Automated Zero-Network Self-Test Suite (v4.1).

Verifies:
  1. Every JSON spec in `specs/` validates cleanly against `schemas/spec-schemas.json`.
  2. Every active modern spec passes `collect_data.py lint` (billboard minimalism,
     zero trailing heading periods, zero normie jargon, zero duplicate coords).
  3. Negative linter traps catch `heading_trailing_period`, `wall_of_text`,
     `normie_jargon`, and `redundant_axis_numbers` AND `agent_forge.auto_trim_spec()`
     repairs heading periods & duplicate quadrant coordinates cleanly.
  4. `catalog/engines.json` stays 100% synchronized with schemas & templates.
  5. `agent_forge.recommend_engine()` picks the expected top engines across 7 distinct stories.
  6. `agent_forge.run_doctor()` reports a healthy local environment.
  7. `mcp_server/server.py` stdio JSON-RPC 2.0 handshake, 12-tool listing, `recommend_engine`, and `doctor`.

Usage:
  python scripts/test_forge.py
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Dict, List

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
SPECS_DIR = REPO_ROOT / "specs"
SCHEMAS_PATH = REPO_ROOT / "schemas" / "spec-schemas.json"
CATALOG_PATH = REPO_ROOT / "catalog" / "engines.json"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from agent_forge import auto_trim_spec, recommend_engine, run_doctor  # noqa: E402
from collect_data import lint_spec_file  # noqa: E402
from validate_spec import validate_spec_file  # noqa: E402

# Legacy v1/v2 archive specs predating v3.1 billboard minimalism lint rules
LEGACY_ARCHIVE_SPECS = {
    "ai-video-apis-8k.json",
    "api-unit-economics-2d.json",
    "credit-receipt-100.json",
    "faceless-niches-3d.json",
    "nano-banana-images-20k.json",
    "use-case-receipts.json",
    "video-cost-with-retries.json",
    "youtube-automation-stacks.json",
}


def test_all_specs_schema_valid() -> Dict[str, Any]:
    specs = sorted(SPECS_DIR.glob("*.json"))
    failures: List[Dict[str, Any]] = []
    for sp in specs:
        res = validate_spec_file(sp)
        if not res["ok"]:
            failures.append({"spec": sp.name, "errors": res["errors"]})
    assert len(specs) >= 12, f"Expected >= 12 specs, found {len(specs)}"
    assert not failures, f"Schema validation failures: {failures}"
    return {"checkedSpecs": len(specs)}


def test_modern_specs_pass_minimalism_lint() -> Dict[str, Any]:
    checked = 0
    failures: List[Dict[str, Any]] = []
    for sp in sorted(SPECS_DIR.glob("*.json")):
        if sp.name in LEGACY_ARCHIVE_SPECS:
            continue
        checked += 1
        issues = lint_spec_file(sp)
        if issues:
            failures.append({"spec": sp.name, "issues": issues})
    assert not failures, f"Minimalism lint failures: {failures}"
    return {"checkedModernSpecs": checked}


def test_linter_negative_traps_and_auto_trim() -> Dict[str, Any]:
    bad_spec = {
        "mode": "quadrant",
        "title": "AI Pricing Map.",
        "subtitle": "This subtitle is intentionally far too long so the linter catches bloated billboard subtitles immediately",
        "xMin": 0,
        "xMax": 100,
        "yMin": 0,
        "yMax": 100,
        "items": [
            {"name": "Alpha", "x": 40, "y": 80, "meta": "Score 80 · $10/1M", "featured": True},
            {"name": "Beta", "x": 70, "y": 50, "meta": "Uses amortized latency for token efficiency"},
        ],
        "explainer": {
            "chapters": [{"headline": "Bad chapter title."}],
            "beats": [{"title": "Bad beat dot."}],
            "endCard": {"headlineHtml": "No dots<br/><em>here.</em>"},
        },
    }
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "bad.json"
        p.write_text(json.dumps(bad_spec, indent=2), encoding="utf-8")
        issues = lint_spec_file(p)
        rules = {i["rule"] for i in issues}
        assert "heading_trailing_period" in rules, f"Missed heading_trailing_period in {rules}"
        assert "redundant_axis_numbers" in rules, f"Missed redundant_axis_numbers in {rules}"
        assert "subtitle_too_long" in rules, f"Missed subtitle_too_long in {rules}"
        assert "normie_jargon" in rules, f"Missed normie_jargon in {rules}"

        changes = auto_trim_spec(p)
        assert len(changes) >= 5, f"Expected >=5 auto-trim fixes, got {changes}"
        after_issues = lint_spec_file(p)
        after_rules = {i["rule"] for i in after_issues}
        assert "heading_trailing_period" not in after_rules, f"auto_trim failed to remove heading dots: {after_issues}"
        assert "redundant_axis_numbers" not in after_rules, f"auto_trim failed to remove duplicate coords: {after_issues}"
    return {"caughtRules": sorted(rules), "autoTrimFixes": len(changes)}


def test_catalog_schema_template_sync() -> Dict[str, Any]:
    schemas = json.loads(SCHEMAS_PATH.read_text(encoding="utf-8"))["modes"]
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    engines = catalog.get("engines", [])
    assert len(engines) >= 13, f"Expected >=13 catalog engines, got {len(engines)}"
    missing_schemas = []
    for eng in engines:
        mode = eng["mode"]
        if mode not in schemas:
            missing_schemas.append(mode)
        assert eng.get("minimalTemplate"), f"Engine '{mode}' missing minimalTemplate"
    assert not missing_schemas, f"Catalog modes missing JSON schemas: {missing_schemas}"
    return {"catalogEngines": len(engines)}


def test_engine_recommender_accuracy() -> Dict[str, Any]:
    cases = [
        ("show where $100 goes and leaks into failed renders", 5, False, "sankey"),
        ("one giant block swallows tiny rivals in a share of budget", 5, False, "treemap"),
        ("expose hidden add-on fees stacking on top of a $35 base plan", 4, False, "waterfall"),
        ("compare 2024 vs 2026 video cost drop across 4 tools", 4, False, "slope"),
        ("who overtook whom in the 2024 to 2026 rank race", 4, True, "bump"),
        ("credit pack melting step by step down a funnel", 4, False, "funnel"),
        ("planet scale circle size contrast of books per $10", 4, False, "bubbles"),
        ("step-by-step full tutorial cheatsheet setup workflow with settings card", 14, False, "tutorial"),
    ]
    results = []
    for goal, n, anim, expected in cases:
        rec = recommend_engine(goal, item_count=n, prefer_animated=anim)
        top_modes = [r["mode"] for r in rec["recommendations"]]
        assert expected in top_modes, f"Goal '{goal}': expected '{expected}' in top 2, got {top_modes}"
        results.append({"expected": expected, "top2": top_modes})
    return {"casesPassed": len(results), "results": results}


def test_doctor_health() -> Dict[str, Any]:
    rep = run_doctor()
    assert rep["ok"], f"Doctor check failed: {json.dumps(rep, indent=2)}"
    return {"checksOk": len(rep["checks"])}


def test_mcp_server_stdio() -> Dict[str, Any]:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "recommend_engine", "arguments": {"goal": "hidden add-on fees stacking up from $35 to $140", "item_count": 4}},
        },
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "doctor", "arguments": {}}},
    ]
    stdin_payload = "\n".join(json.dumps(r) for r in requests) + "\n"
    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "mcp_server" / "server.py")],
        input=stdin_payload,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, f"MCP server exited {proc.returncode}: {proc.stderr}"
    lines = [json.loads(ln) for ln in proc.stdout.strip().splitlines() if ln.strip()]
    assert len(lines) == 4, f"Expected 4 JSON-RPC responses, got {len(lines)}"
    assert lines[0]["result"]["serverInfo"]["version"] == "4.2.0"
    tools = {t["name"]: t for t in lines[1]["result"]["tools"]}
    assert len(tools) == 12, f"Expected 12 MCP tools, got {len(tools)}: {sorted(tools.keys())}"
    assert "waterfall" in tools["render_graphic"]["inputSchema"]["properties"]["mode"]["enum"]
    assert "slope" in tools["render_graphic"]["inputSchema"]["properties"]["mode"]["enum"]
    assert "tutorial" in tools["render_graphic"]["inputSchema"]["properties"]["mode"]["enum"]
    assert "bump" in tools["render_explainer"]["inputSchema"]["properties"]["engine"]["enum"]
    assert "auto_produce" in tools and "doctor" in tools
    rec_payload = json.loads(lines[2]["result"]["content"][0]["text"])
    assert rec_payload["recommendations"][0]["mode"] == "waterfall", f"Expected waterfall first, got {rec_payload['recommendations'][0]['mode']}"
    doc_payload = json.loads(lines[3]["result"]["content"][0]["text"])
    assert doc_payload["ok"] is True
    return {"mcpVersion": lines[0]["result"]["serverInfo"]["version"], "toolCount": len(tools)}


def main() -> None:
    tests: List[tuple[str, Callable[[], Dict[str, Any]]]] = [
        ("all_specs_schema_valid", test_all_specs_schema_valid),
        ("modern_specs_pass_minimalism_lint", test_modern_specs_pass_minimalism_lint),
        ("linter_negative_traps_and_auto_trim", test_linter_negative_traps_and_auto_trim),
        ("catalog_schema_template_sync", test_catalog_schema_template_sync),
        ("engine_recommender_accuracy", test_engine_recommender_accuracy),
        ("doctor_health", test_doctor_health),
        ("mcp_server_stdio", test_mcp_server_stdio),
    ]
    report: Dict[str, Any] = {"ok": True, "passed": 0, "failed": 0, "results": []}
    for name, fn in tests:
        try:
            detail = fn()
            report["passed"] += 1
            report["results"].append({"test": name, "ok": True, "detail": detail})
        except Exception as exc:
            report["ok"] = False
            report["failed"] += 1
            report["results"].append({"test": name, "ok": False, "error": str(exc)})
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if not report["ok"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
