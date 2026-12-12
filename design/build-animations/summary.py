#!/usr/bin/env python3
"""The clip table for the README: each clip's length, step count, the steps that meet issue 41's visibility
targets (70 % of the part, 90 % of its mating features), the tools its captions name, and its video ID.

    python design/build-animations/summary.py            # prints the markdown table
"""
from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lint_captions import POS, const  # noqa: E402

ORDER = ["reaction_chamber", "heater_stage", "bench_frame", "gas_panel", "imaging_mounts", "atline_indenter",
         "insitu_probe", "robot_fixtures", "enclosures"]
TOOL = re.compile(r"hex key|wrench|\bsocket\b|crimp|\btool\b|cutter|bender|gauge|straightedge|spanner|"
                  r"\bdrill\b|\bby hand\b|hand tight", re.I)


def captions(path: Path) -> list[tuple[str, str, str]]:
    out = []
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
            vals.append((const(v) if v is not None else None) or "")
        out.append((node.lineno, *vals))
    return [v[1:] for v in sorted(out)]


def tools(path: Path) -> list[str]:
    """Caption items (split at the middle dot) that name a tool, in order of first use."""
    seen = []
    for _, l1, l2 in captions(path):
        for txt in (l1, l2):
            for item in (t.strip() for t in txt.split("·")):
                if item and TOOL.search(item) and item not in seen:
                    seen.append(item)
    return seen


def main() -> int:
    ids = json.loads((HERE / "videos.json").read_text()) if (HERE / "videos.json").exists() else {}
    print("| Clip | Steps | Length | Visibility targets met | Tools named on screen | Video |")
    print("|---|---|---|---|---|---|")
    for stem in ORDER:
        script = HERE / "clips" / f"{stem}.py"
        slug = stem.replace("_", "-")
        f = HERE / "out" / slug / "steps.json"
        if not script.exists():
            continue
        d = json.loads(f.read_text()) if f.exists() else {}
        n = sum(1 for s in d.get("steps", []) if s.get("step") != "end")
        vid = ids.get(slug, "")
        link = f"[{vid}](https://youtu.be/{vid})" if vid else "not uploaded"
        quick = " (quick)" if d.get("quick") else ""
        print(f"| {d.get('name', slug)} | {n} | {d.get('seconds', '?')} s{quick} | {d.get('steps_meeting_targets', '?')} | "
              f"{'; '.join(tools(script))} | {link} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
