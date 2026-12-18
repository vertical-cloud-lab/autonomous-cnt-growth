"""Value of in-situ Raman against Raman after growth (at-line), for option C (issue 84). Agent-proposed.

Compares four ways to get a forest's D/G:
- conventional: no Raman in the instrument; forests go to a Raman microscope in the lab;
- at-line: after growth, at room temperature, a probe scans up the forest's side at a station off the cell's critical
  path (the root-growth tape recorder read after the fact: the top of the forest grew first);
- in-situ: during growth, the head on option C's backlight-side flat reads the newest material at the forest's base;
- both: one spectrometer and one laser, shared by a fiber switch.
For each it gives what is measured and when, the precision and time from snr.py's model, the science questions served,
the cost from the BOM lines (design/in-situ/bom.csv: traces_to REQ-420 in-situ, REQ-421 at-line), the time per forest,
and the risks. Writes out/value.json and out/value.md.

Run:  python design/in-situ/raman-c/value.py   (after snr.py; reads params.yaml, out/snr.json and the BOM)
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import snr as S  # noqa: E402

CASES = ["low", "mid", "high"]
T_GROWTH_MIN = [5.0, 10.0, 20.0]        # growth step lengths to compare (the twin's recipes run 5 to 30 min)
CELL_OVERHEAD_MIN = 55.3                # option C's cell time per run besides growth (load, heat, purge, cool, unload)
CONV = dict(person_min=(15, 30), instrument_min=(10, 20), turnaround_d=(1, 7))   # agent estimate (no source)
ATLINE_ROBOT_MIN = 1.0                  # carrier to and from the at-line station (agent estimate)
GATE = dict(goal=0.10, t_s=60.0, T_C=735.0)  # POC gate: G/D to +-10 % in 60 s, forest at 735 C, through a quartz flat


def bom_cost() -> dict:
    """Sum the Raman lines of design/in-situ/bom.csv by role: shared (traces to both), in-situ only, at-line only."""
    rows = list(csv.DictReader(open(REPO / "design/in-situ/bom.csv")))
    out = {k: dict(low=0.0, high=0.0, lines=[]) for k in ("shared", "insitu", "atline")}
    for r in rows:
        t = r["traces_to"]
        a, b = "REQ-420" in t, "REQ-421" in t
        if not (a or b):
            continue
        role = "shared" if a and b else ("insitu" if a else "atline")
        q = float(r["qty"] or 0)
        out[role]["low"] += q * float(r["unit_low_usd"] or 0)
        out[role]["high"] += q * float(r["unit_high_usd"] or 0)
        out[role]["lines"].append(r["id"])
    return out


def insitu_times(pname: str, T_C: float) -> dict:
    res = {}
    for c in CASES:
        r = S.evaluate(pname, 532.0, T_C, **S.case_args(c))
        res[c] = dict(t_gd5_s=S.time_to(r, "gd"), t_gd10_s=S.time_to(r, "gd", goal=0.10),
                      t_pos1_s=S.time_to(r, "pos", goal=1.0), P_mW=r["P_mW"])
    return res


def fmt_t(t: float) -> str:
    if not math.isfinite(t):
        return "never"
    if t < 120:
        return f"{t:.2g} s" if t < 10 else f"{t:.0f} s"
    if t < 7200:
        return f"{t / 60:.0f} min"
    return f"{t / 3600:.0f} h"


def main() -> int:
    snr_out = json.loads((HERE / "out" / "snr.json").read_text())
    at = snr_out["atline"]
    T_mid = 750.0                                                   # furnace set point
    T_forest = T_mid - S.PAR["forest"]["coupon_offset_K"]            # the forest sits at the coupon's temperature
    ins1 = insitu_times("backlight_side_1in", T_forest)
    ins2 = insitu_times("backlight_side_2in", T_forest)
    gate = {c: S.time_to(S.evaluate("backlight_side_1in", 532.0, GATE["T_C"], **S.case_args(c)), "gd",
                         goal=GATE["goal"]) for c in CASES}             # the POC's forest at 735 C
    # G/D points (+-10 %) inside one growth step, and the cell time an early abort could save
    points = {c: {str(int(tg)): (int(tg * 60 // ins1[c]["t_gd10_s"]) if math.isfinite(ins1[c]["t_gd10_s"]) else 0)
                  for tg in T_GROWTH_MIN} for c in CASES}
    abort = {}
    for c in CASES:
        t_dec = 2 * ins1[c]["t_gd10_s"] / 60.0           # two readings before a decision
        abort[c] = {str(int(tg)): round(max(0.0, tg - t_dec) / (CELL_OVERHEAD_MIN + tg), 3) for tg in T_GROWTH_MIN}
    cost = bom_cost()
    tot = lambda *ks: (sum(cost[k]["low"] for k in ks), sum(cost[k]["high"] for k in ks))  # noqa: E731
    options = {
        "conventional": dict(cost=(0.0, 0.0), cell_min=0.0, station_min=0.0, person_min=CONV["person_min"],
                             when=f"days later ({CONV['turnaround_d'][0]} to {CONV['turnaround_d'][1]} d), a few spots",
                             what="D/G at a few spots on the forest, by hand"),
        "atline": dict(cost=tot("shared", "atline"), cell_min=0.0,
                       station_min=(ATLINE_ROBOT_MIN + at["mid"]["side_scan_min"], ATLINE_ROBOT_MIN + at["low"]["side_scan_min"]),
                       person_min=(0, 0), when="minutes after unloading, at room temperature",
                       what="D/G profile up the forest's side (50 points), every forest"),
        "insitu": dict(cost=tot("shared", "insitu"), cell_min=0.0, station_min=0.0, person_min=(0, 0),
                       when="during growth, at 725 to 775 C",
                       what="D/G of the newest material at the base, a reading every t_gd10; gas lines (C2H4, H2) at the forest"),
        "both": dict(cost=tot("shared", "insitu", "atline"), cell_min=0.0,
                     station_min=(ATLINE_ROBOT_MIN + at["mid"]["side_scan_min"], ATLINE_ROBOT_MIN + at["low"]["side_scan_min"]),
                     person_min=(0, 0), when="both of the above", what="both; the in-situ base reading against the at-line "
                     "profile at the same height separates as-grown defects from carbon added after growth"),
    }
    sq = [
        ("SQ-01", "what stops a forest", "D/G against height = against growth time (with the camera's height record), "
         "after the fact", "whether the growth front's D/G changes before growth stops, timed in the run, before any "
         "carbon is added after growth or during cooling"),
        ("SQ-03", "path dependence; change gases in response to the measured growth", "only the result",
         "a quality signal to respond to during the run, beside the height rate"),
        ("SQ-32", "delay termination by mid-run gas changes", "only the result", "the trigger and the check of each change"),
        ("SQ-08", "run-to-run spread", "every forest's D/G for the variance budget",
         "forest temperature (G shift, about +-30 K a minute) and the C2H4/H2 lines at the forest"),
        ("SQ-02", "gas and catalyst set density and profile", "D/G profile beside density and modulus", "little more"),
        ("REQ-311", "D/G within 20 % of BYU's furnace forest", "yes, every forest", "not needed"),
    ]
    twin = dict(
        atline=dict(field="ID_IG_profile", shape="(3, n_z)", fidelity="indent and up (or a new 'raman' step)",
                    station_min=round(ATLINE_ROBOT_MIN + at["mid"]["side_scan_min"], 2),
                    sigma_rel=0.05, note="needs a D/G generator in the truth model (child 2): defects against growth time"),
        insitu=dict(field="ID_IG_base", shape="(3, 4) at t_read_min", fidelity="insitu", station_min=0.0,
                    sigma_rel={c: (round(0.10 * math.sqrt(ins1[c]["t_gd10_s"] / 60.0), 3) if math.isfinite(ins1[c]["t_gd10_s"])
                                   else None) for c in CASES},
                    note="1-sigma for a 60 s reading, from t_gd10; a policy may use it to stop or change a run"))
    out = dict(doc=__doc__.split("\n")[0], T_C=T_mid, insitu_1in=ins1, insitu_2in=ins2, atline=at,
               gate=dict(rule=f"buy the in-situ optics if a heated-forest POC reads G/D to +-{GATE['goal']:.0%} in "
                              f"{GATE['t_s']:.0f} s or less at {GATE['T_C']:.0f} C", model_t_s=gate,
                         passes={c: gate[c] <= GATE["t_s"] for c in CASES}),
               points_per_growth=points, early_abort_cell_fraction=abort, cost=cost,
               options={k: dict(v, cost=[round(v["cost"][0]), round(v["cost"][1])]) for k, v in options.items()},
               science=[dict(id=a, topic=b, atline=c, insitu_adds=d) for a, b, c, d in sq], twin=twin,
               recommendation="both, staged: at-line first; the in-situ head designed into option C now and bought "
                              "after the POC gate")
    (HERE / "out" / "value.json").write_text(json.dumps(out, indent=1, default=str))
    L = ["# In-situ Raman against Raman after growth: value table", "",
         f"Generated by `value.py` from `out/snr.json`, `params.yaml` and the BOM. Agent-proposed. Times at {T_mid:.0f} C set "
         "point, 532 nm, the backlight-side flat; low, mid and high are the literature's spread (`literature/constants.md`).",
         "", "| | low | mid | high |", "|---|---|---|---|"]
    L.append("| in-situ, 1 in. optics: G/D +-5 % | " + " | ".join(fmt_t(ins1[c]["t_gd5_s"]) for c in CASES) + " |")
    L.append("| in-situ, 1 in. optics: G/D +-10 % | " + " | ".join(fmt_t(ins1[c]["t_gd10_s"]) for c in CASES) + " |")
    L.append("| in-situ, 2 in. optics: G/D +-10 % | " + " | ".join(fmt_t(ins2[c]["t_gd10_s"]) for c in CASES) + " |")
    L.append("| in-situ: G position +-1 cm-1 (about +-35 K) | " + " | ".join(fmt_t(ins1[c]["t_pos1_s"]) for c in CASES) + " |")
    L.append("| in-situ: G/D readings (+-10 %) in a 10 min growth | " + " | ".join(str(points[c]["10"]) for c in CASES) + " |")
    L.append("| at-line: G/D +-5 % per point | " + " | ".join(fmt_t(at[c]["t_gd5_s"]) for c in CASES) + " |")
    L.append("| at-line: 50-point side scan | " + " | ".join(f"{at[c]['side_scan_min']:.1f} min" for c in CASES) + " |")
    L.append(f"| POC gate (G/D +-10 % at {GATE['T_C']:.0f} C, 1 in.) | " + " | ".join(
        f"{fmt_t(gate[c])} ({'pass' if gate[c] <= GATE['t_s'] else 'fail'})" for c in CASES) + " |")
    L += ["", "| Option | Cost (BOM) | Cell min/forest | Station min/forest | Person min/forest | When | What |",
          "|---|---|---|---|---|---|---|"]
    for k, v in options.items():
        c0, c1 = v["cost"]
        st = v["station_min"] if isinstance(v["station_min"], tuple) else (v["station_min"],) * 2
        pm = v["person_min"]
        L.append(f"| {k} | ${c0 / 1000:.0f}k to ${c1 / 1000:.0f}k | {v['cell_min']:.0f} | {st[0]:.1f} to {st[1]:.1f} | "
                 f"{pm[0]} to {pm[1]} | {v['when']} | {v['what']} |")
    L += ["", "| Question | Topic | At-line answers | Only in-situ adds |", "|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in sq]
    L += ["", f"Stopping a run after two in-situ readings saves at most {abort['high']['10']:.0%} of that run's cell time "
          f"for a 10 min growth ({abort['high']['20']:.0%} for 20 min; the rest of the {CELL_OVERHEAD_MIN} min cycle is "
          "loading, heating, purging and cooling), and only on the runs that are stopped: the in-situ case rests on the "
          "science questions, not on throughput.", "",
          f"Cost by role: shared ${cost['shared']['low'] / 1000:.1f}k to ${cost['shared']['high'] / 1000:.1f}k "
          f"({', '.join(cost['shared']['lines'])}); in-situ only ${cost['insitu']['low'] / 1000:.1f}k to "
          f"${cost['insitu']['high'] / 1000:.1f}k ({len(cost['insitu']['lines'])} lines); at-line only "
          f"${cost['atline']['low'] / 1000:.1f}k to ${cost['atline']['high'] / 1000:.1f}k ({len(cost['atline']['lines'])} lines).",
          "", "Recommendation: " + out["recommendation"] + "."]
    (HERE / "out" / "value.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
