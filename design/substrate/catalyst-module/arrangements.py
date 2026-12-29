#!/usr/bin/env python3
"""Parts cost of the four ways to put e-beam catalyst deposition into the closed loop, by category, and what each
does to the MRI request against NSF 27-500's $1.4M line.

Issue 84, call with Rob Davis of 2026-12-28. Agent-proposed; every added line below is an ESTIMATE or reuses the
price of a part already in a subsystem BOM (named in its basis), and nothing here is a quote.

    1  a separate evaporator module; the mobile robot carries coupons through room air (Sterling's lean). This is
       the evaporator already designed in design/substrate/ (SB01 to SB56, DEC-202): its parts as they stand.
    2  the same, with a sealed carrier and nitrogen-purged hand-offs and storage, so coupons see no room air.
    3  the evaporator joined to the hot-wall tube's load lock by a pumped transfer chamber, so coupons never leave
       vacuum or argon.
    4  an e-beam gun in the growth chamber itself: not costed, ruled out (README section 2).

    python3 design/substrate/catalyst-module/arrangements.py

Writes out/arrangements.json and out/arrangements.md. Reads design/substrate/bom.csv, design/growth/bom.csv and
bom/budget.yaml; needs only the standard library and PyYAML.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"

# design/substrate/README.md section 8: the evaporator's groups by line number
GROUPS = [("Chamber", 1, 15), ("Source", 16, 27), ("Thickness monitor", 28, 31), ("Motion", 32, 32),
          ("Vacuum", 33, 46), ("Made here", 47, 54), ("Coupons", 55, 56)]


def bom(path):
    return {r["id"]: r for r in csv.DictReader(open(ROOT / path))}


SB = bom("design/substrate/bom.csv")
G = bom("design/growth/bom.csv")


def price(src, pid, n=1.0):
    r = src[pid]
    return n * float(r["unit_low_usd"]), n * float(r["unit_high_usd"])


def group_of(pid):
    k = int(pid[2:])
    return next(g for g, a, b in GROUPS if a <= k <= b)


# --- option 2: sealed carrier and nitrogen-purged hand-offs (all estimates, agent-proposed) ---------------------
ADD2 = [
    ("Inert handling", "Sealed carrier box, 6061 with an O-ring lid the gripper lifts, holds one growth carrier "
     "(BYU shop)", 3, (300.0, 800.0), "estimate: shop time for a small machined box with a cord O-ring"),
    ("Inert handling", "Nitrogen-purged enclosure over the evaporator's load-lock lid and the flipper, with an O2 "
     "sensor and a flow meter", 1, (3000.0, 8000.0),
     "estimate: an acrylic or aluminum glove-box-style hood with a robot door; O2 sensor about $1,000"),
    ("Inert handling", "Nitrogen-purged enclosure over the growth module's hand-off shelf and load-lock door", 1,
     (3000.0, 8000.0), "estimate: as above"),
    ("Inert handling", "Nitrogen-purged storage cabinet for coated coupons waiting for their run", 1,
     (1000.0, 3000.0), "estimate: a desiccator cabinet with a purge port"),
]

# --- option 3: a pumped transfer chamber between the evaporator and the tube's load lock -----------------------
ADD3 = [
    ("Chamber", "Transfer chamber: 6-way cross, 6 in. CF (as GC10)", 1, price(G, "GC10"), "GC10, Lesker C6-0600, fetched"),
    ("Chamber", "Blank flanges, 6 in. CF (as GC11)", 2, price(G, "GC11"), "GC11, fetched"),
    ("Chamber", "Adapter, 6 in. CF to KF40, pump port (as GC19)", 1, price(G, "GC19"), "GC19, fetched"),
    ("Chamber", "Copper gaskets and bolt sets, 6 in. CF (as GC20, GC21)", 2,
     tuple(a + b for a, b in zip(price(G, "GC20"), price(G, "GC21"))), "GC20 and GC21, fetched"),
    ("Vacuum", "Gate valve, 4 in. port, 6 in. CF, pneumatic, to the evaporator's process cross (as SB33)", 1,
     price(SB, "SB33"), "SB33, fetched"),
    ("Vacuum", "Gate valve, 4 in., pneumatic, to the tube's load lock (as GC08)", 1, price(G, "GC08"),
     "GC08, fetched"),
    ("Vacuum", "Turbo pump with controller and cables for the transfer chamber (as SB34 to SB37)", 1,
     tuple(sum(x) for x in zip(*(price(SB, p) for p in ("SB34", "SB35", "SB36", "SB37")))),
     "SB34 to SB37, fetched; conservative, a smaller turbo would do: the tube's load lock has only a scroll pump, "
     "so the chamber between it and the evaporator needs its own high vacuum"),
    ("Vacuum", "Full-range gauge for the transfer chamber (as one of SB40)", 1, price(SB, "SB40", 0.5),
     "SB40 is a set of 2 at $4,300; one gauge"),
    ("Motion", "Transfer arm, magnetically coupled, 36 in. stroke, with motor drive (as GC12 and GC13)", 1,
     tuple(a + b for a, b in zip(price(G, "GC12"), price(G, "GC13"))), "GC12 and GC13, quote placeholders"),
    ("Motion", "Flip in vacuum: wobble stick or rotary pick-and-flip (the evaporator coats face down, the sled "
     "carries the coupon face up)", 1, (3000.0, 8000.0), "estimate"),
    ("Made here", "Frame extension, bellows and supports joining the two modules", 1, (1500.0, 3000.0), "estimate"),
    ("Made here", "Interlocks and I/O for two more gates, the turbo and the arm", 1, (1000.0, 2000.0), "estimate"),
    ("Made here", "No flipper in air (SB52 removed)", 1, tuple(-x for x in price(SB, "SB52")), "SB52"),
]


def lines_option1():
    out = []
    for pid, r in SB.items():
        lo, hi = float(r["unit_low_usd"]), float(r["unit_high_usd"])
        out.append(dict(category=group_of(pid), item=f"{pid} {r['item']}", qty=1, low=lo, high=hi,
                        basis=r["price_basis"]))
    return out


def add_lines(spec):
    return [dict(category=c, item=i, qty=q, low=q * p[0], high=q * p[1], basis=b) for c, i, q, p, b in spec]


def by_cat(lines):
    cats = {}
    for x in lines:
        lo, hi = cats.get(x["category"], (0.0, 0.0))
        cats[x["category"]] = (lo + x["low"], hi + x["high"])
    return cats


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    budget = yaml.safe_load(open(ROOT / "bom/budget.yaml"))
    pers = budget["personnel"]
    pers_lo = sum(p["person_years"] * p["loaded_usd_per_year"][0] for p in pers)
    pers_hi = sum(p["person_years"] * p["loaded_usd_per_year"][1] for p in pers)
    base_lo = sum(p["person_years"] * p["loaded_usd_per_year"][0] * (1 - p["tuition_share"]) for p in pers)
    base_hi = sum(p["person_years"] * p["loaded_usd_per_year"][1] * (1 - p["tuition_share"]) for p in pers)
    oth = budget["other_direct_usd"]
    rate = budget["indirect"]["rate"]
    non_parts = (pers_lo + oth[0] + rate * (base_lo + oth[0]), pers_hi + oth[1] + rate * (base_hi + oth[1]))
    line = budget["nsf_27_500"]["impact_line_usd"]

    # Science case parts (bom/cost.md section 4) = baseline + C20; option C's delta from design/growth/options
    allb = {r["id"]: r for r in csv.DictReader(open(ROOT / "bom/bom.csv"))}
    base_parts = [0.0, 0.0]
    for r in allb.values():   # same filter as bom/rollup.py: no operating consumables, no dropped lines
        if r["module"] == "consumables" or r["status"] == "dropped":
            continue
        q = float(r["qty"] or 0)
        base_parts[0] += q * float(r["unit_low_usd"] or 0)
        base_parts[1] += q * float(r["unit_high_usd"] or 0)
    c20 = (float(allb["C20"]["unit_low_usd"]), float(allb["C20"]["unit_high_usd"]))
    science = (base_parts[0] + c20[0], base_parts[1] + c20[1])
    opt_c = (11875.0, 43272.0)   # design/growth/options/bom-delta.md, net change for option C (agent-proposed)

    o1 = lines_option1()
    opts = {"1": o1, "2": o1 + add_lines(ADD2), "3": o1 + add_lines(ADD3)}
    res = {}
    for k, L in opts.items():
        tot = (sum(x["low"] for x in L), sum(x["high"] for x in L))
        req = (science[0] + tot[0] + non_parts[0], science[1] + tot[1] + non_parts[1])
        req_c = (req[0] + opt_c[0], req[1] + opt_c[1])
        res[k] = dict(total=tot, by_category=by_cat(L), added=[x for x in L if not x["item"].startswith("SB")],
                      request=req, request_with_option_c=req_c, over_line_high=req[1] - line,
                      over_line_high_with_option_c=req_c[1] - line)
    # no evaporator: the loop picks from cleanroom lots (DEC-304), the science case's request as it stands
    req0 = (science[0] + non_parts[0], science[1] + non_parts[1])
    res["0"] = dict(total=(0.0, 0.0), by_category={}, added=[], request=req0,
                    request_with_option_c=(req0[0] + opt_c[0], req0[1] + opt_c[1]), over_line_high=req0[1] - line,
                    over_line_high_with_option_c=req0[1] + opt_c[1] - line)
    meta = dict(script="design/substrate/catalyst-module/arrangements.py", science_case_parts=science,
                non_parts=non_parts, option_c_delta=opt_c, impact_line=line,
                note="request = parts + personnel + other direct + indirect on personnel less tuition and other "
                     "direct (bom/budget.yaml; placeholder rates, not BYU's); parts exempt from indirect")
    (OUT / "arrangements.json").write_text(json.dumps(dict(meta=meta, options=res), indent=1))

    cats = [g for g, _, _ in GROUPS] + ["Inert handling"]
    f = lambda p: f"${p[0]:,.0f} to ${p[1]:,.0f}" if abs(p[0] - p[1]) > 0.5 else f"${p[0]:,.0f}"  # noqa: E731
    L = ["# Catalyst deposition arrangements: parts by category and the request", "",
         "Generated by `arrangements.py`. Option 1 is the evaporator in `design/substrate/bom.csv` as it stands; "
         "options 2 and 3 add the lines listed below (estimates, or the price of the same part elsewhere in the "
         "BOM). Option 4 (e-beam in the growth chamber) is ruled out and not costed. Agent-proposed.", "",
         "| Category | 1: separate module, air | 2: sealed carrier, nitrogen | 3: joined by vacuum | 3 minus 1 |",
         "|---|---|---|---|---|"]

    def diff(a, b):
        a, b = a or (0.0, 0.0), b or (0.0, 0.0)
        d = (a[0] - b[0], a[1] - b[1])
        if abs(d[0]) < 0.5 and abs(d[1]) < 0.5:
            return "none"
        return f"+{f(d)}".replace("to $", "to +$")

    for c in cats:
        vals = [res[k]["by_category"].get(c) for k in ("1", "2", "3")]
        if not any(vals):
            continue
        L.append(f"| {c} | " + " | ".join(f(v) if v else "none" for v in vals) + f" | {diff(vals[2], vals[0])} |")
    L.append("| **Parts total** | " + " | ".join(f"**{f(res[k]['total'])}**" for k in ("1", "2", "3"))
             + f" | **{diff(res['3']['total'], res['1']['total'])}** |")
    L.append("| Added to option 1 | | " + " | ".join(
        f(tuple(a - b for a, b in zip(res[k]['total'], res['1']['total']))) for k in ("2", "3")) + " | |")
    L += ["", f"**Against the $1.4M line** (science case parts {f(science)}, plus personnel, other direct and "
          f"indirect {f(non_parts)}; placeholder rates):", "",
          "| | No evaporator (cleanroom lots, DEC-304) | 1 | 2 | 3 |", "|---|---|---|---|---|",
          "| Request, cold-wall cell (today's BOM) | " + " | ".join(f(res[k]["request"]) for k in ("0", "1", "2", "3"))
          + " |",
          "| High end against $1.4M | " + " | ".join(f"{res[k]['over_line_high']:+,.0f}" for k in ("0", "1", "2", "3"))
          + " |",
          "| Request with option C's parts (+$11,875 to +$43,272) | " + " | ".join(
              f(res[k]["request_with_option_c"]) for k in ("0", "1", "2", "3")) + " |",
          "| High end against $1.4M, with option C | " + " | ".join(
              f"{res[k]['over_line_high_with_option_c']:+,.0f}" for k in ("0", "1", "2", "3")) + " |", "",
          "## Lines added to option 1", "",
          "| Option | Category | Item | Qty | Low | High | Basis |", "|---|---|---|---|---|---|---|"]
    for k in ("2", "3"):
        for x in res[k]["added"]:
            L.append(f"| {k} | {x['category']} | {x['item']} | {x['qty']} | ${x['low']:,.0f} | ${x['high']:,.0f} "
                     f"| {x['basis']} |")
    (OUT / "arrangements.md").write_text("\n".join(L) + "\n")
    for k in ("0", "1", "2", "3"):
        print(k, f(res[k]["total"]), "request", f(res[k]["request"]), "over", round(res[k]["over_line_high"]),
              "with C over", round(res[k]["over_line_high_with_option_c"]))


if __name__ == "__main__":
    main()
