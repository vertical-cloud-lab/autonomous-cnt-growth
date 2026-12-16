#!/usr/bin/env python3
"""The case lists (doe/*.csv) of the geometry study, with why each was picked.

- preheat.csv: the preheat tube's bore (10, 16, 25 and 50 mm OD fused quartz) x its heated length (50, 100, 200 and
  400 mm) x set point (650 to 1,000 C) x flow (1,000, 1,300 and 1,700 sccm, PR 89's window at recipe A's ratio),
  growth furnace 750 C, dry, today's gap; plus preheat off at each flow. Narrower and shorter separate "how hot"
  from "how long": residence scales with bore squared times length, while the gas's heating length (laminar,
  Nu 3.66) does not depend on the bore.
- gap.csv: today's gap (heated zones 280 mm apart), the bodies butted (240 mm), custom bodies with 60 mm inner
  vestibules (120 mm), one multi-zone furnace (zones adjacent, 40 mm transition), and today's bodies with the gap
  heat-traced at 300, 450 and 600 C; each with the 2 in. preheat at 650, 700 and 750 C and two narrow preheats
  chosen from preheat.csv; 1,000, 1,300 and 1,700 sccm; each furnace's flat zone as modeled and 50 mm shorter or
  longer on each side (PR 89's bracket). The multi-zone furnace also with a 20 and an 80 mm transition.
- window.csv: the operating window on PR 89's axes for today's preheat (2 in., 200 mm) and four narrow ones (10 mm
  at 200 mm, which fits today's preheat furnace, 10 mm at 50 and 100 mm, 16 mm at 100 mm): preheat off and 600 to 1,000 C x growth furnace 700 to 800 C x 1,000, 1,300,
  1,500 and 1,700 sccm at recipe A's ratio, dry; plus the wall-profile bracket (flat zones 50 mm shorter or longer)
  for today's and the 10 mm preheats at 200 and 100 mm, at 725, 750 and 775 C and 1,000, 1,500 and 1,700 sccm.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_geom as RG  # noqa: E402

BORES = {"10": (10.0, 8.0), "16": (16.0, 13.0), "25": (25.0, 22.0), "50": (50.0, 44.0)}   # OD, ID (mm)
LENGTHS = (50.0, 100.0, 200.0, 400.0)
SETPOINTS = (650.0, 700.0, 750.0, 800.0, 850.0, 900.0, 950.0, 1000.0)
FLOWS = (1000.0, 1300.0, 1700.0)
BASE = dict(r=1.4, dil=0.0, inert="Ar", water_ppm=0.0, Tf_C=750.0)

LAYOUTS = {
    "today": dict(),
    "butted": dict(body_gap=0.0),
    "short": dict(body_gap=0.0, pre_vest_dn=60.0, grow_vest_up=60.0),
    "multizone": dict(layout="multizone", transition=40.0),
    "traced300": dict(trace_C=300.0),
    "traced450": dict(trace_C=450.0),
    "traced600": dict(trace_C=600.0),
}
SHIFTS = {"m50": -50.0, "0": 0.0, "p50": 50.0}


def preheat_cases() -> list[dict]:
    cases = []
    for Q in FLOWS:
        cases.append(dict(name=f"pre_off_Q{Q:.0f}", group="off", geo={}, Q_sccm=Q, Tp_C=None, **BASE))
        for b, (od, id_) in BORES.items():
            for L in LENGTHS:
                for T in SETPOINTS:
                    geo = dict(pre_heated=L)
                    if b != "50":
                        geo.update(pre_od=od, pre_id=id_)
                    cases.append(dict(name=f"pre_D{b}_L{L:.0f}_T{T:.0f}_Q{Q:.0f}", group=f"D{b}", geo=geo, Q_sccm=Q,
                                      Tp_C=T, **BASE))
    return cases


def gap_cases(narrow: list[tuple[str, float, float]]) -> list[dict]:
    """narrow: (bore key, heated length, set point) of the narrow preheats carried into the gap study."""
    pre = [("D50", "50", 200.0, T) for T in (650.0, 700.0, 750.0)] + [(f"D{b}L{L:.0f}", b, L, T) for b, L, T in narrow]
    cases = []
    for lay, lg in LAYOUTS.items():
        for tag, b, L, T in pre:
            for Q in FLOWS:
                for sk, s in SHIFTS.items():
                    geo = dict(lg, pre_heated=L, shift=s)
                    if b != "50":
                        od, id_ = BORES[b]
                        geo.update(pre_od=od, pre_id=id_)
                    cases.append(dict(name=f"gap_{lay}_{tag}_T{T:.0f}_Q{Q:.0f}_s{sk}", group=lay, geo=geo, Q_sccm=Q,
                                      Tp_C=T, **BASE))
    # the multi-zone furnace's transition width, at the modeled profile
    for w in (20.0, 80.0):
        for tag, b, L, T in pre:
            for Q in FLOWS:
                geo = dict(layout="multizone", transition=w, pre_heated=L)
                if b != "50":
                    od, id_ = BORES[b]
                    geo.update(pre_od=od, pre_id=id_)
                cases.append(dict(name=f"gap_multizone-w{w:.0f}_{tag}_T{T:.0f}_Q{Q:.0f}_s0", group="multizone-w",
                                  geo=geo, Q_sccm=Q, Tp_C=T, **BASE))
    # the narrow preheat tube carried on through the gap (Sterling: "different tube diameters to speed up or slow
    # down gas after exiting"): its reducer at the growth body's start (-220 mm) or at the growth zone's start
    # (-100 mm), today's bodies; and a narrow inlet tube with the preheat off
    for xr in (-220.0, -100.0):
        for tag, b, L, T in [(f"D{b}L{L:.0f}", b, L, T) for b, L, T in narrow] + [("D10L100", "10", 100.0, None)]:
            od, id_ = BORES[b]
            for Q in FLOWS:
                for sk, s in SHIFTS.items():
                    geo = dict(pre_heated=L, shift=s, pre_od=od, pre_id=id_, reducer_x=xr)
                    tt = "off" if T is None else f"{T:.0f}"
                    cases.append(dict(name=f"gap_narrowto{-xr:.0f}_{tag}_T{tt}_Q{Q:.0f}_s{sk}", group=f"narrowto{-xr:.0f}",
                                      geo=geo, Q_sccm=Q, Tp_C=T, **BASE))
    # references: preheat off at each flow and shift (today's layout)
    for Q in FLOWS:
        for sk, s in SHIFTS.items():
            cases.append(dict(name=f"gap_off_Q{Q:.0f}_s{sk}", group="off", geo=dict(shift=s), Q_sccm=Q, Tp_C=None,
                              **BASE))
    return cases


WIN_GEOMS = {"D50L200": ("50", 200.0), "D10L200": ("10", 200.0), "D10L100": ("10", 100.0), "D10L50": ("10", 50.0),
             "D16L100": ("16", 100.0)}
WIN_TP = (600.0, 650.0, 700.0, 750.0, 800.0, 850.0, 900.0, 950.0, 1000.0)
WIN_TF = (700.0, 725.0, 750.0, 775.0, 800.0)
WIN_Q = (1000.0, 1300.0, 1500.0, 1700.0)


def window_cases() -> list[dict]:
    base = {k: v for k, v in BASE.items() if k != "Tf_C"}
    cases = []

    def add(tag, b, L, Tp, Tf, Q, sk):
        geo = dict(shift=SHIFTS[sk])
        if b is not None:
            geo["pre_heated"] = L
            if b != "50":
                od, id_ = BORES[b]
                geo.update(pre_od=od, pre_id=id_)
        tt = "off" if Tp is None else f"{Tp:.0f}"
        cases.append(dict(name=f"win_{tag}_T{tt}_F{Tf:.0f}_Q{Q:.0f}_s{sk}", group=tag, geo=geo, Q_sccm=Q, Tp_C=Tp,
                          Tf_C=Tf, **base))

    for Tf in WIN_TF:
        for Q in WIN_Q:
            add("off", None, None, None, Tf, Q, "0")
            for tag, (b, L) in WIN_GEOMS.items():
                for Tp in WIN_TP:
                    add(tag, b, L, Tp, Tf, Q, "0")
    for sk in ("m50", "p50"):
        for Tf in (725.0, 750.0, 775.0):
            for Q in (1000.0, 1500.0, 1700.0):
                add("off", None, None, None, Tf, Q, sk)
                for tag in ("D50L200", "D10L200", "D10L100"):
                    b, L = WIN_GEOMS[tag]
                    for Tp in WIN_TP:
                        add(tag, b, L, Tp, Tf, Q, sk)
    return cases


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "preheat"
    if which == "preheat":
        c = preheat_cases()
        RG.write_design(HERE / "doe" / "preheat.csv", c)
    elif which == "gap":
        narrow = [tuple(x.split(":")) for x in sys.argv[2].split(",")]
        narrow = [(b, float(L), float(T)) for b, L, T in narrow]
        c = gap_cases(narrow)
        RG.write_design(HERE / "doe" / "gap.csv", c)
    elif which == "window":
        c = window_cases()
        RG.write_design(HERE / "doe" / "window.csv", c)
    print(which, len(c), "cases")
