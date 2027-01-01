#!/usr/bin/env python3
"""The bench balance the robot loads: what the samples need, and a semi-micro balance against a microbalance.

Sterling's follow-up on issue 119 (2026-12-31): the robot's path, the control simulator and bench S1 all have a
balance (weigh, grow, weigh, for density), but bom/bom.csv had no line to buy one; C20 is the hang-down head for the
cold-wall cell, at quantity 0. This answers:

  1. How much forest is on one carrier, for the patterned samples Sterling named and a plain twin?
  2. What error does each balance class give on that mass (two weighings, before and after growth)?
  3. Which class, and what else the robot-loaded weighing needs (doors, interface, vibration, static, buoyancy, reach)?

    python bench_balance.py [--out out]

Writes out/bench_balance.md and out/bench_balance.json. Hand estimates; prices are the sourced ones in BALANCES (each
with its page and date) or say they are estimates. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The carrier and its pieces (design/substrate/sputter-module/cad/model.py, DEC-201)
QUARTZ, SILICON = 2.20, 2.329                      # g/cm3, fused quartz and silicon
CARRIER_MM = (44.0, 32.0, 1.6)                     # growth carrier
POCKET_MM = (15.6, 15.6, 0.3)                      # its pocket
VNOTCH_MM2, N_VNOTCH = 9.0, 2                      # 90 deg V-notch 3 mm deep: 9 mm2 of section each, through 1.6 mm
PIECE_MM = (7.0, 15.0, 0.525)                      # sample and twin pieces (525 um wafers)
WINDOW_CM2 = 0.6 * 1.3                             # one 6 x 13 mm mask opening (uniformity.py)
AIR = 1.2e-3                                       # g/cm3 at about 20 C and BYU's altitude it is nearer 1.0e-3
STEEL = 8.0                                        # g/cm3, the calibration weights' density

# Samples Sterling named (quick estimates before infiltration, to be checked here)
SAMPLES = [
    # name, height um, density g/cm3, wall um, opening um, geometry
    ("chromatography lines, 50 um tall", 50.0, 0.03, 4.0, 5.0, "lines"),
    ("chromatography as a square grid, 50 um tall", 50.0, 0.03, 4.0, 5.0, "grid"),
    ("collimator grid, 500 um tall", 500.0, 0.03, 4.0, 25.0, "grid"),
    ("plain twin, 50 um tall", 50.0, 0.03, None, None, "blanket"),
    ("plain twin, 500 um tall", 500.0, 0.03, None, None, "blanket"),
]
TWIN_SIGMA_MG = 0.02          # the digital twin's weighing noise, 1 sigma (twin/calibration_report.py)


def fill(wall, opening, geometry):
    if geometry == "blanket":
        return 1.0
    pitch = wall + opening
    return wall / pitch if geometry == "lines" else 1.0 - (opening / pitch) ** 2


def carrier_mass_g():
    l, w, t = CARRIER_MM
    v = l * w * t - POCKET_MM[0] * POCKET_MM[1] * POCKET_MM[2] - N_VNOTCH * VNOTCH_MM2 * t
    vp = 2 * PIECE_MM[0] * PIECE_MM[1] * PIECE_MM[2]
    return dict(carrier_g=QUARTZ * v / 1000, pieces_g=SILICON * vp / 1000, volume_cm3=(v + vp) / 1000)


# Candidates with motorized draft-shield doors, read 2026-12-31 (a sub-agent's search; the four prices re-read on the pages).
# sigma: repeatability (1 sigma, one weighing) at 5 % load, the carrier's 5.0 g: (typical, the maker's limit).
GOVSCI, MT_SHEETS = "Government Scientific Source", "Mettler Toledo XPR spec sheets"
BALANCES = [
    dict(name="Ohaus Explorer Plus EXP225/AD (C74)", cls="semi-micro", model="Ohaus Explorer Plus EXP225/AD (31059172)",
         readability="0.01 mg", sigma=(0.010, 0.010), capacity="220 g", chamber="not published",
         doors="motorized; serial door command not confirmed", interface="Ethernet, RS-232, USB", price=11891.50,
         source_name="ScalesPlus", url="https://www.scalesplus.com/ohaus-explorer-plus-exp225-ad-semi-microbalance"),
    dict(name="Mettler Toledo XPR225DR (C73)", cls="semi-micro", model="Mettler Toledo XPR225DR (30594483)",
         readability="0.01 mg", sigma=(0.007, 0.015), capacity="220 g", chamber="160 x 137 x 235 mm, pan 78 x 73 mm",
         doors="motorized; MT-SICS WS opens and closes them", interface="LAN, USB", price=27050.00,
         source_name=GOVSCI, url="https://www.govsci.com/product-detail/Mettler--Toledo/30594483/EA/"),
    dict(name="Mettler Toledo XPR106DUH (C72, proposed)", cls="semi-micro, high resolution",
         model="Mettler Toledo XPR106DUH (30532226)", readability="0.002 mg", sigma=(0.003, 0.005), capacity="41 g fine, 120 g",
         chamber="160 x 137 x 159 mm, pan 64 x 56 mm", doors="motorized; MT-SICS WS", interface="LAN, USB", price=36350.00,
         source_name=GOVSCI, url="https://www.govsci.com/product-detail/Mettler--Toledo/30532226/EA/"),
    dict(name="Mettler Toledo XPR36 (C75)", cls="microbalance", model="Mettler Toledo XPR36 (30594493)",
         readability="0.001 mg", sigma=(0.0007, 0.0015), capacity="32 g", chamber="83 x 83 x 115 mm, pan 40 x 40 mm",
         doors="motorized; MT-SICS WS", interface="LAN, USB", price=55100.00,
         source_name=GOVSCI, url="https://www.govsci.com/product-detail/Mettler--Toledo/30594493/EA/"),
]
RULED_OUT = ("A&D BM-20, BM-22 and BM-252 (manual doors); Sartorius MCA6.6S and Mettler XPR10 (27 to 30 mm pans in small "
             "round shields, and the MCA6.6S's 6.1 g leaves about 1 g spare); Sartorius's motorized MCA36S (no public price) "
             "and Cubis II semi-micro (no published door command); Shimadzu AP225WD-AD (0.05 mg repeatability)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "out"))
    out = Path(ap.parse_args().out)
    out.mkdir(exist_ok=True)
    cm = carrier_mass_g()
    samples = []
    for name, h, rho, wall, op, geo in SAMPLES:
        f = fill(wall, op, geo)
        m_mg = WINDOW_CM2 * h * 1e-4 * f * rho * 1000
        samples.append(dict(name=name, height_um=h, density=rho, fill=round(f, 3), mass_mg=round(m_mg, 4)))
    # error of a mass found as the difference of two weighings, against each sample
    classes = [("the digital twin's assumption (on the difference)", (TWIN_SIGMA_MG / math.sqrt(2),) * 2)]
    for b in BALANCES:
        classes.append((b["name"], b["sigma"]))
    table = []
    for cname, (s_typ, s_lim) in classes:
        sd = [math.sqrt(2) * s_typ, math.sqrt(2) * s_lim]
        table.append(dict(balance=cname, sigma_diff_mg=[round(v, 4) for v in sd],
                          pct={x["name"]: [round(100 * v / x["mass_mg"], 1) for v in sd] for x in samples}))
    # buoyancy: the carrier's apparent mass moves with the air's density between the two weighings
    buoy_mg = cm["volume_cm3"] * AIR * 1000 * (1 - QUARTZ / STEEL)      # apparent loss relative to steel weights
    buoy = {f"{p:g} % change in air density": round(buoy_mg * p / 100, 4) for p in (0.1, 0.3, 1.0)}
    data = dict(carrier=cm, window_cm2=WINDOW_CM2, samples=samples, errors=table, buoyancy_mg=round(buoy_mg, 3),
                buoyancy_shift_mg=buoy, balances=BALANCES)
    (out / "bench_balance.json").write_text(json.dumps(data, indent=1) + "\n")
    write_md(out, data)
    print("; ".join(f"{t['balance'][:28]}: {t['pct'][samples[0]['name']]} % on 0.05 mg" for t in table))


def pct(x):
    return f"{x:.0f} %" if x >= 10 else f"{x:.1f} %"


def write_md(out, d):
    cm, S = d["carrier"], d["samples"]
    L = ["# The bench balance the robot loads", "",
         "Generated by [`bench_balance.py`](../bench_balance.py). Hand estimates; balance specifications and prices come from the "
         "pages cited in the last table, read on the date given. Sterling's follow-up on issue 119 (2026-12-31).", "",
         "## 1. What one carrier carries", "",
         f"- **The carrier weighs {cm['carrier_g']:.2f} g** (44 x 32 x 1.6 mm fused quartz less its pocket and V-notches), "
         f"**{cm['carrier_g'] + cm['pieces_g']:.2f} g with its two pieces** ({cm['pieces_g']:.2f} g of silicon). That settles the two "
         "figures in the records: `docs/interfaces.md`'s \"about 5 g\" is right for today's carrier; `sizing.md` S7's 3.6 g was an "
         "earlier, smaller one.",
         f"- **Forest on one 6 x 13 mm window** ({d['window_cm2']:.2f} cm2), at 0.03 g/cm3, before infiltration:", "",
         "| Sample | Height | Filled share | Forest mass |", "|---|---|---|---|"]
    for x in S:
        L.append(f"| {x['name']} | {x['height_um']:g} um | {x['fill']:.3f} | {x['mass_mg']:.3f} mg |")
    L += ["", "Sterling's estimates check out: about 0.05 mg for the chromatography lines (0.08 mg if the pattern is a square grid "
          "rather than lines) and about 0.3 mg for the collimator grid. Infiltration later adds 50 to 155 mg "
          "(`docs/interfaces.md`), which any of these balances resolves.", "",
          "**The twin is weighed with the sample.** A carrier holds the patterned sample and its plain twin, and both grow. At 50 um "
          f"the twin carries {S[3]['mass_mg']:.2f} mg against the chromatography window's {S[0]['mass_mg']:.2f} mg, so weighing "
          "the carrier gives the sum, and the sample's share depends on the twin's density, which is not known either. "
          "A patterned sample's density needs density runs with the twin left out, or the two pieces weighed apart "
          "(a second set of fingers or a piece lifter, not drawn). That is a question for Rob.", "",
          "## 2. The error on a forest's mass", "",
          "The mass is the difference of two weighings (before and after growth), so its error is the balance's repeatability "
          "times the square root of 2. Error as a share of each sample's mass:", "",
          "| Balance | Error on the difference (1 sigma) | " + " | ".join(x["name"] for x in S) + " |",
          "|---|---|" + "---|" * len(S)]
    for t in d["errors"]:
        a, b2 = t["sigma_diff_mg"]
        sd = f"{a:.4f} mg" if a == b2 else f"{a:.4f} ({b2:.4f}) mg"
        cells = []
        for x in S:
            u, v = t["pct"][x["name"]]
            cells.append(pct(u) if u == v else f"{pct(u)} ({pct(v)})")
        L.append(f"| {t['balance']} | {sd} | " + " | ".join(cells) + " |")
    L += ["", "Typical repeatability first, the maker's limit in brackets. Below 10 % on the 0.05 mg window needs a "
          "repeatability of about 0.0037 mg (1 sigma) or better: REQ-424 asks for 0.0035 mg."]
    b = d["buoyancy_shift_mg"]
    L += ["", f"**Air buoyancy** holds the carrier up by about {d['buoyancy_mg']:.1f} mg more than steel calibration weights of the same "
          f"mass. A 0.3 % change in air density between the two weighings (1 C, or 3 hPa) moves the reading by "
          f"{b['0.3 % change in air density']:.3f} mg, which a microbalance sees. Weighing a reference carrier (a spare blank) "
          "next to each sample cancels it, and the balance's drift with it, for about a minute more a weighing.", ""]
    L += ["## 3. The candidates (motorized draft-shield doors only)", "",
          "| Class | Maker and model | Readability | Repeatability, typical (limit) | Capacity | Chamber and pan | Doors | Interface | Price | Source, read 2026-12-31 |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for bb in d["balances"]:
        L.append(f"| {bb['cls']} | {bb['model']} | {bb['readability']} | {bb['sigma'][0]:g} ({bb['sigma'][1]:g}) mg | "
                 f"{bb['capacity']} | {bb['chamber']} | {bb['doors']} | {bb['interface']} | ${bb['price']:,.2f} | "
                 f"[{bb['source_name']}]({bb['url']}) |")
    L += ["", f"Ruled out: {RULED_OUT}. Specifications: Mettler Toledo's XPR spec sheets and its MT-SICS reference manual for XPR "
          "and XSR (command WS opens and closes the doors), Ohaus's product page; a sub-agent read them, and the four prices were "
          "read again on the pages above. The chambers are inside sizes: no maker publishes the door openings.", "",
          "## 4. The choice, and what else weighing by robot needs", "",
          "- **Proposed: the XPR106DUH (C72), $36,350.** It is the cheapest balance found with motorized doors on a documented "
          "command whose typical repeatability meets REQ-424 (about 8 % on a 0.05 mg window, 14 % at the maker's limit, 1.4 % on "
          "0.3 mg). The 1 ug class gives 2 %, but its motorized models cost $55,100 or more and their 83 mm chambers do not take "
          "the robot's hand or the 44 mm carrier (C75). The 0.01 mg class costs $11,892 to $27,050 and gives 19 to 27 % on the "
          "smallest windows (C73, C74). If BYU already has a suitable balance, use it: that is a question for Rob.",
          "- **Doors and interface:** MT-SICS over the LAN opens and closes the doors (WS), zeros, and returns stable readings; "
          "`control/`'s `Balance` interface reads mass only, so it needs door and zero commands (a follow-up).",
          "- **Vibration:** weigh only after the robot's hand has left the chamber and the arm is still; a granite slab on "
          "isolators goes under the balance on bench S1 (C77).",
          "- **Static:** the quartz carrier is an insulator and the fingers charge it, so an ionizer at the door (C76), a grounded "
          "nest, and room humidity of 40 % or more.",
          "- **Buoyancy and drift:** weigh one of the ten G30 carriers as a reference next to each sample, and log the room's "
          "pressure, temperature and humidity.",
          "- **Robot reach** ([`balance_reach.md`](balance_reach.md)): through the top door, with ping A's hand and wrist camera, "
          "the hand goes 90 mm into the 160 x 137 mm chamber. With the carrier centered on the pan the camera's bracket meets the "
          "wall; with the nest (C78) holding the carrier 16 mm off center, away from the camera, the hand clears the chamber by "
          "16 mm (6 mm if a 10 mm frame narrows the opening). Mettler publishes neither the door openings nor the pan's height, "
          "so its dimensioned drawing should confirm this before the nest is made. The nest also gives the blades room below "
          "the carrier.",
          "- **The twin:** weighing the carrier gives the sample's and the twin's forests together (section 1).", ""]
    (out / "bench_balance.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
