#!/usr/bin/env python3
"""Analyze the runner-scale ReaxFF runs (run 8): what happens to ethylene on the Fe particle.

Per frame of traj.lammpstrj (every 0.25 ps) and per line of species.out (every 0.1 ps):
  - carbon: gas (no Fe within 2.3 A and not bonded to particle-bound C), on the surface, or
    dissolved (inside the convex hull of the Fe atoms by more than 0.5 A, no C or H neighbor), and
    subsurface (the same, deeper than 1.0 A: one Fe interlayer is about 1.4 A), Fe coordination of 6
    or more, and the mean depth of bound C;
    particle-bound C that has a C neighbor (C-C <= 1.75 A), and C in C-C clusters of 3 or more;
  - C-H bonds (<= 1.35 A), H2 molecules (H-H <= 0.95 A, no other neighbor), H on or in the Fe;
  - Fe: radius of gyration, and the Lindemann index over the last 10 ps and over 50 to 60 ps
    (liquid-like above about 0.1).
species.out gives the same particle's composition from ReaxFF bond orders (cutoff 0.3), a check on
the distance cutoffs.

    python analyze.py --work /tmp/md_runs [--tags A_T973_s1,...]
Writes out/<tag>/timeseries.csv and out/<tag>/metrics.json.
"""
import argparse
import csv
import json
import re
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull, cKDTree

HERE = Path(__file__).resolve().parent
R_CC, R_CH, R_HH, R_CFE, R_HFE = 1.75, 1.35, 0.95, 2.3, 2.0


def frames(path):
    with open(path) as f:
        while True:
            line = f.readline()
            if not line:
                return
            if not line.startswith("ITEM: TIMESTEP"):
                continue
            step = int(f.readline())
            f.readline()
            n = int(f.readline())
            f.readline()
            L = np.array([[float(v) for v in f.readline().split()[:2]] for _ in range(3)])
            cols = f.readline().split()[2:]
            data = np.loadtxt([f.readline() for _ in range(n)])
            yield step, L, cols, data


def pairs(tree_a, pos_b, r, box):
    """Index pairs (i in a, j in b) within r, periodic."""
    tb = cKDTree(pos_b, boxsize=box)
    return tree_a.query_ball_tree(tb, r)


def analyze_frame(L, cols, data):
    box = L[:, 1] - L[:, 0]
    typ = data[:, cols.index("type")].astype(int)
    x = data[:, [cols.index("x"), cols.index("y"), cols.index("z")]] - L[:, 0]
    x = np.mod(x, box)
    iC, iH, iF = (np.where(typ == t)[0] for t in (1, 2, 3))
    xC, xH, xF = x[iC], x[iH], x[iF]
    # Fe: unwrap around the first Fe atom, then the center
    d = xF - xF[0]
    d -= box * np.round(d / box)
    fe_u = xF[0] + d
    com = fe_u.mean(axis=0)
    rg = float(np.sqrt(((fe_u - com) ** 2).sum(axis=1).mean()))
    out = {"Rg_Fe_A": rg}
    tC = cKDTree(xC, boxsize=box) if len(iC) else None
    tH = cKDTree(xH, boxsize=box) if len(iH) else None
    tF = cKDTree(xF, boxsize=box)
    nC = len(iC)
    # C neighbors
    cc = [set(j for j in s if j != i) for i, s in enumerate(tC.query_ball_tree(tC, R_CC))] if nC else []
    ch = tC.query_ball_tree(tH, R_CH) if nC and len(iH) else [[] for _ in range(nC)]
    cf = tC.query_ball_tree(tF, R_CFE) if nC else []
    out["n_CH_bonds"] = int(sum(len(s) for s in ch))
    # carbon clusters (C-C graph)
    lab = -np.ones(nC, int)
    k = 0
    for i in range(nC):
        if lab[i] >= 0:
            continue
        stack = [i]
        lab[i] = k
        while stack:
            u = stack.pop()
            for v in cc[u]:
                if lab[v] < 0:
                    lab[v] = k
                    stack.append(v)
        k += 1
    fe_contact = np.array([len(s) > 0 for s in cf]) if nC else np.zeros(0, bool)
    clus_bound = {c for c in range(k) if fe_contact[lab == c].any()}
    bound = np.array([lab[i] in clus_bound for i in range(nC)]) if nC else np.zeros(0, bool)
    # depth below the Fe convex hull (negative = inside)
    hull = ConvexHull(fe_u)
    dC = xC - com
    dC -= box * np.round(dC / box)
    pc = com + dC
    depth = np.max(hull.equations[:, :3] @ pc.T + hull.equations[:, 3:4], axis=0) if nC else np.zeros(0)
    isolated = np.array([len(cc[i]) == 0 and len(ch[i]) == 0 for i in range(nC)]) if nC else np.zeros(0, bool)
    dissolved = bound & (depth < -0.5) & isolated
    # stricter: one Fe interlayer (about 1.4 A) below the surface, and Fe coordination of 6 or more
    # within R_CFE (the octahedral site has 6); hollow-site C on a rough surface can dip 0.5 A under the hull
    subsurface = bound & (depth < -1.0) & isolated
    nfe = np.array([len(s) for s in cf]) if nC else np.zeros(0, int)
    sizes = np.bincount(lab) if nC else np.zeros(0, int)
    in_cc = bound & np.array([len(cc[i]) > 0 for i in range(nC)])
    big = bound & (sizes[lab] >= 3) if nC else np.zeros(0, bool)
    out.update({"C_gas": int((~bound).sum()), "C_bound": int(bound.sum()), "C_dissolved": int(dissolved.sum()),
                "C_surface": int(bound.sum() - dissolved.sum()), "C_bound_with_C_neighbor": int(in_cc.sum()),
                "C_in_clusters_ge3": int(big.sum()),
                "C_bound_bare": int((bound & np.array([len(ch[i]) == 0 for i in range(nC)])).sum()) if nC else 0,
                "C_subsurface": int(subsurface.sum()), "C_FeCN_ge6": int((bound & isolated & (nfe >= 6)).sum()),
                "C_bound_mean_depth_A": float(depth[bound].mean()) if bound.any() else 0.0})
    # hydrogen
    nH = len(iH)
    if nH:
        hh = [set(j for j in s if j != i) for i, s in enumerate(tH.query_ball_tree(tH, R_HH))]
        hc = tH.query_ball_tree(tC, R_CH) if nC else [[] for _ in range(nH)]
        hf = tH.query_ball_tree(tF, R_HFE)
        h2 = sum(1 for i in range(nH) if len(hh[i]) == 1 and len(hc[i]) == 0 and len(hf[i]) == 0) // 2
        h_on_fe = sum(1 for i in range(nH) if len(hc[i]) == 0 and len(hh[i]) == 0 and len(hf[i]) > 0)
        out.update({"H2_molecules": int(h2), "H_on_Fe": int(h_on_fe)})
    else:
        out.update({"H2_molecules": 0, "H_on_Fe": 0})
    return out, fe_u - com


def species(path):
    """Time series from species.out: named gas species and the particle's C and H counts."""
    rows = []
    hdr = None
    for line in Path(path).read_text().splitlines():
        if line.startswith("#"):
            hdr = line[1:].split()
            continue
        v = line.split()
        if not hdr or len(v) != len(hdr):
            continue
        r = {"step": int(v[0])}
        for name, cnt in zip(hdr[3:], v[3:]):
            r[name] = int(cnt)
        part = [n for n in hdr[3:] if "Fe" in n]
        pc = ph = 0
        for n in part:
            m = dict((e, int(c) if c else 1) for e, c in re.findall(r"(Fe|C|H)(\d*)", n))
            pc += m.get("C", 0) * r[n]
            ph += m.get("H", 0) * r[n]
        r["spec_C_on_particle"], r["spec_H_on_particle"] = pc, ph
        rows.append(r)
    return rows


def run(tag, work, dt_fs, outdir=None):
    w = Path(work) / tag
    o = Path(outdir) if outdir else HERE / "out" / tag
    o.mkdir(parents=True, exist_ok=True)
    ts, fe_hist = [], []
    for step, L, cols, data in frames(w / "traj.lammpstrj"):
        rec, feu = analyze_frame(L, cols, data)
        rec = {"t_ps": step * dt_fs / 1000.0, **rec}
        ts.append(rec)
        fe_hist.append(feu)
    sp = species(w / "species.out")
    # merge species counts at the frame times
    spd = {r["step"]: r for r in sp}
    for rec in ts:
        s = spd.get(int(round(rec["t_ps"] * 1000 / dt_fs)))
        if s:
            for k in ("C2H4", "H2", "CH4", "C2H2", "C2H6", "C2H3", "C2H5", "spec_C_on_particle", "spec_H_on_particle"):
                rec[f"sp_{k}"] = s.get(k, 0)
    keys = list(ts[0].keys())
    for rec in ts:
        for k in rec:
            if k not in keys:
                keys.append(k)
    with open(o / "timeseries.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=keys, restval=0)
        wr.writeheader()
        wr.writerows(ts)
    # Lindemann index over the last 10 ps (40 frames), and over 50 to 60 ps (the window every run reaches)
    def lindemann(F):
        F = np.array(F)
        iu = np.triu_indices(F.shape[1], 1)
        dij = np.linalg.norm(F[:, :, None, :] - F[:, None, :, :], axis=-1)[:, iu[0], iu[1]]
        return float(np.mean(dij.std(axis=0) / dij.mean(axis=0)))
    lind = lindemann(fe_hist[-40:])
    tt = np.array([r["t_ps"] for r in ts])
    sel = [i for i in range(len(ts)) if 50.0 < tt[i] <= 60.0 + 1e-6]
    lind60 = lindemann([fe_hist[i] for i in sel]) if len(sel) >= 20 else None
    # mean temperatures from the log (stage 2 only)
    log = (w / "log.lammps").read_text().splitlines()
    tfe, tgas = [], []
    stage, cols = 0, None
    for line in log:
        if line.strip().startswith("Step") and "c_tfe" in line:
            stage += 1
            cols = line.split()
            continue
        if cols and stage == 2:
            v = line.split()
            if len(v) == len(cols):
                try:
                    tfe.append(float(v[cols.index("c_tfe")]))
                    tgas.append(float(v[cols.index("c_tgas")]))
                except ValueError:
                    cols = None
    first, last = ts[0], ts[-1]
    n_c = first["C_gas"] + first["C_bound"]
    m = {"tag": tag, "t_end_ps": last["t_ps"], "n_C_total": n_c,
         "CH_bonds_t0": first["n_CH_bonds"], "CH_bonds_end": last["n_CH_bonds"],
         "C_bound_end": last["C_bound"], "C_dissolved_end": last["C_dissolved"], "C_subsurface_end": last["C_subsurface"],
         "C_bound_with_C_neighbor_end": last["C_bound_with_C_neighbor"], "C_in_clusters_ge3_end": last["C_in_clusters_ge3"],
         "H2_t0": first["H2_molecules"], "H2_end": last["H2_molecules"], "H_on_Fe_end": last["H_on_Fe"],
         "spec_C_on_particle_end": last.get("sp_spec_C_on_particle"), "spec_H_on_particle_end": last.get("sp_spec_H_on_particle"),
         "lindemann_last10ps": lind, "lindemann_50_60ps": lind60, "Rg_Fe_end_A": last["Rg_Fe_A"], "Rg_Fe_t0_A": first["Rg_Fe_A"],
         "T_Fe_mean_K": float(np.mean(tfe)) if tfe else None, "T_gas_mean_K": float(np.mean(tgas)) if tgas else None}
    # times to milestones
    def first_time(key, val):
        for r in ts:
            if r[key] >= val:
                return r["t_ps"]
        return None
    m["t_first_dissolved_ps"] = first_time("C_dissolved", 1)
    m["CH_broken_end"] = m["CH_bonds_t0"] - m["CH_bonds_end"]
    (o / "metrics.json").write_text(json.dumps(m, indent=1) + "\n")
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="/tmp/md_runs")
    ap.add_argument("--tags", default="")
    ap.add_argument("--dt", type=float, default=0.25)
    ap.add_argument("--outdir", default="", help="output folder (one tag only); default out/<tag>/ here")
    a = ap.parse_args()
    tags = a.tags.split(",") if a.tags else sorted(p.name for p in Path(a.work).iterdir()
                                                    if (p / "traj.lammpstrj").exists())
    for t in tags:
        try:
            m = run(t, a.work, a.dt, a.outdir or None)
            print(t, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.items() if k != "tag"}, flush=True)
        except Exception as e:  # noqa: BLE001
            print(t, "FAILED", repr(e), flush=True)


if __name__ == "__main__":
    main()
