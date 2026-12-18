#!/usr/bin/env python3
"""Checks every parts-kit clip before upload: 1920 x 1080 at 25 fps, its length, frames whose 3-D view touched
the edge (cropped subject), labels the renderer had to shorten, and the counts and subtotals against bom/cost.md's
module table (bought lines + left-out lines = the module's lines with qty > 0). Writes out/checks.json and prints a
table; exit 1 when a check fails.

    python media/parts-kit/check_clips.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))


def probe(mp4: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                        "stream=width,height,r_frame_rate,nb_read_packets:format=duration", "-of", "json", str(mp4)],
                       capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    st = j["streams"][0]
    num, den = st["r_frame_rate"].split("/")
    return dict(width=st["width"], height=st["height"], fps=round(float(num) / float(den), 2),
                frames=int(st["nb_read_packets"]), seconds=round(float(j["format"]["duration"]), 1))


def bom_commit() -> str | None:
    """The commit of bom/bom.csv the clips were rendered from (out/full/steps.json), if the full cut has run."""
    f = HERE / "out" / "full" / "steps.json"
    return json.loads(f.read_text()).get("bom_commit") if f.exists() else None


def cost_md(commit: str | None = None) -> dict:
    """module -> (lines, low, high) from bom/cost.md's 'By module' table, at `commit` when given (the BOM the clips
    show; sibling runs keep adding lines to the BOM after a render), else in the working tree."""
    import subprocess
    text = (subprocess.run(["git", "show", f"{commit}:bom/cost.md"], cwd=ROOT, capture_output=True, text=True,
                           check=True).stdout if commit else (ROOT / "bom" / "cost.md").read_text())
    out = {}
    for ln in text.splitlines():
        m = re.match(r"\|\s*([a-z-]+)\s*\|.*\|\s*(\d+)\s*\|\s*\$([\d,]+) to \$([\d,]+)\s*\|", ln)
        if m:
            out[m.group(1)] = (int(m.group(2)), float(m.group(3).replace(",", "")), float(m.group(4).replace(",", "")))
    return out


def main() -> int:
    import kit_data as KD
    kit = json.loads((HERE / "out" / "kit.json").read_text())
    bc = bom_commit()
    cm = cost_md(bc)
    print(f"bom/cost.md at {bc or 'the working tree'}")
    rows, ok = [], True
    for slug in list(KD.KITS) + ["full"]:
        mp4 = HERE / "out" / slug / f"{slug}.mp4"
        steps = HERE / "out" / slug / "steps.json"
        if not mp4.exists() or not steps.exists():
            rows.append(dict(clip=slug, ok=False, problem="not rendered"))
            ok = False
            continue
        p = probe(mp4)
        s = json.loads(steps.read_text())
        prob = []
        if (p["width"], p["height"]) != (1920, 1080):
            prob.append(f"size {p['width']} x {p['height']}")
        if abs(p["fps"] - 25) > 0.01:
            prob.append(f"{p['fps']} fps")
        if s.get("quick"):
            prob.append("quick render")
        if s.get("frames_touching_edge"):
            prob.append(f"{s['frames_touching_edge']} frames touch the edge")
        row = dict(clip=slug, **p, edge_frames=s.get("frames_touching_edge", 0),
                   shortened=len(s.get("truncated_text", [])))
        if slug != "full":
            k = kit["kits"][slug]
            ex = kit.get("excluded", {})
            n_mod = sum(cm[m][0] for m in k["modules"] if m in cm)
            lo_mod = sum(cm[m][1] for m in k["modules"] if m in cm)
            hi_mod = sum(cm[m][2] for m in k["modules"] if m in cm)
            n_ex = sum(ex.get(m, {}).get("lines", 0) for m in k["modules"])
            lo_ex = sum(ex.get(m, {}).get("low_usd", 0) for m in k["modules"])
            hi_ex = sum(ex.get(m, {}).get("high_usd", 0) for m in k["modules"])
            row.update(lines=k["lines"], left_out=n_ex, cost_md_lines=n_mod,
                       subtotal=[k["subtotal_low_usd"], k["subtotal_high_usd"]], left_out_usd=[lo_ex, hi_ex],
                       cost_md_usd=[lo_mod, hi_mod])
            if k["lines"] + n_ex != n_mod:
                prob.append(f"lines {k['lines']} + {n_ex} left out != cost.md {n_mod}")
            if abs(k["subtotal_low_usd"] + lo_ex - lo_mod) > 1.0 or abs(k["subtotal_high_usd"] + hi_ex - hi_mod) > 1.0:
                prob.append("subtotal + left out != cost.md")
            if s.get("lines") != k["lines"]:
                prob.append("clip and kit.json disagree on the count")
        row["ok"] = not prob
        row["problem"] = "; ".join(prob)
        ok &= not prob
        rows.append(row)
    (HERE / "out" / "checks.json").write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(f"{r['clip']:15s} {'ok ' if r['ok'] else 'FAIL'} {r.get('width', '')}x{r.get('height', '')} "
              f"{r.get('seconds', '')} s {r.get('frames', '')} frames; lines {r.get('lines', '')} "
              f"(+{r.get('left_out', '')} left out = cost.md {r.get('cost_md_lines', '')}); {r['problem']}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
