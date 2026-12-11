"""Post-process the 3D cell runs (cell_case.py): viewport exposure, substrate heat flux, heat balance, field plots,
and the convective film coefficient on the coupon and carrier for Run 1's conduction model.

Usage: python post_cell.py base-m4 [purge50-m4 ...] [--work /tmp/cfd-runs/cell3d] [--plots]
Writes cell3d/out/summary_<name>.json, cell3d/out/htc_<name>.csv and figures/cell_<name>_*.png.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "scripts"))
import foamcase as F  # noqa: E402
import geometry as G  # noqa: E402
from make_geometry import C, Y_GATE, Z_TOP, Z_PL, BTN_H, BTN_R, CW, CD, CT, SW, SD, ST, SY0, R as R_ARM, TOP_R, \
    X_TIP, R_TO, X_OUT, OUT_R  # noqa: E402
from cell_case import PROBES  # noqa: E402

OUT = HERE / "out"
FIG = HERE.parent / "figures"
Z_SUB = Z_PL + CT + ST      # coupon top, mm


def read_xy(p: Path) -> dict:
    with open(p) as fh:
        head = fh.readline().lstrip("#").split()
    a = np.loadtxt(p, comments="#")
    return {h: a[:, i] for i, h in enumerate(head)}


def last_dat(p: Path) -> dict:
    """Last row of a surfaceFieldValue .dat file as {column: value}."""
    lines = [ln for ln in p.read_text().splitlines() if ln.strip()]
    head = [ln for ln in lines if ln.startswith("# Time")][-1].lstrip("#").split()
    row = lines[-1].split()
    return {h: float(v) for h, v in zip(head, row)}


def tracer_time(case: Path) -> str:
    ts = sorted((case / "postProcessing" / "cuts").iterdir(), key=lambda d: float(d.name))
    return ts[-1].name


def summarize(case: Path) -> dict:
    meta = json.loads((case / "meta.json").read_text())
    pp = case / "postProcessing"
    tt = tracer_time(case)
    out = {"name": case.name, "q_sccm": meta["q"], "purge_sccm": meta["purge"], "T_sub_K": meta["tsub"],
           "T_in_K": meta["tin"], "mesh_base_mm": meta["base"], "mesh_level": meta["level"]}
    log = (case / "log.foamRun").read_text().splitlines()
    out["flow_iterations"] = len([1 for ln in log if ln.startswith("Time = ")])
    res = [ln for ln in log if "Solving for p_rgh" in ln]
    if res:
        out["p_rgh_initial_residual_last"] = float(res[-1].split("Initial residual = ")[1].split(",")[0])
    cells = (case / "constant" / "polyMesh" / "owner").read_text()
    out["cells"] = int(cells.split("nCells:")[1].split()[0]) if "nCells:" in cells else None
    # exhaust: mass-weighted T, s, hz (sum(phi*x) / sum(phi))
    o = last_dat(pp / "outT" / "0" / "surfaceFieldValue.dat") if (pp / "outT" / "0").exists() else {}
    ph = last_dat(pp / "outPhi" / "0" / "surfaceFieldValue.dat")
    phi = ph["sum(phi)"]
    out["outlet_mass_flow_kg_s"] = phi
    out["inlet_mass_flow_kg_s"] = meta["mdot_kg_s"] + meta["mdot_purge_kg_s"]
    for k in ("T", "s", "hz"):
        if f"sum({k})" in o:
            out[f"outlet_{k}_massavg"] = o[f"sum({k})"] / phi
    w = last_dat(pp / "winP" / "0" / "surfaceFieldValue.dat")
    out.update({f"window_{k}_areaavg": w[f"areaAverage({k})"] for k in ("s", "hz", "T")})
    ws = last_dat(pp / "winS" / "0" / "surfaceFieldValue.dat")
    out.update({f"window3mm_{k}_areaavg": ws[f"areaAverage({k})"] for k in ("s", "hz", "T")})
    if "outlet_hz_massavg" in out and out["outlet_hz_massavg"] > 0:
        out["window_exposure_ratio_hz"] = out["window_hz_areaavg"] / out["outlet_hz_massavg"]
    # wall heat flows (W): the last row of wallHeatFlux.dat lists per patch min, max, integral, average
    whf = pp / "wallHeatFlux" / "0" / "wallHeatFlux.dat"
    flows = {}
    for ln in whf.read_text().splitlines():
        if ln.startswith("#") or not ln.strip():
            continue
        t, patch, mn, mx, integ, avg = ln.split()[:6]
        flows[patch] = float(integ)
    out["heat_to_gas_W"] = flows
    # substrate: top face of the coupon
    cut = case / "postProcessing" / "cuts" / tt
    sub = read_xy(cut / "sub.xy")
    qk = "wallHeatFluxMean" if "wallHeatFluxMean" in sub else "wallHeatFlux"
    out["heat_flux_field"] = qk
    top = np.abs(sub["face_z"] * 1e3 - Z_SUB) < 0.15
    q = sub[qk][top]
    out["coupon_top_faces"] = int(top.sum())
    out["coupon_top_q_W_m2"] = {"mean": float(q.mean()), "min": float(q.min()), "max": float(q.max()),
                                "p05": float(np.percentile(q, 5)), "p95": float(np.percentile(q, 95)),
                                "std": float(q.std())}
    out["coupon_top_age_s"] = {"mean": float(sub["age"][top].mean()), "min": float(sub["age"][top].min())}
    # gas 1 mm above the coupon
    zs = read_xy(cut / "zsub.xy")
    on = ((np.abs(zs["face_x"] * 1e3) <= SW / 2) & (np.abs(zs["face_y"] * 1e3 - SY0) <= SD / 2))
    out["gas_1mm_above_coupon"] = {k: {"mean": float(zs[k][on].mean()), "min": float(zs[k][on].min()),
                                       "max": float(zs[k][on].max())} for k in ("T", "s", "hz", "age")}
    out["gas_1mm_above_coupon"]["speed_m_s"] = {
        "mean": float(np.hypot(np.hypot(zs["U_x"][on], zs["U_y"][on]), zs["U_z"][on]).mean()),
        "max": float(np.hypot(np.hypot(zs["U_x"][on], zs["U_y"][on]), zs["U_z"][on]).max())}
    out["tracer_time"] = tt
    lt = case / "log.tracers"
    if lt.exists():
        conv = {}
        for ln in lt.read_text().splitlines():
            for k in ("s", "hz"):
                if f"Solving for {k}," in ln:
                    conv.setdefault(k, []).append(float(ln.split("Initial residual = ")[1].split(",")[0]))
        out["tracer_outer_initial_residuals"] = {k: [float(f"{x:.3g}") for x in v] for k, v in conv.items()}
    # window arm: mean-flow exchange through planes at y = 60 and 100 mm (faces of a cut plane ~ equal area)
    W = json.loads((case / "meta.json").read_text())["W"]
    for nm in ("yarm", "ywin"):
        f = cut / f"{nm}.xy"
        if f.exists():
            d = read_xy(f)
            A = np.pi * (R_ARM * 1e-3) ** 2 / len(d["T"])
            rho = 101325 * W * 1e-3 / (8.314462618 * d["T"])
            v = d["U_y"]
            out[f"{nm}_exchange_kg_s"] = float(np.sum(rho * np.clip(v, 0, None)) * A)
            out[f"{nm}_net_kg_s"] = float(np.sum(rho * v) * A)
            out[f"{nm}_vy_rms_mean_flow_m_s"] = float(np.sqrt(np.mean(v ** 2)))
            out[f"{nm}_hz_mean"] = float(np.mean(d["hz"]))
            out[f"{nm}_s_mean"] = float(np.mean(d["s"]))
            out[f"{nm}_T_mean_K"] = float(np.mean(d["T"]))
    # the transient run: probe statistics and the substrate heat flux history over the averaging window
    tr = case / "postProcessing_transient"
    if tr.exists():
        t_avg = 3.0
        cd = (case / "system" / "controlDict.flow").read_text() if (case / "system" / "controlDict.flow").exists() else ""
        import re as _re
        m = _re.search(r"timeStart\s+([0-9.eE+-]+);", cd)
        if m:
            t_avg = float(m.group(1))
        out["average_from_s"] = t_avg

        def series(sub_dir, fname):
            rows = []
            for d in sorted((tr / sub_dir).iterdir(), key=lambda d: float(d.name)):
                f = d / fname
                if f.exists():
                    for ln in f.read_text().splitlines():
                        if ln.strip() and not ln.startswith("#"):
                            rows.append([float(x) for x in ln.replace("(", " ").replace(")", " ").split()])
            return np.array(rows) if rows else None
        q = series("subQ", "surfaceFieldValue.dat")
        if q is not None:
            w = q[:, 0] >= t_avg
            out["coupon_q_history_W_m2"] = {"mean": float(q[w, 1].mean()), "std": float(q[w, 1].std()),
                                            "min": float(q[w, 1].min()), "max": float(q[w, 1].max()),
                                            "t_end_s": float(q[-1, 0])}
        o = series("outT", "surfaceFieldValue.dat")
        ph = series("outPhi", "surfaceFieldValue.dat")
        if o is not None and ph is not None:
            n = min(len(o), len(ph))
            w = o[:n, 0] >= t_avg
            out["outlet_T_history_K"] = {"mean": float(np.mean(o[:n][w, 1] / ph[:n][w, 1])),
                                         "std": float(np.std(o[:n][w, 1] / ph[:n][w, 1]))}
        pt = series("probesZ", "T")
        if pt is not None:
            w = pt[:, 0] >= t_avg
            out["probe_T_K"] = {"mean": [round(float(x), 1) for x in pt[w, 1:].mean(axis=0)],
                                "std": [round(float(x), 1) for x in pt[w, 1:].std(axis=0)]}
        pu = series("probesZ", "U")
        if pu is not None:
            w = pu[:, 0] >= t_avg
            u = pu[w, 1:].reshape(w.sum(), -1, 3)
            out["probe_speed_m_s"] = {"mean": [round(float(x), 4) for x in np.linalg.norm(u, axis=2).mean(axis=0)],
                                      "vy_std": [round(float(x), 4) for x in u[:, :, 1].std(axis=0)]}
        out["probe_locations_m"] = PROBES
    out["mean_residence_V_over_Q_s"] = None
    return out


def hot_exposure(case: Path) -> dict:
    """Mass of gas above each temperature threshold in the (time-mean) cell, divided by the mass flow: the mean time a
    parcel spends above that temperature between entering and leaving the cell (hold-up over throughput, exact for a
    steady flow), with the gas volume and the mass-weighted mean age."""
    meta = json.loads((case / "meta.json").read_text())
    tt = tracer_time(case)
    mt = "1000" if (case / "1000" / "T").exists() else tt
    T = F.read_internal_scalar(case / mt / "T")
    V = F.read_internal_scalar(case / "0" / "Vc")
    p = F.read_internal_scalar(case / mt / "p")
    rho = p * meta["W"] * 1e-3 / (8.314462618 * T)
    mdot = meta["mdot_kg_s"] + meta["mdot_purge_kg_s"]
    M = float(np.sum(rho * V))
    out = {"fields_time": mt, "gas_volume_cm3": float(V.sum() * 1e6), "gas_mass_mg": M * 1e6,
           "hold_up_over_throughput_s": M / mdot, "T_massavg_K": float(np.sum(rho * V * T) / M)}
    af = case / tt / "age"
    if af.exists():
        age = F.read_internal_scalar(af)
        out["age_massavg_s"] = float(np.sum(rho * V * age) / M)
    for tc in (100, 200, 300, 400, 500, 600, 700):
        m = T > tc + 273.15
        out[f"above_{tc}C"] = {"volume_cm3": float(V[m].sum() * 1e6), "mass_mg": float(np.sum(rho[m] * V[m]) * 1e6),
                               "mean_time_s": float(np.sum(rho[m] * V[m]) / mdot)}
    return out


def lines_for_run3(case: Path) -> Path | None:
    """T, velocity, feed tracer, hot-contact tracer and mean age along three lines in the time-mean cell: the tube axis
    from the tube tip to the exhaust (y = z = 0), the vertical line from the coupon center (x = 0, y = 4 mm) up through
    the plume, and a line 1 mm above the coupon along x. T, U, s and hz are interpolated (cellPoint); the age is the
    nearest cell value on the y = 0 or y = 4 mm cut plane (the age field exists only at write time)."""
    from scipy.spatial import cKDTree
    tt = tracer_time(case)
    ld = case / "postProcessing" / "lines" / tt
    if not ld.exists():
        return None
    cut = case / "postProcessing" / "cuts" / tt
    planes = {"y0": read_xy(cut / "y0.xy"), "ysub": read_xy(cut / "ysub.xy")}
    trees = {k: cKDTree(np.c_[v["face_x"], v["face_z"]]) for k, v in planes.items()}
    zs0, zl = (Z_SUB + 0.05) * 1e-3, (Z_SUB + 1.0) * 1e-3
    spec = {"axis": ("y0", lambda c: (c, 0.0, 0.0)), "above": ("ysub", lambda c: (0.0, SY0 * 1e-3, c)),
            "surf": ("ysub", lambda c: (c, SY0 * 1e-3, zl))}
    rows = []
    for nm, (pl, xyz) in spec.items():
        f = ld / f"{nm}.xy"
        if not f.exists():
            continue
        d = read_xy(f)
        coord = d[list(d)[0]]
        x, y, z = (np.broadcast_to(np.asarray(v, dtype=float), coord.shape) for v in xyz(coord))
        _, idx = trees[pl].query(np.c_[x, z])
        age = planes[pl]["age"][idx] if "age" in planes[pl] else np.full(coord.shape, np.nan)
        dist = np.sqrt((x - x[0]) ** 2 + (y - y[0]) ** 2 + (z - z[0]) ** 2)
        for i in range(len(coord)):
            rows.append([nm, x[i] * 1e3, y[i] * 1e3, z[i] * 1e3, dist[i] * 1e3, d["T"][i], d["U_x"][i], d["U_y"][i],
                         d["U_z"][i], d["s"][i], d["hz"][i], age[i]])
    meta = json.loads((case / "meta.json").read_text())
    out = OUT / f"cell_lines_{case.name}.csv"
    with open(out, "w") as fh:
        fh.write(f"# Run 2 (reactor CFD), 3D cell {case.name}: time-mean flow of the transient run "
                 f"({meta['q']:g} sccm {meta['comp']}, gas in at {meta['tin']:.1f} K, coupon {meta['tsub']:.2f} K, "
                 f"window purge {meta['purge']:g} sccm), tracers solved steady on the mean flow. Lines: axis = tube "
                 f"axis from the tube tip (x = {X_TIP:g} mm) to the exhaust adapter, y = z = 0; above = vertical from "
                 f"the coupon top (z = {Z_SUB:.2f} mm) at the coupon center (x = 0, y = {SY0:g} mm); surf = 1 mm above "
                 "the coupon along x through its center. Cell frame: origin at the cross center, +x downstream, +z up. "
                 "s_feed: fraction of gas that came in through the tube (1 - purge fraction); hz: fraction of gas that "
                 "has touched the substrate, carrier or heater (diffusive contact tracer, Sc = 1); age_s: mean time "
                 "since the gas entered the cell.\n")
        fh.write("line,x_mm,y_mm,z_mm,d_mm,T_K,Ux_m_s,Uy_m_s,Uz_m_s,s_feed,hz,age_s\n")
        for r in rows:
            fh.write(",".join([r[0]] + [f"{v:.6g}" for v in r[1:]]) + "\n")
    return out


def htc(case: Path, t_ref: float) -> np.ndarray:
    """Film coefficient h = q / (T_wall - t_ref) on the coupon and carrier faces, with face centers (mm)."""
    tt = tracer_time(case)
    rows = []
    for nm, lab in (("sub", 0), ("car", 1)):
        d = read_xy(case / "postProcessing" / "cuts" / tt / f"{nm}.xy")
        qk = "wallHeatFluxMean" if "wallHeatFluxMean" in d else "wallHeatFlux"
        h = d[qk] / (d["T"] - t_ref)
        rows.append(np.column_stack([np.full(len(h), lab), d["face_x"] * 1e3, d["face_y"] * 1e3, d["face_z"] * 1e3,
                                     d["T"], d[qk], h]))
    return np.vstack(rows)


# ------------------------------------------------------------------ plots
def _tri(x, y, maxedge):
    import matplotlib.tri as mtri
    tri = mtri.Triangulation(x, y)
    p = np.column_stack([x, y])[tri.triangles]
    e = np.max(np.linalg.norm(p - np.roll(p, 1, axis=1), axis=2), axis=1)
    tri.set_mask(e > maxedge)
    return tri


def outline(ax, plane):
    """Gray outlines of the solids in the plane (mm)."""
    import matplotlib.patches as mp
    kw = dict(facecolor="0.55", edgecolor="0.2", lw=0.6, zorder=5)
    if plane in ("y0", "ysub"):          # x-z
        ax.add_patch(mp.Rectangle((-C - 2, -R_TO), X_TIP + C + 2, 2 * R_TO, **kw))
        ax.add_patch(mp.Rectangle((-BTN_R, Z_PL - BTN_H), 2 * BTN_R, BTN_H, **kw))
        ax.add_patch(mp.Rectangle((-5, -C - 2), 10, Z_PL - BTN_H + C + 2, **kw))
        ax.add_patch(mp.Rectangle((-CW / 2, Z_PL), CW, CT, facecolor="#cfe3f0", edgecolor="0.2", lw=0.6, zorder=5))
        ax.add_patch(mp.Rectangle((-SW / 2, Z_PL + CT), SW, ST, facecolor="0.15", edgecolor="0.1", lw=0.6, zorder=6))
    elif plane == "x0":                    # y-z
        ax.add_patch(mp.Rectangle((-BTN_R, Z_PL - BTN_H), 2 * BTN_R, BTN_H, **kw))
        ax.add_patch(mp.Rectangle((-5, -C - 2), 10, Z_PL - BTN_H + C + 2, **kw))
        ax.add_patch(mp.Rectangle((-CD / 2, Z_PL), CD, CT, facecolor="#cfe3f0", edgecolor="0.2", lw=0.6, zorder=5))
        ax.add_patch(mp.Rectangle((SY0 - SD / 2, Z_PL + CT), SD, ST, facecolor="0.15", edgecolor="0.1", lw=0.6,
                                  zorder=6))
    elif plane == "z0":                    # x-y
        ax.add_patch(mp.Rectangle((-C - 2, -R_TO), X_TIP + C + 2, 2 * R_TO, **kw))


def plot_planes(case: Path, tag: str) -> list:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    tt = tracer_time(case)
    cut = case / "postProcessing" / "cuts" / tt
    FIG.mkdir(parents=True, exist_ok=True)
    files = []
    specs = {"y0": ("face_x", "face_z", "x (mm), exhaust to the right", "z (mm), up"),
             "x0": ("face_y", "face_z", "y (mm), viewport to the right, gate valve to the left", "z (mm), up")}
    fields = [("T", "Gas temperature (K)", "inferno", None),
              ("speed", "Speed (mm/s)", "viridis", None),
              ("hz", "Hot-surface contact tracer (1 = at the hot stage)", "magma", (0, 1)),
              ("age", "Mean age of the gas since the tube outlet (s)", "cividis", None)]
    for plane, (xa, ya, xl, yl) in specs.items():
        d = read_xy(cut / f"{plane}.xy")
        x, y = d[xa] * 1e3, d[ya] * 1e3
        d["speed"] = np.sqrt(d["U_x"] ** 2 + d["U_y"] ** 2 + d["U_z"] ** 2) * 1e3
        tri = _tri(x, y, 9.0)
        fig, axs = plt.subplots(1, 4, figsize=(17, 6.2) if plane == "x0" else (17, 5.2), constrained_layout=True)
        for ax, (k, lab, cmap, lim) in zip(axs, fields):
            v = d[k]
            if lim is None:
                lim = (np.percentile(v, 0.5), np.percentile(v, 99.5)) if k != "T" else (300, float(v.max()))
            if k == "speed":
                lim = (0, min(np.percentile(v, 99.5), 150))
            cs = ax.tricontourf(tri, np.clip(v, *lim), levels=np.linspace(*lim, 41), cmap=cmap, extend="both")
            fig.colorbar(cs, ax=ax, shrink=0.8, label=lab, ticks=np.linspace(*lim, 6))
            outline(ax, plane)
            ax.set_aspect("equal")
            ax.set_xlabel(xl)
            ax.set_ylabel(yl)
            if plane == "y0":
                ax.set_xlim(-C, C); ax.set_ylim(-C, C)
            else:
                ax.set_xlim(Y_GATE, C); ax.set_ylim(-C, Z_TOP)
        meta = json.loads((case / "meta.json").read_text())
        fig.suptitle(f"Reaction cell, {plane[0]} = 0 plane: {meta['q']:g} sccm BYU recipe A, coupon at "
                     f"{meta['tsub'] - 273.15:.0f} °C, gas in at {meta['tin'] - 273.15:.0f} °C"
                     + (f", viewport purge {meta['purge']:g} sccm" if meta["purge"] > 0 else ", no purge"), fontsize=12)
        f = FIG / f"cell_{tag}_{plane}.png"
        fig.savefig(f, dpi=110)
        plt.close(fig)
        files.append(f)
    # coupon heat flux map
    d = read_xy(cut / "sub.xy")
    top = np.abs(d["face_z"] * 1e3 - Z_SUB) < 0.15
    fig, ax = plt.subplots(figsize=(6.2, 5.2), constrained_layout=True)
    qk = "wallHeatFluxMean" if "wallHeatFluxMean" in d else "wallHeatFlux"
    sc = ax.scatter(d["face_x"][top] * 1e3, d["face_y"][top] * 1e3, c=d[qk][top] / 1e3, s=28, marker="s",
                    cmap="viridis")
    fig.colorbar(sc, ax=ax, label="Convective heat flux from the coupon to the gas (kW/m²)")
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(BTN_R * np.cos(th), BTN_R * np.sin(th), "w--", lw=1, label="heater button edge (below the carrier)")
    ax.annotate("", xy=(6, -12), xytext=(-6, -12), arrowprops=dict(arrowstyle="->", color="0.2"))
    ax.text(0, -14.5, "jet from the tube (+x)", ha="center", fontsize=9)
    ax.set_aspect("equal"); ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)")
    ax.legend(loc="upper right", fontsize=8)
    ax.set_title("Coupon top face", fontsize=11)
    f = FIG / f"cell_{tag}_coupon_q.png"
    fig.savefig(f, dpi=120)
    plt.close(fig)
    files.append(f)
    return files


def plot_lines(names: list) -> Path | None:
    """Gas temperature up through the plume from the coupon's center and along the tube axis through the cell, one line
    per case (cell3d/out/cell_lines_<case>.csv), for Run 3."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pal = ["#257de0", "#f47230", "#00b894", "#f2a600"]   # validated categorical order (dataviz validator)
    data = {}
    for nm in names:
        f = OUT / f"cell_lines_{nm}.csv"
        if f.exists():
            a = np.genfromtxt(f, delimiter=",", comments="#", names=True, dtype=None, encoding=None)
            data[nm] = a
    if not data:
        return None
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), constrained_layout=True)
    for i, (nm, a) in enumerate(data.items()):
        m = json.loads((Path("/tmp/cfd-runs/cell3d") / nm / "meta.json").read_text()) \
            if (Path("/tmp/cfd-runs/cell3d") / nm / "meta.json").exists() else {"purge": 0}
        lab = f"{nm}: " + (f"purge {m['purge']:g} sccm" if m.get("purge", 0) > 0 else "no purge")
        ab = a[a["line"] == "above"]
        axs[0].plot(ab["z_mm"] - Z_SUB, ab["T_K"] - 273.15, color=pal[i % 4], lw=2, label=lab)
        ax_ = a[a["line"] == "axis"]
        axs[1].plot(ax_["x_mm"], ax_["T_K"] - 273.15, color=pal[i % 4], lw=2, label=lab)
    axs[0].set_xlabel("Height above the coupon's center (mm)")
    axs[0].set_ylabel("Gas temperature, time mean (°C)")
    axs[0].set_title("Up through the plume (x = 0, y = 4 mm)", fontsize=11)
    axs[1].set_xlabel("x along the tube axis (mm): tube tip at -32, cross center at 0, exhaust adapter from 105")
    axs[1].set_ylabel("Gas temperature, time mean (°C)")
    axs[1].set_title("Tube axis through the cell (y = z = 0)", fontsize=11)
    for ax in axs:
        ax.grid(color="0.88", lw=0.6)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(fontsize=9, frameon=False)
    f = FIG / "cell_lines.png"
    fig.savefig(f, dpi=120)
    plt.close(fig)
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="+")
    ap.add_argument("--work", default="/tmp/cfd-runs/cell3d")
    ap.add_argument("--plots", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for nm in a.names:
        case = Path(a.work) / nm
        s = summarize(case)
        vol_l = 1.9265
        s["cell_gas_volume_L"] = vol_l
        meta = json.loads((case / "meta.json").read_text())
        q_m3s = (meta["mdot_kg_s"] + meta["mdot_purge_kg_s"]) / (101325 * meta["W"] * 1e-3 / (8.314462618 * 303.15))
        s["mean_residence_V_over_Q_s"] = vol_l * 1e-3 / q_m3s
        try:
            s["hot_exposure"] = hot_exposure(case)
        except (FileNotFoundError, TypeError) as e:
            print("hot exposure skipped:", e)
        lf = lines_for_run3(case)
        if lf:
            print("lines", lf)
        (OUT / f"summary_{nm}.json").write_text(json.dumps(s, indent=1))
        h = htc(case, meta["tin"])
        np.savetxt(OUT / f"htc_{nm}.csv", h, delimiter=",", fmt="%.6g",
                   header=(f"film coefficient on the coupon (part 0) and carrier (part 1) from {nm}: h = q/(T_wall - "
                           f"{meta['tin']:.2f} K), the gas inlet temperature; x,y,z face centers in mm (cell frame)\n"
                           "part,x_mm,y_mm,z_mm,T_wall_K,q_W_m2,h_W_m2K"), comments="# ")
        print(json.dumps({k: s[k] for k in s if k not in ("heat_to_gas_W",)}, indent=1)[:2500])
        if a.plots:
            for f in plot_planes(case, nm):
                print("figure", f)
    if a.plots:
        print("figure", plot_lines(a.names))


if __name__ == "__main__":
    main()
