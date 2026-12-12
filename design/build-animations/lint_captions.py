#!/usr/bin/env python3
"""Check every caption in the clip scripts before a render: titles at most two lines at 64 px, the tool line and
the note line one line each at 48 px (the engine's own `bands()` rules, which otherwise stop a render midway).

    python design/build-animations/lint_captions.py [clips/*.py]      # exit 1 on any caption that won't fit
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import engine as E  # noqa: E402

# positional index of (title, line1, line2) per call name
POS = {"fit": (3, 4, 5), "fasten": (3, 4, 5), "stock": (2, 3, 4), "look": (1, 2, 3), "orbit": (0, 1, 2),
       "drive": (1, 2, 3), "clamp": (1, 2, 3)}


def const(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def check(path: Path) -> list[str]:
    bad = []
    ft, fx = E.font(E.TITLE_PX, True), E.font(E.TEXT_PX)
    width = E.W - 2 * E.MARGIN
    tag = fx.getlength("RENDER   ")
    for node in ast.walk(ast.parse(path.read_text())):
        if not isinstance(node, ast.Call):
            continue
        name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", None)
        if name not in POS:
            continue
        kw = {k.arg: k.value for k in node.keywords}
        vals = []
        for i, key in zip(POS[name], ("title", "line1", "line2")):
            v = node.args[i] if i < len(node.args) else kw.get(key)
            vals.append(const(v) if v is not None else None)
        title, l1, l2 = vals
        where = f"{path.name}:{node.lineno}"
        if title and len(E.wrap(f"88  {title}", ft, width)) > 2:
            bad.append(f"{where} title over two lines: {title!r}")
        if l1 and fx.getlength(l1) > width:
            bad.append(f"{where} tool line too long ({fx.getlength(l1):.0f} > {width} px): {l1!r}")
        if l2 and tag + fx.getlength(l2) > width:
            bad.append(f"{where} note line too long ({tag + fx.getlength(l2):.0f} > {width} px): {l2!r}")
    return bad


def main(argv) -> int:
    files = [Path(a) for a in argv] or sorted((HERE / "clips").glob("*.py"))
    bad = [b for f in files for b in check(f)]
    for b in bad:
        print(b)
    print(f"{len(files)} clip scripts, {len(bad)} captions that won't fit")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
