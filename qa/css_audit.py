#!/usr/bin/env python3
"""Audit assets/aurex.css for selectors that never match theme markup.

Dead selectors silently do nothing, which is how the footer rules shipped
unthemed. This flags every class used in aurex.css that no .liquid file emits.

Usage: python3 qa/css_audit.py
"""
import re
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent / "horizon"


def markup_classes():
    """Every class literal that appears in class="" / class: / content_for output."""
    found = set()
    for path in ROOT.rglob("*.liquid"):
        if path.parts[0] in {"node_modules", ".aurex"}:
            continue
        text = path.read_text(errors="ignore")
        found |= set(re.findall(r'class="([^"]+)"', text))
        found |= set(re.findall(r"class:\s*'([^']+)'", text))
        found |= set(re.findall(r'class="([^"]*)\{\{', text))
    out = set()
    for group in found:
        for token in re.split(r"[\s{}\-\(\)\?':,]+", group):
            token = token.strip()
            if token and not token.startswith("$") and "{{" not in token:
                out.add(token)
    return out


def css_classes():
    css = (ROOT / "assets" / "aurex.css").read_text()
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return {c for c in re.findall(r"\.([A-Za-z][\w-]*)", css)}


def main():
    markup = markup_classes()
    css = css_classes()
    dead = sorted(c for c in css if c not in markup)

    print(f"aurex.css classes : {len(css)}")
    print(f"markup classes    : {len(markup)}")
    print(f"unmatched         : {len(dead)}")
    for c in dead:
        print(f"  dead: .{c}")

    if "--strict" in sys.argv and dead:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())