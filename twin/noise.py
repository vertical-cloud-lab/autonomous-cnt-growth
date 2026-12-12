"""Heteroscedastic noise of the CNT twin, per output and per fidelity, sized from the literature scatter.

Three layers, as in the campaign run's virtual lab (``simulation/campaign/virtual_lab.py`` NOISE), with the sizes
and their sources:

1. **What the run really got** (input scatter, 1 sigma). Substrate temperature 2.5 K after calibration (REQ-301),
   water 15 % plus 2 ppm (bubbler and hygrometer), flows and the C2H4 fraction 1 % (MFC accuracy), preheat 5 K.
   The film (Fe, Al2O3) is NOT drawn here: the facility has already put the deposited film in the recipe
   (twin/INTERFACES.md v0.2, section 2). Where the response is steep (thin Fe, the water and tar cliffs, the
   crowding threshold), this alone makes the scatter large; where it is flat, small.
2. **Intrinsic run-to-run and stripe-to-stripe scatter** (log multipliers on the growth rate, the catalyst lifetime
   and the active tube density), sized by ``calibrate_noise`` so the standard recipe gives the height CV of
   Oliver et al. 2013's automated furnace (15 %, n = 26; Run 10 ``run_to_run_variation.csv``) and its density CV
   (23 %, n = 29), with 5 to 6 % between the stripes of one coupon (Meshot 2020: 7 to 12 % across a 4 in. wafer,
   so less across 13 mm). The lifetime scatter grows at the water, carbon and tar cliffs.
3. **Measurement**, per fidelity:

   | Fidelity | Output | 1 sigma | Source |
   |---|---|---|---|
   | all (in situ, cheap) | camera height per reading | sqrt(0.9 um^2 + (1.6 % H)^2), plus a 1 % scale error per run and a 5 % edge effect per stripe (the side camera sees the tallest edge, not the stripe mean) | ping C, REQ-401; Oliver 2013: 7.8 um on a 475 um chip, 60 um between forests |
   | all | stop time | 0.2 min plus camera noise over the rate before the stop | assumed |
   | final | optical height after growth | sqrt(2 um^2 + (2 % H)^2) | assumed (focus depth) |
   | indent and up | density from weighing | balance 0.02 mg (0.01 mg readability plus buoyancy and handling) over the forest mass on the 13 x 13 mm square, plus the height error of the volume | Run 10 ``gravimetric_balance_noise_compiled.csv``; Bedewy 2009 (0.01 mg) |
   | indent and up | axial modulus from the flat punch | 5 % instrument, 10 % forest-local, load-cell noise 0.05 mN over the force at 2 % strain, depth noise 0.1 um over the punch depth, and 0.5 x (shear share of the stiffness) x 0.5 for the assumed G / E_z in the inversion | REQ-504/505, run 6's sizing (1 N cell) and Pasternak layer; the 0.5 log SD of G is assumed |
   | indent and up | recovery | sqrt(0.03^2 + (1 um / imposed depth)^2) | virtual_lab R_meas; 1 um depth readout (REQ-505) |
   | indent_cyclic, sem | modulus retention after the cyclic block | 0.03 | assumed |
   | sem | Hermans alignment, diameter | 0.05; 8 % | virtual_lab sem_S, sem_d |

So the cheap in-situ height is the noisier one at the forest level (edge effect, scale) and the expensive
indentation carries its own heteroscedastic terms: short and soft forests give noisy moduli.
"""
from __future__ import annotations

import numpy as np

NOISE = dict(
    dT=2.5, dW=0.15, dW_abs=2.0, dQ=0.01, dTp=5.0,                     # input scatter
    run_lv=0.08, run_lt=0.10, run_ln=0.20,                             # run-to-run (log), set by calibrate_noise
    str_lv=0.04, str_lt=0.03, str_ln=0.05,                             # stripe-to-stripe within a coupon (log)
    lt_cliff=0.25,                                                     # extra lifetime scatter at the cliffs
    cam_um=0.9, cam_rel=0.016, cam_scale=0.01, cam_edge=0.05,          # in-situ camera
    opt_um=2.0, opt_rel=0.02,                                          # ex-situ optical (final)
    bal_mg=0.02, area_cm2=1.3 * 1.3,                                   # weighing
    E_inst=0.05, E_local=0.10, F_noise_N=5e-5, z_noise_um=0.1, E_strain=0.02,   # indenter
    E_shear=0.5,                                   # log SD of the true G / E_z about the assumed ratio (assumed)
    R_meas=0.03, R_depth_um=1.0,
    cyc_meas=0.03, sem_S=0.05, sem_d=0.08,
    t_term_min=0.2,
)
FIDELITIES = ("insitu", "final", "indent", "indent_cyclic", "sem")
MEASURED = {
    "insitu": {"H_um", "terminated", "t_term_min"},
    "final": {"H_um"},
    "indent": {"H_um", "terminated", "t_term_min", "rho_g_cm3", "E_MPa", "R_recovery"},
    "indent_cyclic": {"H_um", "terminated", "t_term_min", "rho_g_cm3", "E_MPa", "R_recovery", "cyc_retention"},
    "sem": {"H_um", "terminated", "t_term_min", "rho_g_cm3", "E_MPa", "R_recovery", "cyc_retention", "S_align",
            "d_o_nm"},
}


def perturb_inputs(x, rng, n=NOISE):
    """One draw of what a run really got around its recipe (10,), film excluded (the facility's)."""
    xp = np.array(x, float, copy=True)
    xp[0] += rng.normal(0, n["dT"])
    xp[6] = max(xp[6] * np.exp(rng.normal(0, n["dW"])) + rng.normal(0, n["dW_abs"]), 0.3)
    xp[7] *= np.exp(rng.normal(0, n["dQ"]))
    xp[3] *= np.exp(rng.normal(0, n["dQ"]))
    if xp[8] > 100.0:
        xp[8] += rng.normal(0, n["dTp"])
    return xp


def camera_sigma(H, n=NOISE):
    return np.sqrt(n["cam_um"] ** 2 + (n["cam_rel"] * np.asarray(H, float)) ** 2)


def modulus_rel_sigma(E_col_MPa, H_um, a_mm, shear_frac=0.0, n=NOISE):
    """Relative 1 sigma of the axial modulus the at-line punch reports: instrument, forest-local, load-cell and depth
    terms on the stiffness (E_col: the column-equivalent modulus, which sets the force at the test strain), plus the
    inversion's error from the assumed shear ratio, 0.5 x (shear share of the stiffness) x E_shear, since the shear
    term goes as sqrt(G)."""
    E = np.asarray(E_col_MPa, float)
    F = E * 1e6 * n["E_strain"] * np.pi * (np.asarray(a_mm, float) * 1e-3) ** 2      # N at the test strain
    depth = n["E_strain"] * np.maximum(np.asarray(H_um, float), 1e-6)                  # um
    return np.sqrt(n["E_inst"] ** 2 + n["E_local"] ** 2 + (n["F_noise_N"] / np.maximum(F, 1e-12)) ** 2
                   + (n["z_noise_um"] / depth) ** 2 + (0.5 * np.asarray(shear_frac, float) * n["E_shear"]) ** 2)


def recovery_sigma(H_um, strain, n=NOISE):
    depth = np.maximum(np.asarray(strain, float) * np.asarray(H_um, float), 1e-6)
    return np.sqrt(n["R_meas"] ** 2 + (n["R_depth_um"] / depth) ** 2)


def density_sigma(rho, H_um, n=NOISE):
    """Absolute 1 sigma (g/cm^3) of a coupon density from weighing: balance noise over the forest mass."""
    m_mg = np.asarray(rho, float) * np.maximum(np.asarray(H_um, float), 1e-6) * 1e-4 * n["area_cm2"] * 1e3
    return np.asarray(rho, float) * np.sqrt((n["bal_mg"] / np.maximum(m_mg, 1e-9)) ** 2 + 0.02 ** 2)
