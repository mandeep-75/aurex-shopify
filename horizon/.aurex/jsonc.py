#!/usr/bin/env python3
"""Minimal JSONC reader/writer for Shopify theme locale files.

Shopify locale/settings/template JSON files ship with a `/* ... */` banner and
`//` line comments, which `json.load` rejects. This strips comments while
respecting string literals, and re-emits with the banner preserved.
"""
import json
import re
import sys

BANNER = """/*
 * ------------------------------------------------------------
 * IMPORTANT: The contents of this file are auto-generated.
 *
 * This file may be updated by the Shopify admin theme editor
 * or related systems. Please exercise caution as any changes
 * made to this file may be overwritten.
 * ------------------------------------------------------------
 */
"""


def strip_comments(text: str) -> str:
    out = []
    i = 0
    n = len(text)
    in_string = False
    while i < n:
        ch = text[i]
        if in_string:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            out.append(ch)
            i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def _body(raw: str) -> str:
    """Slice off any banner comment and keep the top-level JSON value."""
    start = min(i for i in (raw.find("{"), raw.find("[")) if i != -1)
    return strip_comments(raw[start:])


def load(path: str):
    raw = open(path, encoding="utf-8").read()
    return json.loads(_body(raw))


def save(path: str, data, indent: int = 2, banner: bool = True) -> None:
    body = json.dumps(data, indent=indent, ensure_ascii=False)
    prefix = BANNER if banner else ""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(prefix + body + "\n")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "keys":
        data = load(sys.argv[2])
        node = data
        for part in sys.argv[3].split("."):
            node = node[part]
        for k in sorted(node):
            print(k)
    elif cmd == "get":
        data = load(sys.argv[2])
        node = data
        for part in sys.argv[3].split("."):
            node = node[part]
        print(json.dumps(node, indent=2, ensure_ascii=False))
    elif cmd == "has":
        data = load(sys.argv[2])
        node = data
        for part in sys.argv[3].split("."):
            if not isinstance(node, dict) or part not in node:
                print("no")
                sys.exit(0)
            node = node[part]
        print("yes")