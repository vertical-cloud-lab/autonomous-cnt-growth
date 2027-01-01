#!/usr/bin/env python3
"""Load locks between the sputter module and the growth tube: A as drawn, B one shared lock, C the vacuum link (concept).

Sterling's follow-up on issue 119 (2026-12-31): Rob mentioned a load lock between CNT growth and sputter deposition.
This compares, at concept level (a block layout and priced parts, no CAD):

  A. As drawn: each module has its own load lock and the robot carries the carrier through room air between them,
     with dry loading (base), with and without the sealed argon carrier (argon_transfer.py).
  B. One shared load lock: option C's tube load lock (a 6 in. CF six-way cross) gets a third gate valve, to the
     sputter chamber. The robot loads bare coupons and takes out finished forests at that one door; iron-coated
     coupons go to the tube without meeting air. The sputter module's own load lock, lid and arm go.
  C. The vacuum link as PR 114 priced it (options.py): a turbo-pumped transfer chamber between the two load locks.

Agent-proposed hand estimates. Nothing is measured, drawn in CAD or quoted. Prices of kept or removed parts come
from bom/bom.csv; new parts are the agent's estimates and are labeled so. Run after build.py, options.py and
argon_transfer.py. Writes out/load_lock_options.{json,md,png}.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"

# Minutes, from the sputter README section 3 and argon_transfer.py
PUMP = {"fast": 3.0, "slow": 12.0}      # load lock to transfer pressure (README section 3: the fast and slow assumptions)
SWAP = (1.5, 2.5)                       # B: gate open, x arm swaps the coupons in the sputter chamber, gate closed (estimate)
BACKFILL = (1.2, 3.0)                   # B: 6 L lock refilled with argon at 5 or 2 slpm (argon_transfer.py's LOCK_L, FILL_SLPM)
BATCH1 = {"fast": 18.1, "slow": 27.1}   # one coupon door to door in the sputter module (out/results.md)


def bom_price(ids_and_fraction):
    rows = {r["id"]: r for r in csv.DictReader(open(ROOT / "bom" / "bom.csv"))}
    out = []
    for pid, frac, why in ids_and_fraction:
        r = rows[pid]
        q = float(r["qty"] or 0) * frac
        out.append(dict(id=pid, item=r["item"], why=why, low=round(q * float(r["unit_low_usd"] or 0), 2),
                        high=round(q * float(r["unit_high_usd"] or 0), 2), basis="bom/bom.csv"))
    return out


def tot(lines):
    return [round(sum(l["low"] for l in lines), 2), round(sum(l["high"] for l in lines), 2)]


def est(item, low, high):
    return dict(id="", item=item, why="", low=float(low), high=float(high), basis="agent's estimate")


def runs(base, added):
    """Runs a day when each run takes `added` minutes more than the base (dry loading) cycle."""
    return 1440.0 / (1440.0 / base + added)


def main():
    OUT.mkdir(exist_ok=True)
    at = json.load(open(OUT / "argon_transfer.json"))
    opt = json.load(open(OUT / "options.json"))
    res = json.load(open(OUT / "results.json"))
    base_runs = at["options"]["base, with dry loading"]["runs"]
    base_runs = {k: v[0] for k, v in base_runs.items()}
    over_a = at["options"]["base, with dry loading"]["over_line_high"]
    request_a = res["request_with_hot_wall"]
    dry_min = at["dry_loading"]["minutes"]

    # B: what goes (the sputter module's own load lock, lid, arm, and the lock's halves of the gauge and valve sets)
    removed = bom_price([("SB47", 1, "the sputter module's own load lock"), ("SB48", 1, "its lid"),
                         ("SB32", 1, "the sputter arm: the tube's x arm, lengthened, moves the coupon through both"),
                         ("SB40", 0.5, "the load lock's gauge (one of the set of 2)"),
                         ("SB42", 0.5, "the load lock's roughing valve (one of the set of 2)"),
                         ("SB44", 0.5, "the load lock's vent valve (one of the set of 2)")])
    gc12 = bom_price([("GC12", 1, "")])[0]
    added = [est(f"Longer x arm: about 1.4 m of stroke instead of 0.9 m, so it reaches from the sputter position to the growth "
                 f"zone (GC12 is ${gc12['low']:,.0f} to ${gc12['high']:,.0f} at 36 in.; the extra is a guess)", 2000, 6000),
             est("Spool, bellows and frame extension joining the sputter cross to the tube's load lock", 1500, 3000),
             est("Guides in the sputter cross for the tube's quartz sled, and a mask and aperture plate for the carrier "
                 "not turned (the tube's 44 mm bore sets its direction)", 500, 1500),
             est("Interlocks and I/O for the third gate: the sputter gate never opens with the tube's gate open", 1000, 2000),
             est("Soft-start roughing valve and a particle baffle at the sputter gate", 300, 1000),
             est("Argon and hydrogen purifiers for the tube's gas lines (as option C's dose line), so the iron stays metallic",
                 2000, 8000)]
    # B with two arms (if no single arm has the stroke): keep SB32, add an in-vacuum hand-off instead of the longer arm
    removed2 = [l for l in removed if l["id"] != "SB32"]
    added2 = [est("In-vacuum hand-off in the shared lock: a pin lift on a linear feedthrough that moves the carrier "
                  "between the sputter sled and the tube's sled", 3000, 8000)] + added[1:]

    def delta(rem, add):
        r, a = tot(rem), tot(add)
        return [round(a[0] - r[0], 2), round(a[1] - r[1], 2)]

    d_b1, d_b2 = delta(removed, added), delta(removed2, added2)
    # B's minutes a run, against A with dry loading: one pump-down to transfer pressure, the swap in the sputter
    # chamber and the argon refill, less dry loading's extra purge, which B no longer needs for the coupon
    b_min = {k: [PUMP[k] + SWAP[0] + BACKFILL[0] - dry_min[1], PUMP[k] + SWAP[1] + BACKFILL[1] - dry_min[0]] for k in PUMP}
    b_serial = {k: [BATCH1[k] - dry_min[1], BATCH1[k] - dry_min[0]] for k in PUMP}
    sealed = at["options"]["+ sealed argon carrier"]
    link = at["options"]["+ vacuum link"]

    def pace(mins):
        return {tube: [round(runs(base_runs[tube], mins[1]), 2), round(runs(base_runs[tube], mins[0]), 2)] for tube in base_runs}

    opts = {
        "A, dry loading (base)": dict(
            parts=[0.0, 0.0], minutes=[0.0, 0.0], runs=pace([0.0, 0.0]), robot_moves=4, docks=2,
            iron="no: it oxidizes in room air between the modules; the tube's hydrogen reduces it before growth", iron_short="no",
            moisture_soot="its own lock opens to room air every run and is pumped before its gate opens; no forest ever enters",
            h2_c2h4="no path: the modules share nothing but the robot",
            room_reach="checked: 8.300 x 5.100 m, 43 of 43 plan rules; the robot's place at the sputter load lock passes (2.0 mm closest)",
            one_down="the other runs on: the tube from a stock of coated coupons (40 runs a day from stock), the sputter module coats for stock",
            design="drawn and checked (23 CAD checks)"),
        "A + sealed argon carrier": dict(
            parts=sealed["cost"], minutes=sealed["minutes"], runs=pace(sealed["minutes"]), robot_moves=4, docks=2,
            iron="mostly, if the argon is purified (a lidded carrier opened only inside the load locks)",
            iron_short="mostly, if the argon is purified",
            moisture_soot="as A", h2_c2h4="as A", room_reach="as A; the lid lifters are not drawn",
            one_down="as A", design="not drawn: carriers, lid lifters and the argon vent"),
        "B, one shared load lock": dict(
            parts=d_b1, parts_two_arms=d_b2, minutes=b_min["fast"], minutes_slow_lock=b_min["slow"],
            runs=pace(b_min["fast"]), runs_slow_lock=pace(b_min["slow"]),
            runs_if_sputtering_waits=pace(b_serial["fast"]), robot_moves=2, docks=1,
            iron="yes: from the sputter chamber through vacuum and purified argon into the tube", iron_short="yes",
            moisture_soot=("the shared lock opens to room air every run, as A's does, and every finished forest and the tube's "
                           "carbon-coated sled pass through it: soot and loose tubes can reach the sputter chamber. "
                           "Controls: a soft-start roughing valve, a baffle at the sputter gate, the gate opened only after a "
                           "rate-of-rise check, and a cleaning interval; a second sled and an in-lock hand-off keep the "
                           "tube's sled out of the sputter chamber"),
            h2_c2h4=("one gate apart. A hardwired interlock opens the sputter gate only with the tube's gate closed and the lock "
                     "pumped below transfer pressure after an argon purge, and the tube's gate only with the sputter gate "
                     "closed and the lock full of argon; the pump's exhaust joins the tube's at the lab exhaust. The gun "
                     "and its 1 kV lead sit inside the growth module's ventilated enclosure beside the flammable lines: an "
                     "EHS question"),
            room_reach=("not drawn: the sputter cross goes in line between the tube's load lock and its x arm, so the growth "
                        "module grows about 1 m east and the gas cabinet moves about 1 m; the sputter module's place on the "
                        "south wall and its dock go away; reach at the one door is option C's existing check"),
            one_down=("the sputter chamber vents for a target change behind its closed gate while the tube runs on stock "
                      "coupons through the shared lock; a fault in the shared lock or the long arm stops both"),
            design="new: a long arm through the sputter chamber (or a hand-off in the lock), and the mask for the carrier not turned"),
        "C, vacuum link (PR 114)": dict(
            parts=opt["cost_usd"]["air_free"], minutes=link["minutes"], runs=pace(link["minutes"]), robot_moves=2, docks=2,
            iron="yes", iron_short="yes",
            moisture_soot="the sputter chamber sees only its own lock, as in A; the link stays under vacuum and forests never enter it",
            h2_c2h4="two gates and a turbo-pumped chamber apart, with the same interlock on each gate",
            room_reach="not drawn: the modules stand side by side with the link between them; both docks stay",
            one_down="each module keeps its own lock; if the link fails, the robot carries coupons through air as in A",
            design="priced in PR 114, not drawn"),
    }
    for k, o in opts.items():
        o["request"] = [round(request_a[0] + o["parts"][0], 2), round(request_a[1] + o["parts"][1], 2)]
        o["over_line_high"] = round(over_a + o["parts"][1], 2)
    b = opts["B, one shared load lock"]
    b["request_two_arms"] = [round(request_a[0] + d_b2[0], 2), round(request_a[1] + d_b2[1], 2)]
    b["over_line_high_two_arms"] = round(over_a + d_b2[1], 2)

    data = dict(base_request=request_a, over_line_high_a=over_a, dry_loading_minutes=dry_min, base_runs=base_runs,
                b_removed=removed, b_added=added, b_two_arms_removed=removed2, b_two_arms_added=added2,
                b_parts_delta=d_b1, b_parts_delta_two_arms=d_b2, options=opts,
                assumptions=dict(pump_min=PUMP, swap_min=SWAP, backfill_min=BACKFILL, batch_of_one_min=BATCH1,
                                 note="request moves 1:1 with parts (equipment carries no indirect cost)"))
    (OUT / "load_lock_options.json").write_text(json.dumps(data, indent=1) + "\n")
    write_md(data)
    plot(data)
    print(f"B parts {d_b1[0]:+,.0f} to {d_b1[1]:+,.0f} (two arms {d_b2[0]:+,.0f} to {d_b2[1]:+,.0f}); "
          f"high end over $1.4M: A {over_a:,.0f}, B {b['over_line_high']:,.0f}, C {opts['C, vacuum link (PR 114)']['over_line_high']:,.0f}")


def money(v):
    s = f"${abs(v):,.0f}"
    return ("-" + s) if v < 0 else s


def rng(a):
    return f"{money(a[0])} to {money(a[1])}" if abs(a[0] - a[1]) > 0.5 else money(a[0])


def nrng(a):
    lo, hi = f"{a[0]:.0f}", f"{a[1]:.0f}"
    return lo if lo == hi else f"{lo} to {hi}"


def write_md(d):
    o = d["options"]
    L = ["# Load locks between the sputter module and the tube: A, B and C", "",
         "Generated by [`load_lock_options.py`](../load_lock_options.py). Concept level: priced parts and a block layout, no CAD. "
         "Agent-proposed estimates; nothing measured or quoted. Parts are changes against A (the base request, "
         f"{rng(d['base_request'])}). The request moves dollar for dollar with parts, because equipment carries no indirect cost.", "",
         "| | Parts against A | Request | High end over $1.4M | Runs a day, fast tube (slow tube) | Robot moves a run (docks) | Iron metallic in the tube |",
         "|---|---|---|---|---|---|---|"]
    for k, v in o.items():
        r = v["runs"]
        L.append(f"| **{k}** | {rng(v['parts'])} | {rng(v['request'])} | {money(v['over_line_high'])} | "
                 f"{nrng(r['fast'])} ({nrng(r['slow'])}) | {v['robot_moves']} ({v['docks']}) | {v['iron_short']} |")
    b = o["B, one shared load lock"]
    L += ["", f"B's parts assume one long arm moves the coupon through both chambers. If no arm has the stroke, B keeps the "
          f"sputter arm and adds a hand-off in the lock: {rng(b['parts_two_arms'])} against A, {money(b['over_line_high_two_arms'])} over at the high end. "
          f"B's runs assume the next coupon is sputtered during the current growth and waits in the sputter chamber; if sputtering "
          f"waits in line instead, B makes {nrng(b['runs_if_sputtering_waits']['fast'])} runs a day. "
          f"With the slow load lock (12 min to transfer pressure), B makes {nrng(b['runs_slow_lock']['fast'])}.", "",
          "| | Room water and soot kept from the sputter chamber | Hydrogen and ethylene kept from it | Room and reach | If one module is down |",
          "|---|---|---|---|---|"]
    for k, v in o.items():
        L.append(f"| **{k}** | {v['moisture_soot']} | {v['h2_c2h4']} | {v['room_reach']} | {v['one_down']} |")
    L += ["", "## B's parts against A", "", "| Change | Item | Low | High | Basis |", "|---|---|---|---|---|"]
    for l in d["b_removed"]:
        L.append(f"| out | {l['id']} {l['item']} ({l['why']}) | {money(-l['low'])} | {money(-l['high'])} | {l['basis']} |")
    for l in d["b_added"]:
        L.append(f"| in | {l['item']} | {money(l['low'])} | {money(l['high'])} | {l['basis']} |")
    L.append(f"| | **Net, one long arm** | **{money(d['b_parts_delta'][0])}** | **{money(d['b_parts_delta'][1])}** | |")
    L.append(f"| | Net, two arms and a hand-off in the lock | {money(d['b_parts_delta_two_arms'][0])} | {money(d['b_parts_delta_two_arms'][1])} | |")
    a = d["assumptions"]
    L += ["", f"Minutes a run against A: B adds one pump-down to transfer pressure ({a['pump_min']['fast']:g} min fast, "
          f"{a['pump_min']['slow']:g} slow), the swap in the sputter chamber ({a['swap_min'][0]:g} to {a['swap_min'][1]:g} min) and the argon refill "
          f"({a['backfill_min'][0]:g} to {a['backfill_min'][1]:g} min), and no longer needs dry loading's extra purge "
          f"({d['dry_loading_minutes'][0]:.1f} to {d['dry_loading_minutes'][1]:.1f} min). The sealed carrier and the link's minutes are "
          "argon_transfer.py's and options.py's.", ""]
    (OUT / "load_lock_options.md").write_text("\n".join(L) + "\n")


def plot(d):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, Rectangle

    def esc(t):
        return t.replace("$", r"\$")

    GRAY, ORANGE, BLUE, DARK = "#c9ced6", "#f2b880", "#3a6ea5", "#222222"
    fig, axes = plt.subplots(3, 1, figsize=(11, 9.4))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.83, bottom=0.03, hspace=0.32)
    fig.suptitle("One shared load lock (B) drops a lock, an arm and half the robot's moves,\n"
                 "but brings the tube's gas, soot and forests one gate from the sputter chamber",
                 x=0.02, ha="left", fontsize=14)
    fig.text(0.02, 0.895, "Block layouts in plan view, approximate scale (mm), agent-proposed; only A is drawn in CAD and checked in the lab.",
             fontsize=9.5, color="#555555")

    def box(ax, x, y, w, h, label, color=GRAY, fs=9, va="center"):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor=DARK, lw=0.8))
        ax.text(x + w / 2, y + h / 2 if va == "center" else y + h + 40, label, ha="center", va=va, fontsize=fs)

    def gate(ax, x, y, h=220, label=None):
        ax.add_patch(Rectangle((x - 20, y - h / 2), 40, h, facecolor=DARK, edgecolor=DARK))
        if label:
            ax.text(x, y - h / 2 - 60, label, ha="center", va="top", fontsize=8)

    def robot(ax, x, y, n, text):
        ax.add_patch(FancyArrowPatch((x, y - 520), (x, y - 140), arrowstyle="<|-|>", mutation_scale=12, color=BLUE, lw=1.4))
        ax.text(x, y - 560, f"robot:\n{text}", ha="center", va="top", fontsize=8.5, color=BLUE)

    def tube(ax, x0):
        box(ax, x0, -150, 2300, 300, "tube and two furnaces (option C)")
        box(ax, x0 + 2300, -60, 300, 120, "", GRAY)
        return x0 + 2600

    o = d["options"]
    # A: tube, its lock and door; the sputter module apart with its own lock
    ax = axes[0]
    xe = tube(ax, 0)
    gate(ax, xe + 20, 0)
    box(ax, xe + 40, -150, 300, 300, "tube's\nlock", fs=8)
    gate(ax, xe + 190, -170, label=None)
    box(ax, xe + 340, -40, 900, 80, "x arm", fs=8)
    robot(ax, xe + 190, -170, 2, "coated in, forest out")
    sx = xe + 1500                       # the sputter module apart: its arm pushes the sled through its own lock
    box(ax, sx, -40, 600, 80, "arm", ORANGE, fs=8)
    box(ax, sx + 600, -150, 320, 300, "own\nlock", ORANGE, fs=8)
    gate(ax, sx + 940, 0)
    box(ax, sx + 960, -470, 700, 940, "sputter cross\n(gun on top)", ORANGE, fs=8)
    robot(ax, sx + 760, -170, 2, "bare in, coated out")
    a = o["A, dry loading (base)"]
    ax.set_title(esc(f"A, as drawn: two locks; the robot carries the coupon through room air; "
                 f"high end {money(a['over_line_high'])} over $1.4M; {nrng(a['runs']['fast'])} runs a day",
                 ), loc="left", fontsize=10.5)
    # B: the sputter cross in line between the tube's lock and a longer x arm
    ax = axes[1]
    xe = tube(ax, 0)
    gate(ax, xe + 20, 0)
    box(ax, xe + 40, -150, 300, 300, "shared\nlock", fs=8)
    gate(ax, xe + 190, -170)
    robot(ax, xe + 190, -170, 2, "bare in, forest out")
    gate(ax, xe + 360, 0)
    box(ax, xe + 380, -470, 700, 940, "sputter cross\n(gun on top)", ORANGE, fs=8)
    box(ax, xe + 1080, -40, 1400, 80, "", fs=8)
    ax.text(xe + 1110, -90, "x arm, about 1.4 m of stroke,\nmoves the sled through both", ha="left", va="top", fontsize=8)
    b = o["B, one shared load lock"]
    ax.set_title(esc(f"B, one shared lock: parts {rng(b['parts'])} against A; high end {money(b['over_line_high'])} over; "
                 f"{nrng(b['runs']['fast'])} runs a day; iron stays metallic",
                 ), loc="left", fontsize=10.5)
    # C: both locks kept, a turbo-pumped link chamber between
    ax = axes[2]
    xe = tube(ax, 0)
    gate(ax, xe + 20, 0)
    box(ax, xe + 40, -150, 300, 300, "tube's\nlock", fs=8)
    gate(ax, xe + 190, -170)
    robot(ax, xe + 190, -170, 1, "forest out")
    gate(ax, xe + 360, 0)
    box(ax, xe + 380, -150, 300, 300, "link,\nturbo,\narm", "#e6d3f0", fs=7.5)
    gate(ax, xe + 700, 0)
    box(ax, xe + 720, -470, 700, 940, "sputter cross\n(gun on top)", ORANGE, fs=8)
    gate(ax, xe + 1440, 0)
    box(ax, xe + 1460, -150, 320, 300, "own\nlock", ORANGE, fs=8)
    box(ax, xe + 1780, -40, 600, 80, "arm", ORANGE, fs=8)
    robot(ax, xe + 1620, -170, 1, "bare in")
    c = o["C, vacuum link (PR 114)"]
    ax.set_title(esc(f"C, the vacuum link: parts {rng(c['parts'])}; high end {money(c['over_line_high'])} over; "
                 f"{nrng(c['runs']['fast'])} runs a day; iron stays metallic",
                 ), loc="left", fontsize=10.5)
    for ax in axes:
        ax.set_xlim(-100, 6000)
        ax.set_ylim(-1000, 600)
        ax.set_aspect("equal")
        ax.axis("off")
    fig.savefig(OUT / "load_lock_options.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    main()
