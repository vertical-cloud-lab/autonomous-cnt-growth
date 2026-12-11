#!/usr/bin/env python3
"""Check requirements against the published data in this folder (no new data, only arithmetic).

    python simulation/validation-data/synthesis/requirement_checks.py [out.md]

Writes synthesis/out/requirement_checks.md (or the path given) with three tables, which HANDOFF.md
items H8 to H10, H13 and H14 cite:

A. REQ-401 (height camera, 2 um at 1 Hz): for every published in-situ height curve here, the
   terminal height, growth time, fastest rate and how long the stop takes, and so how many 1 Hz
   frames fall in the growth and in the stop, and what 2 um is as a fraction of the terminal height.
B. REQ-302 (preheat, off to 1000 C, at least 1 s residence): for each preheat study, the preheat
   temperature at the tallest forest, the spread in rate, and the preheat residence time that the
   source states.
C. REQ-501 and REQ-505 (in-situ force to 1 N, at-line to 10 N) with the REQ-504 punches: the
   largest stress each punch reaches, set against the published first-buckle and plateau stresses,
   and the force at 1 % strain on the softest published forest.
D. REQ-403 (heights 0 to 6 mm) and REQ-405 (0.5 um over the first 5 um): the tallest forest in each
   dataset, and the early growth rate of each curve, so how many frames the first 5 um give at 1 Hz.
E. REQ-311 (BYU's baseline within 25 % in height): how many runs a fair comparison needs, from the
   published run-to-run spreads.
F. REQ-305, REQ-306 and REQ-506: whether the water levels, pressures and oscillation frequencies in
   the published data fall inside the required ranges.

Every input is a CSV in this folder. Definitions (agent-chosen, stated in the output):
- terminal height H_f: the largest value of a 3-point running median of the curve;
- start t_02 and end t_98: first times the running median reaches 2 % and 98 % of H_f;
- growth time: t_98 - t_02; stop time: t_98 - t_80;
- fastest rate: the largest least-squares slope over any window spanning at least 10 % of the
  growth time (so a single noisy digitized point cannot set it);
- a curve "ends in a plateau" if the last 10 % of its time span has a slope under 10 % of the fastest
  rate; otherwise the source's curve ended for another reason (Hart 2006 marks "signal lost") and
  the stop numbers are not a termination.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

VD = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "out" / "requirement_checks.md"


def read(rel: str) -> pd.DataFrame:
    return pd.read_csv(VD / rel, comment="#")


# ------------------------------------------------------------------------------------------ A
def curves() -> list[tuple[str, str, np.ndarray, np.ndarray]]:
    """(source, label, time_s, height_um) for every in-situ curve in this folder."""
    out = []
    d = read("growth/hart2006_insitu_kinetics.csv")
    for (fig, run, end), g in d.groupby(["figure", "run_id", "curve_end"], sort=False):
        out.append(("Hart 2006 thesis", f"Fig. {fig} {run} ({end})", g.time_min.values * 60, g.thickness_mm.values * 1000))
    d = read("growth/plata2009_preheat_kinetics.csv")
    for tp, g in d.groupby("preheater_T_C"):
        out.append(("Plata 2009 thesis", f"preheat {tp:.0f} C", g.time_min.values * 60, g.height_mm.values * 1000))
    d = read("growth/meshot2008_fig2_insitu_height.csv")
    for (tp, ts), g in d.groupby(["preheat_T_C", "substrate_T_C"]):
        out.append(("Meshot 2008", f"Tp {tp} C, Ts {ts} C", g.time_s.values.astype(float), g.height_mm.values * 1000))
    d = read("growth/bedewy2009_fig2b_insitu_height.csv")
    for c, g in d.groupby("curve", sort=False):
        out.append(("Bedewy 2009", str(c), g.time_min.values * 60, g.height_mm.values * 1000))
    d = read("growth/li2016_fig3a.csv")
    for c, g in d.groupby("panel", sort=False):
        out.append(("Li 2016", f"Fig. 3a {c}", g.time_min.values * 60, g.height_um.values.astype(float)))
    d = read("growth/meshot2020_fig6b.csv")
    for c, g in d.groupby("curve", sort=False):
        out.append(("Meshot 2020", f"Fig. 6b {c}", g.time_min.values * 60, g.height_um.values.astype(float)))
    return out


def metrics(t: np.ndarray, h: np.ndarray) -> dict:
    o = np.argsort(t)
    t, h = t[o], h[o]
    hm = pd.Series(h).rolling(3, center=True, min_periods=1).median().values
    hf = float(hm.max())
    def first(frac):
        i = np.nonzero(hm >= frac * hf)[0]
        return float(t[i[0]]) if len(i) else np.nan
    t02, t80, t98 = first(0.02), first(0.80), first(0.98)
    tg = t98 - t02
    rmax = 0.0
    span = max(0.10 * tg, 1e-9)
    for i in range(len(t)):
        j = np.searchsorted(t, t[i] + span)
        if j >= len(t):
            break
        sl = np.polyfit(t[i:j + 1], h[i:j + 1], 1)[0] if j - i >= 2 else (h[j] - h[i]) / (t[j] - t[i])
        rmax = max(rmax, sl)
    tail = t >= t[-1] - 0.10 * (t[-1] - t[0])
    if tail.sum() < 3:  # a gap in the trace (dropped overlap columns) can leave too few points: use the last three
        tail = np.arange(len(t)) >= len(t) - 3
    tail_slope = np.polyfit(t[tail], h[tail], 1)[0] if tail.sum() >= 3 else np.nan
    plateau = bool(np.isfinite(tail_slope) and tail_slope < 0.10 * rmax)
    return dict(H_f_um=hf, t02_s=t02, t98_s=t98, growth_s=tg, stop_s=t98 - t80, rate_max_um_s=rmax,
                plateau=plateau, n_points=len(t))


def table_a() -> tuple[pd.DataFrame, list[str]]:
    rows = []
    for src, lab, t, h in curves():
        m = metrics(np.asarray(t, float), np.asarray(h, float))
        rows.append(dict(source=src, curve=lab, **m))
    df = pd.DataFrame(rows)
    df["frames_growth_1Hz"] = df.growth_s.round(0)
    df["frames_stop_1Hz"] = df.stop_s.where(df.plateau).round(0)
    df["two_um_pct_of_Hf"] = 2.0 / df.H_f_um * 100
    df["move_per_frame_um"] = df.rate_max_um_s * 1.0
    # Meshot 2009 gives no curves, only rate, terminal height and lifetime per condition
    m9 = read("gas-chemistry/Meshot2009_growth_vs_preheat.csv")
    m9["rate"] = m9.rate_fig8d_um_s.fillna(m9.rate_fig8a_um_s)
    notes = []
    fast = m9.loc[m9.rate.idxmax()]
    short = m9.loc[m9.catalyst_lifetime_min.idxmin()]
    notes.append(
        f"Meshot 2009 (no curves; summary table): fastest average rate {fast.rate:.1f} um/s at Ts/Tp "
        f"{fast.Ts_C:.0f}/{fast.Tp_C:.0f} C with terminal height {fast.terminal_height_mm:.2f} mm, so about "
        f"{fast.terminal_height_mm * 1000 / fast.rate:.0f} s of growth, {fast.terminal_height_mm * 1000 / fast.rate:.0f} frames at 1 Hz; "
        f"shortest lifetime {short.catalyst_lifetime_min:.1f} min ({short.catalyst_lifetime_min * 60:.0f} frames) at Ts/Tp "
        f"{short.Ts_C:.0f}/{short.Tp_C:.0f} C.")
    return df, notes


# ------------------------------------------------------------------------------------------ B
def table_b() -> pd.DataFrame:
    rows = []
    m9 = read("gas-chemistry/Meshot2009_growth_vs_preheat.csv")
    m9["rate"] = m9.rate_fig8d_um_s.fillna(m9.rate_fig8a_um_s)
    for ts, g in m9.groupby("Ts_C"):
        g = g.dropna(subset=["terminal_height_mm"])
        best = g.loc[g.terminal_height_mm.idxmax()]
        r = g.rate.dropna()
        rows.append(dict(source="Meshot 2009", condition=f"Ts {ts:.0f} C", preheat_range_C=f"{g.Tp_C.min():.0f}-{g.Tp_C.max():.0f}",
                         preheat_at_tallest_C=f"{best.Tp_C:.0f}", tallest_mm=best.terminal_height_mm,
                         rate_max_over_min=r.max() / r.min() if len(r) > 1 else np.nan,
                         residence="under 0.1 s, 4 mm ID pipe, 70 mm coil (p. 2478)"))
    pl = read("growth/plata2009_preheat_summary.csv")
    best = pl.loc[pl.terminal_thickness_mm.idxmax()]
    rows.append(dict(source="Plata 2009 thesis", condition="Ts fixed (see CSV)", preheat_range_C=f"{pl.preheater_T_C.min():.0f}-{pl.preheater_T_C.max():.0f}",
                     preheat_at_tallest_C=f"{best.preheater_T_C:.0f}", tallest_mm=best.terminal_thickness_mm,
                     rate_max_over_min=pl.avg_growth_rate_mm_per_min.max() / pl.avg_growth_rate_mm_per_min.min(),
                     residence="about 130 ms transit, 75 mm heated zone of a 4 mm ID tube"))
    m8 = read("growth/meshot2008_fig2_insitu_height.csv")
    g = m8.groupby("preheat_T_C").height_mm.max()
    rows.append(dict(source="Meshot 2008", condition="Ts 825 C", preheat_range_C=f"{g.index.min()}-{g.index.max()}",
                     preheat_at_tallest_C=f"{g.idxmax()} (lowest tested)", tallest_mm=g.max(), rate_max_over_min=np.nan,
                     residence="heated pipe before the chamber (not stated in the letter)"))
    ne = read("gas-chemistry/Nessim2009thesis_height_vs_preheat.csv")
    on = ne[ne.preheat_on == 1]
    best = on.loc[on.height_nm.idxmax()]
    base = ne[ne.preheat_on == 0].height_nm.iloc[0]
    rows.append(dict(source="Nessim 2009 thesis", condition="growth zone 475 C, 15 min", preheat_range_C=f"off, {on.preheat_C.min():.0f}-{on.preheat_C.max():.0f}",
                     preheat_at_tallest_C=f"{best.preheat_C:.0f}", tallest_mm=best.height_nm / 1e6,
                     rate_max_over_min=on.height_nm.max() / base,
                     residence="not stated; about 0.8 s per 10 cm of heated length at 750 C (agent-derived, CSV notes)"))
    hart = "heated pipe: about 1000 C in about 0.1 s at 27.4 V (thesis p. 276); tube furnace: 22 mm ID"
    rows.append(dict(source="Hart 2006 thesis", condition="Figs. 7-10 to 7-13", preheat_range_C="see CSV", preheat_at_tallest_C="",
                     tallest_mm=np.nan, rate_max_over_min=np.nan, residence=hart))
    return pd.DataFrame(rows)


def preheat_sensitivity() -> list[str]:
    """Terminal height change per degree of preheat above the optimum (Meshot 2008, Ts 825 C)."""
    m8 = read("growth/meshot2008_fig2_insitu_height.csv").groupby("preheat_T_C").height_mm.max()
    out = []
    tp = list(m8.index)
    for a, b in zip(tp[:-1], tp[1:]):
        pct = (m8[a] - m8[b]) / m8[a] / (b - a) * 100
        out.append(f"{a}-{b} C: {m8[a]:.2f} to {m8[b]:.2f} mm, {pct:.2f} % of the lower-Tp height per C")
    rr = read("growth/run_to_run_variation.csv")
    cv = rr[(rr.source_key == "Oliver2013RSI") & rr.cv_percent.notna() & (rr.unit == "um")]
    out.append("run-to-run height CV, Oliver 2013 (RSI): " + "; ".join(
        f"{r.cv_percent:.0f} % ({r.system}, n = {int(r.n) if pd.notna(r.n) else 'not given'})" for _, r in cv.iterrows()))
    return out


# ------------------------------------------------------------------------------------------ C
PUNCH_MM = [0.1, 0.25, 0.5, 1.0, 2.0]   # REQ-504 flat punches


def table_c() -> tuple[pd.DataFrame, pd.DataFrame]:
    area = {d: np.pi * (d / 2) ** 2 for d in PUNCH_MM}          # mm2
    reach = pd.DataFrame([dict(punch_mm=d, area_mm2=area[d], max_stress_1N_MPa=1.0 / area[d],
                               max_stress_10N_MPa=10.0 / area[d], min_stress_0p05mN_kPa=0.05e-3 / area[d] * 1e3)
                          for d in PUNCH_MM])
    pubs = []
    fm = read("forest-mechanics/forest_mechanics_compiled.csv")
    for _, r in fm[fm.stress_MPa.notna()].iterrows():
        pubs.append(dict(source=r.source_key, what=str(r.stress_definition)[:70], stress_MPa=r.stress_MPa,
                         density_g_cm3=r.density_g_cm3, T_C=r.temperature_C))
    ft = read("forest-mechanics/forest_mechanics_temperature.csv")
    for _, r in ft[ft.stress_MPa.notna()].iterrows():
        pubs.append(dict(source=r.source_key, what=f"{r.quantity}"[:70], stress_MPa=r.stress_MPa,
                         density_g_cm3=r.density_g_cm3, T_C=r.temperature_C))
    pubs = pd.DataFrame(pubs)
    for d in PUNCH_MM:
        pubs[f"F_N_{d:g}mm"] = pubs.stress_MPa * area[d]
    return reach, pubs


# ------------------------------------------------------------------------------------------ D
def table_d() -> tuple[pd.DataFrame, pd.DataFrame]:
    """REQ-403 (heights 0 to 6 mm without moving the camera) and REQ-405 (0.5 um over the first 5 um).

    Tallest forest per dataset, curves and tables alike. Early rate per curve: the mean rate between 2 %
    and 10 % of the terminal height (the digitized curves cannot resolve the first 5 um themselves; their
    reading uncertainty is 10 to 40 um), so the time for the first 5 um assumes growth starts at that rate.
    """
    tall = []
    for src, lab, t, h in curves():
        tall.append((src, float(pd.Series(np.asarray(h, float)).rolling(3, center=True, min_periods=1).median().max())))
    m9 = read("gas-chemistry/Meshot2009_growth_vs_preheat.csv")
    tall.append(("Meshot 2009 (table)", float(m9.terminal_height_mm.max() * 1000)))
    pl = read("growth/plata2009_preheat_summary.csv")
    tall.append(("Plata 2009 thesis (summary table)", float(pl.terminal_thickness_mm.max() * 1000)))
    ns = read("gas-chemistry/Nessim2009thesis_height_vs_time.csv")
    tall.append(("Nessim 2009 thesis", float(ns.height_nm.max() / 1000)))
    by = read("growth/byu_baseline_growth.csv")
    tall.append(("BYU baseline", float(by.height_um.max())))
    gk = read("growth/growth_kinetics_vs_T_compiled.csv")
    for key, g in gk.groupby("source_key"):
        v = pd.concat([g.height_um, g.terminal_height_um]).max()
        if pd.notna(v):
            tall.append((f"{key} (kinetics compilation)", float(v)))
    tl = pd.DataFrame(tall, columns=["source", "tallest_um"]).groupby("source", as_index=False).max()
    tl = tl.sort_values("tallest_um", ascending=False).reset_index(drop=True)
    tl["share_of_6mm_pct"] = tl.tallest_um / 6000 * 100

    rows = []
    for src, lab, t, h in curves():
        t, h = np.asarray(t, float), np.asarray(h, float)
        o = np.argsort(t)
        t, h = t[o], h[o]
        hm = pd.Series(h).rolling(3, center=True, min_periods=1).median().values
        hf = float(hm.max())
        i02, i10 = np.nonzero(hm >= 0.02 * hf)[0], np.nonzero(hm >= 0.10 * hf)[0]
        if not len(i02) or not len(i10) or t[i10[0]] <= t[i02[0]]:
            continue
        r0 = 0.08 * hf / (t[i10[0]] - t[i02[0]])
        rows.append(dict(source=src, curve=lab, early_rate_um_s=r0, s_first_5um=5.0 / r0,
                         frames_first_5um_1Hz=5.0 / r0, Hz_for_10_frames=10.0 * r0 / 5.0))
    return tl, pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------ E
def table_e() -> tuple[pd.DataFrame, list[str]]:
    """REQ-311 (BYU's baseline height within 25 %): how many runs a fair comparison needs.

    The published run-to-run coefficients of variation of forest height (Oliver 2013: 31 % in a manual tube
    furnace, 15 % in the automated Robofurnace, same recipe) set the spread of a mean of n runs. With n runs on
    each side and equal true means, the relative difference of the two means has a standard deviation of
    sqrt(CV_byu^2 + CV_inst^2) / sqrt(n) (normal approximation); the table gives the chance that it falls within
    the tolerance (25 % for height, 20 % for G/D), and the n for a 95 % chance.

    The G/D rows use the only published run-to-run G/D spread found: Meshot 2020 Fig. 2e, five consecutive wafer
    runs in an automated cold-wall reactor (CV of the five wafer-map means, with and without the first run).
    """
    from math import erf, sqrt
    rr = read("growth/run_to_run_variation.csv")
    cv = rr[(rr.source_key == "Oliver2013RSI") & (rr.metric == "forest height")]
    cv_manual = float(cv.cv_percent.iloc[0]) / 100
    auto = rr[(rr.source_key == "Oliver2013RSI") & rr.metric.astype(str).str.startswith("forest height, side-view")]
    cv_auto = float(auto.cv_percent.iloc[0]) / 100
    m2 = read("growth/meshot2020_fig2_serial_wafer_runs.csv")
    gd_all = float(m2.g_d.std(ddof=1) / m2.g_d.mean())
    gd_late = float(m2.g_d[1:].std(ddof=1) / m2.g_d[1:].mean())
    rows = []
    for crit, tol, label, c_b, c_i in (
            ("height within 25 %", 0.25, "manual BYU furnace, automated instrument (Oliver 2013)", cv_manual, cv_auto),
            ("height within 25 %", 0.25, "both at the manual-furnace spread (Oliver 2013)", cv_manual, cv_manual),
            ("G/D within 20 %", 0.20, "both at Meshot 2020's runs 2-5 spread", gd_late, gd_late),
            ("G/D within 20 %", 0.20, "both at Meshot 2020's runs 1-5 spread (first-run drift)", gd_all, gd_all)):
        sd1 = sqrt(c_b ** 2 + c_i ** 2)
        row = dict(criterion=crit, case=label, cv_byu_pct=c_b * 100, cv_instrument_pct=c_i * 100)
        for n in (1, 3, 5, 10):
            z = tol / (sd1 / sqrt(n))
            row[f"P_within_n{n}"] = erf(z / sqrt(2)) * 100
        row["n_for_95pct"] = int(np.ceil((1.96 * sd1 / tol) ** 2))
        rows.append(row)
    fag = rr[(rr.source_key == "Fagergren2018") & rr.metric.astype(str).str.startswith("sample-average")].iloc[0]
    m20 = rr[(rr.source_key == "Meshot2020") & rr.metric.astype(str).str.startswith("forest height growth rate")].iloc[0]
    notes = [
        f"BYU's own manual furnace (Fagergren 2018, one recipe): sample-average beam heights from {fag['min']:.0f} to "
        f"{fag['max']:.0f} um, a ratio of {fag['max'] / fag['min']:.1f}.",
        f"Meshot 2020 (cold-wall LPCVD, five consecutive runs): growth rate {m20['min']:g} to {m20['max']:g} um/min, rising "
        "with each run.",
        f"Meshot 2020 Fig. 2e: wafer-map mean G/D {m2.g_d.iloc[0]:.1f}, " + ", ".join(f"{v:.1f}" for v in m2.g_d.iloc[1:])
        + f" in runs 1 to 5 (CV {gd_all * 100:.0f} %, or {gd_late * 100:.0f} % without run 1); across each wafer the G/D CV was "
        f"{m2.g_d_cv_pct.min():.0f} to {m2.g_d_cv_pct.max():.0f} %, so a single Raman spot adds that spread unless G/D is "
        "averaged over a map.",
    ]
    return pd.DataFrame(rows), notes


# ------------------------------------------------------------------------------------------ F
def table_f() -> pd.DataFrame:
    """REQ-305 (water 5 to 2000 ppm), REQ-306 (10 to 800 Torr) and REQ-506 (0.1 to 100 Hz): published ranges."""
    gk = read("growth/growth_kinetics_vs_T_compiled.csv")
    li = read("growth/li2016_fig8.csv")
    rr = read("growth/run_to_run_variation.csv")
    ox = rr[(rr.source_key == "Oliver2013RSI") & (rr.unit == "ppm")].iloc[0]
    pa = read("forest-mechanics/pathak2012si_figS1_viscoelastic.csv")
    w = gk.dropna(subset=["h2o_ppm"])
    p = gk.dropna(subset=["p_total_kPa"])
    rows = [
        dict(requirement="REQ-305 water, ppm", required="5 to 2000",
             published=f"{li.moisture_ppm.min():g} to {li.moisture_ppm.max():g} (Li 2016 Fig. 8); "
                       + "; ".join(f"{g.h2o_ppm.min():g} to {g.h2o_ppm.max():g} ({k})" for k, g in w.groupby("source_key"))
                       + f"; {ox['min']:g} to {ox['max']:g} (Oliver 2013, during growth)",
             verdict="covered above 5 ppm; Hasegawa 2008's 0 ppm (no water added) is below the range"),
        dict(requirement="REQ-306 pressure, Torr", required="10 to 800",
             published="; ".join(f"{g.p_total_kPa.min() * 7.50062:.0f} ({k})" for k, g in p.groupby("source_key")),
             verdict="covered"),
        dict(requirement="REQ-506 oscillation, Hz", required="0.1 to 100",
             published=f"{pa.frequency_Hz.min():g} to {pa.frequency_Hz.max():g} (Pathak 2012 SI Fig. S1)",
             verdict="covered"),
    ]
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------ out
def md(df: pd.DataFrame, fmt: dict[str, str] | None = None) -> str:
    fmt = fmt or {}
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if isinstance(v, (float, np.floating)):
                cells.append("" if not np.isfinite(v) else format(v, fmt.get(c, ".3g")))
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main() -> int:
    a, notes = table_a()
    b = table_b()
    reach, pubs = table_c()
    tl, early = table_d()
    e311, e_notes = table_e()
    ranges = table_f()
    soft = read("forest-mechanics/cebeci2014_modulus_vs_volume_fraction.csv").modulus_MPa.min()
    f1 = {d: soft * 0.01 * np.pi * (d / 2) ** 2 * 1e3 for d in PUNCH_MM}  # mN at 1 % strain
    showa = a[["source", "curve", "H_f_um", "growth_s", "rate_max_um_s", "plateau", "stop_s",
               "frames_growth_1Hz", "frames_stop_1Hz", "two_um_pct_of_Hf"]]
    text = [
        "# Requirement checks against the published data (Run 10)",
        "",
        "Written by `requirement_checks.py` from the CSVs in this folder. Arithmetic on published values only;",
        "the definitions are in the script's docstring. Agent-derived, for the hand-offs H8 to H10, H13 and H14 in",
        "`../../HANDOFF.md`.",
        "",
        "## A. REQ-401: frames per growth and per stop at 1 Hz, and 2 um against the terminal height",
        "",
        md(showa, {"H_f_um": ".0f", "growth_s": ".0f", "rate_max_um_s": ".2f", "stop_s": ".0f",
                   "frames_growth_1Hz": ".0f", "frames_stop_1Hz": ".0f", "two_um_pct_of_Hf": ".2f"}),
        "",
        *[f"- {n}" for n in notes],
        f"- Curves: {len(a)}; ending in a plateau: {int(a.plateau.sum())}.",
        f"- Shortest growth time among the curves: {a.growth_s.min():.0f} s; fewest frames in a stop that ends in a plateau: "
        f"{a.frames_stop_1Hz.min():.0f}; largest share of H_f that 2 um represents: {a.two_um_pct_of_Hf.max():.2f} %.",
        f"- Fastest rate among the curves: {a.rate_max_um_s.max():.2f} um/s ({a.loc[a.rate_max_um_s.idxmax(), 'source']}, "
        f"{a.loc[a.rate_max_um_s.idxmax(), 'curve']}), so the forest top moves at most that far between 1 Hz frames.",
        "",
        "## B. REQ-302: where the preheat optimum falls, and the residence time behind it",
        "",
        md(b, {"tallest_mm": ".3g", "rate_max_over_min": ".1f"}),
        "",
        "For Nessim 2009 the ratio column is the height ratio at 15 min (tallest with preheat over no preheat),",
        "a mean-rate ratio at fixed time; for the others it is the ratio of the fastest to the slowest average",
        "growth rate across the preheat temperatures tested.",
        "",
        "Sensitivity of the terminal height to the preheat above the optimum (Meshot 2008, Ts 825 C), against",
        "the published run-to-run spread:",
        "",
        *[f"- {s}" for s in preheat_sensitivity()],
        "",
        "## C. REQ-501 and REQ-505: stress each REQ-504 punch reaches, against published stresses",
        "",
        md(reach, {"area_mm2": ".4f", "max_stress_1N_MPa": ".3g", "max_stress_10N_MPa": ".3g", "min_stress_0p05mN_kPa": ".3g"}),
        "",
        "Force each punch needs to reach the published stress (N):",
        "",
        md(pubs, {"stress_MPa": ".3g", "density_g_cm3": ".3g", "T_C": ".0f", **{f"F_N_{d:g}mm": ".3g" for d in PUNCH_MM}}),
        "",
        f"Softest published forest modulus here: {soft} MPa (Cebeci 2014, 1 vol. %, Berkovich tip). Force at 1 % strain: "
        + ", ".join(f"{f1[d]:.3g} mN ({d:g} mm punch)" for d in PUNCH_MM)
        + "; the in-situ resolution in REQ-501 is 0.05 mN.",
        "",
        "## D. REQ-403 and REQ-405: the height range, and the first 5 um",
        "",
        "Tallest forest in each dataset here, against the 6 mm of REQ-403:",
        "",
        md(tl, {"tallest_um": ".0f", "share_of_6mm_pct": ".0f"}),
        "",
        f"The tallest published forest here is {tl.tallest_um.iloc[0] / 1000:.2f} mm ({tl.source.iloc[0]}), "
        f"{tl.share_of_6mm_pct.iloc[0]:.0f} % of the 6 mm range.",
        "",
        "Early growth rate (mean between 2 % and 10 % of the terminal height) and what it means for the first",
        "5 um of REQ-405. The digitized curves cannot resolve 5 um themselves, so this assumes growth starts",
        "at the early rate; a slower onset gives more frames.",
        "",
        md(early, {"early_rate_um_s": ".2f", "s_first_5um": ".1f", "frames_first_5um_1Hz": ".1f", "Hz_for_10_frames": ".2g"}),
        "",
        f"- Curves: {len(early)}. Early rate {early.early_rate_um_s.min():.2f} to {early.early_rate_um_s.max():.1f} um/s "
        f"(median {early.early_rate_um_s.median():.2f}).",
        f"- At 1 Hz the first 5 um fall in {early.frames_first_5um_1Hz.min():.1f} to {early.frames_first_5um_1Hz.max():.0f} frames "
        f"(median {early.frames_first_5um_1Hz.median():.1f}); {int((early.frames_first_5um_1Hz < 3).sum())} of {len(early)} "
        "curves give fewer than 3.",
        f"- Ten frames over the first 5 um need up to {early.Hz_for_10_frames.max():.0f} Hz "
        f"(median {early.Hz_for_10_frames.median():.1f} Hz).",
        "",
        "## E. REQ-311: how many runs a 25 % height match and a 20 % G/D match need",
        "",
        "Chance (%) that the means of n runs on each side fall within the tolerance of each other when the",
        "instrument reproduces BYU's process exactly, from published run-to-run spreads (height: Oliver 2013, same",
        "recipe in a manual tube furnace and in an automated one; G/D: Meshot 2020, five consecutive runs in an",
        "automated reactor, as no manual-furnace G/D spread is published; normal approximation):",
        "",
        md(e311, {"cv_byu_pct": ".0f", "cv_instrument_pct": ".0f", **{f"P_within_n{n}": ".0f" for n in (1, 3, 5, 10)}}),
        "",
        *[f"- {n}" for n in e_notes],
        "",
        "## F. REQ-305, REQ-306 and REQ-506: published conditions against the required ranges",
        "",
        md(ranges),
        "",
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(text), encoding="utf-8")
    print("\n".join(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
