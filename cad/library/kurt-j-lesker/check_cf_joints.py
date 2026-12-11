#!/usr/bin/env python3
"""Check every CF joint the instrument makes with these Lesker parts: gasket crush, bolt length and thread
engagement, from the reconstructed geometry (_cf.py and each part's build.py).

    python cad/library/kurt-j-lesker/check_cf_joints.py [--out cad/library/kurt-j-lesker/CF-JOINTS.md]

A joint is made up when the flange faces meet (Lesker's CF technical note: tighten "until the flange faces
meet"). Criteria (engineering judgment, stated so they can be argued with):
- each knife edge sinks 0.15 to 0.50 mm into the copper (the measured geometry gives 0.36 for Lesker's fixed
  flanges), at least 1.0 mm of copper stays between the two tips, and the free gasket fits its recesses;
- a through bolt shows at least one full thread past its nut;
- a stud engages its blind tapped hole at least one diameter and no deeper than the full thread, and shows at
  least one thread past its nut.
Joints whose other flange is drawn by a subsystem model (stage flange, exhaust tee, purge spacer, in-situ port
flange) are checked with a Lesker fixed flange of the same size in its place, as noted.
Exit 1 if a criterion fails.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import libcad  # noqa: E402

M = {pn: libcad.load_module(str(HERE / pn)) for pn in
     ("C6-0450", "FN-0275", "RF450X275", "F0450XQF40", "F0450XQF63", "VPZL-450", "VPZL-275Q", "F0275X000N",
      "GA-0450", "GA-0275", "VZCUA38", "HBS31224200", "HBS25028138", "HSS25028125P-7", "HCUU2528-175S4")}
CF = M["C6-0450"].CF
X = M["C6-0450"]
T45, T275 = CF.SIZES["DN63CF"]["t"], CF.SIZES["DN40CF"]["t"]
ROT45, ROT275 = CF.SIZES["DN63CF"]["rot"]["t"], CF.SIZES["DN40CF"]["rot"]["t"]

PEN = (0.15, 0.50)
COPPER_MIN = 1.0


def kind(port):
    return "rotatable" if port in X.ROTATABLE else "fixed"


def gasket_row(name, gasket, ka, kb, gap=CF.MADE_UP_GAP):
    g = M[gasket]
    j = g.crush(kinds=(ka, kb), gap=gap)
    ok = (all(PEN[0] <= p <= PEN[1] for p in j["penetration"]) and j["copper_left"] >= COPPER_MIN
          and j["radial_clear"] >= 0 and j["hand_tight_gap"] > 0)
    off = abs(CF.knife(g.SIZE, ka)["tip_r"] - CF.knife(g.SIZE, kb)["tip_r"])
    return dict(joint=name, gasket=gasket, kinds=f"{ka} / {kb}", pen=j["penetration"], copper=j["copper_left"],
                crush=j["crush_pct"], clear=j["radial_clear"], hand=j["hand_tight_gap"], off=off, ok=ok)


def bolt_row(name, pn, grip, n):
    b = M[pn]
    pr = b.protrusion(grip)
    ok = pr >= b.PITCH
    return dict(joint=name, hw=f"{n} x {pn}", grip=grip, length=b.LEN, past=pr, threads=pr / b.PITCH,
                engage="through, nut", ok=ok)


def stud_row(name, pn, engage, grip, n, full_thread, washer=True):
    s = M[pn]
    h = CF.HARDWARE["1/4-28"]
    wt = h["washer"][2] if washer else 0.0
    past = s.LEN - engage - grip - wt - h["nut_h"]
    ok = h["d"] <= engage <= full_thread and past >= h["pitch"]
    return dict(joint=name, hw=f"{n} x {pn}", grip=grip, length=s.LEN, past=past, threads=past / h["pitch"],
                engage=f"{engage:.2f} of {full_thread:.2f} thread ({engage / h['d']:.2f} D)", ok=ok)


def rows():
    g, b = [], []
    # growth cell (design/growth/cad/groups/cell.py)
    for port, other, ko, to in (("-x", "F0450XQF40 inlet adapter", "fixed", T45),
                                ("-y", "F0450XQF63 gate adapter", "fixed", T45),
                                ("+y", "VPZL-450 viewport", "VPZL-450", T45),
                                ("+z", "RF450X275 reducer", "fixed", T45),
                                ("-z", "stage flange (drawn by the heater task; Lesker fixed DN63 assumed)", "fixed", T45),
                                ("+x", "exhaust group (drawn by the growth model; Lesker fixed DN63 assumed)", "fixed", T45)):
        name = f"cross {port} ({kind(port)}) to {other}"
        g.append(gasket_row(name, "GA-0450", kind(port), ko))
        b.append(bolt_row(name, "HBS31224200", X.BOLT_T[port] + to, 8))
    name = "RF450X275 DN40 face (tapped) to FN-0275 rotatable end"
    g.append(gasket_row(name, "GA-0275", "fixed", "rotatable"))
    stud = M["HSS25028125P-7"]
    b.append(stud_row(name, "HSS25028125P-7", 9.0, ROT275, 6, stud.FULL_THREAD))
    name = "FN-0275 fixed end to F0275X000N blank"
    g.append(gasket_row(name, "GA-0275", "fixed", "fixed"))
    b.append(bolt_row(name, "HBS25028138", 2 * T275, 6))
    # in-situ optics (design/in-situ/cad/model.py); its port flange and purge spacer are its own parts
    name = "in-situ: VPZL-275Q to port flange or purge spacer (Lesker fixed DN40 assumed)"
    g.append(gasket_row(name, "VZCUA38", "VPZL-275Q", "fixed"))
    name = "in-situ: top VPZL-275Q through-bolted to the lid port flange (12.7)"
    b.append(bolt_row(name, "HBS25028138", M["VPZL-275Q"].T + T275, 6))
    name = "in-situ: HCUU2528-175S4 studs in the purge spacer, 22.0 engaged, nut behind a 12.7 port flange"
    b.append(stud_row(name, "HCUU2528-175S4", 22.0, T275, 6, 22.5, washer=False))
    return g, b


def table(g, b) -> str:
    out = ["## Gasket crush (faces meet)", "",
           "| Joint | Gasket | Knives (upper / lower) | Knife penetration (mm) | Copper between tips (mm) | Crush (% of t) "
           "| Knife edges offset (mm, radial) | Gasket to recess wall (mm) | Hand-tight gap (mm) | OK |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in g:
        out.append(f"| {r['joint']} | {r['gasket']} | {r['kinds']} | {r['pen'][0]:.3f} / {r['pen'][1]:.3f} | "
                   f"{r['copper']:.3f} | {r['crush']:.1f} | {r['off']:.3f} | {r['clear']:.3f} | {r['hand']:.3f} | "
                   f"{'yes' if r['ok'] else '**no**'} |")
    out += ["", "## Bolt length and thread engagement (faces meet, Lesker's 0.032 in. washers)", "",
            "| Joint | Hardware | Grip (mm) | Length (mm) | Past the nut (mm) | Threads past | Engagement | OK |",
            "|---|---|---|---|---|---|---|---|"]
    for r in b:
        out.append(f"| {r['joint']} | {r['hw']} | {r['grip']:.3f} | {r['length']:.3f} | {r['past']:.2f} | "
                   f"{r['threads']:.1f} | {r['engage']} | {'yes' if r['ok'] else '**no**'} |")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    g, b = rows()
    text = ("# CF joints made with the Kurt J. Lesker parts\n\nGenerated by `check_cf_joints.py` from the "
            "reconstructed geometry; criteria in its docstring.\n\n" + table(g, b))
    print(text)
    if a.out:
        a.out.write_text(text)
    bad = [r["joint"] for r in g + b if not r["ok"]]
    if bad:
        print("FAIL:", "; ".join(bad))
        return 1
    print(f"pass  {len(g)} gasket joints and {len(b)} bolted joints")
    return 0


if __name__ == "__main__":
    sys.exit(main())
