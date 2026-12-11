#!/usr/bin/env python3
"""Cross-check of forest mechanics (Run 6), infiltration (Run 7), reactive MD (Run 8), mesoscale forests and
termination fits (Run 9), the growth-kinetics model and the published data gathered in Run 10.

Integration pass of the simulation wave. Reads the committed outputs of those runs (JSON, CSV, Markdown tables)
wherever a number is stored there; numbers that exist only in prose are constants below, each with the file and
line it comes from (checked at run time: the script stops if the quoted text is no longer on that line).

Labels used in every table: [sim] simulation output of a run, [hand] arithmetic done here or in a run's prose,
[pub] published data (as extracted by Run 6, 9 or 10).

Writes, next to this file:
  out/crosscheck.json    every computed number, with its inputs
  out/tables.md          the tables the README quotes (the README must contain each row; --check-readme)
  fig_crosscheck.png     punch force against punch diameter, modulus and stress against density

Run from anywhere:  python simulation/integration/xcheck-forest-growth-md/crosscheck.py [--check-readme]
Needs numpy, pandas, matplotlib (scipy not used). About 5 s.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"

KB_EV = 8.617333262e-5      # eV/K
R_GAS = 8.314462618         # J/(mol K)
EV_PER_KJMOL = 1.0 / 96.485

# ---------------------------------------------------------------------------------------------------------------
# File paths (relative to the repository root)
# ---------------------------------------------------------------------------------------------------------------
R6 = "simulation/forest-mechanics"
R7 = "simulation/infiltration"
R8 = "simulation/md"
R9 = "simulation/mesoscale"
GK = "simulation/growth-kinetics"
R10 = "simulation/validation-data"

F = {
    "r6_sizing": f"{R6}/out/sizing/sizing.json",
    "r6_tables": f"{R6}/out/sizing/tables.md",
    "r6_cal": f"{R6}/out/calibration/summary.json",
    "r6_caldata": f"{R6}/literature/calibration-data.csv",
    "r6_readme": f"{R6}/README.md",
    "r6_pathak": f"{R6}/out/cyclic/pathak2013.json",
    "r6_sizing_py": f"{R6}/cases/sizing.py",
    "r7_cases": f"{R7}/out/cases.json",
    "r7_params": f"{R7}/params.py",
    "r7_signals": f"{R7}/out/signals.json",
    "r7_cal": f"{R7}/out/calibrate_byu.json",
    "r7_kin": f"{R7}/out/kinetics_check.md",
    "r7_diff": f"{R7}/out/diffusivity_check.json",
    "r7_readme": f"{R7}/README.md",
    "r8_arr": f"{R8}/runner/out/arrhenius.json",
    "r8_drag": f"{R8}/bench/out/islam2016_drag.json",
    "r8_readme": f"{R8}/README.md",
    "r9_summary": f"{R9}/out/forest/summary.json",
    "r9_rate": f"{R9}/out/forest/rate_series.json",
    "r9_punch": f"{R9}/out/forest/punch_forces.csv",
    "r9_cov": f"{R9}/out/forest/punch_coverage.csv",
    "r9_lit": f"{R9}/data/forest_modulus_literature.csv",
    "r9_disc": f"{R9}/out/termination/discrimination.json",
    "r9_disc_py": f"{R9}/termination/discriminate.py",
    "r9_fits": f"{R9}/out/termination/published_fits.json",
    "r9_readme": f"{R9}/README.md",
    "r9_handoff": f"{R9}/HANDOFF.md",
    "gk_json": f"{GK}/out/kinetics.json",
    "gk_txt": f"{GK}/out/kinetics.txt",
    "r10_req": f"{R10}/synthesis/out/requirement_checks.md",
    "r10_handoff": f"{R10}/HANDOFF.md",
    "r10_yag": f"{R10}/forest-mechanics/yaglioglu2012_fixed_vs_floating_catalyst.csv",
    "r10_ceb": f"{R10}/forest-mechanics/cebeci2014_modulus_vs_volume_fraction.csv",
    "r10_bri": f"{R10}/forest-mechanics/brieland2014_ald_modulus_strength_vs_density.csv",
    "r10_temp": f"{R10}/forest-mechanics/forest_mechanics_temperature.csv",
    "r10_fmc": f"{R10}/forest-mechanics/forest_mechanics_compiled.csv",
    "r10_byu_dens": f"{R10}/growth/byu_forest_density.csv",
    "r10_byu_growth": f"{R10}/growth/byu_baseline_growth.csv",
    "r10_li2016": f"{R10}/growth/li2016_fig8.csv",
    "r10_bedewy09": f"{R10}/growth/bedewy2009_fig3_mass_density_kinetics.csv",
    "r10_bedewy11": f"{R10}/growth/gravimetric_bedewy2011_fig6_areal_mass_kinetics.csv",
    "r10_gkT": f"{R10}/growth/growth_kinetics_vs_T_compiled.csv",
    "r10_pyc": f"{R10}/infiltration/pyc_deposition_rate_ethylene_compiled.csv",
    "r10_kane": f"{R10}/infiltration/kane2018_knudsen_diffusion_in_forest.csv",
    "r10_cfe": f"{R10}/md-mesoscale/carbon_in_iron_diffusion_reference.csv",
    "r3_readme": "simulation/gas-chemistry/README.md",
    "growth_sizing": "design/growth/analysis/out/sizing.md",
    "reqs": "requirements/requirements.yaml",
}


# ---------------------------------------------------------------------------------------------------------------
# Citation helpers: every cited line is found (or checked) in the file at run time
# ---------------------------------------------------------------------------------------------------------------
_lines_cache: dict[str, list[str]] = {}


def _lines(rel: str) -> list[str]:
    if rel not in _lines_cache:
        _lines_cache[rel] = (ROOT / rel).read_text(encoding="utf-8").splitlines()
    return _lines_cache[rel]


def loc(key: str, needle: str, after: str | None = None) -> str:
    """'path:line' of the first line containing `needle` (after the first line containing `after`, if given)."""
    rel = F.get(key, key)
    lines = _lines(rel)
    start = 0
    if after is not None:
        for i, ln in enumerate(lines):
            if after in ln:
                start = i
                break
        else:
            raise SystemExit(f"anchor not found: {after!r} in {rel}")
    for i in range(start, len(lines)):
        if needle in lines[i]:
            return f"{rel}:{i + 1}"
    raise SystemExit(f"citation not found: {needle!r} in {rel}")


def at(key: str, line: int, needle: str) -> str:
    """Check that `needle` is on `line` of the file and return 'path:line' (for prose constants)."""
    rel = F.get(key, key)
    lines = _lines(rel)
    if line > len(lines) or needle not in lines[line - 1]:
        raise SystemExit(f"prose constant moved: {needle!r} not on {rel}:{line}")
    return f"{rel}:{line}"


def short(c: str) -> str:
    """Shorter citation for tables: drop the leading 'simulation/'."""
    return c.replace("simulation/", "")


def rd_csv(key: str) -> pd.DataFrame:
    return pd.read_csv(ROOT / F[key], comment="#")


def rd_json(key: str):
    return json.loads((ROOT / F[key]).read_text())


def g(x: float, n: int = 3) -> str:
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "n/a"
    if x == 0:
        return "0"
    return f"{x:.{n}g}"


def pct(a: float, b: float) -> str:
    """Difference of a from b, absolute (same units) and in % of b."""
    return f"{g(a - b)} ({(a - b) / b * 100:+.0f} %)"


def fac(a: float, b: float) -> str:
    return f"x{a / b:.2g}"


TABLES: dict[str, list[list[str]]] = {}
HEADER = ["quantity", "run X value (file:line)", "run Y or data value (file:line)", "difference",
          "within stated uncertainty?", "which should move, and corrected value"]
RESULTS: dict[str, object] = {}


def row(table: str, *cells: str) -> None:
    assert len(cells) == len(HEADER), (table, cells)
    TABLES.setdefault(table, []).append([c.replace("|", "/").replace("\n", " ") for c in cells])


def area(d_mm: float) -> float:
    return math.pi * (d_mm * 1e-3 / 2) ** 2


PUNCH = [0.1, 0.25, 0.5, 1.0, 2.0]

# ===============================================================================================================
# (d) Forest mechanics: Run 6 against Run 9 and the published data
# ===============================================================================================================
siz = rd_json("r6_sizing")
cal6 = rd_json("r6_cal")
CF = tuple(siz["assumptions"]["constraint_factor"])
SPREAD = siz["assumptions"]["spread"]
NOISE_1N = siz["assumptions"]["noise_N"]["1 N (GSO-100)"]
cls6 = {}
for c, d in siz["classes"].items():
    m = re.search(r"([0-9.]+) g/cm3", d["label"])
    cls6[c] = dict(label=d["label"], rho=float(m.group(1)) if m else float("nan"), E=d["E_z_MPa"],
                   onset=d["onset_stress_MPa"], s30=d["stress_MPa_at"]["0.30"],
                   cite_label=loc("r6_sizing", d["label"]),
                   cite_E=loc("r6_sizing", '"E_z_MPa"', after=d["label"]),
                   cite_on=loc("r6_sizing", '"onset_stress_MPa"', after=d["label"]),
                   punch={p["punch_d_mm"]: (p["F_onset_N"], p["F_at_30pct_N"]) for p in d["flat_punch_on_film"]})
RESULTS["run6_classes"] = {c: {k: v for k, v in d.items() if not k.startswith("cite") and k != "punch"}
                           for c, d in cls6.items()}

# Run 6 internal: is F_onset = c_f sigma A (1 +/- spread)? (check of the basis)
n_basis = 0
for chk in cls6.values():
    for pd_, (f_on, _) in chk["punch"].items():
        lo = CF[0] * (1 - SPREAD) * chk["onset"] * 1e6 * area(pd_)
        hi = CF[1] * (1 + SPREAD) * chk["onset"] * 1e6 * area(pd_)
        assert abs(lo - f_on[0]) / lo < 1e-6 and abs(hi - f_on[1]) / hi < 1e-6, (pd_, f_on, lo, hi)
        n_basis += 1
RESULTS["run6_force_basis"] = ("F = c_f sigma A (1 +/- spread), c_f = %s, spread = %s (reproduced to 1e-6 for all %d class and punch pairs)"
                               % (CF, SPREAD, n_basis))

# Published modulus and strength against density (Run 10 CSVs, Run 9 literature table)
yag = rd_csv("r10_yag")
ceb = rd_csv("r10_ceb")
bri = rd_csv("r10_bri")
lit9 = rd_csv("r9_lit")


def slope(x, y):
    x, y = np.log(np.asarray(x, float)), np.log(np.asarray(y, float))
    return float(np.polyfit(x, y, 1)[0])


yag_rho = yag.density_kg_m3.to_numpy() / 1000
exp_pub = {
    "Yaglioglu 2012 E, fixed catalyst (2 forests)": slope(yag_rho[:2], yag.modulus_MPa[:2]),
    "Yaglioglu 2012 yield, fixed catalyst (2 forests)": slope(yag_rho[:2], yag.yield_strength_MPa[:2]),
    "Yaglioglu 2012 yield, all three (fixed and floating)": slope(yag_rho, yag.yield_strength_MPa),
    "Cebeci 2014 E, Berkovich (as grown and densified)": slope(ceb[ceb.indenter == "Berkovich"].density_g_cm3,
                                                               ceb[ceb.indenter == "Berkovich"].modulus_MPa),
    "Cebeci 2014 E, spherical (as grown and densified)": slope(ceb[ceb.indenter == "spherical"].density_g_cm3,
                                                               ceb[ceb.indenter == "spherical"].modulus_MPa),
    "Brieland-Shoultz 2014 E, ALD-coated (8 points)": slope(bri.density_kg_m3, bri.modulus_GPa),
}
bs = bri[bri.strength_MPa.notna()]
exp_pub["Brieland-Shoultz 2014 strength, ALD-coated (5 points)"] = slope(bs.strength_density_kg_m3, bs.strength_MPa)
mis = lit9[lit9.source_key.str.startswith("misra2011")].copy()
mis["E"] = pd.to_numeric(mis.modulus_MPa)
mis["s50"] = pd.to_numeric(mis.buckling_or_plateau_stress_MPa)
exp_pub["Misra 2011 stress at 50 % strain (6 forests)"] = slope(mis.mass_density_g_cm3, mis.s50)
exp_pub["Misra 2011 modulus (6 forests)"] = slope(mis.mass_density_g_cm3, mis.E)
RESULTS["published_density_exponents"] = exp_pub

r9s = rd_json("r9_summary")
exp9 = {k: r9s[k]["b"] for k in r9s if k.startswith("exponent_")}
RESULTS["run9_exponents"] = exp9
e6_E = slope([cls6["M"]["rho"], cls6["D"]["rho"]], [cls6["M"]["E"], cls6["D"]["E"]])
e6_s = slope([cls6["M"]["rho"], cls6["D"]["rho"]], [cls6["M"]["onset"], cls6["D"]["onset"]])
RESULTS["run6_exponents_M_to_D"] = {"E": e6_E, "onset": e6_s}

T = "D1"
pub_s_lo = min(exp_pub["Yaglioglu 2012 yield, all three (fixed and floating)"],
               exp_pub["Misra 2011 stress at 50 % strain (6 forests)"])
row(T, "stress-density exponent, peak and mean 1-2 % [sim]",
    f"Run 9 n_A^{g(exp9['exponent_peak_stress_MPa_vs_nA_amp40'], 3)} to n_A^{g(exp9['exponent_mean_1_2pct_MPa_vs_nA_amp40'], 3)} (waviness 40 A), "
    f"n_A^{g(exp9['exponent_peak_stress_MPa_vs_nA_amp10'], 3)} (10 A); 5 m/s, rate-dominated ({short(loc('r9_summary', 'exponent_peak_stress_MPa_vs_nA_amp40'))})",
    f"[pub, hand fit] Yaglioglu 2012 yield {g(exp_pub['Yaglioglu 2012 yield, all three (fixed and floating)'], 2)} ({short(F['r10_yag'])}); "
    f"Misra 2011 stress at 50 % {g(exp_pub['Misra 2011 stress at 50 % strain (6 forests)'], 2)} ({short(F['r9_lit'])}); "
    f"Brieland-Shoultz strength {g(exp_pub['Brieland-Shoultz 2014 strength, ALD-coated (5 points)'], 2)} (coating, {short(F['r10_bri'])}); "
    f"[sim] Run 6 onset M to D {g(e6_s, 2)} ({short(cls6['M']['cite_label'])}, {short(cls6['D']['cite_label'])})",
    f"exponent 1.0 against {g(pub_s_lo, 2)} to {g(exp_pub['Brieland-Shoultz 2014 strength, ALD-coated (5 points)'], 2)} (published); Run 6's M to D pair 0.95",
    "no for the published sets; yes for Run 6's pair (Raney's H2 series also changes tube diameter, so it is not a pure density series)",
    "neither: Run 9's exponent holds at 5 m/s only (README 4.2 says so); compare after ORC phase 1. Do not extrapolate Run 6 classes along n_A^1")
row(T, "modulus-density exponent [sim]",
    f"Run 9 E_initial n_A^{g(exp9['exponent_E_initial_MPa_vs_nA_amp40'], 2)} (40 A), n_A^{g(exp9['exponent_E_initial_MPa_vs_nA_amp10'], 3)} (10 A) "
    f"({short(loc('r9_summary', 'exponent_E_initial_MPa_vs_nA_amp40'))}); Run 6 M to D {g(e6_E, 3)}",
    f"[pub, hand fit] Cebeci 2014 {g(exp_pub['Cebeci 2014 E, spherical (as grown and densified)'], 2)} (spherical) to "
    f"{g(exp_pub['Cebeci 2014 E, Berkovich (as grown and densified)'], 2)} (Berkovich) ({short(F['r10_ceb'])}); "
    f"Yaglioglu fixed catalyst {g(exp_pub['Yaglioglu 2012 E, fixed catalyst (2 forests)'], 2)}; Misra {g(exp_pub['Misra 2011 modulus (6 forests)'], 2)}; "
    f"Brieland-Shoultz {g(exp_pub['Brieland-Shoultz 2014 E, ALD-coated (8 points)'], 2)}",
    f"Run 9 about 1 against 1.5 to 2.8; Run 6 {g(e6_E, 2)} inside the published range",
    "Run 6: yes. Run 9: no (rate-dominated)",
    "Run 9 (phase 1 quasi-static values); Run 6 unchanged")
yf = yag[yag.recipe == "floating catalyst"].iloc[0]
row(T, "modulus of a dense floating-catalyst forest at 0.2 to 0.26 g/cm3 [sim against pub]",
    f"Run 6 class D {g(cls6['D']['E'])} MPa at {g(cls6['D']['rho'])} g/cm3 (Raney 2012) ({short(cls6['D']['cite_E'])})",
    f"[pub] Yaglioglu 2012 floating {g(yf.modulus_MPa)} MPa at {g(yf.density_kg_m3 / 1000)} g/cm3 ({short(loc('r10_yag', 'floating catalyst,200'))}); "
    f"Misra 2011 {g(mis.E.min())} to {g(mis.E.max())} MPa at {g(mis.mass_density_g_cm3.min())} to {g(mis.mass_density_g_cm3.max())} g/cm3 ({short(loc('r9_lit', 'misra2011_blue_0.5'))})",
    f"class D {fac(cls6['D']['E'], yf.modulus_MPa)} Yaglioglu, {fac(cls6['D']['E'], mis.E.max())} Misra's stiffest; published spread x{yf.modulus_MPa / mis.E.min():.0f} over 0.14 to 0.26 g/cm3",
    f"yes: inside the published spread (x{yf.modulus_MPa / mis.E.min():.0f}); the sources disagree, not Run 6",
    "none (calibration matches its own source); Run 6's +/-30 % class spread is narrower than the published scatter")
row(T, "first-buckle / yield stress of a dense floating-catalyst forest [sim against pub]",
    f"Run 6 class D onset {g(cls6['D']['onset'])} MPa ({short(cls6['D']['cite_on'])})",
    f"[pub] Yaglioglu 2012 floating yield {g(yf.yield_strength_MPa)} MPa at {g(yf.density_kg_m3 / 1000)} g/cm3 ({short(loc('r10_yag', 'floating catalyst,200'))})",
    f"{pct(cls6['D']['onset'], yf.yield_strength_MPa)}, x{yf.yield_strength_MPa / cls6['D']['onset']:.1f}",
    "no (Run 6 states +/-30 % class spread)",
    f"Run 6: add Yaglioglu's forest as an upper bound for floating-catalyst forests: with c_f 1.15 to 1.41 it needs "
    f"{g(CF[0] * yf.yield_strength_MPa * 1e6 * area(1.0), 2)} to {g(CF[1] * yf.yield_strength_MPa * 1e6 * area(1.0), 2)} N at onset on the 1 mm punch "
    f"(class D: {g(cls6['D']['punch'][1.0][0][0], 2)} to {g(cls6['D']['punch'][1.0][0][1], 2)} N), so the 10 N cell limit moves from the 2 mm to the 1 mm punch for such forests")
# BYU-like forests: low-density fixed catalyst
yfx = yag[yag.recipe.str.startswith("fixed")]
s_min = float(yfx.yield_strength_MPa.min())
row(T, "softest class against low-density fixed-catalyst forests like BYU's [sim against pub]",
    f"Run 6 class S {g(cls6['S']['rho'])} g/cm3, E {g(cls6['S']['E'])} MPa, onset {g(cls6['S']['onset'])} MPa (softest of four) ({short(cls6['S']['cite_label'])})",
    f"[pub] Yaglioglu 2012 fixed catalyst {g(yfx.density_kg_m3.min() / 1000)} to {g(yfx.density_kg_m3.max() / 1000)} g/cm3: E {g(yfx.modulus_MPa.min())} to "
    f"{g(yfx.modulus_MPa.max())} MPa, yield {g(s_min)} to {g(yfx.yield_strength_MPa.max())} MPa ({short(loc('r10_yag', 'fixed catalyst Ar anneal,'))}); "
    f"BYU forests 0.004 to 0.018 g/cm3 (table E1)",
    f"class S is {cls6['S']['rho'] / 0.018:.0f} to {cls6['S']['rho'] / 0.004:.0f}x denser than BYU forests; its onset is x{cls6['S']['onset'] / s_min:.1f} Yaglioglu's weakest",
    "no: the instrument's own forests are below Run 6's calibrated range",
    f"Run 6: add a low-density fixed-catalyst class (Yaglioglu 2012). Onset force at {g(s_min)} MPa, c_f 1.15 to 1.41: "
    + "; ".join(f"{p:g} mm {g(CF[0] * s_min * 1e6 * area(p) * 1e3, 2)} to {g(CF[1] * s_min * 1e6 * area(p) * 1e3, 2)} mN" for p in (0.1, 0.25, 0.5))
    + f" (20x the 1 N cell's noise is {g(20 * NOISE_1N * 1e3)} mN), so BYU-like forests need the 0.25 mm punch or larger at room temperature")
RESULTS["byu_like_onset_mN"] = {p: [CF[0] * s_min * 1e6 * area(p) * 1e3, CF[1] * s_min * 1e6 * area(p) * 1e3] for p in PUNCH}

# --- D2: punch forces per diameter on one basis -----------------------------------------------------------------
pf9 = rd_csv("r9_punch")


def r9cite(p):
    for i, ln in enumerate(_lines(F["r9_punch"])):
        if ln.startswith(f"{p:g},") and "buckling min" in ln:
            return f"{F['r9_punch']}:{i + 1}"
    raise SystemExit(f"punch_forces.csv row not found for {p}")


def r9force(p, key):
    r = pf9[(np.isclose(pf9.punch_mm, p)) & (pf9.case.str.startswith(key))]
    return float(r.force_N.iloc[0])


# Run 10 table C (requirement_checks.md): stress per source, as-grown forests only (Bhowmick is interconnected)
req_lines = _lines(F["r10_req"])
r10C = []
for i, ln in enumerate(req_lines):
    m = re.match(r"\| (Abadi2012|Abadi2013|Pathak2013|Poelma2014|Bhowmick2018) \| (.+?) \| ([0-9.]+) \| ([0-9.]*) \| ([0-9]*) \|", ln)
    if m:
        r10C.append(dict(src=m.group(1), what=m.group(2), stress=float(m.group(3)),
                         T=float(m.group(5)) if m.group(5) else 25.0, line=i + 1))
asg = [r for r in r10C if r["src"] != "Bhowmick2018" and "adhesion" not in r["what"]]
r10_lo, r10_hi = min(r["stress"] for r in asg), max(r["stress"] for r in asg)
r10_lo_c = f"{F['r10_req']}:{[r for r in asg if r['stress'] == r10_lo][0]['line']}"
r10_hi_c = f"{F['r10_req']}:{[r for r in asg if r['stress'] == r10_hi][0]['line']}"
b9 = r9s["punch"]["buckling_or_plateau_min_median_max_n"]
on6 = {c: d["onset"] for c, d in cls6.items()}
T = "D2"
d2 = {}
for p in PUNCH:
    A = area(p)
    lo6 = min(d["punch"][p][0][0] for d in cls6.values())
    hi6 = max(d["punch"][p][0][1] for d in cls6.values())
    lo9, hi9 = r9force(p, "buckling min"), r9force(p, "buckling max")
    lo10, hi10 = r10_lo * 1e6 * A, r10_hi * 1e6 * A
    d2[p] = dict(run6_onset_N=[lo6, hi6], run6_sigmaA_N=[min(on6.values()) * 1e6 * A, max(on6.values()) * 1e6 * A],
                 run9_N=[lo9, hi9], run10_N=[lo10, hi10], yaglioglu_fixed_N=[s_min * 1e6 * A, float(yfx.yield_strength_MPa.max()) * 1e6 * A])
    row(T, f"onset / buckling force, {p:g} mm flat punch (N)",
        f"[sim] Run 6, four classes, c_f sigma A (1 +/- 0.3): {g(lo6, 2)} to {g(hi6, 2)}; same stresses as sigma A: "
        f"{g(d2[p]['run6_sigmaA_N'][0], 2)} to {g(d2[p]['run6_sigmaA_N'][1], 2)} ({short(loc('r6_tables', f'| {p:g} |', after='## Class S'))})",
        f"[pub, hand] Run 9 sigma A {g(lo9, 2)} to {g(hi9, 2)} ({short(r9cite(p))}); "
        f"Run 10 sigma A {g(lo10, 2)} to {g(hi10, 2)} ({short(r10_lo_c)}, {short(r10_hi_c)})",
        f"basis: Run 6 = c_f (1 +/- 0.3) = {CF[0] * (1 - SPREAD):.2f} to {CF[1] * (1 + SPREAD):.2f} x sigma A; stress ranges differ (below)",
        "the bases differ by 0.80 to 1.83; the stress ranges overlap only between 0.85 and 1.3 MPa",
        "all three: state F = c_f sigma A with c_f = 1.15 (Lu 2012, measured) for a punch on a continuous forest; sigma A for pillars")
row(T, "buckling / plateau stress range used (MPa)",
    f"[sim] Run 6 class onsets {g(min(on6.values()))} to {g(max(on6.values()))} ({short(cls6['S']['cite_on'])}, {short(cls6['D']['cite_on'])})",
    f"[pub] Run 9 {g(b9[0])} to {g(b9[2])} (median {g(b9[1])}, {b9[3]} forests; {short(loc('r9_summary', 'buckling_or_plateau_min_median_max_n'))}); "
    f"Run 10 {g(r10_lo)} to {g(r10_hi)} ({len(asg)} as-grown rows; {short(r10_lo_c)})",
    f"lower ends differ x{b9[0] / r10_lo:.1f} (Run 9 against Run 10); union of all three runs' sources {g(s_min)} (Yaglioglu) to {g(b9[2])} MPa",
    "no: each run's table misses sources the others have (Run 9 drops Pathak 2013, no height in its table; Run 10 lacks Gheitaghy 2020 and Misra 2011; neither run's punch table uses Yaglioglu's yields)",
    f"Run 9 and Run 10: use the union {g(s_min)} to {g(b9[2])} MPa (and Misra's 10 to 30 MPa at 50 % strain) for the REQ-504 rule")

# --- D3: constraint factor and the 20-of-22 coverage ------------------------------------------------------------
cov = rd_csv("r9_cov")


def coverage(cf_large: float, cf_small: float = 1.0):
    n_ok, fails = 0, []
    for _, r in cov.iterrows():
        ok = False
        for p in PUNCH:
            A = area(p)
            if cf_small * r.smallest_signal_MPa * 1e6 * A >= 1e-3 and cf_large * r.largest_stress_MPa * 1e6 * A <= 1.0:
                ok = True
                break
        n_ok += ok
        if not ok:
            fails.append(r.source_key)
    return n_ok, fails


cov1 = coverage(1.0)
assert cov1[0] == r9s["punch_coverage"]["n_with_a_working_punch"], cov1   # reproduces Run 9's 20 of 22
cov115, cov141 = coverage(CF[0]), coverage(CF[1])
cov141s = coverage(CF[1] * (1 + SPREAD))
RESULTS["coverage"] = {"c_f=1 (Run 9)": cov1, "c_f=1.15": cov115, "c_f=1.41": cov141, "c_f=1.41*1.3": cov141s}
T = "D3"
row(T, "force basis for a flat punch on a continuous forest",
    f"[sim] Run 6 c_f = {CF[0]} to {CF[1]} ({short(loc('r6_sizing', '\"constraint_factor\"'))}); model 1.3 to 1.4 in the blind Lu 2012 check "
    f"({short(at('r6_readme', 59, 'Constraint factor 1.3 to 1.4'))})",
    f"Run 9 F = sigma A (punch_forces.csv reproduces sigma pi a^2 exactly, e.g. 0.85 MPa on 0.5 mm = {g(r9force(0.5, 'buckling min'), 4)} N, "
    f"{short(loc('r9_punch', 'buckling min', after='0.5,'))}); Run 10 the same ({short(loc('r10_req', 'Force each punch needs'))}); "
    f"[pub] Lu 2012 measured 1.15 ({short(loc('r6_caldata', 'constraint factor P_m / sigma_y'))})",
    f"+15 to +41 % on every Run 9 and Run 10 punch force",
    "no for a continuous forest (Lu 2012's 1.15 is measured); yes for pillars (Poelma 2014, F proportional to A^1.02, Run 6 README:61)",
    "Run 9 and Run 10 (multiply by 1.15 for punches on continuous forests); Run 6's model 1.3 to 1.4 is 20 % high and should use 1.15 as its central value")
row(T, "forests covered within 1 N by at least one REQ-504 punch (Run 9's rule)",
    f"[hand on pub] Run 9: {cov1[0]} of {len(cov)} (reproduced here; {short(loc('r9_summary', 'n_with_a_working_punch'))})",
    f"[hand] with c_f 1.15: {cov115[0]} of {len(cov)}; with 1.41: {cov141[0]} of {len(cov)}; with 1.41 x 1.3 (Run 6's upper basis): {cov141s[0]} of {len(cov)}",
    f"{cov1[0] - cov141s[0]} forests lost at Run 6's upper basis (lost: {', '.join(sorted(set(cov141s[1]) - set(cov1[1]))) or 'none'})",
    "partly: 20 of 22 holds at the measured 1.15" if cov115[0] == cov1[0] else f"no: {cov115[0]} of {len(cov)} at the measured 1.15",
    "Run 9's HANDOFF REQ-504 evidence: quote the coverage at c_f = 1.15 next to the sigma A number")

# --- D4: load cells and the softest forest ------------------------------------------------------------------------
pmods = r9s["punch"]["E_min_median_max_n"]
soft10 = 1.7
soft10_c = loc("r10_req", "Softest published forest modulus here: 1.7 MPa")
works = {r.source_key: [p for p in PUNCH if r.smallest_signal_MPa * 1e6 * area(p) >= 1e-3 and r.largest_stress_MPa * 1e6 * area(p) <= 1.0]
         for _, r in cov.iterrows()}
only2 = sorted(k for k, v in works.items() if v == [2.0])
only2_text = "no forest needs the 2 mm punch alone" if not only2 else f"{len(only2)} forests need the 2 mm punch alone ({', '.join(only2)})"
RESULTS["run9_working_punches_cf1"] = works
T = "D4"
row(T, "softest published as-grown forest modulus (MPa)",
    f"[pub] Run 9: {g(pmods[0])} (Tong 2005, 500 um; {short(loc('r9_cov', 'tong2005_500um'))}); median {g(pmods[1])}, {pmods[3]} forests",
    f"[pub] Run 10: {g(soft10)} (Cebeci 2014 Berkovich; {short(soft10_c)}); Run 10's own Yaglioglu CSV has {g(yfx.modulus_MPa.min())}",
    f"x{soft10 / pmods[0]:.1f}",
    "no: Run 10's check does not include Tong 2005/2008 (0.23 to 0.25 MPa), which Run 9 has",
    f"Run 10: add Tong or state why it is excluded. Force at 1 % strain, 0.1 mm punch: {g(pmods[0] * 1e6 * 0.01 * area(0.1) * 1e3, 2)} mN (Run 9) against "
    f"{g(soft10 * 1e6 * 0.01 * area(0.1) * 1e3, 3)} mN (Run 10); for E = 0.225 MPa only the 1 and 2 mm punches reach 1 mN "
    f"({g(pmods[0] * 1e6 * 0.01 * area(1.0) * 1e3, 3)} and {g(pmods[0] * 1e6 * 0.01 * area(2.0) * 1e3, 3)} mN), not 'the 0.25 mm punch or larger' (Run 10 H10)")
row(T, "detection rule and noise",
    f"[sim] Run 6: 20x the cell noise, 1 N cell {g(NOISE_1N * 1e3)} mN, 10 N cell {g(siz['assumptions']['noise_N']['10 N (GSO-1K)'] * 1e3)} mN ({short(loc('r6_sizing', '\"noise_N\"'))})",
    f"Run 9: smallest signal 1 mN = 20 steps of 0.05 mN ({short(at('r9_readme', 342, '20 resolution steps'))}); REQ-501: 0.05 mN resolution ({short(loc('reqs', '0.1 mN to 1 N with 0.05 mN resolution'))})",
    "same (1 mN)", "yes", "none")
row(T, "which punch in situ (1 N cell)",
    f"[sim] Run 6: onset within the 1 N cell for punches up to 1 mm (soft, LPCVD) and 0.5 mm (floating catalyst) ({short(at('r6_readme', 18, 'Does the 1 N cell'))})",
    f"Run 9: 1 or 2 mm for soft forests, 0.1 to 0.5 mm for 0.85 to 2.5 MPa ({short(at('r9_handoff', 13, 'Keep REQ-501'))}); "
    f"Run 10: 0.1 to 1 mm in situ, 2 mm at-line only ({short(at('r10_handoff', 198, 'In situ (1 N), use the 0.1 to 1 mm punches'))})",
    "Run 9 keeps the 2 mm punch in situ for soft forests; Run 10 moves it at-line",
    f"yes once Run 9's coverage is read per punch: {only2_text} (per-punch counts "
    + ", ".join(f"{k} {v}" for k, v in r9s['punch_coverage']['per_punch_count'].items()) + ")",
    "none needed; say in REQ-504 that 1 mm covers the softest forests in situ (1.77 mN at 1 % strain on E = 0.225 MPa)")

# --- D5: recovery and loss coefficient ----------------------------------------------------------------------------
fmc = rd_csv("r10_fmc")
pk = rd_json("r6_pathak")
T = "D5"
r9_rec = [f["recovery_fraction"] for f in r9s["forests"] if f.get("recovery_fraction") is not None]
r9_loss = [f["loss_coefficient"] for f in r9s["forests"] if f.get("loss_coefficient") is not None]
cal_rec = {c: cal6[c]["final_run"]["recovery_fraction"] for c in cal6}
cal_dis = {c: cal6[c]["final_run"]["dissipated_fraction"] for c in cal6}
row(T, "dissipated fraction of the loading work (Run 9 calls it loss coefficient)",
    f"[sim] Run 9 {g(min(r9_loss), 2)} to {g(max(r9_loss), 2)} at 5 m/s to 15 % strain ({short(loc('r9_summary', '\"loss_coefficient\"'))}); "
    f"Run 6 calibrated S {g(cal_dis['S'], 2)}, L {g(cal_dis['L'], 2)}, M {g(cal_dis['M'], 2)}, D {g(cal_dis['D'], 2)} ({short(loc('r6_cal', '\"dissipated_fraction\"'))})",
    f"[pub] Lu 2012 70 to 80 % to strain 0.133 ({short(loc('r6_caldata', 'fraction of input work dissipated'))}); "
    f"Pathak 2013 JMR 'loss coefficient' 0.05 (different definition; {short(loc('r6_caldata', 'recovery, loss coefficient, modulus at strain 0.5'))})",
    f"Run 9 x{min(r9_loss) / 0.80:.2f} to x{max(r9_loss) / 0.70:.2f} Lu's; Run 6 L x{cal_dis['L'] / 0.75:.2f} (fitted to it)",
    "not testable: Run 9's values are rate effects at 5e6 times the published speeds (its README 4.2)",
    "none; do not use Run 9's loss coefficient for REQ-506 damping")
pathak_rec = fmc[fmc.source_key == "Pathak2013"].recovery_fraction.dropna().tolist()
ms = pk["measured_S9c"]
pr = pk["predicted_S9c"]
row(T, "recovery after unloading",
    f"[sim] Run 9 {g(min(r9_rec), 2)} to {g(max(r9_rec), 2)} (5 m/s, 15 %); 0.80 to 0.96 for 100 nm tubes at 0.5 to 0.125 m/s to 2 % ({short(at('r9_readme', 208, '0.80'))}); "
    f"Run 6 S9c prediction, zero-force strain {', '.join(g(x['zero_force_strain'], 2) for x in pr[1:4])} ({short(loc('r6_pathak', '\"predicted_S9c\"'))})",
    f"[pub] Pathak 2013 S9c {', '.join(g(x['zero_force_strain'], 2) for x in ms[1:4])} at max strain {', '.join(g(x['max_strain'], 2) for x in ms[1:4])} "
    f"({short(loc('r6_pathak', '\"measured_S9c\"'))}); Pathak 2013 recovery {', '.join(g(x, 2) for x in pathak_rec)} ({short(loc('r10_fmc', 'Pathak2013'))})",
    f"Run 6 within 0.01 to 0.04 of strain on three cycles; first cycle 0.13 against 0.05 (README:60)",
    "Run 6: three of five cycles; Run 9: not comparable (rate)",
    "none; Run 6's cyclic model stays 'not validated' for damping (tan delta 0.02 to 0.12 measured, README:78)")

# --- D6: in situ 750 C scaling --------------------------------------------------------------------------------------
tmp = rd_csv("r10_temp")


def tval(q, Tc, cyc=None):
    s = tmp[(tmp.temperature_C == Tc) & tmp.quantity.str.startswith(q)]
    if cyc is not None:
        s = s[s.cycle == cyc]
    col = "modulus_MPa" if q.startswith("elastic") else "stress_MPa"
    return float(s[col].iloc[0])


ratios = {
    "E": tval("elastic modulus", 750) / tval("elastic modulus", 25),
    "sigma_A": tval("critical stress", 750) / tval("critical stress", 25),
    "sigma_f cycle 2": tval("stress at 12.5%", 750, 2) / tval("stress at 12.5%", 25, 2),
    "sigma_f cycle 100": tval("stress at 12.5%", 750, 100) / tval("stress at 12.5%", 25, 100),
}
RESULTS["bhowmick_750C_over_25C"] = ratios
kd_lo = min(ratios.values())
hot_ok = {}
for c, d in cls6.items():
    for p in PUNCH:
        if d["punch"][p][0][0] * kd_lo >= 20 * NOISE_1N:
            hot_ok[c] = p
            break
hot_yag = next(p for p in PUNCH if CF[0] * s_min * 1e6 * area(p) * kd_lo >= 20 * NOISE_1N)
RESULTS["smallest_punch_750C_at_kd_low"] = {"kd": kd_lo, **hot_ok, "Yaglioglu fixed (BYU-like)": hot_yag}
KD = siz["in_situ_750C"]["knock_down"]
T = "D6"
row(T, "ratio of 750 C to 25 C properties",
    f"[sim input] Run 6 knock-down {KD[0]} to {KD[1]} on modulus and onset ({short(loc('r6_sizing_py', 'KD = (0.23, 0.30)'))})",
    f"[pub, hand] Bhowmick 2018: E {g(ratios['E'], 3)}, first buckle {g(ratios['sigma_A'], 3)}, flow stress {g(ratios['sigma_f cycle 100'], 2)} to "
    f"{g(ratios['sigma_f cycle 2'], 2)} ({short(F['r10_temp'])}); Run 10 uses the 750 C stresses directly ({short(loc('r10_req', '| Bhowmick2018 | critical stress for first buckle (sigma_A) | 6.26'))}); Run 9: no temperature run",
    f"0.23 matches E and first buckle; the 0.30 upper end has no source; flow stress spans {g(kd_lo, 2)} to {g(max(ratios.values()), 2)}",
    "lower end yes; upper end not traceable",
    f"Run 6: use {g(ratios['sigma_A'], 2)} for onset and {g(kd_lo, 2)} to {g(ratios['sigma_f cycle 2'], 2)} for flow. At {g(kd_lo, 2)} the smallest punch at 20x noise is "
    + ", ".join(f"{c} {p:g} mm" for c, p in hot_ok.items())
    + f" (unchanged from Run 6's table); a BYU-like forest (Yaglioglu fixed catalyst) needs {hot_yag:g} mm")
# Run 6 internal: dense pillar at 80 % strain
pd80 = cal6["D"]["final_run"]["points_Pa"][-1] / 1e6
row(T, "Run 6 internal: 1.5 mm dense pillar at 80 % strain (N)",
    f"[sim] README: 37 to 70 N ({short(at('r6_readme', 17, '37 to 70 N at 80 % strain'))})",
    f"[sim] sizing.json / tables.md: nan ({short(loc('r6_tables', 'at 0.8 strain nan to nan N', after='## Class D'))}); calibration point "
    f"{g(pd80)} MPa at strain {g(cal6['D']['final_run']['max_strain'], 4)} ({short(loc('r6_cal', '\"points_Pa\"', after='\"D\"'))})",
    f"[hand] {g(pd80)} MPa x A(1.5 mm) x (1 +/- 0.3) = {g(pd80 * 1e6 * area(1.5) * 0.7, 3)} to {g(pd80 * 1e6 * area(1.5) * 1.3, 3)} N: the README is right",
    "yes (README) / table blank because the curve stops at strain 0.7996",
    "Run 6: evaluate sigma_at at the last calibrated strain (0.7996) so the table shows 37 to 70 N")

# --- D4 (continued): the design's sizing range and the in-situ tip in the BOM ----------------------------------------
F.update({"mech_calc": "design/mechanical/calc/sizing.py", "mech_bom": "design/mechanical/bom.csv",
          "mech_readme": "design/mechanical/README.md"})
T = "D4"
calc_lo, calc_hi = 5e3 / 1e6, 5e6 / 1e6           # MPa, prose constant checked on its line
at("mech_calc", 35, '"buckle_stress_uninf_Pa": ((5e3, 5e6)')
row(T, "onset-stress range the load cells and punches were sized on (MPa)",
    f"[hand, design] design/mechanical calc: {g(calc_lo)} to {g(calc_hi)} (E 0.25 to 47 MPa x onset strain 2 to 5 %; {at('mech_calc', 35, 'buckle_stress_uninf_Pa')})",
    f"[sim] Run 6 classes {g(min(on6.values()))} to {g(max(on6.values()))}; [pub] union of Run 9's and Run 10's sources and Yaglioglu {g(s_min)} to {g(b9[2])} (table D2)",
    f"all inside: the design range is x{s_min / calc_lo:.1f} below the softest and x{calc_hi / b9[2]:.1f} above the stiffest onset",
    "yes", "none: the cells and punch set still bracket every run; only the punch-picking rule moves (D2, D4, D6)")
mbom = _lines(F["mech_bom"])
ln_m25 = next(i for i, l in enumerate(mbom) if l.startswith("M25,")) + 1
assert "the in-situ 1 mm punch (ground on the end)" in mbom[ln_m25 - 1]
small = [l.split(",")[0] for l in mbom if any(k in l for k in ("0.1 mm flat", "0.25 mm flat", "0.5 mm flat", "0.25 mm punch", "0.5 mm punch", "square punch", "wedge", "needle"))]
f1_hot = [CF[0] * s_min * 1e6 * area(1.0) * kd_lo * 1e3, CF[0] * s_min * 1e6 * area(1.0) * ratios["sigma_A"] * 1e3]
f05_hot = [CF[0] * s_min * 1e6 * area(0.5) * kd_lo * 1e3, CF[1] * s_min * 1e6 * area(0.5) * ratios["sigma_A"] * 1e3]
dense_hot = [b9[0] * 1e6 * area(1.0) * ratios["sigma_A"], CF[0] * b9[2] * 1e6 * area(1.0) * ratios["sigma_A"]]
dense_rt = [b9[0] * 1e6 * area(1.0), CF[0] * b9[2] * 1e6 * area(1.0)]
RESULTS["in_situ_tip_1mm"] = {"byu_like_750C_mN": f1_hot, "byu_like_750C_0.5mm_mN": f05_hot, "run9_dense_750C_N": dense_hot, "run9_dense_25C_N": dense_rt,
                              "bom_lines_for_small_tips": small}
row(T, "in-situ flat punch in the BOM against the punches the runs recommend",
    f"[design] one in-situ tip: M25 alumina rod 1.98 mm, 'the in-situ 1 mm punch (ground on the end)' (design/mechanical/bom.csv:{ln_m25}); "
    f"no BOM line for the 0.1, 0.25 or 0.5 mm flat punches, the square punches, the wedge or the needle of REQ-504 ({len(small)} found)",
    "[sim, hand] Run 6: 0.25 mm or larger at 750 C on soft forests; Run 9: 0.1 to 0.5 mm for 0.85 to 2.5 MPa forests; Run 10: 0.1 to 1 mm in situ; "
    f"here: a BYU-like forest needs 1 mm at 750 C ({g(f1_hot[0], 2)} to {g(f1_hot[1], 2)} mN at onset, c_f 1.15, knock-down {g(kd_lo, 2)} to {g(ratios['sigma_A'], 2)}; "
    f"the 0.5 mm punch gives {g(f05_hot[0], 2)} to {g(f05_hot[1], 2)} mN with c_f 1.15 to 1.41, marginal)",
    f"the BOM's 1 mm tip is the size BYU-like forests need hot; on Run 9's dense forests it needs {g(dense_rt[0], 2)} to {g(dense_rt[1], 2)} N at 25 C "
    f"(over the 1 N cell) and {g(dense_hot[0], 2)} to {g(dense_hot[1], 2)} N at 750 C",
    "n/a (design against simulation)",
    "mechanical BOM: keep the 1 mm in-situ tip; add 0.25 and 0.5 mm in-situ tips (or a tip-change step) only if dense forests are to be tested in situ near room temperature, "
    "and give the at-line 0.1 to 0.5 mm punches, square punches, wedge and needle of REQ-504 their own lines")

# ===============================================================================================================
# (e) Infiltration (Run 7) against the growth data
# ===============================================================================================================
cases7 = rd_json("r7_cases")
fo = cases7["forest"]
cal7 = rd_json("r7_cal")["fit"]
sig7 = rd_json("r7_signals")
byd = rd_csv("r10_byu_dens")
byg = rd_csv("r10_byu_growth")
li16 = rd_csv("r10_li2016")
be09 = rd_csv("r10_bedewy09")
be11 = rd_csv("r10_bedewy11")

# Run 7's forest geometry -> areal tube density and as-grown density (check of its rho_f)
spacing7 = 150e-9
at("r7_params", 33, '"spacing": (150e-9')
nA7 = 2.0 / (math.sqrt(3) * spacing7 ** 2)                      # hex packing, 1/m2
lin_mass7 = math.pi / 4 * (fo["d_out"] ** 2 - fo["d_in"] ** 2) * fo["rho_wall"]    # kg/m per tube
rho7_check = nA7 * lin_mass7
assert abs(rho7_check - fo["rho_f"]) / fo["rho_f"] < 0.01, (rho7_check, fo["rho_f"])
kane_sig = float(byd[byd.quantity.str.startswith("areal CNT number density")].value.iloc[0])     # um^-2
kane_d = float(byd[byd.quantity.str.startswith("CNT diameter used")].value.iloc[0]) * 1e-9
rho_kane = kane_sig * 1e12 * math.pi / 4 * (kane_d ** 2 - (kane_d / 2) ** 2) * fo["rho_wall"]  # Run 7's wall rule (d_in = d_out/2)
rho_cited = float(byd[byd.quantity.str.startswith("approximate mass density")].value.iloc[0]) * 1000   # kg/m3
noyce = (70.0, 152.0)
at("r7_params", 33, "Noyce 2019 FIB counts 70-152 tubes/um2")
rho_noyce = [n * 1e12 * lin_mass7 for n in noyce]
li_rho = li16.density_g_per_cm3.to_numpy() * 1000
be09_rho = be09.mass_density_ug_per_mm3.dropna().to_numpy()
rho9 = rd_json("r9_disc")["true_parameters"]["M2"]["rho0"] * 1000
RESULTS["densities_kg_m3"] = {"run7": fo["rho_f"], "run7_nA_per_um2": nA7 / 1e12, "kane_counts_run7_wall_rule": rho_kane,
                              "cited_byu": rho_cited, "noyce_counts": rho_noyce, "li2016": [li_rho.min(), li_rho.max()],
                              "bedewy2009": [be09_rho.min(), be09_rho.max()], "run9_discrimination": rho9}
T = "E1"
row(T, "areal tube density of BYU forests (per um2)",
    f"[sim input] Run 7: {nA7 / 1e12:.0f} (150 nm hex spacing; {short(at('r7_params', 33, 'spacing'))})",
    f"[pub] Kane 2018 {kane_sig:.0f} ({short(loc('r10_byu_dens', 'areal CNT number density'))}); Noyce 2019 FIB {noyce[0]:.0f} to {noyce[1]:.0f} (quoted in {short(at('r7_params', 33, 'Noyce'))})",
    f"Run 7 x{nA7 / 1e12 / kane_sig:.2f} Kane, x{nA7 / 1e12 / noyce[1]:.2f} to x{nA7 / 1e12 / noyce[0]:.2f} Noyce",
    "no for the central value; Run 7's Monte Carlo range (90 to 160 nm, 45 to 143 per um2) covers the counts",
    "Run 7 (central spacing): its own V3 fit to Song 2011 is why it chose 150 nm; see E4 for what the counts do to k_s")
row(T, "as-grown density of a BYU forest (kg/m3)",
    f"[sim] Run 7 {g(fo['rho_f'], 3)} ({short(loc('r7_cases', '\"rho_f\"'))}); reproduced here as {g(rho7_check, 3)} from 8/4 nm tubes, 2100 kg/m3 walls",
    f"[pub] cited BYU {g(rho_cited, 2)} (Hutchison 2010 via Jensen 2012, {short(loc('r10_byu_dens', 'approximate mass density'))}); [hand] Kane's 120 per um2 x 11 nm: {g(rho_kane, 3)}; "
    f"Noyce counts x Run 7's tubes: {g(rho_noyce[0], 2)} to {g(rho_noyce[1], 3)}",
    f"Run 7 x{fo['rho_f'] / rho_cited:.2f} cited, x{fo['rho_f'] / rho_kane:.2f} Kane-based",
    "no BYU thesis measures it (Run 10's CSV says so); Run 7 is at the low end",
    "Run 7 for any use of absolute mass (as-grown areal mass, mass fraction added); carry 4 to 18 kg/m3 as the BYU range")
row(T, "forest density used by other runs and in published forests (kg/m3)",
    f"[sim input] Run 9's termination discrimination: rho0 = {g(rho9)} ({short(loc('r9_disc', '\"rho0\"'))}; base 'about 1 mm at 0.03 g/cm3', {short(at('r9_disc_py', 29, '0.03 g/cm3'))})",
    f"[pub] Li 2016 {g(li_rho.min(), 2)} to {g(li_rho.max(), 2)} ({short(F['r10_li2016'])}); Bedewy 2009 {g(be09_rho.min(), 2)} to {g(be09_rho.max(), 2)} "
    f"({short(F['r10_bedewy09'])}); growth-kinetics: Einarsson SWCNT forests, heights only (no density)",
    f"Run 9 x{rho9 / rho_kane:.1f} to x{rho9 / fo['rho_f']:.1f} the BYU estimates; inside the Hart-group range",
    "no for BYU forests (yes for Hart-group forests)",
    "Run 9's REQ-404 margin must be restated for BYU forests (table E2)")

# --- E2: balance signals against REQ-404 ------------------------------------------------------------------------------
disc = rd_json("r9_disc")
hm = disc["height_2um_1Hz_plus_mass_10s"]
thr = {}
for pair in ("M2->M1s", "M3->M1s"):
    a300, a1000 = hm[pair]["300.0"], hm[pair]["1000.0"]
    A_ = (a300 - a1000) / (1 / 300 ** 2 - 1 / 1000 ** 2)
    c_ = a1000 - A_ / 1000 ** 2
    thr[pair] = math.sqrt(A_ / (10 - c_))
tp = disc["true_parameters"]["M2"]
m2_final = tp["rho0"] * tp["v0"] * 1e-4 * tp["tau_d"] * (1 - tp["fc"]) * 1e6         # ug/cm2 (k = 1)
h2_final = tp["v0"] * tp["tau_d"] * math.log(1 / tp["fc"])                           # um
rule = 0.13                                                                           # Run 9: noise up to 13 % of rho0 H
at("r9_readme", 112, "about 13 % of the final areal mass (3 mg/cm²)")
RESULTS["run9_threshold_ug"] = {"from_dAIC_table": thr, "README": 390, "M2_final_mass_ug_cm2": m2_final, "M2_final_height_um": h2_final}


def margin(rho_kg_m3, H_um):
    m = rho_kg_m3 * 1e-3 * H_um * 1e-4 * 1e6    # ug/cm2
    return m, rule * m / 10.0


byu_cases = {"300 um, Run 7 density": (fo["rho_f"], 300), "300 um, cited 9 kg/m3": (rho_cited, 300),
             "1.3 mm (Kane), Run 7 density": (fo["rho_f"], 1300), "1.3 mm, cited 9 kg/m3": (rho_cited, 1300),
             "1.3 mm, Kane 2018 tube density": (rho_kane, 1300)}
marg = {k: margin(*v) for k, v in byu_cases.items()}
RESULTS["req404_margin_byu"] = marg
longg = byg[byg.height_um >= 1000].sort_values("source_key")     # BYU's long growths (closest to termination)
long_marg = (margin(fo["rho_f"], float(longg.height_um.min()))[1], margin(rho_kane, float(longg.height_um.max()))[1])
long_txt = (f"BYU's longest growths are {g(longg.height_um.min() / 1000, 2)} to {g(longg.height_um.max() / 1000, 2)} mm in "
            f"{longg.growth_time_s.min() / 60:.0f} to {longg.growth_time_s.max() / 60:.0f} min ({', '.join(longg.source_key)}): margin "
            f"{g(long_marg[0], 2)} to {g(long_marg[1], 2)}")
RESULTS["req404_margin_byu_long_growths"] = {"sources": list(longg.source_key), "margin": long_marg}
syp = byg[byg.source_key == "Sypherd2019"]
v_syp = (syp.height_um / syp.growth_time_s).to_numpy()            # um/s
sig_10s = {f"{r:.3g} kg/m3": [r * 1e-3 * v * 1e-4 * 1e6 * 10 for v in (v_syp.min(), v_syp.max())] for r in (fo["rho_f"], rho_cited, rho_kane)}
be11f = be11[be11.curve == "gompertz_fit"].sort_values("time_s")
be11_rate = np.gradient(be11f.areal_density_mg_per_cm2.to_numpy(), be11f.time_s.to_numpy())
be11_peak10 = float(be11_rate.max()) * 1e3 * 10      # ug per 10 s
RESULTS["growth_mass_per_10s_ug"] = {"byu_sypherd_rates": sig_10s, "bedewy2011_peak": be11_peak10}
T = "E2"
row(T, "REQ-404 margin for telling the termination hypotheses apart (needed noise / 10 ug)",
    f"[sim] Run 9: about 40 for mm forests ('390 ug ... 13 % of 3 mg/cm2', {short(at('r9_readme', 111, '390'))}); about 1 for a 100 um, 0.01 g/cm3 forest "
    f"({short(at('r9_readme', 113, '13 µg'))})",
    f"[hand] Run 9's rule (13 % of rho0 H) on BYU forests: " + "; ".join(f"{k}: {g(v[1], 2)}" for k, v in marg.items()),
    f"x{marg['1.3 mm (Kane), Run 7 density'][1] / 39:.2f} to x{marg['1.3 mm, Kane 2018 tube density'][1] / 39:.2f} of 'about 40' at 1.3 mm; "
    f"{g(marg['300 um, Run 7 density'][1], 2)} to {g(marg['300 um, cited 9 kg/m3'][1], 2)} at 300 um",
    f"no: Run 9's 40 assumes {g(rho9 / 1000)} g/cm3, x{rho9 / rho_kane:.1f} to x{rho9 / fo['rho_f']:.1f} BYU's density",
    f"Run 9's HANDOFF row for REQ-404 and the overview question: state the margin for BYU forests ({g(marg['300 um, Run 7 density'][1], 2)} to "
    f"{g(marg['300 um, cited 9 kg/m3'][1], 2)} at 300 um, {g(marg['1.3 mm (Kane), Run 7 density'][1], 2)} to {g(marg['1.3 mm, Kane 2018 tube density'][1], 2)} at 1.3 mm), not 40. "
    f"The termination question needs long growths: {long_txt}; the 300 um growths (5.5 min, Sypherd 2019) are stopped by time")
row(T, "Run 9 internal: the mass noise at which M2 or M3 against M1s reaches dAIC 10 (ug per 10 s)",
    f"[sim] README 'about 390' ({short(at('r9_readme', 111, '390'))})",
    f"[hand] from the dAIC table (dAIC = A/sigma^2 + c through 300 and 1000 ug; {short(loc('r9_disc', 'height_2um_1Hz_plus_mass_10s'))}): "
    f"M2 {g(thr['M2->M1s'], 3)}, M3 {g(thr['M3->M1s'], 3)}; M2's own final mass {g(m2_final, 4)} ug/cm2 at {g(h2_final, 3)} um, not 3000",
    f"{pct(thr['M2->M1s'], 390)}; threshold = {thr['M2->M1s'] / m2_final * 100:.0f} % of M2's mass, {thr['M2->M1s'] / 3000 * 100:.0f} % of rho0 x 1 mm",
    "yes within 10 % for the threshold; the '13 %' is of rho0 H (3 mg/cm2), not of the forest's mass",
    "Run 9: say '13 % of rho0 H' (the scaling rule used above), or 23 % of the final mass")
row(T, "mass gained per 10 s sample during growth, 1 cm2 (ug)",
    f"[pub, hand] Run 10 H11: Bedewy 2011 peak 133 ({short(at('r10_handoff', 232, '133 ug'))}); recomputed from the digitized fit: {g(be11_peak10, 3)}",
    f"[hand] BYU forest at Sypherd 2019's mean rate {g(v_syp.min(), 2)} to {g(v_syp.max(), 2)} um/s ({short(loc('r10_byu_growth', 'Sypherd2019'))}): "
    + "; ".join(f"{k}: {g(v[0], 2)} to {g(v[1], 2)}" for k, v in sig_10s.items()),
    f"BYU at Run 7 density x{sig_10s[list(sig_10s)[0]][1] / be11_peak10:.3f} of Bedewy's peak",
    "no: Run 10's 'signal-to-noise about 13 at the peak' is for a Hart-group forest (about 2 mg/cm2 in 400 s); BYU forests give 0.4 to 2.3 per sample",
    "Run 10 H11 and REQ-404's source: add the BYU case; per-sample SNR below 1 means BYU growth curves are read from fits over many samples, a larger substrate, or optical absorbance (Run 9 HANDOFF)")
s7 = sig7["balance"]["cases"]
init_rates = {k: v["1 cm2"]["initial_rate_ug_per_min"] for k, v in s7.items()}
r30 = {k: v["1 cm2"]["rate_rel_se_by_window"]["30 s"] for k, v in s7.items()}
row(T, "infiltration starting rate on 1 cm2 and how fast REQ-404 resolves it",
    f"[sim] Run 7 {g(min(init_rates.values()), 3)} to {g(max(init_rates.values()), 3)} ug/min at central inputs ({short(loc('r7_signals', '\"initial_rate_ug_per_min\"'))}; README says 450 to 900, "
    f"{short(at('r7_readme', 158, '450 to 900'))}); resolved to {min(r30.values()) * 100:.0f} to {max(r30.values()) * 100:.0f} % in 30 s",
    f"[pub] Run 10 H11: gas-switch dips 0.1 to 0.8 mg recovering in 0.5 to 1.2 min; +0.56 mg heating 700 to 800 C ({short(at('r10_handoff', 252, '0.1 to 0.8 mg'))}, {short(at('r10_handoff', 251, '+0.56 mg'))})",
    f"first-minute infiltration gain {g(min(init_rates.values()) / 1000, 2)} to {g(max(init_rates.values()) / 1000, 2)} mg, the same size as the switch dip",
    "no: Run 7's 30 s and 1 min resolutions assume white noise only",
    "Run 7: quote the starting rate after the switch transient (blank-subtracted), or from 1.2 min on; the seal (7 to 26 min) and tortuosity results are unaffected")
row(T, "total infiltration mass against the balance (300 um forest, 1 cm2)",
    f"[sim] Run 7 about 50 mg (155 mg at 1 mm) ({short(at('r7_readme', 157, 'about 50 mg'))}); seal at 14 min (7 to 26) at 900 C ({short(at('r7_readme', 167, '14 min (7 to 26)'))})",
    f"[hand] as-grown forest {g(margin(fo['rho_f'], 300)[0], 3)} ug/cm2 at Run 7's density: infiltration multiplies the mass x{50e3 / margin(fo['rho_f'], 300)[0]:.0f}",
    "REQ-404's 10 ug is 2e-4 of the gain", "yes (Run 7: noise is not the limit; range, buoyancy and drift are)",
    "none; the head range (Run 7 H1) is the binding item")

# --- E3: deposition kinetics against Run 10's pyrocarbon sets ------------------------------------------------------
pyc = rd_csv("r10_pyc")
li08 = pyc[(pyc.source_key == "Li2008") & (pyc.precursor == "C2H4")].iloc[0]
inhib = 0.545
k_li_900 = li08.A_m_s * math.exp(-li08.Ea_kJ_mol * 1e3 / (R_GAS * 1173.15)) * inhib
nor = pyc[(pyc.source_key == "Norinaga2006") & pyc.k_surface_m_s.notna()]
nor_order = pyc[(pyc.source_key == "Norinaga2006") & pyc.order.notna()].set_index("residence_time_s").order
p_byu = 0.521 * 86.0
at("r7_kin", 3, "x_C2H4 = 0.521, 86 kPa")
k_nor = []
for _, r in nor.iterrows():
    n = nor_order.get(r.residence_time_s, np.nan)
    k_nor.append(r.k_surface_m_s * (p_byu / r.p_precursor_kPa) ** (n - 1) * inhib)
k_nor_15 = [k for k, (_, r) in zip(k_nor, nor.iterrows()) if r.p_precursor_kPa == 15.0]
lac = pyc[(pyc.source_key == "Lacroix2009") & (pyc.precursor == "C2H4")].iloc[0]
lin = pyc[pyc.precursor.str.startswith("linear unsaturated")].iloc[0]
aro = pyc[pyc.precursor.str.startswith("aromatic")].iloc[0]
Ea7, sEa7, k7 = cal7["Ea_kJ_mol"], cal7["Ea_sd_kJ_mol"], cal7["k900_m_s"]
RESULTS["deposition"] = {"run7_Ea": Ea7, "run7_Ea_sd": sEa7, "run7_k900": k7, "li2008_k900_inhib": k_li_900,
                         "norinaga_15kPa_carried": k_nor_15, "norinaga_all_carried": [min(k_nor), max(k_nor)]}
T = "E3"
row(T, "apparent activation energy of C2H4 deposition (kJ/mol)",
    f"[sim fit] Run 7 {g(Ea7, 3)} +/- {g(sEa7, 2)} ({short(loc('r7_cal', '\"Ea_kJ_mol\"'))})",
    f"[pub] Li 2008 {g(li08.Ea_kJ_mol, 3)} ({short(loc('r10_pyc', 'Li2008,'))}); Lacroix 2009 {g(lac.Ea_kJ_mol, 4)} (pseudo-homogeneous); linear unsaturated "
    f"{g(lin.Ea_min_kJ_mol, 3)} to {g(lin.Ea_max_kJ_mol, 3)}, aromatics {g(aro.Ea_min_kJ_mol, 3)} to {g(aro.Ea_max_kJ_mol, 3)} ({short(loc('r10_pyc', 'linear unsaturated'))})",
    f"{pct(Ea7, li08.Ea_kJ_mol)} against Li ({(Ea7 - li08.Ea_kJ_mol) / sEa7:.1f} sd); {pct(Ea7, lac.Ea_kJ_mol)} against Lacroix ({(Ea7 - lac.Ea_kJ_mol) / sEa7:.1f} sd)",
    "yes for the published spread (Run 7's Monte Carlo samples 155 to 265); no against Li 2008 alone",
    "none: 244 sits between the C2H4 and aromatic values, as a lump of what C2H4 becomes in 1.5 s would")
row(T, "surface rate constant at 900 C in BYU's recipe (m/s)",
    f"[sim fit] Run 7 {g(k7, 3)} ({short(loc('r7_cal', '\"k900_m_s\"'))})",
    f"[pub, hand] Li 2008 with H2 inhibition 0.545: {g(k_li_900, 3)}; Norinaga 2006 at 15 kPa carried to {p_byu:.1f} kPa (order 0.60 to 0.71) with 0.545: "
    f"{g(min(k_nor_15), 3)} to {g(max(k_nor_15), 3)} ({short(loc('r10_pyc', 'Norinaga2006'))})",
    f"Li x{k_li_900 / k7:.1f} the fit (Run 7: 4.1); Norinaga x{min(k_nor_15) / k7:.1f} to x{max(k_nor_15) / k7:.1f} (Run 7: 1.3 to 2.9; {short(at('r7_kin', 10, '1.3 to 2.9'))})",
    "reproduced: Run 7's kinetics check is right; the fit is below every source (Run 7 says so)",
    "none here; see E4 for the tube count")

# --- E4: Kane site density and Run 7's tube count -----------------------------------------------------------------------
dfc = rd_json("r7_diff")["kane2018"]
sd = dfc["site_density"]
Sv7 = nA7 * math.pi * fo["d_out"]
Sv_k = kane_sig * 1e12 * math.pi * kane_d
T = "E4"
row(T, "nucleation-site density in Kane 2018's diffusivity fit (per um2), H15",
    f"[sim] Run 7 recomputed Kane's D with the counted {g(sd['counted_um2'])}: D x{sd['ratio']:.1f}, tortuosity {g(sd['implied_tau_k_kane_geometry'], 2)} "
    f"({g(sd['implied_tau_k_kane_geometry_range'][0], 2)} to {g(sd['implied_tau_k_kane_geometry_range'][1], 2)}) ({short(loc('r7_diff', '\"counted_um2\"'))})",
    f"[pub] Kane used {g(sd['used_um2'])}, counted 1e4 ({short(loc('r10_kane', 'nucleation (active) site density'))})",
    f"x{sd['ratio']:.1f} in D; tortuosity 4.4 to 0.26",
    "yes: Run 7 used both and kept 0.54 (parallel-tube limit) to 4.4 in its Monte Carlo; it did not adopt 1e4 as central",
    "none: Run 7 answered H15 (README item 4)")
row(T, "tube surface per volume, and what it does to k_s",
    f"[sim input] Run 7 S_v {g(Sv7, 3)} 1/m ({nA7 / 1e12:.0f} per um2 x 8 nm)",
    f"[pub, hand] Kane's forest {g(Sv_k, 3)} 1/m (120 per um2 x 11 nm; Run 7's own {g(dfc['model_isotropic_chord']['S_v_per_m'], 3)}, {short(loc('r7_diff', '\"S_v_per_m\"'))})",
    f"x{Sv_k / Sv7:.1f}",
    "no for the central forest; Run 7 lists 'an over-estimated tube count' as one reason its k_s is low (README:151), but the counts are higher, not lower",
    f"Run 7: drop that explanation. With Kane's 120 per um2 the beams give k_s = {g(k7 * Sv7 / Sv_k, 2)} m/s, x{k_li_900 / (k7 * Sv7 / Sv_k):.0f} below Li 2008 (not x4.1). "
    "Fill and mass predictions are unchanged (they depend on k_s S_v only)")

# ===============================================================================================================
# (f) MD (Run 8) against the kinetics fits
# ===============================================================================================================
arr = rd_json("r8_arr")
drag = rd_json("r8_drag")
gkj = rd_json("gk_json")
gm = gkj["global_model"]
th = dict(zip(gm["names"], gm["theta"]))
se = dict(zip(gm["names"], gm["se"]))
gkT = rd_csv("r10_gkT")
eaT = gkT[gkT.Ea_eV.notna()][["source_key", "gas", "Ea_eV"]]
cfe = rd_csv("r10_cfe")
cfe_ea = cfe[cfe.quantity.str.contains("migration energy|migration barrier") & cfe.unit.eq("eV")].value.astype(float)
wert = float(cfe[cfe.quantity.str.startswith("activation enthalpy for C in alpha-Fe")].value.iloc[0]) * 4.184 / 96485 * 1


def model_ea_at_optimum():
    """Apparent Ea of the initial growth rate beta at the pressure that maximizes final height (growth-kinetics
    global model, kinetics.py), over 750 to 825 C. Final height of the stretched model is beta lam Gamma(1 + 1/k)."""
    Tc = np.array([750.0, 775.0, 800.0, 825.0])
    lnb, inv = [], []
    for t in Tc:
        it = 1 / (t + 273.15) - 1 / (800 + 273.15)
        P = np.logspace(2, 4.5, 4000)
        beta = th["c"] * (P / 1000) ** th["m"] * np.exp(-th["E_b"] / KB_EV * it)
        q = th["q_ref"] + th["q_T"] * (t - 800)
        pc = th["P_c_ref"] * math.exp(-th["E_c"] / KB_EV * it)
        lam = th["lam0"] * np.exp(th["E_d"] / KB_EV * it) * (P / 1000) ** q / (1 + (P / pc) ** th["n"])
        H = beta * lam
        i = int(np.argmax(H))
        lnb.append(math.log(beta[i]))
        inv.append(1 / (KB_EV * (t + 273.15)))
    return -float(np.polyfit(inv, lnb, 1)[0])


ea_opt = model_ea_at_optimum()
ea_opt_lin = th["E_b"] + th["m"] * th["E_c"]
ea_opt_se = math.sqrt(se["E_b"] ** 2 + (th["E_c"] * se["m"]) ** 2 + (th["m"] * se["E_c"]) ** 2)
einar = float(eaT[eaT.source_key == "Einarsson2008"].Ea_eV.iloc[0])
RESULTS["growth_kinetics_Ea"] = {"E_b_fixed_P": th["E_b"], "E_b_se": se["E_b"], "E_d": th["E_d"], "E_c": th["E_c"],
                                 "Ea_at_optimum_P_numeric": ea_opt, "Ea_at_optimum_P_linear": ea_opt_lin, "se_no_corr": ea_opt_se,
                                 "einarsson_reported": einar}
T = "F1"
row(T, "apparent activation energies of the steps MD resolves (eV)",
    f"[sim] Run 8: uptake {g(arr['uptake_10ps']['Ea_eV'], 2)} ({g(arr['uptake_10ps']['Ea_p2.5_eV'], 2)} to {g(arr['uptake_10ps']['Ea_p97.5_eV'], 1)}), C-H scission "
    f"{g(arr['ch_scission']['Ea_eV'], 2)} ({g(arr['ch_scission']['Ea_p2.5_eV'], 2)} to {g(arr['ch_scission']['Ea_p97.5_eV'], 2)}), full dehydrogenation "
    f"{g(arr['full_dehydrogenation']['Ea_eV'], 2)} ({g(arr['full_dehydrogenation']['Ea_p2.5_eV'], 2)} to {g(arr['full_dehydrogenation']['Ea_p97.5_eV'], 2)}) "
    f"({short(loc('r8_arr', '\"uptake_10ps\"'))})",
    f"[pub] forest growth: " + "; ".join(f"{r.source_key} {g(r.Ea_eV, 2)} ({r.gas})" for r in eaT.itertuples())
    + f" ({short(F['r10_gkT'])}); Run 8's survey 1.0 to 2.8 ({short(at('r8_readme', 309, '1.0 to 2.8'))})",
    f"MD steps 0 to 0.5 against 1.4 to 2.0 (C2H4 and ethanol forests): at least 0.9 eV apart",
    "yes, as Run 8 concludes: the resolved steps do not limit growth", "none")
row(T, "growth-kinetics model: Ea of the initial growth rate (eV)",
    f"[sim fit] E_b = {g(th['E_b'], 3)} +/- {g(se['E_b'], 2)} at fixed pressure ({short(loc('gk_txt', 'E_b'))}); at the height-optimal pressure "
    f"[hand] {g(ea_opt, 3)} (numeric) = E_b + m E_c = {g(ea_opt_lin, 3)} +/- {g(ea_opt_se, 2)} (no correlations)",
    f"[pub] Einarsson 2008, same curves, 'at the optimum ethanol pressure': {g(einar, 2)} ({short(loc('r10_gkT', 'Einarsson2008'))})",
    f"{pct(ea_opt_lin, einar)}; fixed-pressure value has the opposite sign",
    f"marginal: {(ea_opt_lin - einar) / ea_opt_se:.1f} sd (correlations among E_b, m and E_c not included)",
    "growth-kinetics: report the Ea at the optimum pressure beside E_b and add Einarsson's 1.5 eV as a check; the closed-loop prior's temperature slope is the part at stake")
row(T, "catalyst-lifetime activation energy (eV)",
    f"[sim fit] growth-kinetics E_d = {g(th['E_d'], 2)} +/- {g(se['E_d'], 2)} ({short(loc('gk_txt', 'E_d'))})",
    f"[pub] Bronikowski 2007 deactivation 3.4 ({short(loc('r10_gkT', 'Bronikowski2007'))}); Run 8: no lifetime (100 ps)",
    "x4 (different system)", "not comparable (one MWCNT source, different chemistry)", "none")

hop = drag["barrier_upper_bound_eV"]
dft = 0.86
at("r8_readme", 78, "at most 0.47 eV")
T_k = 1073.0
fac_hop = math.exp((dft - hop) / (KB_EV * T_k))
fac_tet = math.exp((dft - 0.39) / (KB_EV * T_k))
fac_hop_w = math.exp((wert - hop) / (KB_EV * T_k))
fac_tet_w = math.exp((wert - 0.39) / (KB_EV * T_k))
D_750 = 0.02 * math.exp(-wert / (KB_EV * 1023.15))
T = "F2"
row(T, "C migration barrier in bcc Fe (eV)",
    f"[sim] Run 8 at most {g(hop, 3)} (straight-line drag; {short(loc('r8_drag', '\"barrier_upper_bound_eV\"'))}); tetrahedral site 0.39 ({short(at('r8_readme', 78, '0.39 eV'))})",
    f"[pub] Run 10: Wert 1950 {wert:.3f} (20,100 cal/mol), experiments {g(cfe_ea.min(), 2)} to {g(cfe_ea.max(), 2)} ({short(loc('r10_cfe', 'C migration energy in alpha-Fe (experiment)'))}); DFT 0.86",
    f"{pct(hop, wert)}; bulk C hops x{fac_hop:.0f} (0.47) to x{fac_tet:.0f} (0.39) too fast at 1073 K against DFT's 0.86 (Run 8's 70 to 160, reproduced); "
    f"x{fac_hop_w:.0f} to x{fac_tet_w:.0f} against Wert's {wert:.2f}",
    "no (Run 8 says so)",
    f"Run 8 (force field): no fix on the runner; any MD dissolution or bulk-diffusion rate is 70 to 160x too fast. Run 10's D at 750 C: {g(D_750, 2)} cm2/s (D0 0.02, Wert)")

fits9 = rd_json("r9_fits")["fits"]
k9 = [v["height_only"]["M4"]["params"]["k"] for v in fits9 if v["name"].startswith("Einarsson")]
tau9 = [v["height_only"]["M4"]["params"]["tau_d"] for v in fits9 if v["name"].startswith("Einarsson")]
kgk = [v["stretched"]["k"] for v in gkj["per_curve"].values()]
tgk = [v["exponential"]["tau"] for v in gkj["per_curve"].values()]
tau_e = float(gkT[(gkT.source_key == "Einarsson2008") & gkT.tau_min.notna()].tau_min.iloc[0]) * 60
T = "F3"
row(T, "Weibull shape k of Einarsson's 25 curves",
    f"[sim fit] Run 9 median {g(np.median(k9), 2)} ({g(min(k9), 2)} to {g(max(k9), 2)}) ({short(loc('r9_fits', 'Einarsson2008'))})",
    f"[sim fit] growth-kinetics median {g(np.median(kgk), 2)} ({g(min(kgk), 2)} to {g(max(kgk), 2)}) ({short(loc('gk_txt', 'stretched shape k'))})",
    pct(float(np.median(k9)), float(np.median(kgk))),
    "yes: ranges overlap; Run 9 frees the onset time and profiles the noise (its HANDOFF:76)", "none")
row(T, "catalyst lifetime on Einarsson's curves (s)",
    f"[sim fit] growth-kinetics single-exponential tau median {g(np.median(tgk), 3)} ({g(min(tgk), 2)} to {g(max(tgk), 3)}) ({short(loc('gk_json', '\"exponential\"'))}); "
    f"Run 9 Weibull scale median {g(np.median(tau9), 3)}",
    f"[pub] Einarsson 2008 'typical' tau {g(tau_e, 3)} s (4.5 +/- 2.5 min; {short(loc('r10_gkT', 'catalyst lifetime tau'))})",
    f"growth-kinetics x{np.median(tgk) / tau_e:.2f} the reported value",
    "partly: the fitted range reaches into 120 to 420 s, the median does not",
    "growth-kinetics: check whether the 600 s window (curves end at 586 to 600 s) truncates tau; Einarsson's 4.5 min may come from longer runs. Not settled here")
row(T, "termination physics in MD",
    f"[sim] Run 8: 100 ps reaches neither encapsulation nor carbide filling ({short(loc('r8_readme', 'dies by encapsulation'))})",
    f"[sim fit] Run 9: lifetimes and stops from 54 s (Xiang 2007, {short(at('r9_readme', 59, '54.4'))}) to 13,200 s (Meshot 2020, {short(at('r9_readme', 57, '13,200'))})",
    "10^12 to 10^14 times the MD time", "not testable", "none")

# --- F4: pressures and gas composition --------------------------------------------------------------------------------
p8_c2h4, p8_h2 = 108.0, 77.0
at("r8_readme", 185, "108 bar of C2H4 and 77 bar")
box = 34e-10
n_c2h4 = 28
p_ideal = n_c2h4 / (box ** 3 - 4 / 3 * math.pi * (6e-10) ** 3) * 1.380649e-23 * 1073 / 1e5
recipes = {
    "Run 3 'BYU growth A' 700/500 sccm C2H4/H2 at 101.3 kPa": 700 / 1200 * 101.325,
    "BYU 2018-2024 338/311 at Provo's 86 kPa (Run 7 basis)": 0.521 * 86.0,
    "REQ-312 infiltration 190 C2H4 / 200 Ar at 86 kPa": 189.9 / (189.9 + 199.5) * 86.0,
    "Bedewy 2011 120/610 sccm at 101.3 kPa": 120 / 610 * 101.325,
}
at("r3_readme", 40, "700/500 sccm C2H4/H2, 1200 sccm")
RESULTS["pressures"] = {"run8_bar": [p8_c2h4, p8_h2], "run8_ideal_check_bar": p_ideal, "recipes_kPa": recipes}
T = "F4"
row(T, "C2H4 partial pressure in MD against the recipes",
    f"[sim input] Run 8 {p8_c2h4:g} bar C2H4, {p8_h2:g} bar H2 at 1073 K ({short(at('r8_readme', 185, '108 bar'))}); [hand] ideal gas, box minus particle: {g(p_ideal, 3)} bar",
    "[hand] recipes: " + "; ".join(f"{k}: {g(v, 3)} kPa" for k, v in recipes.items()),
    f"x{p8_c2h4 * 100 / max(recipes.values()):.0f} to x{p8_c2h4 * 100 / min(recipes.values()):.0f}",
    "by design (Run 8 compares temperature slopes only); the uptake Ea at 100 bar is collision-limited, so it says nothing about sticking at kPa",
    "none; carry 'x180 to x540 the recipe pressure' next to every MD rate")
bg = rd_csv("r10_byu_growth").groupby("source_key")[["H2_sccm", "C2H4_sccm", "Ar_sccm"]].first()
bg["total"] = bg[["H2_sccm", "C2H4_sccm", "Ar_sccm"]].fillna(0).sum(axis=1)
bg["ratio"] = bg.H2_sccm / bg.C2H4_sccm
bg["year"] = bg.index.str.extract(r"(\d{4})", expand=False).astype(int)
since13 = bg[bg.year >= 2013]
pre13 = bg[bg.year < 2013]
tau_lo, tau_hi = 0.88 * 1200 / since13.total.max(), 0.88 * 1200 / since13.total.min()
RESULTS["byu_recipes_run10"] = {"per_source": bg.round(3).reset_index().to_dict(orient="records"),
                                "since_2013_total_sccm": [float(since13.total.min()), float(since13.total.max())],
                                "req302_residence_750C_s_since_2013": [tau_lo, tau_hi]}
row(T, "H2/C2H4 ratio and total flow of the 'BYU recipe'",
    f"[sim input] Run 8 20/28 = {20 / 28:.2f} (= Run 3's 500/700, {short(at('r3_readme', 40, '700/500'))}; Hutchison 2008, {short(at('growth_sizing', 25, 'Hutchison 2008'))}); "
    f"REQ-302 'the BYU flow of 1200 sccm' ({short(at('reqs', 205, 'BYU flow of 1200 sccm'))})",
    f"[pub] BYU 2018-2024 (Kane, Sypherd, Fagergren, Olsen, Syme): 311/338 = {311 / 338:.2f} at 649 sccm ({short(loc('r10_byu_growth', 'Sypherd2019'))}); Run 7 uses these. "
    f"All {len(bg)} BYU sources in that file: {bg.total.min():.0f} to {bg.total.max():.0f} sccm, H2/C2H4 {bg.ratio.min():.2f} to {bg.ratio.max():.2f}; "
    f"the {len(since13)} from 2013 on: {since13.total.min():.0f} to {since13.total.max():.0f} sccm",
    f"{pct(20 / 28, 311 / 338)}; total flow 1200 against 649 sccm (x{1200 / 649:.2f})",
    f"BYU's recipe has changed: 1200 sccm in Hutchison 2008, {pre13.total.min():.0f} to {pre13.total.max():.0f} sccm in {pre13.year.min()} to {pre13.year.max()}, "
    f"{since13.total.min():.0f} to {since13.total.max():.0f} sccm since 2013; runs mix them, and REQ-311 does not name one",
    "integration: name the recipe REQ-311 reproduces (the 2018-2024 theses use 649 sccm, 338/311) and use it in REQ-302 and Run 3; at 649 sccm the MTI tube's 0.88 s at 750 C becomes "
    f"{0.88 * 1200 / 649:.2f} s ({tau_lo:.2f} to {tau_hi:.1f} s for every BYU recipe since 2013), which meets REQ-302's 1 s ({short(at('reqs', 214, '0.88 s at 750 C'))})")
row(T, "Run 7 deposition Ea against Run 8 surface steps",
    f"[sim fit] Run 7 {g(Ea7, 3)} kJ/mol = {g(Ea7 * EV_PER_KJMOL, 3)} eV (pyrocarbon on carbon, no Fe)",
    f"[sim] Run 8 0.13 to 0.32 eV = {g(0.13 / EV_PER_KJMOL, 2)} to {g(0.32 / EV_PER_KJMOL, 2)} kJ/mol (C2H4 on Fe65)",
    f"x{Ea7 * EV_PER_KJMOL / 0.32:.0f}", "not comparable: different surface and steps (Run 7 is checked against Run 10's sets, table E3)", "none")

# --- F5: shared inputs, the same published figures digitized twice ------------------------------------------------
F.update({
    "r9_li8": f"{R9}/data/growth_curves/li2016_fig8bd.csv",
    "r9_li3a": f"{R9}/data/growth_curves/li2016_fig3a.csv",
    "r9_meshot": f"{R9}/data/growth_curves/meshot2020_fig6b.csv",
    "r9_fitpub": f"{R9}/termination/fit_published.py",
    "r10_li3a": f"{R10}/growth/li2016_fig3a.csv",
    "r10_meshot": f"{R10}/growth/meshot2020_fig6b.csv",
    "gk_py": f"{GK}/kinetics.py",
})
T = "F5"
li9 = rd_csv("r9_li8")
li9["ppm"] = li9.moisture_ppm.astype(str).str.replace("<", "", regex=False).astype(int)
li10 = rd_csv("r10_li2016")
li10["nom"] = li10.time_min.round().astype(int)
pairs = {"height_um": "height_um", "avg_density_ug_per_mm3": "density_ug_per_mm3"}
dig = {}
for q9, q10 in pairs.items():
    a9 = li9[li9.quantity == q9][["ppm", "time_nominal_min", "value"]].rename(columns={"time_nominal_min": "nom"})
    m = a9.merge(li10[["moisture_ppm", "nom", q10]].rename(columns={"moisture_ppm": "ppm"}), on=["ppm", "nom"], how="outer")
    both = m.dropna()
    d = (both[q10] - both["value"]).abs()
    dig[q9] = dict(n9=int(m["value"].notna().sum()), n10=int(m[q10].notna().sum()), n_both=len(both),
                   max_abs=float(d.max()), max_rel=float((d / both["value"]).max()),
                   only10=[f"{int(r.ppm)} ppm {int(r.nom)} min" for r in m[m["value"].isna()].itertuples()])
h, dd = dig["height_um"], dig["avg_density_ug_per_mm3"]
at("r9_li8", 4, "+/- u_value (2 px)")
at("r10_li2016", 9, "+/-4 um height")
row(T, "Li 2016 Fig. 8b heights and 8d densities (4 moisture levels)",
    f"[pub, digitized] Run 9: {h['n9']} heights, {dd['n9']} densities; +/-8 um, +/-0.36 ug/mm3 stated ({short(at('r9_li8', 4, 'u_value'))})",
    f"[pub, digitized] Run 10: {h['n10']} rows; +/-4 um, +/-0.2 ug/mm3 stated ({short(at('r10_li2016', 9, '+/-4 um'))})",
    f"{h['n_both']} matched heights: at most {g(h['max_abs'], 2)} um ({h['max_rel'] * 100:.1f} %); {dd['n_both']} matched densities: at most {g(dd['max_abs'], 2)} ug/mm3 ({dd['max_rel'] * 100:.1f} %)",
    f"yes (inside both stated reading uncertainties); Run 9 lacks the heights Run 10 read from occluded markers ({', '.join(h['only10'])})",
    "none; the 12 to 72 kg/m3 density range in E1 is the same from either file")
a3, b3 = rd_csv("r9_li3a"), rd_csv("r10_li3a")
d3 = []
for pnl in ("main", "inset"):
    A3 = a3[a3.panel == pnl].sort_values("time_min").reset_index(drop=True)
    B3 = b3[b3.panel == pnl].sort_values("time_min").reset_index(drop=True)
    assert len(A3) == len(B3), pnl
    d3.append((pnl, float((A3.height_um - B3.height_um).abs().max()), float((A3.time_min - B3.time_min).abs().max())))
row(T, "Li 2016 Fig. 3a and inset (decoupled recipe, 10 s to 30 min)",
    f"[pub, digitized] Run 9: {len(a3)} points ({short(F['r9_li3a'])})",
    f"[pub, digitized] Run 10: {len(b3)} points ({short(F['r10_li3a'])})",
    "; ".join(f"{pnl}: height at most {g(dh, 2)} um apart, time {g(dt, 2)} min" for pnl, dh, dt in d3),
    "yes (Run 9 states +/-6.3 um on the main panel)", "none")
m9, m10 = rd_csv("r9_meshot"), rd_csv("r10_meshot")
mres = []
for cat in ("Fe", "Fe/Mo"):
    A = m9[m9.catalyst == cat].sort_values("time_min")
    B = m10[m10.curve == cat].sort_values("time_min")
    tt = B.time_min.values
    tt = tt[(tt >= A.time_min.min()) & (tt <= A.time_min.max())]
    hA = np.interp(tt, A.time_min, A.height_um)
    hB = np.interp(tt, B.time_min, B.height_um)
    big = hA > 100
    mres.append((cat, len(tt), float(np.abs(hB - hA).max()), float(np.abs((hB - hA)[big] / hA[big]).max()),
                 float(A.height_um.max()), float(B.height_um.max())))
at("r9_meshot", 4, "+/- 11 um")
row(T, "Meshot 2020 Fig. 6b (Fe and Fe/Mo, to full termination)",
    f"[pub, digitized] Run 9: color trace on a 2 min grid, +/-11 um stated ({short(at('r9_meshot', 4, '+/- 11 um'))})",
    f"[pub, digitized] Run 10: 5 min grid, about +/-10 um stated ({short(at('r10_meshot', 11, 'about +/-10 um'))})",
    "; ".join(f"{c}: {n} common times, at most {g(dmax, 2)} um ({rmax * 100:.1f} % above 100 um); plateau {g(h9, 4)} against {g(h10, 4)} um"
              for c, n, dmax, rmax, h9, h10 in mres),
    "yes", "none")
row(T, "Einarsson 2008 Fig. 3 curves behind the Weibull and lifetime fits (F3)",
    f"[pub, digitized] Run 9 reads growth-kinetics' file ({short(at('r9_fitpub', 38, 'einarsson2008_fig3.csv'))})",
    f"[pub, digitized] growth-kinetics, 25 curves ({short(at('gk_py', 10, 'einarsson2008_fig3.csv'))})",
    "same file", "yes (identical input)", "none: the k and tau differences in F3 come from the fit models, not the data")
RESULTS["digitizations"] = {"li2016_fig8": dig, "li2016_fig3a": d3, "meshot2020_fig6b": mres}

# ---------------------------------------------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------------------------------------------
TITLES = {
    "D1": "D1. Modulus and buckling stress against density (Run 6 classes, Run 9 mesocnt, published)",
    "D2": "D2. Punch forces per diameter on one basis (Run 6 sizing, Run 9 punch table, Run 10 table C)",
    "D3": "D3. Constraint factor and Run 9's coverage of 22 measured forests",
    "D4": "D4. Load cells and the softest forest",
    "D5": "D5. Recovery and loss coefficient",
    "D6": "D6. In situ at 750 C, and one Run 6 internal check",
    "E1": "E1. Forest structure and density (Run 7 against the growth data)",
    "E2": "E2. Balance signals against REQ-404 (Run 7, Run 9, Run 10)",
    "E3": "E3. C2H4 deposition kinetics (Run 7 against Run 10's pyrocarbon sets)",
    "E4": "E4. Kane 2018 site density (H15) and Run 7's tube count",
    "F1": "F1. Activation energies (Run 8 against the kinetics fits and published growth)",
    "F2": "F2. Carbon in iron (Run 8 against Run 10's diffusion data)",
    "F3": "F3. Termination fits (Run 9 against the growth-kinetics model and Einarsson)",
    "F4": "F4. Pressures and gas composition (Run 8, Run 3, Run 7, the recipes)",
    "F5": "F5. Shared inputs: the same published figures digitized by two runs",
}


PAIR_HEADS = {
    "D1": "## Pair (d): forest mechanics (Run 6) against mesoscale (Run 9) against published data",
    "E1": "## Pair (e): infiltration (Run 7) against the growth data, REQ-404 and Kane 2018's site density",
    "F1": "## Pair (f): MD (Run 8) against the kinetics fits, carbon in iron, termination fits, pressures and compositions",
}


def tables_md() -> str:
    out = ["<!-- written by crosscheck.py; do not edit by hand -->", ""]
    for key, rows in TABLES.items():
        out += [f"### {TITLES[key]}", "", "| " + " | ".join(HEADER) + " |", "|" + "---|" * len(HEADER)]
        out += ["| " + " | ".join(r) + " |" for r in rows]
        out.append("")
    return "\n".join(out)


def figure(path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    C = {"r6": "#257de0", "r9": "#f47230", "r10": "#00b894", "byu": "#6a4ce2", "r7": "#f2a600", "r8": "#ec4647", "gk": "#008a17",
         "ink": "#3d3d3d", "ink2": "#6b6b6b", "grid": "#e4e4e4"}
    fig = plt.figure(figsize=(16, 16.5), layout="constrained")
    top, bot = fig.subfigures(2, 1, height_ratios=[1.0, 0.92], hspace=0.02)
    axs = top.subplots(1, 3)
    axb = bot.subplots(1, 3, gridspec_kw={"width_ratios": [1.0, 1.0, 0.9]})
    # (a) punch force against punch diameter
    ax = axs[0]
    d = np.array(PUNCH)
    lo6 = [d2[p]["run6_onset_N"][0] for p in PUNCH]
    hi6 = [d2[p]["run6_onset_N"][1] for p in PUNCH]
    ax.fill_between(d, lo6, hi6, color=C["r6"], alpha=0.22, lw=0)
    ax.plot(d, lo6, color=C["r6"], lw=2, label="Run 6 classes S to D, onset, c_f sigma A (1 +/- 0.3) [simulation]")
    ax.plot(d, hi6, color=C["r6"], lw=2)
    for key, col, lab, ls in [("run9_N", C["r9"], "Run 9 published buckling 0.85 to 2.5 MPa, sigma A", "--"),
                              ("run10_N", C["r10"], "Run 10 published as-grown 0.225 to 1.3 MPa, sigma A", ":"),
                              ("yaglioglu_fixed_N", C["byu"], "Yaglioglu 2012 fixed catalyst (BYU-like) 0.021 to 0.117 MPa", "-.")]:
        ax.plot(d, [d2[p][key][0] for p in PUNCH], color=col, lw=2, ls=ls, marker="o", ms=8, mec="white", label=lab)
        ax.plot(d, [d2[p][key][1] for p in PUNCH], color=col, lw=2, ls=ls, marker="s", ms=8, mec="white")
    for y, t, x0 in [(20 * NOISE_1N, "1 mN = 20x noise of the 1 N cell", 0.55), (1.0, "1 N cell range", 0.105), (10.0, "10 N cell range", 0.105)]:
        ax.axhline(y, color=C["ink2"], lw=1, ls=(0, (4, 3)))
        ax.annotate(t, (x0, y * 1.15), fontsize=7.5, color=C["ink2"])
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xticks(PUNCH); ax.set_xticklabels([f"{p:g}" for p in PUNCH])
    ax.set_xlabel("flat punch diameter (mm)"); ax.set_ylabel("force at onset / buckling (N)")
    ax.set_title("(a) Punch force: Runs 6, 9, 10 on one plot\n(Run 6 band is simulation; the lines are published stresses x area)", fontsize=9)
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.12), frameon=False); ax.grid(color=C["grid"], lw=0.6)
    # (b) modulus against density
    ax = axs[1]
    ax.plot([cls6[c]["rho"] for c in "SMD"], [cls6[c]["E"] for c in "SMD"], "D", ms=9, color=C["r6"], mec="white",
            label="Run 6 classes S, M, D: calibrated E_z [simulation]")
    for c in "SMD":
        ax.annotate(c, (cls6[c]["rho"] * 1.06, cls6[c]["E"] * 0.8), fontsize=8, color=C["ink"])
    rr = [f["mass_density_g_cm3"] for f in r9s["forests"]]
    ax.plot(rr, [f["E_initial_MPa"] for f in r9s["forests"]], "^", ms=8, color=C["r9"], mec="white",
            label="Run 9 mesocnt E_initial at 5 m/s, (10,10) SWCNT [simulation, upper bound]")
    ax.plot(yag.density_kg_m3 / 1000, yag.modulus_MPa, "s", ms=8, color=C["r10"], mec="white", label="Yaglioglu 2012 (Run 10) [published]")
    ax.plot(ceb.density_g_cm3, ceb.modulus_MPa, "o", ms=8, color=C["r10"], mfc="none", mew=1.6, label="Cebeci 2014, as grown and densified (Run 10) [published]")
    ax.plot(mis.mass_density_g_cm3, mis.E, "v", ms=8, color=C["ink2"], mec="white", label="Misra 2011 (Run 9 table) [published]")
    b0 = bri[bri.coated == "no"]
    ax.plot(b0.density_kg_m3 / 1000, b0.modulus_GPa * 1000, "h", ms=9, color=C["r10"], mec="white", label="Brieland-Shoultz 2014, as grown (Run 10) [published]")
    ax.axvspan(0.004, 0.018, color=C["byu"], alpha=0.12, lw=0)
    ax.annotate("BYU forests\n(Run 7 to Kane 2018 density)", (0.0042, 5200), fontsize=7.5, color=C["byu"])
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(0.002, 0.5)
    ax.set_xlabel("forest density (g/cm3)"); ax.set_ylabel("modulus (MPa)")
    ax.set_title("(b) Modulus against density\n(Run 9 points are rate-dominated: not comparable in value)", fontsize=9)
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.12), frameon=False); ax.grid(color=C["grid"], lw=0.6)
    # (c) stress against density
    ax = axs[2]
    ax.plot([cls6[c]["rho"] for c in "SMD"], [cls6[c]["onset"] for c in "SMD"], "D", ms=9, color=C["r6"], mec="white",
            label="Run 6 classes: onset stress [simulation]")
    ax.plot(rr, [f["peak_stress_MPa"] for f in r9s["forests"]], "^", ms=8, color=C["r9"], mec="white",
            label="Run 9 mesocnt peak at 5 m/s [simulation, upper bound]")
    ax.plot(rr, [f["mean_1_2pct_MPa"] for f in r9s["forests"]], "<", ms=8, color=C["r9"], mfc="none", mew=1.6,
            label="Run 9 mesocnt mean over 1 to 2 % at 5 m/s [simulation, upper bound]")
    rs = rd_json("r9_rate")
    qs = rs["fit_100nm_mean_1_2pct"]
    sq = qs.get("sigma_qs_MPa", qs.get("sigma_qs")) if isinstance(qs, dict) else None
    rho_rate = [f["mass_density_g_cm3"] for f in r9s["forests"] if f["name"] == "p200_a40_s1"][0]   # rate test: 4 x 4, 200 A pitch
    if sq is not None:
        ax.plot([rho_rate], [sq], "*", ms=14, color=C["r9"], mec="white", label="Run 9 quasi-static mean 1 to 2 %, 100 nm tubes [simulation]")
    sq2 = rs["fit_200nm_mean_1_2pct"]["sigma_qs_MPa"]
    ax.plot([rho_rate], [sq2], "*", ms=14, color=C["r9"], mfc="none", mew=1.4, label="Run 9 exact 3-point fit, 200 nm tubes (untested) [simulation]")
    ax.plot(yag.density_kg_m3 / 1000, yag.yield_strength_MPa, "s", ms=8, color=C["r10"], mec="white", label="Yaglioglu 2012 yield (Run 10) [published]")
    ax.plot(mis.mass_density_g_cm3, mis.s50, "v", ms=8, color=C["ink2"], mec="white", label="Misra 2011 at 50 % strain (Run 9 table) [published]")
    ax.axvspan(0.004, 0.018, color=C["byu"], alpha=0.12, lw=0)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(0.002, 0.5)
    ax.set_xlabel("forest density (g/cm3)"); ax.set_ylabel("buckling, peak or flow stress (MPa)")
    ax.set_title("(c) Stress against density\n(Run 9 exponent 1.0 holds at 5 m/s only)", fontsize=9)
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.12), frameon=False); ax.grid(color=C["grid"], lw=0.6)
    # (d) REQ-404 margin: Run 9's stated cases against BYU forests
    ax = axb[0]
    rows_d = [("Run 9: 100 um at 0.01 g/cm3 (13 ug needed)", 1.3, C["r9"], "o", "Run 9 termination discrimination [simulation]"),
              ("Run 9: 1 mm at 0.03 g/cm3 (390 ug needed)", 39.0, C["r9"], "o", None)]
    rows_d += [(f"BYU {k}", v[1], C["byu"], "s", "BYU forests, Run 9's 13 % rule [hand, published and simulated densities]" if i == 0 else None)
               for i, (k, v) in enumerate(marg.items())]
    for i, (lab, val, col, mk, leg) in enumerate(rows_d):
        ax.plot([val], [i], mk, ms=10, color=col, mec="white", label=leg)
        ax.annotate(f"{val:.2g}", (val, i), xytext=(8, 0), textcoords="offset points", va="center", fontsize=8, color=C["ink"])
    yl = len(rows_d)
    ax.plot(long_marg, [yl, yl], "-", lw=3, color=C["byu"], solid_capstyle="round")
    ax.plot(long_marg, [yl, yl], "s", ms=8, color=C["byu"], mec="white")
    ax.annotate(f"{long_marg[0]:.2g} to {long_marg[1]:.2g}", (long_marg[1], yl), xytext=(8, 0), textcoords="offset points", va="center",
                fontsize=8, color=C["ink"])
    labels_d = [r[0] for r in rows_d] + ["BYU long growths, 1 to 1.3 mm"]
    ax.axvline(1.0, color=C["ink2"], lw=1, ls=(0, (4, 3)))
    ax.annotate("needed noise = 10 ug\n(no margin)", (1.08, -0.6), fontsize=7.5, color=C["ink2"])
    ax.set_yticks(range(len(labels_d))); ax.set_yticklabels(labels_d, fontsize=7.5)
    ax.set_xscale("log"); ax.set_xlim(0.5, 200); ax.set_ylim(-1, len(labels_d))
    ax.set_xlabel("margin of REQ-404's 10 ug (noise that still separates the hypotheses / 10 ug)")
    ax.set_title("(d) REQ-404 margin: Run 9's forests against BYU's\n(Run 9 assumes 0.03 g/cm3; BYU forests are 0.004 to 0.018 g/cm3)", fontsize=9)
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.1), frameon=False); ax.grid(color=C["grid"], lw=0.6, axis="x")
    # (e) activation energies
    ax = axb[1]
    ea_rows = [
        ("C2H4 uptake on Fe65 (Run 8 MD)", arr["uptake_10ps"], C["r8"], "o"),
        ("C-H scission (Run 8 MD)", arr["ch_scission"], C["r8"], "o"),
        ("full dehydrogenation (Run 8 MD)", arr["full_dehydrogenation"], C["r8"], "o"),
    ]
    yy = 0
    labels_e = []
    first = {"r8": True, "gk": True, "r7": True, "pub": True}

    def leg(key, text):
        if first[key]:
            first[key] = False
            return text
        return None
    for lab, a_, col, mk in ea_rows:
        ax.errorbar([a_["Ea_eV"]], [yy], xerr=[[a_["Ea_eV"] - a_["Ea_p2.5_eV"]], [a_["Ea_p97.5_eV"] - a_["Ea_eV"]]], fmt=mk, ms=9, color=col,
                    mec="white", capsize=3, lw=1.6, label=leg("r8", "Run 8 ReaxFF MD [simulation]"))
        labels_e.append(lab); yy += 1
    ax.plot([0.39, hop], [yy, yy], "-", lw=3, color=C["r8"], solid_capstyle="round")
    ax.plot([0.39, hop], [yy, yy], "o", ms=8, color=C["r8"], mec="white")
    labels_e.append("C hop in bcc Fe (Run 8 MD, 0.39 to 0.47)"); yy += 1
    ax.plot([wert], [yy], "s", ms=9, color=C["r10"], mec="white", label=leg("pub", "published (Run 10's compilations) [published]"))
    labels_e.append("C hop in bcc Fe (Wert 1950)"); yy += 1
    ax.errorbar([th["E_b"]], [yy], xerr=[se["E_b"]], fmt="D", ms=9, color=C["gk"], mec="white", capsize=3, lw=1.6,
                label=leg("gk", "growth-kinetics fit to Einarsson [simulation fit]"))
    labels_e.append("forest growth, fixed pressure (growth-kinetics E_b)"); yy += 1
    ax.errorbar([ea_opt_lin], [yy], xerr=[ea_opt_se], fmt="D", ms=9, color=C["gk"], mec="white", capsize=3, lw=1.6)
    labels_e.append("forest growth, optimum pressure (growth-kinetics)"); yy += 1
    for r in eaT.itertuples():
        ax.plot([r.Ea_eV], [yy], "s", ms=9, color=C["r10"], mec="white")
        nm = re.sub(r"(\d{4})", r" \1", r.source_key).replace("thesis", " thesis")
        labels_e.append(f"forest growth, {nm}" + ("" if "not stated" in str(r.gas) else f" ({r.gas})")); yy += 1
    ax.errorbar([Ea7 * EV_PER_KJMOL], [yy], xerr=[sEa7 * EV_PER_KJMOL], fmt="^", ms=9, color=C["r7"], mec="white", capsize=3, lw=1.6,
                label=leg("r7", "Run 7 fit to BYU infiltration [simulation fit]"))
    labels_e.append("C2H4 to pyrocarbon (Run 7)"); yy += 1
    for nm, val in (("Li 2008", li08.Ea_kJ_mol), ("Lacroix 2009", lac.Ea_kJ_mol)):
        ax.plot([val * EV_PER_KJMOL], [yy], "s", ms=9, color=C["r10"], mec="white")
        labels_e.append(f"C2H4 to pyrocarbon ({nm})"); yy += 1
    ax.axvline(0, color=C["ink2"], lw=0.8)
    ax.set_yticks(range(len(labels_e))); ax.set_yticklabels(labels_e, fontsize=7.5); ax.set_ylim(-1, len(labels_e))
    ax.set_xlabel("activation energy (eV)")
    ax.set_title("(e) Activation energies: MD, kinetics fits, published\n(MD steps sit at least 0.9 eV below forest growth)", fontsize=9)
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.1), frameon=False); ax.grid(color=C["grid"], lw=0.6, axis="x")
    # (f) BYU recipe flows
    ax = axb[2]
    ax.plot(bg.year, bg.total, "s", ms=9, color=C["byu"], mec="white", label="BYU theses and papers (Run 10's file) [published]")
    ax.plot([2008], [1200], "s", ms=9, color=C["byu"], mfc="none", mew=1.6, label="Hutchison 2008 700/500 sccm (Run 3, Run 8, REQ-302) [published]")
    for k, r in bg.iterrows():
        if k in ("Kane2018", "JensenDS2012", "Lund2019", "Tanner2013", "Moulton2010"):
            off, ha = {"Kane2018": ((7, -9), "left"), "Lund2019": ((0, -13), "center"), "Moulton2010": ((0, -13), "center")}.get(k, ((7, 0), "left"))
            ax.annotate(re.sub(r"(\d{4})", r" \1", k).replace("DS", ""), (r.year, r.total), xytext=off, ha=ha,
                        textcoords="offset points", fontsize=7, color=C["ink"], va="center")
    q1s = 0.88 * 1200 / 1.0
    ax.axhline(1200, color=C["ink2"], lw=1, ls=(0, (4, 3)))
    ax.annotate("REQ-302: 'the BYU flow of 1200 sccm'", (2007.4, 1225), fontsize=7.5, color=C["ink2"])
    ax.axhline(q1s, color=C["ink"], lw=1, ls=":")
    ax.annotate(f"{q1s:.0f} sccm: 1 s mean residence\nat 750 C (MTI tube) [hand];\nbelow it REQ-302 is met",
                (2014.6, q1s - 20), va="top", fontsize=7.5, color=C["ink"])
    ax.set_xlim(2007, 2025.5); ax.set_ylim(0, 1550)
    ax.set_xlabel("year of the BYU source"); ax.set_ylabel("total flow, H2 + C2H4 (+ Ar) (sccm)")
    ax.set_title("(f) Which 'BYU recipe'? Total flow by year\n(every BYU source since 2013: 480 to 728 sccm)", fontsize=9)
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.1), frameon=False); ax.grid(color=C["grid"], lw=0.6)
    top.suptitle("Pair (d): forest mechanics, simulation (Runs 6, 9) against published data (Runs 9, 10). Simulated values are labeled [simulation].",
                 fontsize=10)
    bot.suptitle("Pairs (e) and (f): REQ-404 margin, activation energies and recipe flows across Runs 7, 8, 9, growth-kinetics and published data",
                 fontsize=10)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-readme", action="store_true", help="fail if a generated table row is missing from README.md")
    ap.add_argument("--no-figure", action="store_true")
    ap.add_argument("--sync-readme", action="store_true", help="rewrite the tables between the README's tables:start and tables:end markers")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    md = tables_md()
    (OUT / "tables.md").write_text(md + "\n")

    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        if isinstance(o, float) and not math.isfinite(o):
            return None
        return o

    (OUT / "crosscheck.json").write_text(json.dumps(clean(RESULTS), indent=1) + "\n")
    if not a.no_figure:
        figure(HERE / "fig_crosscheck.png")
    n = sum(len(v) for v in TABLES.values())
    print(f"wrote {len(TABLES)} tables, {n} rows; coverage {RESULTS['coverage']['c_f=1 (Run 9)'][0]}/22 at c_f 1, "
          f"{RESULTS['coverage']['c_f=1.15'][0]} at 1.15, {RESULTS['coverage']['c_f=1.41'][0]} at 1.41")
    if a.sync_readme:
        readme_path = HERE / "README.md"
        text = readme_path.read_text()
        start = text.index("<!-- tables:start")
        start = text.index("-->", start) + 3
        end = text.index("<!-- tables:end -->")
        body = md.split("\n", 1)[1].strip("\n")
        for key, head in PAIR_HEADS.items():
            body = body.replace(f"### {key}.", f"{head}\n\n### {key}.", 1)
        readme_path.write_text(text[:start] + "\n\n" + body + "\n\n" + text[end:])
        print("README.md tables rewritten")
    if a.check_readme:
        readme = (HERE / "README.md").read_text()
        missing = [ln for ln in md.splitlines() if ln.startswith("| ") and ln not in readme]
        if missing:
            print(f"README.md lacks {len(missing)} generated rows, first: {missing[0][:120]}")
            return 1
        print("README.md contains every generated row")
    return 0


if __name__ == "__main__":
    sys.exit(main())
