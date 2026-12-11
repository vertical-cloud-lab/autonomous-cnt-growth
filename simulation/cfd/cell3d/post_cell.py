"""Post-process the 3D cell runs (cell_case.py): viewport exposure, substrate heat flux, heat balance, field plots,
and the convective film coefficient on the coupon and carrier for Run 1's conduction model.

Usage: python post_cell.py base-m4 [purge50-m4 ...] [--work /tmp/cfd-runs/cell3d] [--plots]
Writes cell3d/out/summary_<name>.json, cell3d/out/htc_<name>.csv and figures/cell_<name>_*.png.
"""
from __future__ import annotations

import argparse
import json
import math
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


def patch_scalar(path: Path, patch: str):
    """Boundary values of a volScalarField on one patch (ascii)."""
    import re
    txt = Path(path).read_text()
    i = txt.index("boundaryField")
    j = txt.index(f"\n    {patch}\n", i)
    blk = txt[j: txt.index("\n    }\n", j)]
    m = re.search(r"value\s+nonuniform\s+List<scalar>\s*(\d+)\s*\(", blk)
    if m:
        return np.array(blk[m.end(): blk.index(")", m.end())].split(), dtype=float)[: int(m.group(1))]
    m = re.search(r"value\s+uniform\s+([-0-9.eE+]+)", blk)
    return float(m.group(1))


def wall_flux(case: Path, patch: str):
    """Face centers (m), wall temperature (K) and wall heat flux (W/m2, positive from the wall into the gas) on a patch:
    the time mean of the transient run (wallHeatFluxMean, written to the mean-flow folder 1000) when it exists, else
    the flux of the tracer stage's field."""
    c = np.atleast_2d(F.read_patch_vector_centres(case / "0" / "C", patch))
    mt = "1000" if (case / "1000" / "wallHeatFluxMean").exists() else None
    if mt:
        q = patch_scalar(case / mt / "wallHeatFluxMean", patch)
        t = patch_scalar(case / mt / "T", patch)
        src = "wallHeatFluxMean (time mean of the transient run)"
    else:
        tt = tracer_time(case)
        q = patch_scalar(case / tt / "wallHeatFlux", patch)
        t = patch_scalar(case / F.latest_time(case) / "T", patch)
        src = "wallHeatFlux"
    q = np.broadcast_to(np.asarray(q, dtype=float), (len(c),))
    t = np.broadcast_to(np.asarray(t, dtype=float), (len(c),))
    return c, t, q, src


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
    cw, tw, qw, src = wall_flux(case, "substrate")
    out["heat_flux_field"] = src
    topw = np.abs(cw[:, 2] * 1e3 - Z_SUB) < 0.15
    q = qw[topw]
    out["coupon_top_faces"] = int(topw.sum())
    out["coupon_top_q_W_m2"] = {"mean": float(q.mean()), "min": float(q.min()), "max": float(q.max()),
                                "p05": float(np.percentile(q, 5)), "p95": float(np.percentile(q, 95)),
                                "std": float(q.std())}
    top = np.abs(sub["face_z"] * 1e3 - Z_SUB) < 0.15
    out["coupon_top_q_of_mean_T_W_m2"] = float(sub["wallHeatFlux"][top].mean())
    out["coupon_top_h_W_m2K"] = float(q.mean() / (tw[topw].mean() - meta["tin"]))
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
    # window arm: mean-flow exchange through planes at y = 60 and 100 mm (faces of a cut plane ~ equal area); a plane
    # inside a purged sleeve cuts only its bore
    m0 = json.loads((case / "meta.json").read_text())
    W = m0["W"]
    for nm in ("yarm", "ywin"):
        f = cut / f"{nm}.xy"
        if f.exists():
            d = read_xy(f)
            r_pl = R_ARM
            if m0.get("sleeve_r", 0) > 0 and np.mean(d["face_y"]) * 1e3 > C - m0.get("sleeve_l", 0.0):
                r_pl = m0["sleeve_r"]
            A = np.pi * (r_pl * 1e-3) ** 2 / len(d["T"])
            rho = 101325 * W * 1e-3 / (8.314462618 * d["T"])
            v = d["U_y"]
            out[f"{nm}_exchange_kg_s"] = float(np.sum(rho * np.clip(v, 0, None)) * A)
            out[f"{nm}_net_kg_s"] = float(np.sum(rho * v) * A)
            out[f"{nm}_vy_rms_mean_flow_m_s"] = float(np.sqrt(np.mean(v ** 2)))
            out[f"{nm}_hz_mean"] = float(np.mean(d["hz"]))
            out[f"{nm}_s_mean"] = float(np.mean(d["s"]))
            out[f"{nm}_T_mean_K"] = float(np.mean(d["T"]))
    # purged sleeve: the instantaneous axial velocity in the first 4 mm of the bore (from the animation frames of the
    # x = 0 plane); positive U_y is cell gas flowing into the bore, which the mean-flow tracers do not see
    fr_dir = case / "postProcessing_transient" / "frames"
    if m0.get("sleeve_r", 0) > 0 and fr_dir.exists():
        rows = []
        for td in sorted(fr_dir.iterdir(), key=lambda q: float(q.name)):
            if (td / "x0.xy").exists():
                d = read_xy(td / "x0.xy")
                y, z = d["face_y"] * 1e3, d["face_z"] * 1e3
                sel = (y > C - m0["sleeve_l"]) & (y < C - m0["sleeve_l"] + 4) & (np.abs(z) < m0["sleeve_r"] - 0.5)
                rows.append((float(td.name), float(d["U_y"][sel].max() * 1e3), float(d["U_y"][sel].min() * 1e3)))
        out["sleeve_mouth_Uy_mm_s"] = {"t_s": [r[0] for r in rows], "max_into_bore": [round(r[1], 2) for r in rows],
                                       "min": [round(r[2], 2) for r in rows],
                                       "note": "x = 0 plane, faces within 4 mm of the bore's mouth and 0.5 mm of its "
                                               "wall; positive = toward the window"}
        # how deep gas from the cell flows into the bore: by depth from the mouth, the largest axial velocity toward
        # the window in the frames after the start and in the time-mean flow, and the largest tracer shares there
        mean = read_xy(cut / "x0.xy")
        frames = [read_xy(td / "x0.xy") for td in sorted(fr_dir.iterdir(), key=lambda q: float(q.name))[1:]
                  if (td / "x0.xy").exists()]
        y0 = C - m0["sleeve_l"]

        def band(d, b0, b1):
            return ((d["face_y"] * 1e3 > y0 + b0) & (d["face_y"] * 1e3 <= y0 + b1)
                    & (np.abs(d["face_z"] * 1e3) < m0["sleeve_r"]))
        depth = []
        bands = [(b0, min(b1, m0["sleeve_l"])) for b0, b1 in ((0, 4), (4, 8), (8, 12), (12, 16), (16, 20), (20, 25),
                                                             (25, 30)) if b0 < m0["sleeve_l"]]
        for b0, b1 in bands:
            inst = [float(fd["U_y"][band(fd, b0, b1)].max() * 1e3) for fd in frames]
            mb = band(mean, b0, b1)
            depth.append({"depth_mm": [b0, b1], "frames_max_Uy_mm_s": round(max(inst), 2),
                          "frames_with_inflow": int(sum(v > 0 for v in inst)), "frames": len(inst),
                          "mean_flow_max_Uy_mm_s": round(float(mean["U_y"][mb].max() * 1e3), 2),
                          "mean_flow_s_max": float(f"{mean['s'][mb].max():.3g}"),
                          "mean_flow_hz_max": float(f"{mean['hz'][mb].max():.3g}")})
        out["sleeve_inflow_by_depth"] = depth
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
                                            "t_end_s": float(q[-1, 0]),
                                            "note": "area average over the whole coupon patch (top and sides)",
                                            **batch_stats(q[:, 0], q[:, 1], t_avg)}
        o = series("outT", "surfaceFieldValue.dat")
        ph = series("outPhi", "surfaceFieldValue.dat")
        if o is not None and ph is not None:
            n = min(len(o), len(ph))
            w = o[:n, 0] >= t_avg
            out["outlet_T_history_K"] = {"mean": float(np.mean(o[:n][w, 1] / ph[:n][w, 1])),
                                         "std": float(np.std(o[:n][w, 1] / ph[:n][w, 1])),
                                         **batch_stats(o[:n, 0], o[:n, 1] / ph[:n, 1], t_avg)}
        pt = series("probesZ", "T")
        if pt is not None:
            w = pt[:, 0] >= t_avg
            bs = [batch_stats(pt[:, 0], pt[:, j], t_avg) for j in range(1, pt.shape[1])]
            out["probe_T_K"] = {"mean": [round(float(x), 1) for x in pt[w, 1:].mean(axis=0)],
                                "std": [round(float(x), 1) for x in pt[w, 1:].std(axis=0)],
                                "se_batch": [round(b.get("se_batch", float("nan")), 1) for b in bs]}
        pu = series("probesZ", "U")
        if pu is not None:
            w = pu[:, 0] >= t_avg
            u = pu[w, 1:].reshape(w.sum(), -1, 3)
            out["probe_speed_m_s"] = {"mean": [round(float(x), 4) for x in np.linalg.norm(u, axis=2).mean(axis=0)],
                                      "vy_std": [round(float(x), 4) for x in u[:, :, 1].std(axis=0)]}
        out["probe_locations_m"] = PROBES
    out["mean_residence_V_over_Q_s"] = None
    return out


def batch_stats(t: np.ndarray, y: np.ndarray, t0: float, nb: int = 6) -> dict:
    """Mean of a sampled history y(t) over t >= t0 with its statistical uncertainty: the standard error from nb
    equal-time batch means (the batches must be longer than the plume's correlation time for this to hold) and the
    means of the window's first and second halves (a drift check)."""
    w = t >= t0
    t, y = t[w], y[w]
    if len(t) < 2 * nb:
        return {}
    edges = np.linspace(t[0], t[-1], nb + 1)
    b = np.array([y[(t >= a) & (t <= c)].mean() for a, c in zip(edges[:-1], edges[1:])])
    h = 0.5 * (t[0] + t[-1])
    return {"mean": float(y.mean()), "std": float(y.std()), "se_batch": float(b.std(ddof=1) / np.sqrt(nb)),
            "batches": nb, "batch_s": float(edges[1] - edges[0]),
            "first_half": float(y[t <= h].mean()), "second_half": float(y[t > h].mean())}


def hot_exposure(case: Path) -> dict:
    """Mass of gas above each temperature threshold in the (time-mean) cell, divided by the mass flow: the mean time a
    parcel spends above that temperature between entering and leaving the cell (hold-up over throughput, exact for a
    steady flow), with the gas volume and the mass-weighted mean age."""
    meta = json.loads((case / "meta.json").read_text())
    tt = tracer_time(case)
    mt = "1000" if (case / "1000" / "T").exists() else tt
    T = F.read_internal_scalar(case / mt / "T")
    if not (case / "0" / "Vc").exists():
        F.run(case, "foamPostProcess -func writeCellVolumes -time 0", log="Vc")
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


def step_summary(case: Path) -> dict | None:
    """Feed-step response of the cell (cell_case.py --step-response): the fraction of new feed F(t) 1.4 mm above the
    coupon's center, averaged over the coupon's faces, over the window and in the exhaust (mass-weighted), with the
    times to 10, 50 and 90 %. Two runs are merged: dt = 0.02 s (Courant number up to 35) for the first seconds and
    dt = 0.5 s for the tail; their difference where they overlap is the time-step error."""
    runs = sorted(case.glob("postProcessing_step_dt*"), key=lambda d: float(d.name.split("dt")[1]))
    if not runs:
        return None

    def curves(pp):
        def col(fo, fname, k=1):
            a = np.loadtxt(next((pp / fo).iterdir()) / fname, comments="#")
            return a[:, 0], a[:, k]
        t, so = col("stepOut", "surfaceFieldValue.dat")
        _, ph = col("stepPhi", "surfaceFieldValue.dat")
        _, sw = col("stepWin", "surfaceFieldValue.dat")
        _, ss = col("stepSub", "surfaceFieldValue.dat")
        _, sp = col("stepProbes", "sr", 1)
        return t, {"coupon_probe": sp, "coupon_faces": ss, "window": sw, "exhaust": so / ph}
    data = [curves(pp) for pp in runs]           # finest step first
    t_cut = data[0][0][-1] if len(data) > 1 else np.inf
    t = np.concatenate([data[0][0]] + [d[0][d[0] > t_cut] for d in data[1:]])
    F = {k: np.concatenate([data[0][1][k]] + [d[1][k][d[0] > t_cut] for d in data[1:]]) for k in data[0][1]}

    def cross(f, lev):
        i = int(np.argmax(f >= lev))
        if f[i] < lev:
            return None
        return float(np.interp(lev, [f[i - 1], f[i]], [t[i - 1], t[i]])) if i > 0 else float(t[0])
    names = {"coupon_probe": "coupon, 1.4 mm above its center", "coupon_faces": "coupon faces, area mean",
             "window": "window, area mean", "exhaust": "exhaust, mass-weighted"}
    out = {"runs": [d.name for d in runs], "t_end_s": float(t[-1]), "merged_at_s": float(t_cut)}
    for k, f in F.items():
        out[names[k]] = {"t10_s": cross(f, 0.1), "t50_s": cross(f, 0.5), "t90_s": cross(f, 0.9),
                         "F_at_5s": float(np.interp(5.0, t, f)), "F_end": float(f[-1])}
    if len(data) > 1:
        tc, Fc = data[1]
        out["time_step_check_at_merge"] = {names[k]: float(abs(np.interp(t_cut, tc, Fc[k]) - data[0][1][k][-1]))
                                           for k in F}
    np.savetxt(OUT / f"step_response_{case.name}.csv", np.c_[t, F["coupon_probe"], F["coupon_faces"], F["window"],
                                                            F["exhaust"]],
               delimiter=",", fmt="%.6g", comments="# ",
               header=(f"Run 2, cell {case.name}: response to a step in the feed at the tube outlet at t = 0 (time-mean "
                       f"flow, molecular diffusion, upwind, Euler; dt 0.02 s to {t_cut:g} s, 0.5 s after). F = fraction "
                       "of gas fed after the step; add the tube's transit (7.1 s at 1200 sccm) for a switch at the "
                       "mass flow controllers.\nt_s,F_coupon_probe_1p4mm,F_coupon_faces,F_window,F_exhaust"))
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
                 "has touched the substrate, carrier or heater (diffusive contact tracer, Sc = 1.05); age_s: mean time "
                 "since the gas entered the cell.\n")
        fh.write("line,x_mm,y_mm,z_mm,d_mm,T_K,Ux_m_s,Uy_m_s,Uz_m_s,s_feed,hz,age_s\n")
        for r in rows:
            fh.write(",".join([r[0]] + [f"{v:.6g}" for v in r[1:]]) + "\n")
    return out


def htc(case: Path, t_ref: float) -> np.ndarray:
    """Film coefficient h = q / (T_wall - t_ref) on the coupon and carrier faces, with face centers (mm)."""
    rows = []
    for nm, lab in (("substrate", 0), ("carrier", 1)):
        c, t, q, _ = wall_flux(case, nm)
        h = q / (t - t_ref)
        rows.append(np.column_stack([np.full(len(h), lab), c[:, 0] * 1e3, c[:, 1] * 1e3, c[:, 2] * 1e3, t, q, h]))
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
             "x0": ("face_y", "face_z", "y (mm): gate valve at -y, viewport at +y", "z (mm), up")}
    fields = [("T", "Gas temperature (K)", "inferno", None),
              ("speed", "Speed (mm/s)", "viridis", None),
              ("hz", "Hot-surface contact tracer (1 = at the hot stage)", "magma", (0, 1)),
              ("age", "Mean age of the gas since the tube outlet (s)", "cividis", None)]
    meta0 = json.loads((case / "meta.json").read_text())
    if meta0.get("purge", 0) > 0:      # show where the purge gas goes instead of the age
        fields = fields[:2] + [("s", "Process gas from the tube (0 = purge gas)", "cividis", (0, 1))] + fields[2:3]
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
    cw, tw, qw, _ = wall_flux(case, "substrate")
    top = np.abs(cw[:, 2] * 1e3 - Z_SUB) < 0.15
    fig, ax = plt.subplots(figsize=(6.2, 5.2), constrained_layout=True)
    qv = qw[top] / 1e3
    lo, hi = np.percentile(qv, 2), np.percentile(qv, 98)
    sc = ax.scatter(cw[top, 0] * 1e3, cw[top, 1] * 1e3, c=np.clip(qv, lo, hi), s=28, marker="s", cmap="viridis",
                    vmin=lo, vmax=hi)
    fig.colorbar(sc, ax=ax, extend="both",
                 label="Convective heat flux, coupon to gas, time mean (kW/m²)\n2nd to 98th percentile; edges beyond")
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(BTN_R * np.cos(th), BTN_R * np.sin(th), color="#f47230", ls="--", lw=1.4,
            label="heater button edge (below the carrier)")
    ax.annotate("", xy=(6, -10.5), xytext=(-6, -10.5), arrowprops=dict(arrowstyle="->", color="0.2"))
    ax.text(0, -12.8, "jet from the tube (+x)", ha="center", va="top", fontsize=9)
    ax.set_ylim(-15, 17)
    ax.set_aspect("equal"); ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)")
    ax.legend(loc="upper right", fontsize=8, framealpha=0.9)
    ax.set_title(f"Coupon top face, mean {qv.mean():.1f} kW/m²", fontsize=11)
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
            a = np.genfromtxt(f, delimiter=",", skip_header=1, names=True, dtype=None, encoding=None)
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
    axs[1].set_xlabel("x along the tube axis (mm); tube tip at -32, exhaust adapter beyond 105")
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


def plot_step(name: str) -> Path | None:
    """F(t) after a feed step at the tube outlet: coupon, window and exhaust, with an ideal stirred tank of the same
    hold-up for comparison; full time and the first 10 s."""
    f = OUT / f"step_response_{name}.csv"
    sf = OUT / f"summary_{name}.json"
    if not f.exists():
        return None
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    a = np.loadtxt(f, delimiter=",", comments="#")
    tau = json.loads(sf.read_text())["hot_exposure"]["hold_up_over_throughput_s"] if sf.exists() else None
    pal = ["#257de0", "#f47230", "#00b894", "#f2a600"]   # validated categorical order (dataviz validator)
    labs = ["coupon, 1.4 mm above its center", "coupon, mean over its faces", "window, mean over its face",
            "exhaust, mass-weighted"]
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), constrained_layout=True)
    for ax, tmax in zip(axs, (a[-1, 0], 10.0)):
        for i, lab in enumerate(labs):
            ax.plot(a[:, 0], a[:, 1 + i], color=pal[i], lw=2, label=lab)
        if tau:
            tt = np.linspace(0, tmax, 300)
            ax.plot(tt, 1 - np.exp(-tt / tau), color="0.45", lw=1.2, ls="--",
                    label=f"ideal stirred tank, hold-up {tau:.0f} s")
        ax.axhspan(0.1, 0.9, color="0.95", lw=0)
        ax.set_xlim(0, tmax)
        ax.set_ylim(0, 1)
        ax.set_xlabel("Time after the step at the tube outlet (s)")
        ax.set_ylabel("Fraction of new feed")
        ax.grid(color="0.88", lw=0.6)
        ax.spines[["top", "right"]].set_visible(False)
    axs[0].set_title("Full response (gray band: 10 to 90 %)", fontsize=11)
    axs[1].set_title("First 10 s (REQ-304 asks for 10 to 90 % within 5 s)", fontsize=11)
    axs[0].legend(fontsize=9, frameon=False, loc="lower right")
    out = FIG / f"cell_step_response_{name}.png"
    fig.savefig(out, dpi=120)
    plt.close(fig)
    return out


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
        meta = json.loads((case / "meta.json").read_text())
        # gas volume of the geometry (make_geometry.py prints it); a purged sleeve's plug fills the end of the arm
        vol_l = 1.9265 - math.pi * (R_ARM ** 2 - meta.get("sleeve_r", 0.0) ** 2) * meta.get("sleeve_l", 0.0) * 1e-6 * (
            meta.get("sleeve_r", 0.0) > 0)
        s["cell_gas_volume_L"] = vol_l
        q_m3s = (meta["mdot_kg_s"] + meta["mdot_purge_kg_s"]) / (101325 * meta["W"] * 1e-3 / (8.314462618 * 303.15))
        s["mean_residence_V_over_Q_s"] = vol_l * 1e-3 / q_m3s
        try:
            s["hot_exposure"] = hot_exposure(case)
        except (FileNotFoundError, TypeError) as e:
            print("hot exposure skipped:", e)
        st = step_summary(case)
        if st:
            s["feed_step_response"] = st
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
        for nm in a.names:
            f = plot_step(nm)
            if f:
                print("figure", f)


if __name__ == "__main__":
    main()
