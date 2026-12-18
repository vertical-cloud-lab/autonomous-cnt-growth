#!/usr/bin/env python3
"""The clip table for the README: each clip's video ID, length, step count, the steps that meet issue 41's
visibility targets (70 % of the part, 90 % of its mating features), and the tools and torques it names on screen.

The tools column is a curated list per clip (the captions also name parts, sizes and checks, which a pattern
can't tell from tools). Every entry is checked against the clip's own script, so the table can't name a tool the
clip doesn't show; the script exits 1 if one is missing.

    python design/build-animations/summary.py            # prints the markdown table
    python design/build-animations/summary.py --short    # lists the steps short of the targets
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

ORDER = ["reaction_chamber", "heater_stage", "bench_frame", "gas_panel", "imaging_mounts", "atline_indenter",
         "insitu_probe", "robot_fixtures", "enclosures"]

# (text as it appears in the clip's script, how the table says it)
TOOLS = {
    "reaction_chamber": [("4 mm hex key", "4 mm hex key"), ("1/2 in. socket", "1/2 in. socket"),
                         ("1/2 in. combination wrench", "1/2 in. combination wrench"),
                         ("7/16 in. wrench", "7/16 in. wrench"), ("13 mm wrench", "13 mm wrench"),
                         ("(straightedge)", "straightedge"), ("wing nut hand tight", "KF clamps hand tight"),
                         ("Torque: 25 N m", "torque: 25 N m on the hygrometer's hex")],
    "heater_stage": [("3/32 in. hex key", "3/32 in. hex key"), ("0.050 in. hex key", "0.050 in. hex key"),
                     ("Accu-Glass 100190 tool", "Accu-Glass T-1 (100190) and T-3 (101080) crimp tools")],
    "bench_frame": [("4 mm hex key, ball end", "4 mm hex key, ball end"), ("(straightedge)", "straightedge")],
    "gas_panel": [("4 mm hex key", "4 mm hex key"), ("9/64 in. hex key", "9/64 in. hex key"),
                  ("cutter, deburring tool, MS-HTB-4 bender", "tube cutter, deburring tool, MS-HTB-4 bender"),
                  ("back-up wrench", "back-up wrench"), ("MS-IG-468", "MS-IG-468 gap gauge"),
                  ("Torque: 2.5 N m", "torque: 2.5 N m into the valve bodies")],
    "imaging_mounts": [("1/8 in. hex key", "1/8 in. hex key"), ("7/16 in. wrench", "7/16 in. wrenches"),
                       ("3/16 in. hex key", "3/16 in. hex key"), ("SM2 spanner wrench", "SM2 spanner wrench"),
                       ("5 mm hex key", "5 mm hex key")],
    "atline_indenter": [("5 mm hex key", "5 mm hex key"), ("3 mm hex key", "3 mm hex key"),
                        ("2.5 mm hex key", "2.5 mm hex key"), ("7/64 in. hex key", "7/64 in. hex key")],
    "insitu_probe": [("7/64 in. hex key", "7/64 in. hex key"), ("3 mm hex key", "3 mm hex key"),
                     ("hand tight", "KF clamps hand tight")],
    "robot_fixtures": [("2 mm hex key", "2 mm hex key"), ("2.5 mm hex key", "2.5 mm hex key"),
                       ("3 mm hex key", "3 mm hex key"), ("5 mm hex key", "5 mm hex key")],
    "enclosures": [("drill and M6 tap", "drill and M6 tap"), ("4 mm hex key", "4 mm hex key"),
                   ("5 mm hex key", "5 mm hex key")],
}


def shortfalls() -> int:
    """Each step under 70 % of the part or 90 % of its mating features, with both numbers."""
    for stem in ORDER:
        f = HERE / "out" / stem.replace("_", "-") / "steps.json"
        if not f.exists():
            continue
        d = json.loads(f.read_text())
        for st in d["steps"]:
            if st.get("meets_targets") is False:
                pf, mf = st.get("part"), st.get("mate")
                parts = [f"{pf * 100:.1f} % of the part" if pf is not None else None,
                         f"{mf * 100:.1f} % of its mating features" if mf is not None else None]
                print(f"- {d['name'].split(':')[0]}, step {st['step']} ({st['title']}): "
                      + ", ".join(p for p in parts if p))
    return 0


def main() -> int:
    if "--short" in sys.argv:
        return shortfalls()
    ids = json.loads((HERE / "videos.json").read_text()) if (HERE / "videos.json").exists() else {}
    missing = []
    print("| Clip | Video | Length | Steps | Steps meeting the visibility targets | Tools and torques on screen |")
    print("|---|---|---|---|---|---|")
    for stem in ORDER:
        script = HERE / "clips" / f"{stem}.py"
        if not script.exists():
            continue
        text = script.read_text()
        for needle, _ in TOOLS.get(stem, []):
            if needle not in text:
                missing.append(f"{stem}: {needle!r}")
        slug = stem.replace("_", "-")
        f = HERE / "out" / slug / "steps.json"
        d = json.loads(f.read_text()) if f.exists() else {}
        n = sum(1 for s in d.get("steps", []) if s.get("step") != "end")
        vid = ids.get(slug, "")
        link = f"[`{vid}`](https://youtu.be/{vid})" if vid else "not uploaded"
        quick = " (quick render)" if d.get("quick") else ""
        tools = "; ".join(label for _, label in TOOLS.get(stem, []))
        print(f"| {d.get('name', slug)} | {link} | {d.get('seconds', '?')} s{quick} | {n} | "
              f"{d.get('steps_meeting_targets', '?')} | {tools} |")
    if missing:
        print("\nnot in the clip's script: " + ", ".join(missing), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
