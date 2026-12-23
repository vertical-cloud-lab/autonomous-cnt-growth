#!/usr/bin/env python3
"""Check assembly instructions (steps.json) against the BOM and replay them against the CAD model.

    python check_assembly.py steps.json                          # structure only (standard library)
    python check_assembly.py steps.json --bom bom/bom.csv        # + every BOM line used, quantities add up
                                                                 #   (a callout's "pieces_per_unit" counts packs)
    python check_assembly.py steps.json --model design/growth/cad/model.py   # + CAD replay (needs cadquery)

CAD replay, in step order, with only the parts fitted so far:
  order      every cad_part in a step exists in the model and is fitted once; every model part is fitted
  insertion  each part slides in along its `insert` direction from --sweep mm away; it must not hit
             anything already fitted (a part that cannot be put where the step says fails here). A step
             entry may set its own "sweep" (mm), and "as_unit": true moves all its cad_parts together
             (a sub-assembly built on the bench and offered up as one); an entry's own "cad_parts", even
             an empty list, replaces the callout's. An entry's "path" replaces `insert` for a part that
             takes more than one straight move to seat (a keyhole: lowered, then slid): a list of
             {"dir": [x, y, z], "mm": length} in the order the part travels, the last ending at the seat;
             each segment is checked at --n positions. Other readers of steps.json keep using `insert`.
             An entry's "label_with": "<callout>" is for the step pictures only (a part that part covers
             is named on its label; growth's make_build_doc.py); this check ignores it
  tools      each tool envelope (a cylinder along the fastener axis) must not hit fitted parts
Exit 1 on any failure. Pairs listed in steps.json "allowed_contact" may touch or overlap.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import sys
from collections import Counter
from pathlib import Path

CLASSES = {"A": "custom parts and sub-assemblies", "B": "bought parts", "H": "hardware",
           "W": "wires and cables", "G": "gas and vacuum lines and fittings"}


def structure(doc: dict) -> list[str]:
    errs = []
    callouts = doc.get("callouts", {})
    for c, d in callouts.items():
        if c[:1] not in CLASSES or not c[1:].isdigit():
            errs.append(f"callout {c}: use a class letter ({', '.join(CLASSES)}) and a number")
        if not d.get("label"):
            errs.append(f"callout {c}: no label (e.g. 'M5 x 12 socket head', never just 'screw')")
    for s in doc.get("steps", []):
        n = s.get("n", "?")
        for k in ("title", "action", "parts"):
            if not s.get(k):
                errs.append(f"step {n}: missing {k}")
        for p in s.get("parts", []):
            if p.get("callout") not in callouts:
                errs.append(f"step {n}: unknown callout {p.get('callout')}")
            for g in p.get("path") or []:
                if len(g.get("dir") or []) != 3 or not any(g["dir"]) or not float(g.get("mm", 0)) > 0:
                    errs.append(f"step {n}: {p.get('callout')} path segment {g} needs a nonzero 'dir' and 'mm' > 0")
        if not s.get("render"):
            errs.append(f"step {n}: no render (every step gets a picture from the CAD replay)")
    gas_steps = [s["n"] for s in doc.get("steps", [])
                 if any(p.get("callout", "")[:1] == "G" for p in s.get("parts", []))]
    if gas_steps:
        last = max(gas_steps)
        if not any("leak" in " ".join(s.get("checks", [])).lower()
                   for s in doc["steps"] if s.get("n", 0) >= last):
            errs.append(f"gas parts fitted (steps {gas_steps}) but no leak check at or after step {last}")
    return errs


def bom_check(doc: dict, bom_path: Path) -> list[str]:
    errs = []
    rows = {r["id"].strip(): r for r in csv.DictReader(bom_path.open(newline="", encoding="utf-8"))}
    wanted = set(doc.get("bom_ids") or [i for i, r in rows.items()
                                         if r.get("subsystem", "").strip() == doc.get("bom_subsystem")])
    used = Counter()
    per_unit = {}            # BOM id -> pieces per BOM unit (callout "pieces_per_unit", e.g. 25 for a pack of 25)
    for s in doc.get("steps", []):
        mult = s.get("repeat", 1)
        for p in s.get("parts", []):
            c = doc["callouts"].get(p.get("callout"), {})
            b = c.get("bom_id")
            if not b:        # context parts (other tasks' hardware, interface envelopes) carry no BOM line
                continue
            used[b] += p.get("qty", 1) * mult
            if c.get("pieces_per_unit"):
                per_unit[b] = float(c["pieces_per_unit"])
    for b in sorted(wanted):
        need = float(rows[b]["qty"]) if b in rows else None
        if need is None:
            errs.append(f"BOM line {b} not found in {bom_path}")
            continue
        got = used[b]
        if b in per_unit:    # packs: pieces fitted, rounded up to whole packs; a pack line may carry spare packs
            got = math.ceil(got / per_unit[b] - 1e-9)
            if got > need:
                errs.append(f"BOM line {b} ({rows[b]['item']}): steps use {used[b]:g} pieces = {got:g} packs of "
                            f"{per_unit[b]:g}, BOM buys {need:g}")
        elif got != need:
            errs.append(f"BOM line {b} ({rows[b]['item']}): steps use {got:g}, BOM says {need:g}")
    for b in sorted(set(used) - wanted):
        errs.append(f"steps use BOM line {b}, which is not in this assembly's BOM lines")
    return errs


def replay(doc: dict, model_path: Path, sweep: float, n: int) -> list[str]:
    import cadquery as cq

    spec = importlib.util.spec_from_file_location("model", model_path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses in the model need this
    spec.loader.exec_module(mod)
    parts = mod.build(mod.Params()) if hasattr(mod, "Params") else mod.build()
    allowed = {frozenset(p) for p in doc.get("allowed_contact", [])}
    fitted: list[str] = []
    errs, lines = [], []

    boxes = {}

    def bbox(wp):
        b = wp.val().BoundingBox()
        return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)

    def hits(shape, exclude=()):
        out = []
        a = bbox(shape)
        for f in fitted:
            if f in exclude:
                continue
            if f not in boxes:
                boxes[f] = bbox(parts[f]["shape"])
            b = boxes[f]
            if a[0] > b[1] or b[0] > a[1] or a[2] > b[3] or b[2] > a[3] or a[4] > b[5] or b[4] > a[5]:
                continue                     # bounding boxes apart: no common volume (same result, minutes faster)
            v = sum(s.Volume() for s in shape.intersect(parts[f]["shape"]).vals())
            if v > 1e-3:
                out.append((f, v))
        return out

    def slide(names, shape, d, sw):
        """(t, hits) of the first blocked position from sw mm out, or None when the path is clear."""
        for i in range(n, -1, -1):
            t = sw * i / n
            moved = shape.translate(tuple(-t * c for c in d))
            h = [x for x in hits(moved) if not any(frozenset((nm, x[0])) in allowed for nm in names)]
            if h:
                return t, h
        return None

    def unit(v):
        L = math.sqrt(sum(c * c for c in v))
        return tuple(c / L for c in v)

    def follow(names, shape, path):
        """slide() along a path of straight segments [{"dir", "mm"}], in travel order: (mm of path left, hits) of
        the first blocked position, or None when the whole path is clear."""
        segs = [(unit(g["dir"]), float(g["mm"])) for g in path]
        left = sum(L for _, L in segs)
        start = [-sum(L * u[k] for u, L in segs) for k in range(3)]       # offset from the seat at the path's start
        for u, L in segs:
            for i in range(n + 1):
                t = L * i / n
                off = tuple(start[k] + t * u[k] for k in range(3))
                h = [x for x in hits(shape.translate(off)) if not any(frozenset((nm, x[0])) in allowed for nm in names)]
                if h:
                    return left - t, h
            start = [start[k] + L * u[k] for k in range(3)]
            left -= L
        return None

    for s in doc.get("steps", []):
        for p in s.get("parts", []):
            names = p["cad_parts"] if "cad_parts" in p else doc["callouts"][p["callout"]].get("cad_parts", [])
            d = p.get("insert") or doc["callouts"][p["callout"]].get("insert")
            path = p.get("path")
            sw = float(p.get("sweep", sweep))
            ok = []
            for name in names:
                if name not in parts:
                    errs.append(f"step {s['n']}: cad part {name!r} is not in the model")
                elif name in fitted or name in ok:
                    errs.append(f"step {s['n']}: {name} is fitted twice")
                else:
                    ok.append(name)
            groups = [ok] if (p.get("as_unit") and ok) else [[nm] for nm in ok]
            for grp in groups:
                label = grp[0] if len(grp) == 1 else f"sub-assembly ({len(grp)} parts: {', '.join(grp)})"
                if d or path:
                    shape = (parts[grp[0]]["shape"] if len(grp) == 1 else
                             cq.Workplane().add(cq.Compound.makeCompound(
                                 [v for nm in grp for v in parts[nm]["shape"].vals() if isinstance(v, cq.Shape)])))
                    if path:
                        how = " then ".join(f"{float(g['mm']):.1f} mm along {list(g['dir'])}" for g in path)
                        blocked = follow(grp, shape, path)
                    else:
                        how = f"along {d}"
                        blocked = slide(grp, shape, d, sw)
                    if blocked:
                        t, h = blocked
                        errs.append(f"step {s['n']}: {label} inserted {how} hits "
                                    f"{', '.join(f'{f} ({v:.1f} mm^3)' for f, v in h)} {t:.{0 if t >= 10 else 1}f} mm "
                                    f"before seating")
                    elif path:
                        lines.append(f"step {s['n']}: {label} moves {how} clear")
                    else:
                        lines.append(f"step {s['n']}: {label} slides in along {d} over {sw:.0f} mm clear")
                fitted.extend(grp)
        for tool in s.get("tools_at", []):
            ax = tool["axis"]
            cyl = (cq.Workplane(cq.Plane(origin=tuple(tool["at"]), xDir=None, normal=tuple(-a for a in ax)))
                   .circle(tool["d"] / 2).extrude(tool["length"]))
            h = hits(cyl, exclude=tool.get("ignore", []))
            if h:
                errs.append(f"step {s['n']}: tool '{tool['tool']}' at {tool['at']} hits "
                            f"{', '.join(f for f, _ in h)}")
            else:
                lines.append(f"step {s['n']}: tool '{tool['tool']}' has room")
    for m in sorted(set(parts) - set(fitted)):
        errs.append(f"model part {m} is never fitted in any step")
    for l in lines:
        print("ok   " + l)
    return errs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("steps", type=Path)
    ap.add_argument("--bom", type=Path)
    ap.add_argument("--model", type=Path)
    ap.add_argument("--sweep", type=float, default=400.0, help="mm each part travels while inserted")
    ap.add_argument("--n", type=int, default=40, help="positions checked along the sweep")
    a = ap.parse_args()
    doc = json.loads(a.steps.read_text())
    errs = structure(doc)
    if a.bom:
        errs += bom_check(doc, a.bom)
    if a.model:
        errs += replay(doc, a.model, a.sweep, a.n)
    for e in errs:
        print("FAIL " + e)
    print(f"{len(errs)} failure(s) in {a.steps}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
