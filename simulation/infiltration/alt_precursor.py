#!/usr/bin/env python3
"""Do the cold-wall predictions depend on what kind of species caps the forest? (labeled "Simulation")

calibrate_byu.py fits BYU's beams with a lumped capping precursor whose reaction probability is held
fixed. A rare, reactive species (1e-3: RMS 92 kg/m3) and an abundant, slowly reacting one (2.5e-5:
RMS 97 kg/m3; the PAH with two or more rings in the Norinaga-Deutschmann mechanism are the nearest real
candidate, precursor_chem.py) both fit. A still slower one (5e-6: RMS 158 kg/m3) does not. This script
reruns the 300 um reference cases at 850 and 900 C with each calibration and compares the fill when the
top seals, so the preheater on/off prediction can be read for either kind of species.

    python alt_precursor.py [--out out]

Reads out/calibrate_byu.json, out/calibrate_byu_gamma2.5e-5.json and out/calibrate_byu_gamma5e-6.json
(python calibrate_byu.py --gamma 2.5e-5 --tag _gamma2.5e-5, and the same with 5e-6); writes
out/alt_precursor.json and out/alt_precursor.md. Run time a few seconds.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

import cvi_model as cm
import params as P
import run_cases as rc

HERE = Path(__file__).resolve().parent
H2_FACTOR = 0.545            # Li 2008's H2 inhibition at BYU's H2/C2H4 = 0.92, as params.KIN uses
CALS = [("1e-3 (central)", "calibrate_byu.json"), ("2.5e-5", "calibrate_byu_gamma2.5e-5.json"),
        ("5e-6", "calibrate_byu_gamma5e-6.json")]
SCENS = ["hot-wall furnace (BYU-like)", "cold-wall, preheater on", "cold-wall, preheater off"]
TEMPS = (850.0, 900.0)
H = 300e-6


def apply(fit: dict) -> None:
    """Point params at one calibration (C2H4 kinetics, precursor reaction probability, level and E)."""
    P.KIN["C2H4"]["k_ref"] = fit["k900_m_s"] / H2_FACTOR
    P.KIN["C2H4"]["Ea"] = fit["Ea_kJ_mol"] * 1e3
    P.KIN["C6H6"]["gamma"] = fit["gamma_M_fixed"]
    P.MATURED["x900"] = fit["xM900"]
    P.MATURED["E"] = fit["EM_kJ_mol"] * 1e3


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    a = ap.parse_args()
    t0 = time.time()
    kin0, mat0 = copy.deepcopy(P.KIN), copy.deepcopy(P.MATURED)
    f = P.forest(H=H)
    res = {}
    for lab, fn in CALS:
        path = a.out / fn
        if not path.exists():
            print(f"missing {path}; run calibrate_byu.py with that reaction probability first", file=sys.stderr)
            continue
        fit = json.load(open(path))["fit"]
        apply(fit)
        rows = {}
        for T in TEMPS:
            for s in SCENS:
                p = rc.scenario_process(s, T)
                r = cm.simulate(f, p, replace(rc.numerics(t_end=12 * 3600.0, N=100, n_out=121), stop_at_seal=True))
                sm = cm.summarize(f, p, r)
                rows[f"{T:.0f} C | {s}"] = {"fill_at_seal": sm.get("fill_fraction_at_seal"),
                                           "t_seal_min": r.t_seal / 60.0,
                                           "x_precursor_at_forest": p.x.get("C6H6", 0.0)}
        for T in TEMPS:
            on = rows[f"{T:.0f} C | cold-wall, preheater on"]["fill_at_seal"]
            off = rows[f"{T:.0f} C | cold-wall, preheater off"]["fill_at_seal"]
            rows[f"{T:.0f} C | off minus on"] = {"fill_at_seal": (off - on) if on is not None and off is not None else None}
        res[lab] = {"fit": {k: fit[k] for k in ("k900_m_s", "Ea_kJ_mol", "xM900", "xM900_sd_log", "EM_kJ_mol",
                                                "EM_sd_kJ_mol", "gamma_M_fixed", "rms_kg_m3")}, "cases": rows}
        P.KIN.clear(); P.KIN.update(copy.deepcopy(kin0))
        P.MATURED.clear(); P.MATURED.update(copy.deepcopy(mat0))
    out = {"forest_H_m": H, "temperatures_C": list(TEMPS), "results": res, "cpu_s": round(time.time() - t0, 1)}
    (a.out / "alt_precursor.json").write_text(json.dumps(out, indent=1))

    md = ["# Fill when the top seals under each capping-precursor calibration (simulation)", "",
          "300 µm BYU forest, REQ-312 Ar + C2H4 recipe, 86 kPa. Each column refits BYU's beams (calibrate_byu.py) with the "
          "precursor's reaction probability fixed at the value shown, then reruns the reference cases.", "",
          "| | " + " | ".join(lab for lab in res) + " |", "|---|" + "---|" * len(res)]
    def fmt_fit(k, f_):
        v = f_[k]
        return {"rms_kg_m3": f"{v:.0f}", "xM900": f"{v:.2g}", "EM_kJ_mol": f"{v:.0f} +/- {f_['EM_sd_kJ_mol']:.0f}",
                "k900_m_s": f"{v:.2g}", "Ea_kJ_mol": f"{v:.0f}"}[k]
    for k, name in (("rms_kg_m3", "fit RMS (kg/m3)"), ("xM900", "precursor level at the sample, 900 C"),
                    ("EM_kJ_mol", "precursor E (kJ/mol)"), ("k900_m_s", "C2H4 k_s at 900 C (m/s)"),
                    ("Ea_kJ_mol", "C2H4 Ea (kJ/mol)")):
        md.append(f"| {name} | " + " | ".join(fmt_fit(k, r["fit"]) for r in res.values()) + " |")
    for T in TEMPS:
        for s in SCENS + ["off minus on"]:
            key = f"{T:.0f} C | {s}"
            cells = []
            for r in res.values():
                c = r["cases"][key]
                v = c["fill_at_seal"]
                cells.append("not sealed" if v is None else (f"{v:+.2f}" if s == "off minus on" else
                                                             f"{v:.2f} ({c['t_seal_min']:.0f} min)"))
            md.append(f"| fill at seal, {T:.0f} C, {s} | " + " | ".join(cells) + " |")
    md += ["", "Fill fraction when the top seals (1 = uniform) with the seal time in brackets; the precursor level scales "
           "with residence as params.x_matured. Central values only, no Monte Carlo."]
    # the nearest real candidate (precursor_chem.py): PAH with 2+ rings in the Norinaga-Deutschmann mechanism
    pc = a.out / "precursor_chem.json"
    lab25 = "2.5e-5"
    if pc.exists() and lab25 in res:
        nor = (json.load(open(pc)).get("norinaga") or {})
        if "stats" in nor:
            import math
            fit = res[lab25]["fit"]
            cmp_rows = []
            for t in ("1", "1.5", "3"):
                s_ = nor["stats"][t].get("PAH (2+ rings, C >= 10)")
                if not s_:
                    continue
                zl = math.log(s_["x900"] / fit["xM900"]) / fit["xM900_sd_log"]
                zE = (s_["E_kJ_mol"] - fit["EM_kJ_mol"]) / math.hypot(fit["EM_sd_kJ_mol"], s_["E_se_kJ_mol"])
                cmp_rows.append({"residence_s": float(t), "x900": s_["x900"], "E_kJ_mol": s_["E_kJ_mol"],
                                 "level_ratio": s_["x900"] / fit["xM900"], "level_z": zl, "E_z": zE})
            out["norinaga_PAH_vs_gamma2.5e-5_fit"] = cmp_rows
            (a.out / "alt_precursor.json").write_text(json.dumps(out, indent=1))
            md += ["", "Nearest real candidate against the 2.5e-5 fit (PAH with two or more rings, Norinaga-Deutschmann "
                   "mechanism, BYU recipe, precursor_chem.py):", "",
                   "| hot residence (s) | PAH at 900 C | E (kJ/mol) | PAH / fitted level | z level | z E |", "|---|---|---|---|---|---|"]
            md += [f"| {r['residence_s']:g} | {r['x900']:.2g} | {r['E_kJ_mol']:.0f} | {r['level_ratio']:.1f} | {r['level_z']:+.1f} | "
                   f"{r['E_z']:+.1f} |" for r in cmp_rows]
    md += ["", f"Run time {out['cpu_s']} s. Command: `python alt_precursor.py`."]
    (a.out / "alt_precursor.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
