#!/usr/bin/env python3
"""Build and check the instrument's wiring: WireViz harnesses from connections.csv, plus four checks.

connections.csv is the source (one row per conductor). This script
  1. writes one WireViz YAML per harness (harnesses/H*.yml) from it and renders each to out/
     (SVG, PNG and the BOM TSV WireViz writes), unless --no-render;
  2. checks every conductor has a gauge, a color, both terminations and both labels;
  3. checks every IO id in control/io-list.csv maps to a conductor (a row with gauge "none" or
     "wireless" is a stated reason instead of a wire);
  4. checks every protective device in fuses.md (the table between the fuse-table markers) against
     the smallest conductor on its load side, found by walking the netlist: rating <= ampacity
     (NFPA 79 Table 12.5.1, 60 C column, values as listed in fuses.md) and rating >= 125 % of the
     continuous load; and that the pass/fail written in fuses.md matches;
  5. checks every connector pin used here appears in pinouts.md.
Exit 1 on any failure.

    /tmp/cadvenv/bin/python electronics/build_harnesses.py            # render and check
    /tmp/cadvenv/bin/python electronics/build_harnesses.py --no-render # checks only (any Python 3 with PyYAML)
"""
from __future__ import annotations

import argparse
import collections
import csv
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CONN = HERE / "connections.csv"
DEVICES = HERE / "devices.csv"
PINOUTS = HERE / "pinouts.md"
FUSES = HERE / "fuses.md"
IOLIST = ROOT / "control" / "io-list.csv"
HARN_DIR = HERE / "harnesses"
OUT = HERE / "out"

HARNESSES = {
    "H1": ("H1_ac_mains", "H1 AC mains distribution and PE bonding"),
    "H2": ("H2_safety_chain", "H2 safety chain (XS26-2 + XS16SI x2 + XS2SO), status and tower light"),
    "H3": ("H3_heater_thermocouples", "H3 stage-heater power and thermocouples"),
    "H4": ("H4_mfc_bus", "H4 mass flow controllers (Alicat MC, RS-485) and serial links"),
    "H5": ("H5_valves_vacuum", "H5 valve pilots, vacuum valves, gauges and PLC power"),
    "H6": ("H6_instruments_cameras", "H6 instruments, cameras, USB and Ethernet"),
    "H7": ("H7_robot_charger", "H7 robot and charger interfaces (what is wired, what is not)"),
}
NO_WIRE = {"none", "wireless"}          # documentation rows: a stated reason, not a conductor
NOT_COPPER = {"resistor"}               # components drawn as rows; never merge nets through them
WV_CODES = {"BG", "BK", "BN", "BU", "CU", "GD", "GN", "GY", "IV", "LB", "OG", "OL", "PK", "RD", "SL", "SN", "SR", "TQ", "VT", "WH", "YE"}
REQUIRED = ["wire_id", "harness", "awg", "color", "term_from", "term_to", "label_from", "label_to",
            "from_tag", "from_terminal", "to_tag", "to_terminal"]
# Switching devices whose poles carry a protected conductor on to the next one (fuse check walks through them)
PASS_THROUGH = {("CWBS12-33-30C03", "1"): "2", ("CWBS12-33-30C03", "3"): "4", ("CWBS12-33-30C03", "5"): "6",
                ("CWBS9-33-30C03", "1"): "2", ("CWBS9-33-30C03", "3"): "4", ("CWBS9-33-30C03", "5"): "6"}


def load_rows():
    with open(CONN, newline="") as f:
        return list(csv.DictReader(f))


def load_devices():
    with open(DEVICES, newline="") as f:
        return {r["tag"]: r for r in csv.DictReader(f)}


def wv_color(text: str) -> str:
    tok = (text or "").split(" ")[0]
    if re.fullmatch(r"([A-Z]{2})+", tok) and all(tok[i:i + 2] in WV_CODES for i in range(0, len(tok), 2)):
        return tok
    return ""


def is_wire(r):
    return r["awg"] not in NO_WIRE


# ------------------------------------------------------------------ WireViz
def wv_name(tag: str) -> str:
    """WireViz reads '.' as template syntax: use '_' in designators (labels keep the real tag)."""
    return re.sub(r"[^A-Za-z0-9_-]+", "_", tag)


def harness_yaml(h, rows, devs):
    rows = [r for r in rows if r["harness"] == h and is_wire(r) and r["awg"] not in NOT_COPPER]
    pins = collections.defaultdict(list)
    for r in rows:
        for end in ("from", "to"):
            t, p = r[end + "_tag"], r[end + "_terminal"]
            if p not in pins[t]:
                pins[t].append(p)
    connectors = {}
    for t, plist in pins.items():
        d = devs.get(t, {})
        connectors[wv_name(t)] = {"type": f"{t} {(d.get('part') or '')}"[:56], "subtype": f"{d.get('bom', '')}: {d.get('description', '')}"[:60],
                                  "pins": list(range(1, len(plist) + 1)), "pinlabels": plist}
    groups = collections.OrderedDict()
    for r in rows:
        key = r["cable"] if r["cable"] != r["wire_id"] else f"B {r['from_tag']}-{r['to_tag']} {r['awg']}"
        groups.setdefault(key, []).append(r)
    cables, connections = {}, []
    for i, (key, lst) in enumerate(groups.items(), start=1):
        name = "W_" + re.sub(r"[^A-Za-z0-9_-]+", "_", key)[:40] + f"_{i}"
        awgs = sorted({r["awg"] for r in lst})
        cab = {"category": "bundle", "wirecount": len(lst), "colors": [wv_color(r["color"]) or "GY" for r in lst],
               "wirelabels": [r["wire_id"] for r in lst], "length": round(max(float(r["length_m"] or 0) for r in lst), 2)}
        if len(awgs) == 1 and re.fullmatch(r"\d+", awgs[0]):
            cab["gauge"] = f"{awgs[0]} AWG"
        else:
            cab["type"] = ("; ".join(awgs))[:60]
        cables[name] = cab
        for j, r in enumerate(lst, start=1):
            a = pins[r["from_tag"]].index(r["from_terminal"]) + 1
            b = pins[r["to_tag"]].index(r["to_terminal"]) + 1
            connections.append([{wv_name(r["from_tag"]): [a]}, {name: [j]}, {wv_name(r["to_tag"]): [b]}])
    return {"metadata": {"title": HARNESSES[h][1], "source": "electronics/connections.csv (generated by build_harnesses.py; edit the CSV, not this file)"},
            "options": {"fontname": "arial", "bgcolor": "WH"},
            "connectors": connectors, "cables": cables, "connections": connections}


def render(rows, devs):
    HARN_DIR.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    wv = shutil.which("wireviz") or str(Path(sys.executable).parent / "wireviz")
    made = []
    for h, (stem, _) in HARNESSES.items():
        y = harness_yaml(h, rows, devs)
        p = HARN_DIR / f"{stem}.yml"
        p.write_text("# generated from connections.csv by build_harnesses.py: edit the CSV, then rebuild\n"
                     + yaml.safe_dump(y, sort_keys=False, width=200))
        made.append(p)
    errs = []
    for p in made:
        res = subprocess.run([wv, "-f", "spt", "-o", str(OUT), str(p)], capture_output=True, text=True)
        if res.returncode != 0:
            errs.append(f"wireviz failed on {p.name}: {res.stderr.strip().splitlines()[-1:]}")
        else:
            shrink_png(OUT / f"{p.stem}.png")
    return made, errs


def shrink_png(path, long_side=6000, colors=64):
    """Keep the committed PNGs small: cap the long side and use a palette (the SVG keeps full detail)."""
    try:
        from PIL import Image
    except ImportError:
        return
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(path).convert("RGB")
    k = long_side / max(im.size)
    if k < 1:
        im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    im.quantize(colors=colors, method=Image.MEDIANCUT).save(path, optimize=True)


# ------------------------------------------------------------------ checks
def check_fields(rows):
    errs = []
    seen = set()
    for r in rows:
        if r["wire_id"] in seen:
            errs.append(f"duplicate wire id {r['wire_id']}")
        seen.add(r["wire_id"])
        for k in REQUIRED:
            if not (r.get(k) or "").strip():
                errs.append(f"{r['wire_id']}: empty {k}")
        if is_wire(r) and not r["label_from"].startswith(r["wire_id"]):
            errs.append(f"{r['wire_id']}: label_from does not start with the wire id")
    return errs


def check_io(rows):
    with open(IOLIST, newline="") as f:
        ids = [r["id"] for r in csv.DictReader(f)]
    have = collections.defaultdict(list)
    for r in rows:
        for m in re.findall(r"IO-\d\d", r["io_id"]):
            have[m].append(r)
    errs, table = [], []
    for i in ids:
        lst = have.get(i, [])
        wires = [r for r in lst if is_wire(r)]
        reasons = [r for r in lst if not is_wire(r)]
        if not lst:
            errs.append(f"{i}: no conductor and no stated reason in connections.csv")
        table.append((i, len(wires), len(reasons)))
    return errs, table


def nets(rows):
    par = {}

    def f(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for r in rows:
        if not is_wire(r) or r["awg"] in NOT_COPPER:
            continue
        a = (r["from_tag"], r["from_terminal"])
        b = (r["to_tag"], r["to_terminal"])
        par[f(a)] = f(b)
    return f, par


def parse_fuse_table():
    text = FUSES.read_text()
    m = re.search(r"<!-- fuse-table -->(.*?)<!-- /fuse-table -->", text, re.S)
    if not m:
        return None, ["fuses.md: no fuse-table markers"]
    lines = [ln for ln in m.group(1).strip().splitlines() if ln.startswith("|")]
    head = [c.strip() for c in lines[0].strip("|").split("|")]
    out = []
    for ln in lines[2:]:
        cells = [c.strip() for c in ln.strip("|").split("|")]
        out.append(dict(zip(head, cells)))
    return out, []


def parse_ampacity():
    text = FUSES.read_text()
    m = re.search(r"<!-- ampacity-table -->(.*?)<!-- /ampacity-table -->", text, re.S)
    amp = {}
    for ln in m.group(1).strip().splitlines()[2:]:
        cells = [c.strip() for c in ln.strip("|").split("|")]
        amp[int(cells[0])] = float(cells[1])
    return amp


def check_fuses(rows, devs):
    table, errs = parse_fuse_table()
    if table is None:
        return errs, []
    amp = parse_ampacity()
    f, par = nets(rows)
    part_of = {t: d["part"] for t, d in devs.items()}
    # adjacency of nodes by wire, with gauge
    adj = collections.defaultdict(list)
    for r in rows:
        if not is_wire(r) or r["awg"] in NOT_COPPER:
            continue
        a = (r["from_tag"], r["from_terminal"])
        b = (r["to_tag"], r["to_terminal"])
        adj[a].append((b, r))
        adj[b].append((a, r))
    results = []
    for row in table:
        dev = row["device"]
        rating = float(row["rating_A"])
        load = float(row["continuous_load_A"])
        starts = [tuple(x.strip().split(":", 1)) for x in row["load_terminals"].split(",")]
        seen, stack, gauges, wires = set(starts), list(starts), [], set()
        while stack:
            node = stack.pop()
            nxt = []
            for (other, r) in adj.get(node, []):
                if r["wire_id"] in wires:
                    continue
                wires.add(r["wire_id"])
                if re.fullmatch(r"\d+", r["awg"]):
                    gauges.append(int(r["awg"]))
                nxt.append(other)
            for o in nxt:
                tag, term = o
                if o in seen:
                    continue
                seen.add(o)
                stack.append(o)
                pt = PASS_THROUGH.get((part_of.get(tag, ""), term))
                if pt:
                    q = (tag, pt)
                    if q not in seen:
                        seen.add(q)
                        stack.append(q)
        if not gauges:
            errs.append(f"{dev}: no conductor found on its load side ({row['load_terminals']})")
            continue
        g = max(gauges)  # largest AWG number = smallest conductor
        a = amp.get(g)
        ok_amp = rating <= a
        ok_load = rating >= 1.25 * load
        verdict = "pass" if (ok_amp and ok_load) else "FAIL"
        results.append((dev, rating, g, a, load, ok_amp, ok_load, verdict, len(wires)))
        stated = row.get("result", "").split()[0].strip("*").lower() if row.get("result") else ""
        if stated and stated != verdict.lower():
            errs.append(f"{dev}: fuses.md says {row['result']!r} but the netlist check gives {verdict}")
        if verdict == "FAIL" and "accepted" not in row.get("result", ""):
            errs.append(f"{dev}: rating {rating} A vs smallest conductor {g} AWG ({a} A) and 125 % of {load} A = {1.25 * load:.2f} A")
    return errs, results


def parse_pinouts():
    covered = set()
    for ln in PINOUTS.read_text().splitlines():
        if not ln.startswith("|") or set(ln.replace("|", "").strip()) <= set("-: "):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) < 6 or cells[0].lower().startswith("connector"):
            continue
        part = cells[0].strip("`")
        for pin in cells[1].split(";"):
            covered.add((part, pin.strip().strip("`")))
    return covered


def check_pinouts(rows):
    covered = parse_pinouts()
    errs = []
    used = set()
    for r in rows:
        for end in ("from", "to"):
            used.add((r[end + "_part"], r[end + "_terminal"]))
    for part, pin in sorted(used):
        if (part, pin) in covered or (part, "*") in covered:
            continue
        errs.append(f"pin not in pinouts.md: {part} {pin}")
    counts = collections.Counter()
    for ln in PINOUTS.read_text().splitlines():
        if ln.startswith("|") and ln.count("|") >= 7:
            cells = [c.strip() for c in ln.strip("|").split("|")]
            st = cells[5].lower() if len(cells) > 5 else ""
            if st.startswith("verified"):
                counts["verified"] += 1
            elif st.startswith("not verified"):
                counts["not verified"] += 1
            elif st.startswith("partly"):
                counts["partly verified"] += 1
            elif st.startswith("n/a"):
                counts["n/a"] += 1
    return errs, used, counts


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--no-render", action="store_true", help="skip WireViz (checks only)")
    args = ap.parse_args()
    rows = load_rows()
    devs = load_devices()
    fails = []
    if not args.no_render:
        made, errs = render(rows, devs)
        fails += errs
        print(f"rendered {len(made)} harnesses to {OUT.relative_to(ROOT)}/ (svg, png, bom tsv)")
    e = check_fields(rows)
    fails += e
    wires = [r for r in rows if is_wire(r)]
    per = collections.Counter(r["harness"] for r in wires)
    print(f"conductor records: {len(wires)} (plus {len(rows) - len(wires)} stated-reason rows); per harness: "
          + ", ".join(f"{h} {per[h]}" for h in HARNESSES))
    print(f"field check: {'pass' if not e else f'{len(e)} problems'}")
    e, io_table = check_io(rows)
    fails += e
    print(f"io-list check: {sum(1 for _, w, s in io_table if w or s)}/{len(io_table)} ids mapped "
          f"({sum(1 for _, w, s in io_table if w)} to wires, {sum(1 for _, w, s in io_table if not w and s)} by stated reason)")
    e, fres = check_fuses(rows, devs)
    fails += e
    npass = sum(1 for x in fres if x[7] == "pass")
    print(f"fuse check: {npass}/{len(fres)} protective devices pass (rating <= ampacity of the smallest conductor and >= 125 % of load)")
    for dev, rating, g, a, load, oka, okl, verdict, nw in fres:
        if verdict != "pass":
            print(f"  {dev}: {rating:g} A, smallest {g} AWG = {a:g} A, load {load:g} A -> {verdict}")
    e, used, counts = check_pinouts(rows)
    fails += e
    print(f"pinout check: {len(used)} connector pins used, {len(used) - len(e)} found in pinouts.md; "
          f"pinouts.md rows: {counts['verified']} verified, {counts['partly verified']} partly verified, {counts['not verified']} not verified, {counts['n/a']} n/a (our numbering)")
    if fails:
        print(f"\nFAIL: {len(fails)} problems")
        for x in fails[:60]:
            print("  -", x)
        return 1
    print("\nall checks pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
