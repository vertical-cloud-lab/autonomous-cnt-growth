"""Size the load cells, stages and frame against the calibrated forest classes (S, L, M, D).

Question: do the chosen parts (design/mechanical/bom.csv: GSO-100 1 N and GSO-1K 10 N cells, MTS25/M-Z8
stage, HL-G103-S-J laser sensor, PAS005 piezo, DRV225 in-situ actuator) cover the forces, depths and
stiffnesses of REQ-501, REQ-504, REQ-505 and REQ-506 for as-grown forests?

Inputs (all with sources in the outputs):
  * uniaxial loading curves of the four calibrated classes (out/calibration/*_curve.csv);
  * constraint factor of a flat punch on a continuous forest, mean pressure / uniaxial onset stress:
    1.15 (Lu 2012, published) to 1.41 (this model, cases/indent_lu2012.py);
  * punch stiffness on a layer: CalculiX table of validation V5 (k / column stiffness against a/H,
    G/Ez = 0.01-0.2); half-space limit 2 a E_ind with the Delafargue-Ulm modulus (V1-V2 validated);
  * class-to-class spread: +/-30 % on stresses (Raney 2012 reports 5.9 +/- 1.8 MPa at 0.8 strain for
    one recipe; agent-proposed for the others);
  * load-cell noise 0.05 mN (1 N) and 0.5 mN (10 N): design/mechanical/calc/sizing.py (agent estimates);
    detection needs 20x noise (design/mechanical/README.md);
  * load-cell stiffness: NOT in the maker's web page; assumed 50-150 um deflection at full scale
    (agent-proposed range for low-capacity bending-beam cells; confirm from the GSO datasheet).
Writes out/sizing/sizing.json and out/sizing/tables.md, figures/sizing_forces.png.
Run from simulation/forest-mechanics: python cases/sizing.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cases"))
from common import class_params  # noqa: E402
from forestfe import analytic as AN  # noqa: E402

OUT = ROOT / "out" / "sizing"
OUT.mkdir(parents=True, exist_ok=True)
CAL = ROOT / "out" / "calibration"
CF = (1.15, 1.41)                       # constraint factor range (published, model)
SPREAD = 0.30
NOISE = {"1 N (GSO-100)": 5e-5, "10 N (GSO-1K)": 5e-4}
RANGE = {"1 N (GSO-100)": 1.0, "10 N (GSO-1K)": 10.0}
CELL_DEFL = (50e-6, 150e-6)              # full-scale deflection range, agent-proposed
PUNCH_D = [0.1e-3, 0.25e-3, 0.5e-3, 1e-3, 2e-3]
HEIGHTS = [0.05e-3, 0.2e-3, 0.5e-3, 1e-3, 2e-3, 3e-3]
PILLAR_D = 1.5e-3


def loading_branch(cls):
    e, s = np.loadtxt(CAL / f"{cls}_curve.csv", delimiter=",", skiprows=1).T
    k = int(np.argmax(e))
    e, s = e[:k + 1], s[:k + 1]
    o = np.argsort(e)
    return e[o], s[o]


def sigma_at(cls, eps):
    """Loading-branch stress; NaN beyond the calibrated strain (class L stops at 0.133)."""
    e, s = loading_branch(cls)
    if eps > e.max() + 1e-9:
        return float("nan")
    return float(np.interp(eps, e, s))


def onset(cls):
    """Buckling onset: the stress peak if there is one (S, L), else the knee (stress at strain 0.1)."""
    e, s = loading_branch(cls)
    m = e <= 0.1
    i = int(np.argmax(s[m]))
    if i < m.sum() - 1:             # interior maximum: a peak
        return float(s[m][i]), float(e[m][i])
    return float(np.interp(0.1, e, s)), 0.1


def softening_slope(cls):
    """Secant slope d sigma / d eps from the stress peak to the minimum that follows it (0 if no peak).

    Classes without an initial peak (M, D) harden monotonically apart from fold-by-fold humps, which
    are not counted."""
    e, s = loading_branch(cls)
    m = e <= 0.1
    i = int(np.argmax(s[m]))
    if i >= m.sum() - 1:
        return 0.0
    after = (e > e[i]) & (e <= e[i] + 0.1)
    j = np.where(after)[0][np.argmin(s[after])]
    return float((s[j] - s[i]) / (e[j] - e[i]))


def v5_ratio_table():
    rows = list(csv.DictReader(open(ROOT / "out" / "validation" / "v5_layer_punch_vs_pasternak.csv")))
    tab = {}
    for r in rows:
        tab.setdefault(float(r["G_over_Ez"]), []).append((float(r["a_over_H"]), float(r["FE_over_column"]),
                                                          float(r["k_FE_N_per_m"]) / float(r["k_halfspace"])))
    return {g: sorted(v) for g, v in tab.items()}


V5 = v5_ratio_table()


def punch_stiffness(a, H, Ez, G_over_Ez=0.05):
    """Flat punch on a forest layer on a rigid base (as-grown anisotropy E_t = G).

    Uses the CalculiX ratio k/k_column(a/H) of validation V5 inside its range (a/H = 0.05-1),
    k -> k_column (1 + c H/a) above it and the half-space ratio below it.
    """
    t = np.array(V5[G_over_Ez])
    x = a / H
    kc = AN.column_stiffness(a, H, Ez)
    E_ind = AN.indentation_modulus_M3(G_over_Ez * Ez, Ez, G_over_Ez * Ez)
    k_hs = 2 * a * E_ind
    if x < t[0, 0]:
        return float(k_hs * t[0, 2])
    if x > t[-1, 0]:
        return float(kc * (1 + (t[-1, 1] - 1) * t[-1, 0] / x))
    return float(np.exp(np.interp(np.log(x), np.log(t[:, 0]), np.log(t[:, 1]))) * kc)


def main():
    out = {"assumptions": {"constraint_factor": CF, "spread": SPREAD, "noise_N": NOISE, "range_N": RANGE,
                           "cell_full_scale_deflection_m": CELL_DEFL,
                           "detection_rule": "force feature at least 20x the cell noise"}, "classes": {}}
    lines = ["# Sizing tables (simulation; as-grown forests)\n",
             "Forces in N. Flat punch on a continuous forest: F = c_f sigma(eps) pi a^2 with c_f = 1.15-1.41 and "
             "+/-30 % class spread; pillar: F = sigma(eps) A. 'OK' means at least 20x the noise of the cell and below "
             "its range.\n"]
    for cls in "SLMD":
        p, ratio = class_params(cls)
        s_on, e_on = onset(cls)
        Ez = p.EA_z + p.EB_z
        d = {"label": json.loads((CAL / f"{cls}.json").read_text())["label"], "E_z_MPa": Ez / 1e6,
             "onset_stress_MPa": s_on / 1e6, "onset_strain": e_on,
             "stress_MPa_at": {f"{e:.2f}": sigma_at(cls, e) / 1e6 for e in (0.1, 0.3, 0.5, 0.8)},
             "softening_slope_MPa": softening_slope(cls) / 1e6}
        # flat punches on a continuous forest
        rows = []
        for D in PUNCH_D:
            a = D / 2
            A = np.pi * a ** 2
            F_on = [CF[0] * s_on * A * (1 - SPREAD), CF[1] * s_on * A * (1 + SPREAD)]
            F_30 = [CF[0] * sigma_at(cls, 0.3) * A * (1 - SPREAD), CF[1] * sigma_at(cls, 0.3) * A * (1 + SPREAD)]
            ks = {f"{H * 1e3:g} mm": punch_stiffness(a, H, Ez) for H in HEIGHTS}
            rows.append({"punch_d_mm": D * 1e3, "F_onset_N": F_on, "F_at_30pct_N": F_30, "k_N_per_m": ks,
                         "cell_for_onset": [c for c in NOISE if F_on[0] >= 20 * NOISE[c] and F_on[1] <= RANGE[c]],
                         "cell_to_30pct": [c for c in NOISE if F_on[0] >= 20 * NOISE[c] and F_30[1] <= RANGE[c]]})
        d["flat_punch_on_film"] = rows
        # 1.5 mm pillar, uniaxial (2 mm punch)
        Ap = np.pi * (PILLAR_D / 2) ** 2
        d["pillar_1p5mm"] = {f"F_at_{e:.1f}_N": [sigma_at(cls, e) * Ap * (1 - SPREAD), sigma_at(cls, e) * Ap * (1 + SPREAD)]
                             for e in (0.1, 0.3, 0.5, 0.8)}
        d["pillar_1p5mm"]["F_onset_N"] = [s_on * Ap * (1 - SPREAD), s_on * Ap * (1 + SPREAD)]
        d["pillar_1p5mm"]["k_N_per_m"] = {f"{H * 1e3:g} mm": Ez * Ap / H for H in HEIGHTS}
        # 1 mm sphere: Hertz to the onset of the plateau, then mean pressure c_f sigma over 2 pi R delta
        R = 0.5e-3
        E_ind = AN.indentation_modulus_M3(0.05 * Ez, Ez, 0.05 * Ez)
        dy = R * (3 * np.pi * CF[0] * s_on / (4 * E_ind)) ** 2
        sph = {"E_ind_MPa": E_ind / 1e6, "hertz_limit_depth_um": dy * 1e6}
        for dd in (5e-6, 20e-6, 100e-6):
            F_h = 4 / 3 * E_ind * np.sqrt(R) * dd ** 1.5
            F_p = [CF[0] * s_on * 2 * np.pi * R * dd * (1 - SPREAD), CF[1] * s_on * 2 * np.pi * R * dd * (1 + SPREAD)]
            sph[f"F_at_{dd * 1e6:g}um_N"] = [min(F_h, F_p[0]), min(F_h, F_p[1])] if dd < dy else F_p
        d["sphere_1mm"] = sph
        # in situ touch: force to reach 1 % strain under the punch (non-destructive contact), 50 um - 2 mm tall
        touch = {}
        for D in (0.25e-3, 1e-3, 2e-3):
            for H in (0.05e-3, 0.5e-3, 2e-3):
                k = punch_stiffness(D / 2, H, Ez)
                touch[f"d{D * 1e3:g}mm_H{H * 1e3:g}mm"] = {"k_N_per_m": k, "F_at_1pct_N": k * 0.01 * H,
                                                          "depth_at_1pct_um": 0.01 * H * 1e6,
                                                          "detectable_1N_cell": bool(k * 0.01 * H >= 20 * 5e-5)}
        d["in_situ_touch"] = touch
        # oscillation (REQ-506): force amplitude for 0.1 and 15 um on a 1 mm punch and on the pillar, 1 mm tall
        osc = {}
        for lab, k in (("1 mm punch, 1 mm forest", punch_stiffness(0.5e-3, 1e-3, Ez)), ("1.5 mm pillar, 1 mm tall", Ez * Ap / 1e-3)):
            osc[lab] = {"k_N_per_m": k, "F_amp_0.1um_N": k * 0.1e-6, "F_amp_15um_N": k * 15e-6}
        d["oscillation"] = osc
        # machine stability on the softening branch: |dF/d delta| of a punch vs the cell stiffness
        k_soft = {}
        for D in (0.5e-3, 2e-3):
            for H in (0.2e-3, 1e-3):
                k_soft[f"d{D * 1e3:g}mm_H{H * 1e3:g}mm"] = abs(d["softening_slope_MPa"] * 1e6) * np.pi * (D / 2) ** 2 / H
        d["softening_stiffness_N_per_m"] = k_soft
        out["classes"][cls] = d
        # table
        lines.append(f"\n## Class {cls}: {d['label']}\n")
        lines.append(f"E_z {d['E_z_MPa']:.1f} MPa; onset {d['onset_stress_MPa']:.2f} MPa at strain {d['onset_strain']:.2f}; "
                     f"stress at 0.3 / 0.8 strain {d['stress_MPa_at']['0.30']:.2f} / {d['stress_MPa_at']['0.80']:.2f} MPa\n")
        lines.append("| punch (mm) | F at onset (N) | F at 30 % (N) | k on 0.05 / 1 / 3 mm forest (N/m) | cell for onset | cell to 30 % |")
        lines.append("|---|---|---|---|---|---|")
        for r in rows:
            k = r["k_N_per_m"]
            lines.append(f"| {r['punch_d_mm']:g} | {r['F_onset_N'][0]:.2g} to {r['F_onset_N'][1]:.2g} | "
                         f"{r['F_at_30pct_N'][0]:.2g} to {r['F_at_30pct_N'][1]:.2g} | "
                         f"{k['0.05 mm']:.3g} / {k['1 mm']:.3g} / {k['3 mm']:.3g} | {', '.join(r['cell_for_onset']) or 'none'} | "
                         f"{', '.join(r['cell_to_30pct']) or 'none'} |")
        pl = d["pillar_1p5mm"]
        lines.append(f"\n1.5 mm pillar: onset {pl['F_onset_N'][0]:.2g} to {pl['F_onset_N'][1]:.2g} N; at 0.5 strain "
                     f"{pl['F_at_0.5_N'][0]:.2g} to {pl['F_at_0.5_N'][1]:.2g} N; at 0.8 strain {pl['F_at_0.8_N'][0]:.2g} to "
                     f"{pl['F_at_0.8_N'][1]:.2g} N.\n")
    # frame and cell stiffness
    kmin = min(r["k_N_per_m"]["3 mm"] for c in out["classes"].values() for r in c["flat_punch_on_film"])
    kmax = max(r["k_N_per_m"]["0.05 mm"] for c in out["classes"].values() for r in c["flat_punch_on_film"])
    kmax_p = max(max(c["pillar_1p5mm"]["k_N_per_m"].values()) for c in out["classes"].values())
    k_cell = {c: (RANGE[c] / CELL_DEFL[1], RANGE[c] / CELL_DEFL[0]) for c in RANGE}
    out["stiffness"] = {"contact_min_N_per_m": kmin, "contact_max_N_per_m_punch": kmax, "contact_max_N_per_m_pillar": kmax_p,
                        "cell_stiffness_N_per_m": k_cell,
                        "note": "measure displacement at the punch (laser on the punch holder against the substrate), "
                                "not from the stage: the cell deflects more than a stiff forest does"}
    # moving mass resonance of the at-line load train (oscillation up to 100 Hz)
    m_train = (0.02, 0.1)   # kg, punch + holder + cell moving end, agent-proposed
    out["load_train_resonance_Hz"] = {c: [float(np.sqrt(k_cell[c][0] / m_train[1]) / (2 * np.pi)),
                                          float(np.sqrt(k_cell[c][1] / m_train[0]) / (2 * np.pi))] for c in k_cell}
    # in situ at growth temperature: knock-down of modulus and buckling stress at 750 C, 0.23-0.30 of room
    # temperature (Bhowmick et al. 2018, Carbon 140, 290, doi:10.1016/j.carbon.2018.09.075, dense interconnected
    # pillars in vacuum; via simulation/validation-data/forest-mechanics/forest_mechanics_temperature.csv).
    # A trend only: different material and atmosphere.
    KD = (0.23, 0.30)
    hot = {}
    for cls, d in out["classes"].items():
        for r in d["flat_punch_on_film"]:
            lo = r["F_onset_N"][0] * KD[0]
            hot.setdefault(cls, {})[f"{r['punch_d_mm']:g} mm"] = {
                "F_onset_750C_N": [lo, r["F_onset_N"][1] * KD[1]],
                "at_least_20x_noise_1N_cell": bool(lo >= 20 * NOISE["1 N (GSO-100)"])}
    out["in_situ_750C"] = {"knock_down": KD, "source": "Bhowmick2018 via Run 10 (trend only)", "classes": hot}
    (OUT / "sizing.json").write_text(json.dumps(out, indent=1))
    lines.append(f"\n## Stiffness\n\nContact stiffness of as-grown forests: {kmin:.3g} N/m (0.1 mm punch, 3 mm forest, softest class) "
                 f"to {kmax:.3g} N/m (2 mm punch, 0.05 mm forest) and {kmax_p:.3g} N/m for the 1.5 mm pillar 0.05 mm tall. "
                 f"Cell stiffness (assumed 50-150 um full-scale deflection): 1 N cell {k_cell['1 N (GSO-100)'][0]:.3g}-"
                 f"{k_cell['1 N (GSO-100)'][1]:.3g} N/m, 10 N cell {k_cell['10 N (GSO-1K)'][0]:.3g}-{k_cell['10 N (GSO-1K)'][1]:.3g} N/m.\n")
    lines.append("\n## In situ at 750 C (trend only)\n\nModulus and buckling stress taken as 0.23-0.30 of room temperature "
                 "(Bhowmick 2018, dense interconnected pillars in vacuum). Smallest punch whose onset force stays at 20x the 1 N "
                 "cell's noise:\n")
    for cls, v in out["in_situ_750C"]["classes"].items():
        ok = [k for k, x in v.items() if x["at_least_20x_noise_1N_cell"]]
        lines.append(f"- class {cls}: {ok[0] if ok else 'none'} (onset {v[ok[0]]['F_onset_750C_N'][0] * 1e3:.2g} to "
                     f"{v[ok[0]]['F_onset_750C_N'][1] * 1e3:.2g} mN)" if ok else f"- class {cls}: none")
    (OUT / "tables.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    plot(out)


def plot(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors = {"S": "#4C72B0", "L": "#55A868", "M": "#C44E52", "D": "#8172B2"}
    fig, ax = plt.subplots(figsize=(7.5, 5))
    Ds = np.array(PUNCH_D) * 1e3
    for cls, d in out["classes"].items():
        lo = [r["F_onset_N"][0] for r in d["flat_punch_on_film"]]
        hi = [r["F_at_30pct_N"][1] for r in d["flat_punch_on_film"]]
        ax.fill_between(Ds, lo, hi, color=colors[cls], alpha=0.25)
        ax.plot(Ds, [r["F_onset_N"][0] for r in d["flat_punch_on_film"]], color=colors[cls], lw=1.5,
                label=f"class {cls}: onset (low) to 30 % depth (high)")
    for c, col in (("1 N (GSO-100)", "k"), ("10 N (GSO-1K)", "0.45")):
        ax.axhline(RANGE[c], color=col, lw=1.2, ls="-")
        ax.axhline(20 * NOISE[c], color=col, lw=1.0, ls="--")
        ax.text(0.1, RANGE[c] * 1.12, f"{c} range", fontsize=8, color=col)
        ax.text(0.1, 20 * NOISE[c] * 1.12, f"{c}: 20x noise", fontsize=8, color=col)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("flat punch diameter (mm)")
    ax.set_ylabel("force (N)")
    ax.set_title("Flat punch on as-grown forests: force at buckling onset and at 30 % depth\n(simulation; c_f 1.15-1.41, +/-30 % class spread)", fontsize=9)
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=7.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "sizing_forces.png", dpi=150)


if __name__ == "__main__":
    main()
