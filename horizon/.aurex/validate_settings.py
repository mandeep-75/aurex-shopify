#!/usr/bin/env python3
"""Validate every setting VALUE in the theme against its schema's allowed options.

`shopify theme push` rejects a whole file when one select value is not a real
option. This walks templates/*.json, section group files and settings_data.json
and checks each value against the owning section/block schema.

Usage: python3 .aurex/validate_settings.py [root]
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import jsonc  # noqa: E402

# Values that are legitimately not literal enum members.
DYNAMIC_PREFIXES = ("{{", "shopify://", "http")


def load_schema_map(root: pathlib.Path):
    """Return {(type_name, kind): schema_dict} for every section and block."""
    out = {}
    for kind in ("sections", "blocks"):
        for path in sorted((root / kind).rglob("*.liquid")):
            text = path.read_text(encoding="utf-8")
            if "{% schema %}" not in text:
                continue
            body = text.split("{% schema %}", 1)[1].split("{% endschema %}", 1)[0]
            try:
                schema = json.loads(jsonc.strip_comments(body))
            except Exception:
                continue
            name = schema.get("name")
            if not name or not name.startswith("t:"):
                # Fall back to the filename-derived type used in templates.
                name = path.stem
            out[(name, kind)] = schema
            out[(path.stem, kind)] = schema
    return out


def allowed_values(schema):
    """Map setting id -> set of legal values, plus nested block schemas."""
    flat = {}
    blocks = {}

    def collect(node):
        for st in node.get("settings", []) or []:
            if not isinstance(st, dict) or "id" not in st:
                continue
            opts = st.get("options")
            if opts:
                flat[st["id"]] = {o["value"] for o in opts if isinstance(o, dict) and "value" in o}
            elif st.get("type") == "range":
                lo, hi, step = st.get("min"), st.get("max"), st.get("step", 1)
                if None not in (lo, hi):
                    vals, v = set(), lo
                    for _ in range(101):
                        vals.add(round(v, 6))
                        v += step
                        if v > hi + 1e-9:
                            break
                    flat[st["id"]] = vals
        for b in node.get("blocks", []) or []:
            if isinstance(b, dict) and b.get("type"):
                blocks[b["type"]] = b
        for p in node.get("presets", []) or []:
            collect(p)

    collect(schema)
    return flat, blocks


def check_instance(label, stype, settings, smap, errors):
    schema = smap.get((stype, "sections"))
    kind = "sections"
    if schema is None:
        schema = smap.get((stype, "blocks"))
        kind = "blocks"
    if schema is None:
        return
    flat, block_schemas = allowed_values(schema)

    for sid, value in (settings or {}).items():
        if sid not in flat:
            continue  # unknown to this schema — custom-liquid / dynamic, skip
        if not isinstance(value, str):
            continue
        if value.startswith(DYNAMIC_PREFIXES):
            continue
        if value not in flat[sid]:
            sample = sorted(flat[sid])[:8]
            errors.append(
                f"{label}.{sid} = {value!r} is not a valid option "
                f"for {stype} ({kind}); allowed: {sample}{'…' if len(flat[sid]) > 8 else ''}"
            )


def walk_sections(label, sections, smap, errors):
    for sid, s in (sections or {}).items():
        if not isinstance(s, dict):
            continue
        stype = s.get("type")
        if not stype:
            continue
        check_instance(f"{label}[{sid}]", stype, s.get("settings"), smap, errors)
        for bid, b in (s.get("blocks") or {}).items():
            if isinstance(b, dict) and b.get("type"):
                check_instance(
                    f"{label}[{sid}].blocks[{bid}]", b["type"], b.get("settings"), smap, errors
                )
                walk_blocks(f"{label}[{sid}].blocks[{bid}]", b, smap, errors)


def walk_blocks(label, block, smap, errors):
    """Nested static blocks (group-style composition)."""
    for bid, b in (block.get("blocks") or {}).items():
        if isinstance(b, dict) and b.get("type"):
            check_instance(f"{label}.blocks[{bid}]", b["type"], b.get("settings"), smap, errors)
            walk_blocks(f"{label}.blocks[{bid}]", b, smap, errors)


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    smap = load_schema_map(root)
    errors = []

    for path in sorted((root / "templates").glob("*.json")):
        try:
            d = jsonc.load(path)
        except Exception as exc:
            errors.append(f"{path.name}: invalid JSON — {exc}")
            continue
        if isinstance(d, dict):
            walk_sections(f"templates/{path.name}", d.get("sections"), smap, errors)

    for path in sorted((root / "sections").glob("*.json")):
        try:
            d = jsonc.load(path)
        except Exception as exc:
            errors.append(f"sections/{path.name}: invalid JSON — {exc}")
            continue
        if isinstance(d, dict):
            walk_sections(f"sections/{path.name}", d.get("sections"), smap, errors)

    # Global theme settings values.
    schema_path = root / "config/settings_schema.json"
    data_path = root / "config/settings_data.json"
    if schema_path.exists() and data_path.exists():
        globals_flat = {}
        for group in jsonc.load(schema_path):
            for st in group.get("settings", []) or []:
                if not isinstance(st, dict) or "id" not in st:
                    continue
                opts = st.get("options")
                if opts:
                    globals_flat[st["id"]] = {o["value"] for o in opts if isinstance(o, dict)}
                elif st.get("type") == "range":
                    lo, hi, step = st.get("min"), st.get("max"), st.get("step", 1)
                    if None not in (lo, hi):
                        vals, v = set(), lo
                        for _ in range(101):
                            vals.add(round(v, 6))
                            v += step
                            if v > hi + 1e-9:
                                break
                        globals_flat[st["id"]] = vals
        data = jsonc.load(data_path)
        scopes = {"current": data.get("current", {})}
        presets = data.get("presets")
        if isinstance(presets, dict):
            scopes.update({f"presets.{k}": v for k, v in presets.items() if isinstance(v, dict)})
        for scope, settings in scopes.items():
            for sid, value in (settings or {}).items():
                if sid not in globals_flat or not isinstance(value, str):
                    continue
                if value.startswith(DYNAMIC_PREFIXES):
                    continue
                if value not in globals_flat[sid]:
                    errors.append(
                        f"settings_data.json:{scope}.{sid} = {value!r} is not a valid option; "
                        f"allowed: {sorted(globals_flat[sid])[:8]}"
                    )

    print(f"checked values against {len(smap)} schemas")
    if errors:
        print(f"\n{len(errors)} problem(s):")
        for e in errors:
            print(f"  ✗ {e}")
        return 1
    print("all setting values valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())