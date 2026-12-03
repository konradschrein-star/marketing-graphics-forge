#!/usr/bin/env python3
"""
Marketing Graphics Forge — Strict JSON Schema & Self-Healing Spec Validator.

Validates any chart or explainer spec JSON before Playwright/Chrome ever opens,
catching missing keys, invalid numbers, literal 'undefined'/'NaN' strings, and
broken numeric ranges — returning structured `fix_hints[]` so autonomous agent
swarms can self-heal specs in 1 retry.

Examples:
  python scripts/validate_spec.py --spec specs/30-dollars-video-matrix.json --strict
  python scripts/validate_spec.py --spec specs/ --strict
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import jsonschema

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMAS_PATH = REPO_ROOT / "schemas" / "spec-schemas.json"

FORBIDDEN_TOKENS_RE = re.compile(r"(?i)(?:^|\b)(undefined|nan|\[object object\])(?:\b|$)")


def load_schema_registry() -> Dict[str, Any]:
    return json.loads(SCHEMAS_PATH.read_text(encoding="utf-8"))


def walk_values(obj: Any, path: str = "") -> List[Tuple[str, Any]]:
    out: List[Tuple[str, Any]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("iconDataUrl", "image"):
                continue
            p = f"{path}.{k}" if path else k
            out.append((p, v))
            out.extend(walk_values(v, p))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            p = f"{path}[{i}]"
            out.append((p, item))
            out.extend(walk_values(item, p))
    return out


def validate_spec_data(data: Any, label: str = "spec.json") -> Dict[str, Any]:
    """Validate an already-parsed spec dict and return structured errors + fix_hints."""
    errors: List[Dict[str, str]] = []
    fix_hints: List[str] = []

    if not isinstance(data, dict):
        return {
            "ok": False,
            "file": label,
            "mode": None,
            "errors": [{"path": "$", "rule": "root_type", "message": "Spec root must be a JSON object."}],
            "fix_hints": ["Wrap your chart spec in a top-level JSON object with a valid `mode` field."],
        }

    registry = load_schema_registry()
    modes = registry["modes"]
    mode = data.get("mode")
    if mode not in modes:
        valid_list = ", ".join(sorted(modes.keys()))
        errors.append(
            {
                "path": "mode",
                "rule": "invalid_mode",
                "message": f"Unsupported or missing mode '{mode}'. Valid modes: {valid_list}.",
            }
        )
        fix_hints.append(f"Set top-level `mode` to one of: {valid_list}.")
        return {"ok": False, "file": label, "mode": mode, "errors": errors, "fix_hints": fix_hints}

    schema = modes[mode]
    validator = jsonschema.Draft7Validator(schema)
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        err_path = ".".join(str(p) for p in err.path) or "$"
        errors.append(
            {
                "path": err_path,
                "rule": f"schema.{err.validator}",
                "message": err.message,
            }
        )
        if err.validator == "required":
            fix_hints.append(f"At `{err_path}`: {err.message}.")
        elif err.validator == "anyOf":
            fix_hints.append(f"At `{err_path}`: satisfy at least one required key group in schema for mode `{mode}`.")
        else:
            fix_hints.append(f"Fix `{err_path}` ({err.message}).")

    # Validate optional explainer block if present
    if "explainer" in data and isinstance(data["explainer"], dict):
        exp_validator = jsonschema.Draft7Validator(registry["commonDefs"]["explainerBlock"])
        for err in sorted(exp_validator.iter_errors(data["explainer"]), key=lambda e: list(e.path)):
            err_path = "explainer." + ".".join(str(p) for p in err.path)
            errors.append({"path": err_path, "rule": f"explainer.{err.validator}", "message": err.message})
            fix_hints.append(f"Fix `{err_path}`: {err.message}.")

    # Domain numeric & forbidden-token checks
    for field_path, val in walk_values(data):
        if isinstance(val, float) and (math.isnan(val) or math.isinf(val)):
            errors.append({"path": field_path, "rule": "non_finite_number", "message": f"Non-finite number: {val}"})
            fix_hints.append(f"Replace non-finite numeric value at `{field_path}` with a valid finite number.")
        elif isinstance(val, str):
            clean = re.sub(r"<[^>]+>", " ", val)
            m = FORBIDDEN_TOKENS_RE.search(clean)
            if m:
                errors.append(
                    {
                        "path": field_path,
                        "rule": "forbidden_literal",
                        "message": f"Found literal '{m.group(1)}' inside text: {val[:80]}",
                    }
                )
                fix_hints.append(f"Remove literal '{m.group(1)}' from `{field_path}` and supply real copy.")

    # Cross-field domain invariants
    if mode == "2d" and isinstance(data.get("xMin"), (int, float)) and isinstance(data.get("xMax"), (int, float)):
        if data["xMin"] >= data["xMax"]:
            errors.append({"path": "xMin", "rule": "axis_range", "message": "xMin must be strictly less than xMax."})
            fix_hints.append("Ensure `xMin < xMax` for mode `2d`.")
    if mode == "quadrant":
        for axis_name in ("xAxis", "yAxis"):
            ax = data.get(axis_name)
            if isinstance(ax, dict):
                mn, mx = ax.get("min"), ax.get("max")
                if isinstance(mn, (int, float)) and isinstance(mx, (int, float)) and mn >= mx:
                    errors.append({"path": f"{axis_name}.min", "rule": "axis_range", "message": f"{axis_name}.min must be < max."})
                    fix_hints.append(f"Ensure `{axis_name}.min < {axis_name}.max`.")
                if ax.get("scale") == "log" and isinstance(mn, (int, float)) and mn <= 0:
                    errors.append({"path": f"{axis_name}.min", "rule": "log_non_positive", "message": "Log axis min must be > 0."})
                    fix_hints.append(f"Set `{axis_name}.min` to a strictly positive value (> 0) when `scale` is `log`.")

    return {
        "ok": len(errors) == 0,
        "file": label,
        "mode": mode,
        "errors": errors,
        "fix_hints": list(dict.fromkeys(fix_hints)),
    }


def validate_spec_file(spec_path: Path) -> Dict[str, Any]:
    try:
        data = json.loads(spec_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return {
            "ok": False,
            "file": spec_path.name,
            "mode": None,
            "errors": [{"path": "$", "rule": "invalid_json", "message": str(exc)}],
            "fix_hints": [f"Fix JSON syntax error in {spec_path.name}: {exc}"],
        }
    return validate_spec_data(data, label=spec_path.name)


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate Marketing Graphics Forge specs against strict JSON Schemas")
    parser.add_argument("--spec", required=True, help="Path to a spec JSON file or directory of specs")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any validation error is found")
    args = parser.parse_args()

    target = Path(args.spec).resolve()
    files = [target] if target.is_file() else sorted(target.glob("*.json"))
    results = [validate_spec_file(f) for f in files]
    total_errors = sum(len(r["errors"]) for r in results)
    all_hints = [h for r in results for h in r["fix_hints"]]

    summary = {
        "ok": total_errors == 0,
        "filesChecked": len(files),
        "errorCount": total_errors,
        "results": results,
        "fix_hints": all_hints,
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    if args.strict and total_errors > 0:
        sys.exit(2)


if __name__ == "__main__":
    main()
