#!/usr/bin/env python3
"""Where the 1D model is not enough: the chemistry of each finished 3D case along the 3D growth zone's gas, against
the 1D history the sweep uses everywhere else (PR 87's `c_chem3d.py`, generalized to the sweep's mixtures and flows).

Upstream of x = -250 mm (inlet coupling and preheater) both histories are the case's 1D model. From x = -250 to the
coupon's center the 3D history takes the gas field in 5 mm slices, each an isothermal batch reactor at its
mass-weighted mean temperature for its mass over the mass flow (plug flow; the slice's radial spread is averaged);
the 1D history keeps the 1D rings. Both march CRECK C1-C3 with `run1d.march` and report the gas at the coupon's
center with `run1d.composition`, then the growth each predicts (species link, best-fit constants).

    python options/sweep-c/chem3d.py            # every runner 3D case (c3_*) in out/3d/; writes out/chem3d.csv
    python options/sweep-c/chem3d.py "orc_*" chem3d_orc.csv     # the ORC grid's cases
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent / "cht"))
import common as C  # noqa: E402
import run1d as R1  # noqa: E402
from c_post import cell_data  # noqa: E402
from case import RUNS  # noqa: E402
from post import latest_time  # noqa: E402

OUT3 = C.OUT / "3d"
X0 = -250.0          # mm: where the 3D growth zone starts (PR 87's coupling plane)


def one(name: str) -> dict:
    case = RUNS / name
    spec = json.loads((case / "spec.json").read_text())
    sc = spec["sweep_case"]
    fits = json.loads((case / "gas_fits.json").read_text())
    X = C.mixture(sc["r"], sc["dil"], sc["inert"], sc["water_ppm"])
    t = latest_time(case)
    Cc, V, T = cell_data(case, t, "gas")
    rho = spec["P"] * fits["W"] / 1000.0 / (8.314462618 * T)
    mdot = fits["mdot_kg_s"]
    edges = np.arange(X0 / 1e3, 0.0 + 1e-9, 0.005)
    idx = np.digitize(Cc[:, 0], edges) - 1
    ok = (idx >= 0) & (idx < len(edges) - 1)
    m_bin = np.bincount(idx[ok], weights=(rho * V)[ok], minlength=len(edges) - 1)
    T_bin = np.bincount(idx[ok], weights=(rho * V * T)[ok], minlength=len(edges) - 1) / m_bin
    dt3 = m_bin / mdot
    d = pd.read_csv(OUT3 / "gas1d" / f"{name}.csv")
    x1, Tg1, t1 = d.x_mm.values, d.gas_C.values + 273.15, d.time_from_inlet_s.values
    dt1 = np.diff(np.concatenate([[0.0], 0.5 * (t1[1:] + t1[:-1]), [t1[-1] + 0.5 * (t1[-1] - t1[-2])]]))
    up, zone = x1 < X0, (x1 >= X0) & (x1 < 0.0)
    out = dict(name=name)
    for key, Th, dth in (("1d", Tg1[x1 < 0.0], dt1[x1 < 0.0]),
                         ("3d", np.concatenate([Tg1[up], T_bin]), np.concatenate([dt1[up], dt3]))):
        rec, _ = R1.march(X, Th, dth, record_idx=(len(Th) - 1,))
        comp = R1.composition(rec[len(Th) - 1])
        out.update({f"{k}_{key}": v for k, v in comp.items()})
    out.update(zone_s_above_700C_1d=float(dt1[zone & (Tg1 > 973.15)].sum()),
               zone_s_above_700C_3d=float(dt3[T_bin > 973.15].sum()),
               zone_s_1d=float(dt1[zone].sum()), zone_s_3d=float(dt3.sum()))
    return out


def growth(df: pd.DataFrame) -> pd.DataFrame:
    """Best-fit growth (species link) from each history's gas at the catalyst, at the 3D coupon temperature, through
    growth.py's own inputs (`case_inputs`), conversion map and BYU anchor."""
    import growth as GR
    cal = GR.calibration_series()
    Ps, _ = GR.load_draws(1, 84)
    P = Ps[0]                                          # draw 0 is the best fit
    lv_a, lt_a, _ = GR.byu_anchor(P, cal)
    rows = []
    for _, r in df.iterrows():
        Tc = json.loads((OUT3 / f"{r['name']}.json").read_text())["coupon_top"]["center_C"]
        sc = json.loads((RUNS / r["name"] / "spec.json").read_text())["sweep_case"]
        res = {}
        for key in ("1d", "3d"):
            row = {k: sc[k] for k in ("r", "dil", "inert", "water_ppm", "Tf_C", "Tp_C")}
            row.update({k[:-3]: v for k, v in r.items() if isinstance(k, str) and k.endswith(f"_{key}")
                        and (k.startswith("x_") or k.startswith("cshare_"))})
            I = GR.case_inputs(pd.DataFrame([row]))
            a_b, a_t = GR.species_map(P, cal, I["f_act"].values, I["f_tar"].values)
            k = GR.kin(P, np.array([Tc]), I.xc_in.values, I.xh_in.values, np.array([sc["water_ppm"]]),
                       I.p_c2h4_cat.values, a_b, a_t, lv_a, lt_a)
            res[f"f_act_{key}"] = float(I["f_act"].iloc[0])
            res[f"v0_{key}"] = float(np.squeeze(k["v0"]))
            res[f"tau_{key}"] = float(np.squeeze(k["tau"]))
            res[f"H_term_{key}_um"] = float(np.squeeze(k["H_term"]))
        rows.append(res)
    return pd.concat([df.reset_index(drop=True), pd.DataFrame(rows)], axis=1)


def main(pattern: str = "c3_*", out_name: str = "chem3d.csv"):
    names = sorted(p.stem for p in OUT3.glob(f"{pattern}.json") if not p.stem.endswith("_window_stress"))
    rows = []
    for n in names:
        rows.append(one(n))
        r = rows[-1]
        print(f"{n[:5]}  C2H4 left {100 * r['cshare_C2H4_1d']:.1f} / {100 * r['cshare_C2H4_3d']:.1f} %   "
              f"C2H2 {r['x_C2H2_ppm_1d']:.0f} / {r['x_C2H2_ppm_3d']:.0f} ppm   tar {100 * r['cshare_tar_1d']:.2f} / "
              f"{100 * r['cshare_tar_3d']:.2f} %   zone above 700 C {r['zone_s_above_700C_1d']:.2f} / "
              f"{r['zone_s_above_700C_3d']:.2f} s", flush=True)
    df = pd.DataFrame(rows)
    try:
        df = growth(df)
    except Exception as e:  # noqa: BLE001  (the chemistry comparison stands without the growth numbers)
        print("growth step skipped:", str(e)[:200])
    df.to_csv(C.OUT / out_name, index=False, float_format="%.6g")
    print(f"wrote out/{out_name} ({len(df)} cases)")


if __name__ == "__main__":
    main(*sys.argv[1:3])
