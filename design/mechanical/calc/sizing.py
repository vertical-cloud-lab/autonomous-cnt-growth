#!/usr/bin/env python3
"""Hand sizing for the mechanical-testing module (simulation skill: hand estimates at the concept).

Answers four questions that decide the concept, and writes the numbers and three figures:

  1. Flat-punch forces: which load cell covers un-infiltrated and infiltrated forests, per punch size?
  2. Bending forests on thin stainless foil (Rob's idea): how big is the forest's share of the
     bending stiffness, un-infiltrated and infiltrated, so can a bend test resolve it?
  3. A vibrating foil reed in the hot zone: how far does its resonance move as the forest grows
     (added mass) and as it is infiltrated (added stiffness)?
  4. The in-situ probe's bellows: what force does the reactor pressure put on the actuator?

    python design/mechanical/calc/sizing.py [--out design/mechanical/calc/out]

Every input is listed in INPUTS with its basis; numbers marked "agent estimate" are first guesses
to be replaced by the literature review (design/mechanical/literature/review.md) and the POC data.
Standard library plus numpy and matplotlib.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

INPUTS = {
    "steel_E_20C_Pa": (193e9, "AISI 304 at 20 C, handbook value (ASM)"),
    "steel_E_750C_Pa": (150e9, "AISI 304 near 750 C, approximate handbook trend; agent estimate"),
    "steel_rho": (8000.0, "AISI 304 density, kg/m3"),
    "forest_rho": ((10.0, 100.0), "un-infiltrated VACNT forest density range, kg/m3; agent estimate (literature/review.md gives areal tube densities, 7e8 to 2e10 per cm2 [Dee2019], not mass densities)"),
    "forest_Einplane_Pa": ((1e4, 1e7), "in-plane (bending-direction) modulus of an un-infiltrated forest; agent estimate: no measurement found (literature/review.md, short answer 9)"),
    "infiltrated_E_Pa": ((2e7, 2e10), "modulus of a carbon-infiltrated forest: 19.6 to 168 MPa after 0 to 30 s at 900 C [Roberts2026] up to 4.1 to 20.4 GPa after long infiltration (BYU theses), literature/review.md section 4"),
    "infiltrated_rho": ((300.0, 1500.0), "density after carbon infiltration, kg/m3; agent estimate"),
    "buckle_stress_uninf_Pa": ((5e3, 5e6), "buckling onset stress, un-infiltrated forests: E 0.25 to 47 MPa [Tong2008; Kaiser2021] times onset strain 2 to 5 % [Maschmann2011sem; Maschmann2012dic] gives 5 kPa to 2.4 MPa (our arithmetic); upper end kept at 5 MPa to size the 10 N cell"),
    "strength_inf_Pa": ((1e7, 3e8), "compressive strength, infiltrated forests; agent estimate; best BYU CI-CNT strength 289.8 MPa (Sypherd thesis, literature/review.md section 4)"),
    "load_cell_1N_noise_N": (5e-5, "1 N cell with a 24-bit bridge amplifier, about 5e-5 of full scale; agent estimate"),
    "load_cell_10N_noise_N": (5e-4, "10 N cell, same ratio; agent estimate"),
}


def v(key):
    return INPUTS[key][0]


def composite_EI(layers):
    """Bending stiffness per unit width of stacked layers [(E, thickness), ...] bottom to top."""
    z0, EA, EAz = 0.0, 0.0, 0.0
    spans = []
    for E, t in layers:
        spans.append((E, t, z0 + t / 2))
        EA += E * t
        EAz += E * t * (z0 + t / 2)
        z0 += t
    zn = EAz / EA
    return sum(E * (t ** 3 / 12 + t * (zc - zn) ** 2) for E, t, zc in spans)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "out")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    res: dict = {"inputs": {k: {"value": val, "basis": b} for k, (val, b) in INPUTS.items()}}

    # 1. Flat-punch forces ------------------------------------------------------------------
    punches_mm = [0.1, 0.25, 0.5, 1.0, 2.0]
    sig = np.logspace(3, 9, 200)
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    for d in punches_mm:
        A = np.pi * (d * 1e-3) ** 2 / 4
        ax.loglog(sig / 1e6, sig * A, lw=1.8, label=f"{d:g} mm flat punch")
    lo, hi = INPUTS["buckle_stress_uninf_Pa"][0]
    ax.axvspan(lo / 1e6, hi / 1e6, color="0.85", zorder=0)
    ax.text(np.sqrt(lo * hi) / 1e6, 2e-6, "un-infiltrated\nbuckling onset", ha="center", fontsize=8)
    lo2, hi2 = INPUTS["strength_inf_Pa"][0]
    ax.axvspan(lo2 / 1e6, hi2 / 1e6, color="0.92", zorder=0)
    ax.text(np.sqrt(lo2 * hi2) / 1e6, 2e-6, "infiltrated\nstrength", ha="center", fontsize=8)
    for F, lab in [(1.0, "1 N cell full scale"), (10.0, "10 N cell full scale")]:
        ax.axhline(F, color="k", ls="--", lw=0.8)
        ax.text(8e2, F * 1.15, lab, fontsize=8, ha="right")
    for F, lab in [(v("load_cell_1N_noise_N") * 20, "1 N cell, 20x noise floor")]:
        ax.axhline(F, color="k", ls=":", lw=0.8)
        ax.text(8e2, F * 1.15, lab, fontsize=8, ha="right")
    ax.set_xlim(1e-3, 1e3)
    ax.set_ylim(1e-6, 1e3)
    ax.set_xlabel("stress under the punch (MPa)")
    ax.set_ylabel("force (N)")
    ax.set_title("Flat-punch force vs stress: which load cell (Simulation: hand estimate)")
    ax.legend(fontsize=8, loc="upper left", framealpha=0.95)
    fig.tight_layout()
    fig.savefig(a.out / "flat_punch_forces.png", dpi=150)
    plt.close(fig)
    table = []
    for d in punches_mm:
        A = np.pi * (d * 1e-3) ** 2 / 4
        table.append({"punch_mm": d,
                      "uninfiltrated_force_N": [lo * A, hi * A],
                      "infiltrated_force_N": [lo2 * A, hi2 * A]})
    res["flat_punch"] = table

    # 2. Bending a forest on foil: stiffness share ---------------------------------------------
    Es = v("steel_E_20C_Pa")
    Ef = np.logspace(3, 10.5, 300)
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    bend = []
    for ts_um, ls in [(25, "-"), (50, "--")]:
        ts = ts_um * 1e-6
        EI0 = composite_EI([(Es, ts)])
        for h_mm, c in [(0.1, "C0"), (0.5, "C1"), (2.0, "C2")]:
            h = h_mm * 1e-3
            ratio = np.array([composite_EI([(Es, ts), (E, h)]) / EI0 for E in Ef])
            ax.loglog(Ef / 1e6, ratio - 1, ls=ls, color=c, lw=1.6,
                      label=f"foil {ts_um} um, forest {h_mm:g} mm")
            for name, E in [("uninf_low", INPUTS["forest_Einplane_Pa"][0][0]),
                            ("uninf_high", INPUTS["forest_Einplane_Pa"][0][1]),
                            ("inf_low", INPUTS["infiltrated_E_Pa"][0][0])]:
                bend.append({"foil_um": ts_um, "forest_mm": h_mm, "case": name, "E_Pa": E,
                             "stiffness_increase": composite_EI([(Es, ts), (E, h)]) / EI0 - 1})
    ax.axhline(0.01, color="k", ls=":", lw=0.8)
    ax.text(1.5e-3, 0.012, "1 % (assumed repeatability of a bare-foil bend)", fontsize=8)
    lo, hi = INPUTS["forest_Einplane_Pa"][0]
    ax.axvspan(lo / 1e6, hi / 1e6, color="0.88", zorder=0)
    ax.text(np.sqrt(lo * hi) / 1e6, 2e-6, "un-infiltrated\n(in-plane, guess)", ha="center", fontsize=8)
    lo, hi = INPUTS["infiltrated_E_Pa"][0]
    ax.axvspan(lo / 1e6, hi / 1e6, color="0.93", zorder=0)
    ax.text(np.sqrt(lo * hi) / 1e6, 2e-6, "carbon-\ninfiltrated", ha="center", fontsize=8)
    ax.set_xlim(1e-3, 3e4)
    ax.set_ylim(1e-6, 1e6)
    ax.set_xlabel("forest layer modulus in the bending direction (MPa)")
    ax.set_ylabel("increase in bending stiffness over bare foil (fraction)")
    ax.set_title("Bending a forest on stainless foil (Simulation: composite-beam estimate)")
    ax.legend(fontsize=7, loc="upper left", framealpha=0.95)
    fig.tight_layout()
    fig.savefig(a.out / "foil_bending_share.png", dpi=150)
    plt.close(fig)
    res["foil_bending"] = bend
    # The bend test needs a force the cell can read: four-point bend, 25 um x 5 mm foil, span 15 mm.
    b, L = 5e-3, 15e-3
    k3 = 48 * Es * b * (25e-6) ** 3 / 12 / L ** 3
    res["bare_foil_3pt_stiffness_N_per_m_25um_5mm_15mm"] = k3
    res["bare_foil_force_at_0p5mm_N"] = k3 * 0.5e-3

    # 3. Vibrating reed in the hot zone -------------------------------------------------------
    Eh, rs = v("steel_E_750C_Pa"), v("steel_rho")
    ts, L = 25e-6, 15e-3
    f0 = (1.8751 ** 2 / (2 * np.pi)) * np.sqrt(Eh * ts ** 3 / 12 / (rs * ts)) / L ** 2
    res["reed_f0_Hz_25um_15mm_750C"] = f0
    h = np.linspace(0, 2e-3, 200)
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 4.0))
    for rho_f, c in [(10.0, "C0"), (30.0, "C1"), (100.0, "C2")]:
        # growth: forest adds mass; its in-plane stiffness is taken at the low guess (1e4 Pa)
        r = [np.sqrt(composite_EI([(Eh, ts), (1e4, x)]) / composite_EI([(Eh, ts)]) if x > 0 else 1.0)
             * np.sqrt(rs * ts / (rs * ts + rho_f * x)) for x in h]
        axs[0].plot(h * 1e3, f0 * np.array(r), color=c, lw=1.8, label=f"forest {rho_f:g} kg/m3")
    axs[0].set_xlabel("forest height (mm)")
    axs[0].set_ylabel("first resonance (Hz)")
    axs[0].set_title("Growth: added mass lowers f")
    axs[0].legend(fontsize=8)
    Einf = np.logspace(5, 10.3, 200)
    for hh, c in [(0.1e-3, "C0"), (0.5e-3, "C1"), (1.0e-3, "C2")]:
        rho_inf = 30 + (1000 - 30) * (np.log10(Einf) - 5) / 5.3  # density rises with infiltration
        r = [np.sqrt(composite_EI([(Eh, ts), (E, hh)]) / composite_EI([(Eh, ts)]))
             * np.sqrt(rs * ts / (rs * ts + rr * hh)) for E, rr in zip(Einf, rho_inf)]
        axs[1].semilogx(Einf / 1e6, f0 * np.array(r), color=c, lw=1.8, label=f"forest {hh * 1e3:g} mm")
    axs[1].set_yscale("log")
    axs[1].set_xlabel("forest modulus during infiltration (MPa)")
    axs[1].set_title("Infiltration: added stiffness raises f")
    axs[1].legend(fontsize=8)
    fig.suptitle(f"25 um x 15 mm stainless reed at 750 C, bare f0 = {f0:.0f} Hz (Simulation: Euler-Bernoulli estimate)",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(a.out / "reed_resonance.png", dpi=150)
    plt.close(fig)
    # mass resolution: a 1e-4 relative frequency resolution resolves 2e-4 relative mass
    m_area = rs * ts
    res["reed_mass_resolution_kg_per_m2_at_1e-4_df_over_f"] = 2e-4 * m_area
    res["reed_height_equiv_um_at_30kg_m3"] = 2e-4 * m_area / 30.0 * 1e6
    res["reed_f_after_1mm_forest_30kg_m3_Hz"] = f0 * np.sqrt(m_area / (m_area + 30 * 1e-3))

    # 4. Bellows pressure force on the in-situ probe -------------------------------------------
    bell = {}
    for name, d_eff_mm in [("KF16-size bellows (about 19 mm effective diameter)", 19.0),
                           ("KF25-size bellows (about 28 mm effective diameter)", 28.0),
                           ("KF40-size bellows (about 42 mm effective diameter)", 42.0)]:
        A = np.pi * (d_eff_mm * 1e-3) ** 2 / 4
        bell[name] = {f"{p_kPa:g} kPa reactor": round((86.0 - p_kPa) * 1e3 * A, 2)
                      for p_kPa in (0.13, 1.3, 13.3, 86.0)}
    res["bellows_force_N_vs_reactor_pressure_at_86kPa_ambient"] = bell

    (a.out / "sizing.json").write_text(json.dumps(res, indent=2, default=float))
    print(json.dumps({k: res[k] for k in res if k not in ("inputs", "foil_bending", "flat_punch")},
                     indent=2, default=float))
    for row in res["flat_punch"]:
        print("punch", row["punch_mm"], "mm: uninf", ["%.2g" % x for x in row["uninfiltrated_force_N"]],
              "N; inf", ["%.2g" % x for x in row["infiltrated_force_N"]], "N")
    for row in res["foil_bending"]:
        print("bend", row["foil_um"], "um foil,", row["forest_mm"], "mm forest,", row["case"],
              "-> +%.3g" % row["stiffness_increase"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
