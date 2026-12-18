#!/usr/bin/env python3
"""Tables of the geometry study: the preheat geometry, the gap arrangements, the operating window against PR 89's,
the "how hot against how long" map and the downstream condensation. Writes out/summary.md and out/tables.json; the
README quotes them.

    python analysis.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tube1d as T1  # noqa: E402
import common as C  # noqa: E402

OUT = HERE / "out"
BORE_NAME = {"D10": "10 mm (8 mm bore)", "D16": "16 mm (13 mm bore)", "D25": "25 mm (22 mm bore)",
             "D50": "2 in., 50 mm (44 mm bore)"}
LAYOUT_NAME = {"today": "today: two bodies 40 mm apart (heated zones 280 mm apart)",
               "butted": "bodies butted (240 mm)", "short": "60 mm inner vestibules, butted (120 mm)",
               "multizone": "one multi-zone furnace (40 mm transition)", "traced300": "gap heat-traced at 300 C",
               "traced450": "gap heat-traced at 450 C", "traced600": "gap heat-traced at 600 C",
               "narrowto220": "narrow tube on through the gap to -220 mm",
               "narrowto100": "narrow tube on to the growth zone, -100 mm"}


def band(r, key, nd=0):
    f = f"{{:,.{nd}f}}"
    return f"{f.format(r[key + '_p50'])} ({f.format(r[key + '_p16'])} to {f.format(r[key + '_p84'])})"


def load(name: str) -> pd.DataFrame:
    d = pd.read_csv(OUT / f"{name}_growth.csv")
    d["Tp"] = pd.to_numeric(d.Tp_C, errors="coerce")
    return d


def body_tau(row) -> float:
    """Arrhenius-equivalent time at the set point of the whole preheat body (heated zone and both vestibules, up to
    the reducer), from a thermal solve of the case's geometry (no chemistry)."""
    if not np.isfinite(row.Tp):
        return 0.0
    geo = {k[2:]: row[k] for k in row.index if k.startswith("g_") and k != "g_name"}
    for k in ("pre_od", "pre_id", "grow_od", "grow_id", "pre_heated", "pre_vest_up", "pre_vest_dn", "grow_heated",
              "grow_vest_up", "grow_vest_dn", "body_gap", "transition", "shift"):
        geo[k] = float(geo[k])
    for k in ("trace_C", "reducer_x"):
        geo[k] = None if (k not in geo or pd.isna(geo[k])) else float(geo[k])
    geo["reducer_loss"] = True
    g = T1.geometry(**geo)
    X = C.mixture(row.r, row.dil, row.inert, row.water_ppm)
    r = T1.solve(g, row.Tp, row.Tf_C, gas=X, sccm=row.Q_sccm)
    x, Tg, dt = r["x_mm"], r["Tg"], r["dt"]
    pre = r["furnaces"][0]
    end = pre["body_b"] if pre["body_b"] is not None else r["furnaces"][1]["a"]
    m = x <= end
    E = 1.5271 / 8.617333262e-5
    return float(np.sum(dt[m] * np.exp(-E / Tg[m])) / math.exp(-E / (row.Tp + 273.15)))


def preheat_tables(d: pd.DataFrame) -> dict:
    off = d[d.group == "off"].set_index("Q_sccm")
    rows = []
    for (b, L, Q), q in d[d.group != "off"].groupby(["group", "g_pre_heated", "Q_sccm"]):
        q = q.sort_values("Tp")
        w = q[q.in_window]
        tmax = float(w.Tp.max()) if len(w) else float("nan")
        at = q[q.Tp == tmax].iloc[0] if len(w) else None
        best = w.loc[w.H_term_M2_p50.idxmax()] if len(w) else None
        r750 = q[q.Tp == 750.0].iloc[0]
        rows.append(dict(bore=b, L_mm=L, Q_sccm=Q, tau_heated_750_s=r750.preheat_zone_residence_s,
                         max_Tp_in_window=tmax, n_in_window=int(len(w)),
                         C2H2_at_max=at.x_C2H2_ppm if at is not None else np.nan,
                         C6H6_at_max=at.x_C6H6_ppm if at is not None else np.nan,
                         CH4_at_max=at.x_CH4_ppm if at is not None else np.nan,
                         H_M2_at_max=at.H_term_M2_p50 if at is not None else np.nan,
                         H_M1_at_max=at.H_term_M1_p50 if at is not None else np.nan,
                         best_H_M2=best.H_term_M2_p50 if best is not None else np.nan,
                         best_Tp=best.Tp if best is not None else np.nan,
                         H_M2_off=off.loc[Q, "H_term_M2_p50"], H_M1_off=off.loc[Q, "H_term_M1_p50"],
                         dp_Pa_1000C=float(q.dp_total_Pa.max()), Re_pre_max=float(q.preheat_Re.max())))
    T = pd.DataFrame(rows)
    # same acetylene, how much benzene and methane: interpolate each bore's set-point curve (log-log) at fixed C2H2
    eq = []
    for (b, L, Q), q in d[d.group != "off"].groupby(["group", "g_pre_heated", "Q_sccm"]):
        q = q.sort_values("x_C2H2_ppm")
        for c in (1000.0, 2000.0):
            if q.x_C2H2_ppm.min() <= c <= q.x_C2H2_ppm.max():
                lx = np.log(q.x_C2H2_ppm.values)
                eq.append(dict(bore=b, L_mm=L, Q_sccm=Q, C2H2_ppm=c,
                               C6H6_ppm=float(np.exp(np.interp(math.log(c), lx, np.log(q.x_C6H6_ppm.values)))),
                               CH4_ppm=float(np.exp(np.interp(math.log(c), lx, np.log(q.x_CH4_ppm.values)))),
                               tar_pct=float(100 * np.exp(np.interp(math.log(c), lx, np.log(q.cshare_tar.values)))),
                               Tp_C=float(np.interp(math.log(c), lx, q.Tp.values))))
    E = pd.DataFrame(eq)
    return dict(table=T, equal_acetylene=E)


def gap_tables(d: pd.DataFrame) -> dict:
    d = d.copy()
    d["layout"] = d.group
    d["pre"] = d.name.str.extract(r"gap_[^_]+_([^_]+)_T")[0]
    d.loc[d.group == "off", "pre"] = "off"
    d["shift"] = d.name.str.extract(r"_s(m50|0|p50)$")[0]
    rows = []
    base = d[(d.group != "multizone-w")]
    for (lay, pre, tp, Q), q in base.groupby(["layout", "pre", d.Tp.fillna(-1), "Q_sccm"]):
        mid = q[q["shift"] == "0"]
        if not len(mid):
            continue
        m = mid.iloc[0]
        rows.append(dict(layout=lay, pre=pre, Tp=tp if tp >= 0 else None, Q_sccm=Q,
                         gas_gap_min_C=m.gas_C_gap_min, t700_s=m.time_above_700C_before_coupon_s,
                         t600_s=m.time_above_600C_before_coupon_s, C2H2_ppm=m.x_C2H2_ppm, C6H6_ppm=m.x_C6H6_ppm,
                         CH4_ppm=m.x_CH4_ppm, C2H4_left=m.cshare_C2H4, tar_pct=100 * m.cshare_tar,
                         T_coupon_C=m.T_coupon_C, H_M2=m.H_term_M2_p50, H_M2_p16=m.H_term_M2_p16,
                         H_M2_p84=m.H_term_M2_p84, H_M2_profile_lo=q.H_term_M2_p50.min(),
                         H_M2_profile_hi=q.H_term_M2_p50.max(), H_M1=m.H_term_M1_p50,
                         H_M1_profile_lo=q.H_term_M1_p50.min(), H_M1_profile_hi=q.H_term_M1_p50.max(),
                         in_window=bool(m.in_window), in_window_all_profiles=bool(q.in_window.all()),
                         in_window_M1=bool(m.in_window_M1), seal_in_C=m.seal_inlet_C,
                         heat_pre_W=m.heat_to_tube_preheat_W))
    G = pd.DataFrame(rows)
    W = d[d.group == "multizone-w"].copy()
    return dict(table=G, multizone_w=W)


WIN_NAME = {"D50L200": "2 in., 200 mm (today)", "D10L200": "10 mm, 200 mm (fits today's furnace)",
            "D10L100": "10 mm, 100 mm", "D10L50": "10 mm, 50 mm", "D16L100": "16 mm, 100 mm"}


def window_tables(d: pd.DataFrame) -> pd.DataFrame:
    """The hottest preheat set point inside PR 89's limits, by preheat tube, growth set point and flow: on the
    species link and on the twin's own law, at the modeled wall profile and (where run) the lowest over the profile
    bracket; and whether the preheat-off setting itself passes."""
    d = d.copy()
    d["shift"] = d.name.str.extract(r"_s(m50|0|p50)$")[0]
    rows = []

    def hottest(q, col):
        w = q[q[col].astype(bool) & q.Tp.notna()]
        return float(w.Tp.max()) if len(w) else float("nan")

    for (g, Tf, Q), q in d.groupby(["group", "Tf_C", "Q_sccm"]):
        q0 = q[q["shift"] == "0"]
        r = dict(geometry=g, Tf_C=Tf, Q_sccm=Q)
        if g == "off":
            r.update(off_in_window=bool(q0.in_window.astype(bool).any()),
                     off_in_window_M1=bool(q0.in_window_M1.astype(bool).any()),
                     off_in_window_all_profiles=bool(q.groupby("shift").in_window.apply(
                         lambda s_: s_.astype(bool).any()).all()) if q["shift"].nunique() > 1 else None)
        else:
            r.update(hottest_M2=hottest(q0, "in_window"), hottest_M1=hottest(q0, "in_window_M1"))
            if q["shift"].nunique() > 1:
                per = [hottest(q[q["shift"] == sk], "in_window") for sk in ("m50", "0", "p50")]
                r.update(hottest_M2_profile_low=float(np.nanmin(per)) if np.isfinite(per).any() else float("nan"),
                         hottest_M2_profile_high=float(np.nanmax(per)) if np.isfinite(per).any() else float("nan"))
        rows.append(r)
    return pd.DataFrame(rows)


def md_table(df: pd.DataFrame, cols: list[tuple[str, str, str]]) -> str:
    """cols: (column, header, format)"""
    out = ["| " + " | ".join(h for _, h, _ in cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        cells = []
        for c, _, f in cols:
            v = r[c]
            if isinstance(v, float) and not np.isfinite(v):
                cells.append("–")
            elif f == "bool":
                cells.append("yes" if v else "no")
            elif f:
                cells.append(format(v, f))
            else:
                cells.append(str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def main():
    res = {}
    lines = ["# Geometry C: summary tables (generated by analysis.py)", ""]
    if (OUT / "preheat_growth.csv").exists():
        d = load("preheat")
        P = preheat_tables(d)
        T = P["table"]
        # Arrhenius-equivalent time of the whole preheat body at 850 C, 1,300 sccm (heated zone + vestibules)
        sub = d[(d.Q_sccm == 1300) & (d.Tp == 850.0)].copy()
        sub["tau_body_eq_s"] = [body_tau(r) for _, r in sub.iterrows()]
        sub["tau_heated_eq_s"] = sub.preheat_tau_eq_at_setpoint_s
        res["preheat_body_tau_850"] = sub[["group", "g_pre_heated", "preheat_zone_residence_s", "tau_heated_eq_s",
                                           "tau_body_eq_s"]].to_dict(orient="records")
        T.to_csv(OUT / "preheat_table.csv", index=False, float_format="%.5g")
        P["equal_acetylene"].to_csv(OUT / "preheat_equal_acetylene.csv", index=False, float_format="%.5g")
        res["preheat"] = T.to_dict(orient="records")
        res["equal_acetylene"] = P["equal_acetylene"].to_dict(orient="records")
        t13 = T[T.Q_sccm == 1300].copy()
        t13["bore_name"] = t13.bore.map(BORE_NAME)
        lines += ["## Preheat geometry at 1,300 sccm (recipe A's ratio, growth furnace 750 C, dry)", "",
                  md_table(t13, [("bore_name", "Preheat tube", ""), ("L_mm", "Heated length, mm", ".0f"),
                                 ("tau_heated_750_s", "Gas time in the heated zone at 750 C, s", ".2f"),
                                 ("max_Tp_in_window", "Hottest set point inside the window, C", ".0f"),
                                 ("C2H2_at_max", "C2H2 at the catalyst there, ppm", ",.0f"),
                                 ("C6H6_at_max", "Benzene there, ppm", ",.0f"),
                                 ("H_M2_at_max", "Height there, species link, um", ".0f"),
                                 ("H_M1_at_max", "Height there, twin's own law, um", ".0f"),
                                 ("best_H_M2", "Tallest inside the window, um", ".0f"),
                                 ("H_M2_off", "Preheat off, um", ".0f"),
                                 ("dp_Pa_1000C", "Pressure drop at 1,000 C, Pa", ".2g")]), ""]
        e = P["equal_acetylene"]
        e13 = e[(e.Q_sccm == 1300)].copy()
        e13["bore_name"] = e13.bore.map(BORE_NAME)
        lines += ["## At equal acetylene at the catalyst (1,300 sccm)", "",
                  md_table(e13.sort_values(["C2H2_ppm", "bore", "L_mm"]),
                           [("C2H2_ppm", "C2H2, ppm", ",.0f"), ("bore_name", "Preheat tube", ""),
                            ("L_mm", "Heated length, mm", ".0f"), ("Tp_C", "Set point needed, C", ".0f"),
                            ("C6H6_ppm", "Benzene, ppm", ",.0f"), ("CH4_ppm", "Methane, ppm", ",.0f"),
                            ("tar_pct", "Tar, % of carbon", ".2f")]), ""]
    if (OUT / "gap_growth.csv").exists():
        d = load("gap")
        G = gap_tables(d)
        g = G["table"]
        g.to_csv(OUT / "gap_table.csv", index=False, float_format="%.5g")
        res["gap"] = g.to_dict(orient="records")
        g13 = g[g.Q_sccm == 1300].copy()
        g13["layout_name"] = g13.layout.map(lambda s: LAYOUT_NAME.get(s, s))
        g13["Tp_s"] = g13.Tp.map(lambda v: "off" if v is None or (isinstance(v, float) and not np.isfinite(v))
                                 else f"{v:.0f}")
        g13["H_M2_s"] = [f"{a:.0f} ({b:.0f} to {c:.0f}); profile {e:.0f} to {f:.0f}" for a, b, c, e, f in
                         zip(g13.H_M2, g13.H_M2_p16, g13.H_M2_p84, g13.H_M2_profile_lo, g13.H_M2_profile_hi)]
        g13["H_M1_s"] = [f"{a:.0f} (profile {b:.0f} to {c:.0f})" for a, b, c in
                         zip(g13.H_M1, g13.H_M1_profile_lo, g13.H_M1_profile_hi)]
        lines += ["## Gap arrangements at 1,300 sccm", "",
                  md_table(g13.sort_values(["pre", "Tp_s", "layout"]),
                           [("layout_name", "Gap", ""), ("pre", "Preheat tube", ""), ("Tp_s", "Preheat, C", ""),
                            ("gas_gap_min_C", "Gas in the gap, coldest, C", ".0f"),
                            ("t700_s", "Gas above 700 C before the coupon, s", ".2f"),
                            ("C2H2_ppm", "C2H2, ppm", ",.0f"), ("C6H6_ppm", "Benzene, ppm", ",.0f"),
                            ("tar_pct", "Tar, % of carbon", ".2f"),
                            ("H_M2_s", "Height, species link, um (16-84 %; wall profile)", ""),
                            ("H_M1_s", "Height, twin's own law, um", ""),
                            ("in_window_all_profiles", "In the window at every profile", "bool")]), ""]
    if (OUT / "window_growth.csv").exists():
        d = load("window")
        W = window_tables(d)
        W.to_csv(OUT / "window_table.csv", index=False, float_format="%.5g")
        res["window"] = W.to_dict(orient="records")
        Tfs = sorted(W.Tf_C.unique())
        hdr = "| Preheat tube | sccm | " + " | ".join(f"growth {t:.0f} C" for t in Tfs) + " |"
        out = [hdr, "|---|---|" + "---|" * len(Tfs)]
        for g in ["D50L200", "D10L200", "D10L100", "D10L50", "D16L100"]:
            for Q in sorted(W.Q_sccm.unique()):
                cells = []
                for Tf in Tfs:
                    r = W[(W.geometry == g) & (W.Tf_C == Tf) & (W.Q_sccm == Q)]
                    if not len(r):
                        cells.append("")
                        continue
                    r = r.iloc[0]
                    a = "none" if not np.isfinite(r.hottest_M2) else f"{r.hottest_M2:.0f}"
                    b = "none" if not np.isfinite(r.hottest_M1) else f"{r.hottest_M1:.0f}"
                    c = ""
                    if "hottest_M2_profile_low" in r and np.isfinite(r.get("hottest_M2_profile_low", np.nan)):
                        c = f" ({r.hottest_M2_profile_low:.0f} to {r.hottest_M2_profile_high:.0f})"
                    cells.append(f"{a}{c}; {b}")
                out.append(f"| {WIN_NAME.get(g, g)} | {Q:,.0f} | " + " | ".join(cells) + " |")
        offrow = []
        for Q in sorted(W.Q_sccm.unique()):
            cells = []
            for Tf in Tfs:
                r = W[(W.geometry == "off") & (W.Tf_C == Tf) & (W.Q_sccm == Q)].iloc[0]
                cells.append(("yes" if r.off_in_window else "no") + "; " + ("yes" if r.off_in_window_M1 else "no"))
            offrow.append(f"| preheat off | {Q:,.0f} | " + " | ".join(cells) + " |")
        lines += ["## The operating window on PR 89's axes (recipe A's ratio, dry)", "",
                  "Hottest preheat set point, C, that passes all of PR 89's limits: species link (lowest to highest "
                  "over the wall-profile bracket, where run); twin's own law. Preheat off: passes on each link.", "",
                  *out, *offrow, ""]
    if (OUT / "map_ttau_growth.csv").exists():
        m = pd.read_csv(OUT / "map_ttau_growth.csv")
        off = m.H_term_M2_p50.max()
        res["map"] = dict(n=int(len(m)), max_H_M2=float(off), max_H_M1=float(m.H_term_M1_p50.max()))
    (OUT / "tables.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    (OUT / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:200]))


if __name__ == "__main__":
    main()
