"""Temperature across the Si coupon: a two-layer conduction model (quartz carrier and Si coupon, each a 2D sheet with
in-plane conduction) heated by the HeatWave button through the carrier's contact, losing heat by radiation to the
water-cooled cross and by convection with the film coefficient map from the 3D CFD (htc_<case>.csv).

Geometry (../geometry.py): button 25.4 mm diameter centered at (0, 0) under the 44 x 32 x 1.6 mm quartz carrier; the
20 x 20 x 0.5 mm coupon centered at (0, SUB_Y0 = 4 mm), so its +y edge overhangs the button's edge by up to 4.5 mm.

Agent-set parameters and brackets (README section 7): contact conductance button-carrier 1500 W/m2K (500 to 5000) and
carrier-coupon 5000 W/m2K (1500 to 20000) (gas-filled gaps of 10 to 100 um in an H2-rich gas, k 0.15 to 0.3 W/mK at
1000 K, plus radiation); emissivity of the coupon 0.65 (0.5 to 0.7, oxidized or rough Si at 1000 K), of the carrier
0.8 (0.7 to 0.9); k of fused quartz 1.9 W/mK at 1000 K; k of Si 148 (300/T)^1.3 W/mK; surroundings at 303 K, view
factor 1 for every exposed face (the stage shields are not modeled, so the overhang's loss is an upper bound).
The button temperature is solved so that the coupon's mean is the set point.

Usage: python coupon_conduction.py [--htc out/htc_base-m4.csv] [--tset 750] [--y0 4] [--case NAME]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import geometry as G  # noqa: E402

SIG = 5.670374419e-8
T_ENV = 303.15


def k_si(T):
    return 148.0 * (300.0 / T) ** 1.3


def solve(t_set_c=750.0, y0=G.SUB_Y0, h_bc=1500.0, h_cs=5000.0, eps_s=0.65, eps_c=0.8, k_c=1.9, htc=None, t_ref=315.0,
          h_uniform=None, dx=0.5, sides=True, rb=None, t_bot=T_ENV):
    CW, CD, CT = G.CARRIER
    SW, SD, ST = G.SUBSTRATE
    rb = G.HEATER_D / 2 if rb is None else rb
    nx, ny = int(round(CW / dx)), int(round(CD / dx))
    xc = (np.arange(nx) + 0.5) * dx - CW / 2
    yc = (np.arange(ny) + 0.5) * dx - CD / 2
    X, Y = np.meshgrid(xc, yc, indexing="ij")
    on_btn = np.hypot(X, Y) <= rb
    on_cpn = (np.abs(X) <= SW / 2) & (np.abs(Y - y0) <= SD / 2)
    A = (dx * 1e-3) ** 2
    # convective film coefficients on the grid: coupon top, carrier top (exposed), carrier bottom (off the button)
    if htc is not None:
        from scipy.interpolate import griddata
        d = np.loadtxt(htc, delimiter=",", comments="#")
        part, fx, fy, fz, h = d[:, 0], d[:, 1], d[:, 2], d[:, 3], d[:, 6]
        z_top_c, z_bot_c, z_top_s = G.Z_PLATEN + CT, G.Z_PLATEN, G.Z_PLATEN + CT + ST

        def grid_h(sel):
            return griddata(np.column_stack([fx[sel], fy[sel] - (0.0)]), h[sel], (X, Y), method="nearest")
        hs = grid_h((part == 0) & (np.abs(fz - z_top_s) < 0.15))
        # the CFD coupon sits at y = 4: shift its map with the coupon when y0 differs
        if abs(y0 - G.SUB_Y0) > 1e-9:
            hs = griddata(np.column_stack([fx[(part == 0) & (np.abs(fz - z_top_s) < 0.15)],
                                           fy[(part == 0) & (np.abs(fz - z_top_s) < 0.15)] - G.SUB_Y0 + y0]),
                          h[(part == 0) & (np.abs(fz - z_top_s) < 0.15)], (X, Y), method="nearest")
        hct = grid_h((part == 1) & (np.abs(fz - z_top_c) < 0.15))
        hcb = grid_h((part == 1) & (np.abs(fz - z_bot_c) < 0.15))
    else:
        hv = 0.0 if h_uniform is None else h_uniform
        hs = np.full(X.shape, hv); hct = np.full(X.shape, hv); hcb = np.full(X.shape, hv)
    if h_uniform is not None and htc is not None:
        hs = np.full(X.shape, h_uniform); hct = np.full(X.shape, h_uniform); hcb = np.full(X.shape, h_uniform)
    hs, hct, hcb = (np.clip(a, 0, None) for a in (hs, hct, hcb))
    gb = 1.0 / (1.0 / h_bc + (CT / 2e3) / k_c)                 # button -> carrier mid-plane
    nc = nx * ny
    idx_c = np.arange(nc).reshape(nx, ny)
    ci, cj = np.nonzero(on_cpn)
    ns = len(ci)
    idx_s = -np.ones((nx, ny), dtype=int)
    idx_s[ci, cj] = nc + np.arange(ns)
    N = nc + ns
    t_target = t_set_c + 273.15

    def assemble(T, Tb):
        rows, cols, vals = [], [], []
        b = np.zeros(N)
        diag = np.zeros(N)
        # in-plane conduction, carrier and coupon
        Tc = T[:nc].reshape(nx, ny)
        for (lay, kk, t, idx, mask) in (("c", lambda T_: k_c + 0 * T_, CT * 1e-3, idx_c, np.ones_like(on_cpn)),
                                        ("s", k_si, ST * 1e-3, idx_s, on_cpn)):
            for di, dj in ((1, 0), (0, 1)):
                a = mask[:-di or None, :-dj or None] & mask[di:, dj:]
                i1 = idx[:-di or None, :-dj or None][a]
                i2 = idx[di:, dj:][a]
                kf = kk(0.5 * (T[i1] + T[i2]))
                g = kf * t          # conductance between neighbors on a square grid: k t (dx/dx)
                rows += list(i1) + list(i2) + list(i1) + list(i2)
                cols += list(i2) + list(i1) + list(i1) + list(i2)
                vals += list(g) + list(g) + list(-g) + list(-g)
        # button -> carrier
        ib = idx_c[on_btn]
        diag[ib] -= gb * A
        b[ib] -= gb * A * Tb
        # carrier <-> coupon
        isub, icar = idx_s[ci, cj], idx_c[ci, cj]
        gcs = 1.0 / ((CT / 2e3) / k_c + 1.0 / h_cs + (ST / 2e3) / k_si(T[isub]))
        rows += list(isub) + list(icar) + list(isub) + list(icar)
        cols += list(icar) + list(isub) + list(isub) + list(icar)
        vals += list(gcs * A) + list(gcs * A) + list(-gcs * A) + list(-gcs * A)
        # losses, linearized about T (Newton on the T^4 term)
        F = np.zeros(N); dF = np.zeros(N)

        def loss(ix, eps, h, area, te=T_ENV):
            Ti = T[ix]
            F[ix] += area * (eps * SIG * (Ti ** 4 - te ** 4) + h * (Ti - t_ref))
            dF[ix] += area * (4 * eps * SIG * Ti ** 3 + h)
        top_c = idx_c[~on_cpn]
        loss(top_c, eps_c, hct[~on_cpn], A)
        bot_c = idx_c[~on_btn]
        loss(bot_c, eps_c, hcb[~on_btn], A, t_bot)
        loss(isub, eps_s, hs[ci, cj], A)
        if sides:   # carrier rim and coupon rim
            rim_c = np.zeros_like(on_cpn); rim_c[0, :] = rim_c[-1, :] = rim_c[:, 0] = rim_c[:, -1] = True
            loss(idx_c[rim_c], eps_c, np.zeros(rim_c.sum()), dx * 1e-3 * CT * 1e-3)
            rim_s = on_cpn & ~(np.roll(on_cpn, 1, 0) & np.roll(on_cpn, -1, 0) & np.roll(on_cpn, 1, 1)
                               & np.roll(on_cpn, -1, 1))
            loss(idx_s[rim_s], eps_s, np.zeros(rim_s.sum()), dx * 1e-3 * ST * 1e-3)
        M = sp.coo_matrix((vals, (rows, cols)), shape=(N, N)).tocsr() + sp.diags(diag)
        return M, b, F, dF

    def run(Tb, T):
        for _ in range(60):
            M, b, F, dF = assemble(T, Tb)
            # residual R = M T - b - F = 0 ; Newton: (M - diag(dF)) dT = -(M T - b - F)
            R = M @ T - b - F
            J = M - sp.diags(dF)
            dT = spla.spsolve(J.tocsc(), -R)
            T = T + dT
            if np.max(np.abs(dT)) < 1e-6:
                break
        return T

    T = np.full(N, t_target)
    tb0, tb1 = t_target + 50, t_target + 150
    T = run(tb0, T); m0 = T[nc:].mean()
    T = run(tb1, T); m1 = T[nc:].mean()
    for _ in range(30):     # secant on the button temperature
        tb2 = tb1 + (t_target - m1) * (tb1 - tb0) / (m1 - m0)
        tb0, m0 = tb1, m1
        tb1 = tb2
        T = run(tb1, T); m1 = T[nc:].mean()
        if abs(m1 - t_target) < 1e-4:
            break
    Ts = T[nc:]
    Tc = T[:nc].reshape(nx, ny)
    Smap = np.full((nx, ny), np.nan); Smap[ci, cj] = Ts
    # heat flows (W)
    q_rad_s = float(np.sum(A * eps_s * SIG * (Ts ** 4 - T_ENV ** 4)))
    q_conv_s = float(np.sum(A * hs[ci, cj] * (Ts - t_ref)))
    return {"T_button_K": float(tb1), "coupon_mean_K": float(Ts.mean()), "coupon_min_K": float(Ts.min()),
            "coupon_max_K": float(Ts.max()), "coupon_range_K": float(Ts.max() - Ts.min()),
            "coupon_std_K": float(Ts.std()),
            "coupon_central_16mm_range_K": float(np.nanmax(np.where((np.abs(X) <= 8) & (np.abs(Y - y0) <= 8), Smap,
                                                                    np.nan)) -
                                                 np.nanmin(np.where((np.abs(X) <= 8) & (np.abs(Y - y0) <= 8), Smap,
                                                                    np.nan))),
            "coupon_top_radiation_W": q_rad_s, "coupon_top_convection_W": q_conv_s,
            "coupon_h_mean_W_m2K": float(hs[ci, cj].mean()),
            "_maps": (X, Y, Smap, Tc)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--htc", default=str(HERE / "out" / "htc_base-m4.csv"))
    ap.add_argument("--tset", type=float, default=750.0)
    ap.add_argument("--tref", type=float, default=315.0)
    ap.add_argument("--case", default="", help="output name (default: from the htc file, htc_<case>.csv)")
    ap.add_argument("--plot", action="store_true")
    a = ap.parse_args()
    if not a.case:
        a.case = Path(a.htc).stem.replace("htc_", "", 1)
    htc = a.htc if Path(a.htc).exists() else None
    base = dict(t_set_c=a.tset, htc=htc, t_ref=a.tref)
    runs = {
        "nominal (CFD h, coupon at y = 4 mm)": dict(),
        "coupon centered on the button (y = 0)": dict(y0=0.0),
        "no convection (radiation only)": dict(h_uniform=0.0),
        "uniform h = CFD mean": dict(h_uniform=-1.0),
        "contact button-carrier 500 W/m2K": dict(h_bc=500.0),
        "contact button-carrier 5000 W/m2K": dict(h_bc=5000.0),
        "contact carrier-coupon 1500 W/m2K": dict(h_cs=1500.0),
        "contact carrier-coupon 20000 W/m2K": dict(h_cs=20000.0),
        "coupon emissivity 0.5": dict(eps_s=0.5),
        "coupon emissivity 0.7": dict(eps_s=0.7),
        "carrier emissivity 0.7": dict(eps_c=0.7),
        "carrier emissivity 0.9": dict(eps_c=0.9),
        "carrier underside sees a 600 C shield, not the cold cross": dict(t_bot=873.15),
        "design option: SiC carrier (k 60 W/mK, emissivity 0.9)": dict(k_c=60.0, eps_c=0.9),
        "design option: SiC carrier, coupon centered": dict(k_c=60.0, eps_c=0.9, y0=0.0),
        "design option: 2 in. (50.8 mm) button, quartz carrier": dict(rb=25.4),
        "design option: 2 in. button, quartz carrier, coupon centered": dict(rb=25.4, y0=0.0),
        "design option: 2 in. button, SiC carrier, coupon centered": dict(rb=25.4, y0=0.0, k_c=60.0, eps_c=0.9),
    }
    out, maps = {}, {}
    hmean = None
    for name, kw in runs.items():
        kw = {**base, **kw}
        if kw.get("h_uniform") == -1.0:
            kw["h_uniform"] = hmean
        r = solve(**kw)
        if hmean is None:
            hmean = r["coupon_h_mean_W_m2K"]
        maps[name] = r.pop("_maps")
        out[name] = r
        print(f"{name:42s} T_button {r['T_button_K'] - 273.15:7.1f} C   coupon range {r['coupon_range_K']:6.1f} K  "
              f"(central 16 mm {r['coupon_central_16mm_range_K']:5.1f} K)  rad {r['coupon_top_radiation_W']:.2f} W  "
              f"conv {r['coupon_top_convection_W']:.2f} W")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / f"coupon_conduction_{a.case}.json").write_text(json.dumps(
        {"htc_file": str(Path(htc).resolve().relative_to(HERE.parent)) if htc else None, "t_set_C": a.tset, "runs": out},
        indent=1))
    if a.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), constrained_layout=True)
        names = ("nominal (CFD h, coupon at y = 4 mm)", "design option: 2 in. button, SiC carrier, coupon centered")
        fig.set_size_inches(11, 4.6)
        for ax, name in zip(axs, names):
            X, Y, S, Tc = maps[name]
            r = out[name]
            lim = (out["nominal (CFD h, coupon at y = 4 mm)"]["coupon_min_K"] - 273.15,
                   out["nominal (CFD h, coupon at y = 4 mm)"]["coupon_max_K"] - 273.15)
            cs = ax.pcolormesh(X, Y, S - 273.15, cmap="inferno", vmin=lim[0], vmax=lim[1], shading="nearest")
            th = np.linspace(0, 2 * np.pi, 200)
            rb = runs[name].get("rb", G.HEATER_D / 2)
            ax.plot(rb * np.cos(th), rb * np.sin(th), color="#5c5c5c", lw=1, ls="--")
            ax.add_patch(plt.Rectangle((-G.CARRIER[0] / 2, -G.CARRIER[1] / 2), G.CARRIER[0], G.CARRIER[1], fill=False,
                                       ec="#5c5c5c", lw=0.8))
            ax.set_aspect("equal"); ax.set_xlim(-27, 27); ax.set_ylim(-27, 27)
            ax.set_xlabel("x (mm), jet from -x"); ax.set_ylabel("y (mm), viewport at +y")
            ax.set_title(f"{name}\nrange {r['coupon_range_K']:.1f} K, button {r['T_button_K'] - 273.15:.0f} °C",
                         fontsize=10, loc="left")
            ax.grid(False)
        fig.colorbar(cs, ax=axs, label="Coupon temperature (°C); dashed: button edge; box: carrier")
        f = HERE.parent / "figures" / f"coupon_temperature_{a.case}.png"
        fig.savefig(f, dpi=130)
        print("figure", f)


if __name__ == "__main__":
    main()
