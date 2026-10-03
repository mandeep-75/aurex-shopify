#!/usr/bin/env python3
"""Validate theme schema JSON against the constraints Shopify enforces on upload.

Catches the two classes of failure that abort a `theme push`:
  - range settings with more than 101 steps
  - blank `default` values
Plus a few adjacent traps worth failing early.

Usage: python3 .aurex/validate_schema.py [root]
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import jsonc  # noqa: E402

MAX_RANGE_STEPS = 101
BLANK_DEFAULTS = ("", " ", None)


def walk_settings(node, path, out):
    """Collect every settings array anywhere in a schema (sections nest blocks)."""
    if isinstance(node, dict):
        if isinstance(node.get("settings"), list):
            out.append((path, node["settings"]))
        for key in ("blocks", "default", "sections"):
            if key in node:
                child = node[key]
                if isinstance(child, list):
                    for i, item in enumerate(child):
                        walk_settings(item, f"{path}.{key}[{i}]", out)
                elif isinstance(child, dict):
                    for name, item in child.items():
                        walk_settings(item, f"{path}.{key}.{name}", out)
        for key, val in node.items():
            if key not in ("settings", "blocks", "default", "sections"):
                walk_settings(val, f"{path}.{key}", out)
    elif isinstance(node, list):
        for i, item in enumerate(node):
            walk_settings(item, f"{path}[{i}]", out)


def check_schema(label, schema, errors):
    arrays = []
    walk_settings(schema, label, arrays)
    for path, settings in arrays:
        for s in settings:
            if not isinstance(s, dict):
                continue
            sid = s.get("id", "<no id>")
            stype = s.get("type")

            if stype == "range":
                lo, hi, step = s.get("min"), s.get("max"), s.get("step", 1)
                has_step = all(isinstance(v, (int, float)) for v in (lo, hi, step))
                if has_step:
                    steps = (hi - lo) / step + 1
                    if steps > MAX_RANGE_STEPS:
                        errors.append(
                            f"{path}.{sid}: range has {steps:g} steps "
                            f"(min={lo} max={hi} step={step}); max is {MAX_RANGE_STEPS}"
                        )
                default = s.get("default")
                if default is not None and None not in (lo, hi, step):
                    offset = (default - lo) / step
                    if abs(offset - round(offset)) > 1e-9:
                        errors.append(
                            f"{path}.{sid}: default {default} is not reachable "
                            f"from min={lo} step={step}"
                        )
                if default is not None and not (lo <= default <= hi):
                    errors.append(f"{path}.{sid}: default {default} outside [{lo}, {hi}]")

            # Shopify rejects blank defaults on text-like settings. Selects legitimately
            # ship "" in this theme, so scope the rule to text types.
            if (
                stype in ("text", "textarea", "url")
                and "default" in s
                and isinstance(s["default"], str)
                and s["default"].strip() == ""
            ):
                errors.append(f"{path}.{sid}: default can't be blank")

            if stype == "select" and not s.get("options"):
                errors.append(f"{path}.{sid}: select has no options")

            if stype in ("text", "textarea") and "default" in s and s["default"] is None:
                errors.append(f"{path}.{sid}: default can't be null")


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    errors = []
    checked = 0

    for group in ("sections", "blocks", "snippets"):
        for path in sorted((root / group).rglob("*.liquid")):
            text = path.read_text(encoding="utf-8")
            if "{% schema %}" not in text:
                continue
            body = text.split("{% schema %}", 1)[1].split("{% endschema %}", 1)[0]
            checked += 1
            try:
                schema = json.loads(jsonc.strip_comments(body))
            except Exception as exc:
                errors.append(f"{path.relative_to(root)}: invalid JSON — {exc}")
                continue
            check_schema(f"{group}/{path.name}", schema, errors)

    for name in ("config/settings_schema.json",):
        path = root / name
        if not path.exists():
            continue
        checked += 1
        try:
            schema = jsonc.load(str(path))
        except Exception as exc:
            errors.append(f"{name}: invalid JSON — {exc}")
            continue
        check_schema(name, schema, errors)

    # Locale + settings data must still be valid JSONC.
    for path in sorted((root / "locales").glob("*.json")) + [root / "config/settings_data.json"]:
        if not path.exists():
            continue
        checked += 1
        try:
            jsonc.load(str(path))
        except Exception as exc:
            errors.append(f"{path.relative_to(root)}: invalid JSON — {exc}")

    print(f"checked {checked} schema/data files")
    if errors:
        print(f"\n{len(errors)} problem(s):")
        for e in errors:
            print(f"  ✗ {e}")
        return 1
    print("all schemas valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())