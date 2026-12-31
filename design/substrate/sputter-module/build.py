#!/usr/bin/env python3
"""Sputter module (draft): parts list, time per coupon, pace against the hot-wall tube, and geometry.

Agent-proposed. Estimates, not quotes or measurements. Writes bom.csv and out/results.{json,md}.

    python design/substrate/sputter-module/build.py
"""
from __future__ import annotations

import csv
import importlib.util
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import argon_transfer as argon  # noqa: E402
SUB = HERE.parent
OUT = HERE / "out"

# --- parts: lines kept from the e-beam module (design/substrate/bom.csv), scaled lines, and new lines -------------
DROP = {
    "SB02": "no tray over-travel with one carrier; a blank flange closes that arm",
    "SB15": "X-ray shield, no e-beam", "SB16": "e-beam gun", "SB17": "10 kV supply", "SB18": "beam sweep",
    "SB19": "HV feedthroughs", "SB20": "HV cover", "SB21": "replaced by SP06", "SB22": "pocket indexer",
    "SB24": "e-beam liners", "SB25": "e-beam liners", "SB26": "Fe pellets, replaced by SP03",
    "SB27": "Al2O3 charge, alumina is made beforehand", "SB50": "face-down carriers", "SB51": "gun pedestal",
    "SB52": "no flip, coupons stay face up",
}
SCALE = {  # share of the e-beam module's line still needed
    "SB01": (0.5, "one cross, the source cross is gone"),
    "SB03": (2 / 3, "two multiport flanges: process +y and bottom"),
}
ONE = {  # item and spec for a tray of one carrier (README section 2, floor space); price ranges kept until quoted
    "SB32": ("Motorized magnetically coupled linear transfer arm, 457 mm stroke, 2.75 in. CF (UHV Design LPP40)",
             "linear, 457 mm (18 in.) stroke, stepper with gearbox, 2.75 in. CF (CF40); pushes the one-carrier tray"),
    "SB47": ("Load lock body, 6061, with rails and a 6 in. CF stainless flange insert",
             "120 x 110 x 40 mm cavity, 16 mm walls, O-ring lid groove, KF ports, rails for the tray"),
    "SB49": ("Tray, rails and aperture plate",
             "6061 tray for 1 carrier turned 90 degrees, PEEK pads, two stainless rails, 304 aperture plate with a 24 mm opening"),
}
NEW = [  # id, item, spec, unit, vendor, pn, link, low, high, basis, note
    ("SP01", "Magnetron sputter gun, 3 in. target, magnets for iron, axial mount, no shutter (KJLC TORUS Mag Keeper 3)",
     "3 in. target; iron up to 0.100 in. thick; 0.5 to 50 mTorr; 3.35 in. body, 3.53 in. over its pins, fits a 4 in. tube", "EA",
     "Kurt J. Lesker", "TMK3HABNNN", "https://www.lesker.com/newweb/deposition_sources/torus_sputtercathodes_circularmagkeeper.cfm", 3620, 3620,
     "fetched", "List price from the maker's configurator, read 2026-12-31, with a 14 in. stem (same price as 10 in.), which reaches 150 to 250 mm; to be confirmed"),
    ("SP02", "DC sputter supply, 1 kW (KJLC PD500X2)", "0 to 1000 V, 0 to 3 A, listed for 3 in. guns", "EA", "Kurt J. Lesker",
     "PD500X2", "https://www.lesker.com/newweb/process_instruments/dc_powersupply_kjlc_series.cfm", 6570, 6570,
     "fetched", "The 500 W PD500X1 stops at 500 V; the maker ran iron on this gun at 520 to 593 V. Series is stated stable down to 20 W"),
    ("SP03", "Iron targets, 99.95 %, 3 in. diameter, 0.090 in. thick, set of 2", "listed by the maker for this gun", "set of 2",
     "Kurt J. Lesker", "EJTFEXX353A.09", "https://www.lesker.com/newweb/deposition_materials/depositionmaterials_sputtertargets_1.cfm?pgid=fe1",
     270, 270, "fetched", "$135 each, 4 to 5 weeks, read 2026-12-31"),
    ("SP04", "Mass flow controller, Ar, 50 sccm (as GW01)", "0.005 to 50 sccm", "EA", "Alicat Scientific",
     "MC-50SCCM-D kit", "https://store.alicat.com/products/mc-50sccm-d?variant=43584891388089", 2201, 2201,
     "fetched", "Same part as GW01 in the growth BOM, price read 2026-12-16"),
    ("SP05", "Capacitance manometer, 0.1 Torr full scale", "reads 1 to 10 mTorr independent of gas", "EA", "", "", "",
     1000, 2000, "estimate", "Holds the sputter pressure; the PKR 361 covers base pressure"),
    ("SP06", "Water flow switch, 24 VDC (gun cooling interlock)", "trips the DC supply when water stops", "EA",
     "Telemark", "271-0831-3", "https://telemark.com/shop/feedthroughs/water/water-flow-switch/", 550, 550,
     "fetched", "As SB21, price read 2026-12-12; check its set point against the gun's minimum flow, which the maker's page does not give"),
    ("SP07", "Gun mount: 10 to 6 in. CF reducer (RF1000X600), 6 in. CF nipple (FN-0600), flange with quick coupler, gaskets",
     "gun sits in the nipple above the top port; the stem slides to set 150 to 250 mm", "set", "Kurt J. Lesker", "", "", 1350, 1950, "estimate",
     "Reducer $586 and nipple $396 are list prices; the flange with coupler and the gaskets are a guess"),
    ("SP08", "Argon line: regulator, tubing, filter, shut-off valve", "UHP Ar, 1/4 in. tube", "lot", "", "", "",
     500, 1200, "estimate", "Shares the growth module's argon cylinder if the plan allows"),
    ("SP09", "Shutter paddle and chimney shield", "50 mm disk 40 mm above the coupon, 304, on SB23's 90 degree drive", "EA", "", "", "", 300, 600,
     "estimate", "Shop-made"),
    ("SP10", "Border masks for face-up coupons, set of 24", "0.1 mm sheet on a stiff ring; two 6 x 13 mm openings with a 2 mm strip over the twins' gap, or one 13 mm window",
     "set", "", "", "", 500, 1200, "estimate", "Shop-made; keeps iron off the carrier and coupon edge"),
    ("SP11", "Pre-patterned alumina wafers, 100 mm, set of 10, with photomasks",
     "native oxide only, 50 nm sputtered Al2O3, blanket or lithographic pattern, 21 coupons of 15 mm a wafer", "set of 10", "", "", "",
     1000, 4000, "estimate", "Made by people in the BYU cleanroom; rates not public, so this is a guess"),
    ("SP12", "Two custom 10 in. CF end flanges, each with a tilted 2.75 in. CF port", "beam 70 degrees from normal", "set of 2",
     "", "", "", 4000, 8000, "estimate", "In-chamber ellipsometry (REQ-205). The head itself is MTR1 in metrology/bom.csv, "
     "a Film Sense FS-8, moved here from the at-line station"),
    ("SP13", "Low-strain windows and head adapters, set of 2", "2.75 in. CF, low birefringence", "set of 2", "", "", "",
     1000, 3000, "estimate", "In-chamber ellipsometry (REQ-205)"),
    ("SP14", "Window shields or shutters", "keep iron off the windows", "set of 2", "", "", "", 500, 1500, "estimate",
     "In-chamber ellipsometry (REQ-205)"),
    ("SP15", "Slotted aperture plate, and turbo moved to the bottom port", "clears the ellipsometer beam", "EA", "", "", "",
     500, 1500, "estimate", "In-chamber ellipsometry (REQ-205)"),
    ("SP16", "Power cable, HN to N, 3 ft (KJLC EJCBL3HN)", "supply to gun", "EA", "Kurt J. Lesker", "EJCBL3HN", "https://www.lesker.com/newweb/deposition_sources/torus_sputtercathodes_circularmagkeeper.cfm", 284, 284,
     "fetched", "Read 2026-12-31; confirm the length"),
]

# --- time ---------------------------------------------------------------------------------------------------------
# Rate anchor: the maker's chart for this gun gives SiO2 0.36 A/s at 200 W, 6 in. away, 3 mTorr, and its rate table puts iron at
# 0.57 and SiO2 at 0.21 of aluminum (lesker.com, read 2026-12-31). Scaled with power and 1/distance^2 (an estimate).
THROW_MM = 200.0
RATE_200W = 0.36 * 0.57 / 0.21 * (152.4 / THROW_MM) ** 2      # A/s at the coupon
FILMS = {"1 nm Fe at 40 W": (10.0, 40.0), "4 nm Fe at 100 W": (40.0, 100.0), "8 nm Fe at 200 W": (80.0, 200.0)}   # angstrom, W
STEP_S = 15.0 + 20.0                                  # tray step and settle (throughput.py), plus ellipsometer alignment and reads
ROBOT_MIN = 2.0                                       # load and unload a carrier, as throughput.py; no flip
ROUGH, TRAY, ARGON, PRESPUTTER, VENT = 3.0, 2.0, 1.0, 3.0, 2.0   # min; argon and pre-sputter are assumptions
PUMP = {"fast load lock": 3.0, "slow load lock": 12.0}   # 12 is the e-beam module's assumption


def batch(n_coupons, film, pump):
    ang, watts = FILMS[film]
    n = n_coupons                                     # no witness: the iron is read on the plain twin (README section 4)
    dep = ang / (RATE_200W * watts / 200) / 60
    fixed = ROUGH + PUMP[pump] + TRAY + ARGON + PRESPUTTER + VENT
    return dict(dep_min=dep, fixed=fixed, per_carrier=dep + STEP_S / 60,
                total=fixed + n * (dep + STEP_S / 60 + ROBOT_MIN))


def load_schedule():
    s = importlib.util.spec_from_file_location("sched", SUB / "catalyst-module/schedule/schedule.py")
    m = importlib.util.module_from_spec(s)
    sys.modules["sched"] = m
    s.loader.exec_module(m)
    return m


def main():
    OUT.mkdir(exist_ok=True)
    src = list(csv.DictReader(open(SUB / "bom.csv")))
    cols = list(src[0])
    rows, eb = [], [0.0, 0.0]
    for r in src:
        lo, hi = float(r["unit_low_usd"]), float(r["unit_high_usd"])
        eb[0] += lo
        eb[1] += hi
        if r["id"] in DROP:
            continue
        k, why = SCALE.get(r["id"], (1.0, ""))
        q = dict(r, unit_low_usd=f"{lo * k:.2f}", unit_high_usd=f"{hi * k:.2f}",
                 notes=(f"Sputter module draft: {why}. " if why else "") + "Kept from the e-beam module's "
                 f"{r['id']}. " + r["notes"])
        if why:
            q["item"] = r["item"].split(", set of")[0] + (" (one)" if r["id"] == "SB01" else ", set of 2")
            q["unit"] = "EA" if r["id"] == "SB01" else "set of 2"
        if r["id"] in ONE:
            q["item"], q["spec"] = ONE[r["id"]]
            q["notes"] = "Sputter module draft: made smaller, for one carrier; price kept from the larger part. " + q["notes"]
            if r["id"] == "SB32":
                q["vendor_pn"] = "LPP40 (457 mm stroke, stepper; per quote)"
        q["qty"] = "1"
        rows.append(q)
    for i, item, spec, unit, ven, pn, link, lo, hi, basis, note in NEW:
        q = {c: "" for c in cols}
        q.update(id=i, subsystem="substrate: sputter source", item=item, spec=spec, qty="1", unit=unit, vendor=ven,
                 vendor_pn=pn, link=link, unit_low_usd=f"{lo:.2f}", unit_high_usd=f"{hi:.2f}", price_basis=basis,
                 price_date="2026-12-30", status="candidate" if basis == "fetched" else "to-source",
                 traces_to="REQ-201; REQ-203", notes="Sputter module draft. " + note)
        if i == "SP04":
            q["price_date"] = "2026-12-16"
        if i == "SP06":
            q["price_date"] = "2026-12-12"
        if i == "SP11":
            q["subsystem"] = "substrate: coupons"
        rows.append(q)
    with open(HERE / "bom.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    tot = [sum(float(r[c]) for r in rows) for c in ("unit_low_usd", "unit_high_usd")]
    saves = [eb[0] - tot[0], eb[1] - tot[1]]
    arr = json.load(open(SUB / "catalyst-module/out/arrangements.json"))["options"]["0"]["request_with_option_c"]
    # arrangements.py starts from the science case, which adds C20 (a hang-down balance for the cold-wall cell only)
    c20 = next(r for r in csv.DictReader(open(HERE.parents[2] / "bom/bom.csv")) if r["id"] == "C20")
    dry = [sum(x[i] for x in argon.MOIST) for i in (1, 2)]
    dry_min = argon.extra_minutes()
    req = [arr[i] + tot[i] + dry[i] - float(c20[c]) for i, c in enumerate(("unit_low_usd", "unit_high_usd"))]
    with open(HERE / "dry-loading-bom.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["id", "item", "low_usd", "high_usd", "price_basis"])
        w.writerows([f"DL{i}", *x, "estimate"] for i, x in enumerate(argon.MOIST, 1))

    m = load_schedule()
    # dry loading lengthens every tube run: shorter extra with the fast argon refill, longer with the slow one
    tube = {k: round(v + dict(fast=dry_min[0], slow=dry_min[1])[k], 1) for k, v in m.T_RUN.items()}
    times = []
    for film in FILMS:
        for pump in PUMP:
            for n in (1, 2, 7):
                b = batch(n, film, pump)
                times.append(dict(film=film, pump=pump, coupons=n, **b, per_coupon=b["total"] / n))
    m.ROBOT_PER_CARRIER = ROBOT_MIN
    m.WITNESSES = 0                                   # the iron is read on the plain twin
    sims = []
    for speed, t in tube.items():
        sims.append(dict(speed=speed, case="cleanroom stock", film="", pump="", coupons=None,
                         **agg([m.simulate(t, None, 0.0, 14.0, s) for s in range(20)])))
        for film in FILMS:
            for pump in PUMP:
                b = batch(2, film, pump)
                m.EVAP_FIXED, m.EVAP_PER_CARRIER = b["fixed"], b["per_carrier"]
                for n in (1, 2):
                    sims.append(dict(speed=speed, case="sputter", film=film, pump=pump, coupons=n,
                                     **agg([m.simulate(t, n, 15.0, 14.0, s) for s in range(20)])))

    vol = math.pi * 3.81 ** 2 * 0.2                   # cm3 per cm of thickness: 3 in. target, 20 % used (assumption)
    # runs on one target, one coupon a batch: pre-sputtering wears the target as deposition does, at the same power
    per_nm = math.pi * (THROW_MM / 10) ** 2 * 1e-7    # cm3 of iron sputtered per nm on the coupon (cosine source)
    runs = {}
    for film, (ang, watts) in FILMS.items():
        dep = ang / (RATE_200W * watts / 200) / 60
        for mm in (2.29,):
            for pre in (PRESPUTTER, 0.5):
                runs[f"{film}, {mm:g} mm target, {pre:g} min pre-sputter"] = vol * mm / 10 / (ang / 10 * (1 + pre / dep) * per_nm)
    ar_sccm = 2e-3 * 260 / 760 * 1000 * 60            # 2 mTorr at the turbo's 260 l/s
    corner = math.hypot(6.5, 6.5)
    falloff = 1 - (1 + (corner / THROW_MM) ** 2) ** -2
    shape = lambda r: (1 + (r / THROW_MM) ** 2) ** -2   # noqa: E731  same source model, coupon center off the gun's axis
    spread = {}
    for off in (0.0, 3.0, 5.0):
        v = [shape(math.hypot(x + off, y)) for x in (-6.5, 0, 6.5) for y in (-6.5, 0, 6.5)]
        spread[f"{off:g}"] = 100 * (max(v) - min(v)) / max(v)
    late = {k: RATE_200W * w / 200 / 10 for k, (_, w) in FILMS.items()}
    geo = dict(spread_pct_by_offset_mm=spread, nm_per_s_of_shutter_delay=late, rate_A_s_20W=RATE_200W * 0.1, s_for_0p3nm_at_20W=3 / (RATE_200W * 0.1), runs_per_target=runs, argon_sccm_upper=ar_sccm,
               corner_falloff_pct=100 * falloff, mask_blur_um_at_0p1mm_gap=0.1 * 52 / THROW_MM * 1000)
    res = dict(tube_min=tube, dry_loading_usd=dry, dry_loading_min=dry_min, c20_left_out_usd=[float(c20["unit_low_usd"]), float(c20["unit_high_usd"])],
               ebeam_usd=eb, sputter_usd=tot, saving_usd=saves, request_with_hot_wall=req,
               over_line_high=req[1] - 1.4e6, times=times, schedule=sims, geometry=geo)
    (OUT / "results.json").write_text(json.dumps(res, indent=1) + "\n")
    L = ["# Sputter module: numbers", "", "Generated by `build.py`. Estimates and simulation, nothing measured.", "",
         f"Parts ${tot[0]:,.0f} to ${tot[1]:,.0f}, against ${eb[0]:,.0f} to ${eb[1]:,.0f} for the e-beam module "
         f"(${saves[0]:,.0f} to ${saves[1]:,.0f} less). Request with the hot-wall tube, dry loading "
         f"(${dry[0]:,.0f} to ${dry[1]:,.0f}) and no in-situ balance (C20) ${req[0]:,.0f} to "
         f"${req[1]:,.0f} (${req[1] - 1.4e6:,.0f} over $1.4M at the high end; placeholder personnel rates).", "",
         "## Batch time (a coupon is one carrier: a patterned sample and its plain twin, or one blanket square)", "",
         "| Film | Load lock | Coupons | Iron per coupon (min) | Batch, door to door (min) | Per coupon (min) |",
         "|---|---|---|---|---|---|"]
    L += [f"| {t['film']} | {t['pump']} | {t['coupons']} | {t['dep_min']:.1f} | {t['total']:.1f} | "
          f"{t['per_coupon']:.1f} |" for t in times]
    L += ["", "## One robot serving the hot-wall tube and the sputter module (SIMULATED, 14 days, 20 seeds)", "",
          "| Tube run (min) | Supply | Film | Load lock | Coupons a batch | Runs a day | Tube wait a run (min) | "
          "Worst minutes in air |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| {tube[s['speed']]} | {s['case']} | {s['film']} | {s['pump']} | {s['coupons'] or ''} | "
          f"{s['runs_per_day']:.1f} | {s['tube_idle_mean']:.1f} | {s.get('air_max') and round(s['air_max']) or ''} |"
          for s in sims]
    L += ["", "## Geometry", ""] + [
        f"- {k}: " + (", ".join(f"{a}: {b:.2g}" for a, b in v.items()) if isinstance(v, dict) else f"{v:.3g}")
        for k, v in geo.items()]
    (OUT / "results.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def agg(per):
    return {k: (max if k in ("air_max", "tube_idle_max") else statistics.fmean)([p[k] for p in per]) for k in per[0]}


if __name__ == "__main__":
    main()
