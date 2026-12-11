#!/usr/bin/env python3
"""Validation of LAMMPS's mesoscopic CNT model (pair, bond and angle style mesocnt) before any forest
is simulated with it. Each case has a known answer computed here independently of LAMMPS:

V1  Tube-tube adhesion: energy per length of two parallel (10,10) tubes against center distance.
    LAMMPS: two long finite tubes, (E(L2) - E(L1)) / (L2 - L1) cancels the ends.
    Known answers: (a) a direct surface integral of cntpot's switched LJ (my own quadrature, not
    the table); (b) an atomistic sum over two explicit (10,10) tubes (ASE), averaged over registry.
V2  Cantilever bending: tip deflection under a transverse tip force against F L^3 / (3 EI), for three
    segment lengths (discretization convergence).
V3  Euler buckling of a clamped-free column under a dead tip load: critical load by bisection
    against pi^2 EI / (4 L^2).
V4  Axial stiffness under a dead tip load against L / EA.
V5  Wavy tubes (the forest builder's shapes) under a vertical tip load: compliance against
    Castigliano's integral  c = (1/EI) * int |r_perp(tip) - r_perp(s)|^2 ds + L/EA.

    python validate_mesocnt.py --out ../out/validation      # about 10 min on 4 cores
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from numpy.polynomial.legendre import leggauss

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesolib as ml  # noqa: E402

PATCHED = "/home/runner/lmp9/bin/lmp_patched"
STOCK = "/home/runner/lmp9/bin/lmp_stock"

HEAD = """units           metal
atom_style      angle
boundary        p p p
read_data       {data}
bond_style      mesocnt
bond_coeff      1 C 10 10 {seg}
angle_style     mesocnt
angle_coeff     1 {amode} C 10 10 {seg}
special_bonds   lj/coul 1.0 1.0 1.0
"""


# ---------------------------------------------------------------- V1: adhesion
def v1_lammps(work: Path, seg: float, lengths=(4000.0, 8000.0), d_list=None) -> dict:
    d_list = np.arange(15.6, 26.01, 0.2) if d_list is None else d_list
    out = {}
    for L in lengths:
        n = int(round(L / seg))
        z = np.arange(n + 1) * seg
        t1 = np.column_stack([np.zeros_like(z), np.zeros_like(z), z])
        t2 = t1.copy()
        t2[:, 0] += d_list[0]
        ty = np.ones(n + 1, int)
        ty[0] = ty[-1] = 2
        d = work / f"v1_L{int(L)}"
        d.mkdir(parents=True, exist_ok=True)
        box = ((-200.0, 400.0), (-300.0, 300.0), (-200.0, L + 200.0))
        ml.write_data(d / "data.pair", [t1, t2], [ty, ty], box, seg, ntypes=2)
        step = float(d_list[1] - d_list[0])
        inp = HEAD.format(data="data.pair", seg=seg, amode="harmonic") + f"""
pair_style      mesocnt 60.0
pair_coeff      * * {ml.POT} 2
neighbor        20.0 bin
neigh_modify    every 1 delay 0 check yes one 10000 page 200000
group           t2 molecule 2
thermo_style    custom step pe evdwl ebond eangle
variable        i loop {len(d_list)}
label           loop
variable        D equal {d_list[0]}+({step})*(v_i-1)
run             0 post no
print           "${{D}} $(evdwl:%.10g)" append ener.txt screen no
displace_atoms  t2 move {step} 0 0
next            i
jump            SELF loop
"""
        (d / "in.v1").write_text(inp)
        (d / "ener.txt").unlink(missing_ok=True)
        ml.run_lammps("in.v1", d, np_=1)
        arr = np.loadtxt(d / "ener.txt")
        out[L] = arr
    L1, L2 = lengths
    D = out[L1][:, 0]
    u = (out[L2][:, 1] - out[L1][:, 1]) / (L2 - L1)
    return {"D": D, "u": u, "E_L1": out[L1][:, 1], "E_L2": out[L2][:, 1]}


def v1_continuum(D: np.ndarray, nphi: int = 720, nz: int = 48) -> np.ndarray:
    """Per-length interaction of two parallel infinite cylinders: n^2 R^2 int dphi1 dphi2 dz V(r)."""
    R, rc = ml.R_CNT, 3.0 * ml.LJ_SIG
    phi = (np.arange(nphi) + 0.5) * 2 * np.pi / nphi
    dphi = 2 * np.pi / nphi
    c1, s1 = np.cos(phi)[:, None], np.sin(phi)[:, None]
    c2, s2 = np.cos(phi)[None, :], np.sin(phi)[None, :]
    xg, wg = leggauss(nz)
    res = []
    for d in D:
        rho = np.sqrt((d + R * c2 - R * c1) ** 2 + (R * s2 - R * s1) ** 2).ravel()
        m = rho < rc
        rho = rho[m]
        zmax = np.sqrt(rc ** 2 - rho ** 2)
        # z in [0, zmax], doubled; Gauss-Legendre on t = z / zmax
        t = 0.5 * (xg + 1.0)
        zz = zmax[:, None] * t[None, :]
        r = np.sqrt(rho[:, None] ** 2 + zz ** 2)
        line = 2.0 * (ml.lj_switched(r) * (0.5 * wg)[None, :]).sum(axis=1) * zmax
        res.append(ml.N_SIGMA ** 2 * R * R * dphi * dphi * line.sum())
    return np.array(res)


def v1_atomistic(D: np.ndarray, ncell: int = 40, nrot: int = 6, nshift: int = 5) -> np.ndarray:
    from ase.build import nanotube
    from scipy.spatial import cKDTree
    tube = nanotube(10, 10, length=ncell, bond=ml.A_CC)
    pos = tube.get_positions()
    Lz = tube.cell[2, 2]
    pos[:, :2] -= pos[:, :2].mean(axis=0)
    rc = 3.0 * ml.LJ_SIG
    res = []
    for d in D:
        e = []
        for ir in range(nrot):
            ang = ir / nrot * (2 * np.pi / 10)
            ca, sa = math.cos(ang), math.sin(ang)
            for js in range(nshift):
                dz = js / nshift * (Lz / ncell)
                p2 = pos.copy()
                p2[:, 0], p2[:, 1] = ca * pos[:, 0] - sa * pos[:, 1] + d, sa * pos[:, 0] + ca * pos[:, 1]
                p2[:, 2] = (p2[:, 2] + dz) % Lz
                off = np.array([500.0, 500.0, 0.0])
                box = np.array([5000.0, 5000.0, Lz])
                top = np.nextafter(box, 0)
                a = np.minimum(np.mod(pos + off, box), top)
                b = np.minimum(np.mod(p2 + off, box), top)
                tb = cKDTree(b, boxsize=box)
                ta = cKDTree(a, boxsize=box)
                sdm = ta.sparse_distance_matrix(tb, rc, output_type="ndarray")
                e.append(ml.lj_switched(sdm["v"]).sum() / Lz)
        res.append(np.mean(e))
    return np.array(res)


def well(D: np.ndarray, u: np.ndarray) -> tuple[float, float]:
    i = int(np.argmin(u))
    if 0 < i < len(u) - 1:  # parabola through the three points around the minimum
        a, b, c = np.polyfit(D[i - 1:i + 2], u[i - 1:i + 2], 2)
        dmin = -b / (2 * a)
        return float(dmin), float(np.polyval([a, b, c], dmin))
    return float(D[i]), float(u[i])


# ------------------------------------------------- V2 to V5: one tube, bonded terms only
def single_tube_input(seg: float, extra: str, amode: str = "buckling") -> str:
    return HEAD.format(data="data.tube", seg=seg, amode=amode) + f"""
pair_style      zero 10.0
pair_coeff      * *
neighbor        2.0 bin
group           clamp type 2 4
group           tip type 3
fix             hold clamp setforce 0.0 0.0 0.0
{extra}
"""


def build_single(path: Path, xyz: np.ndarray, seg: float):
    ty = np.ones(len(xyz), int)
    ty[0], ty[1], ty[-1] = 2, 4, 3
    lo, hi = xyz.min(axis=0) - 3000.0, xyz.max(axis=0) + 3000.0
    ml.write_data(path, [xyz], [ty], tuple(zip(lo, hi)), seg, ntypes=4)


def tip_reaction(work: Path, xyz: np.ndarray, seg: float, steps: list, constrain=(True, True, True),
                 lmp: str | None = None, tag: str = "run", maxiter: int = 400000) -> np.ndarray:
    """Displacement control: move the tip node by each (dx, dy, dz) in steps in turn, hold the
    constrained components, minimize (CG, quadratic line search) and record the reaction on the tip.
    Returns an array of rows: cumulative dx, dy, dz, reaction fx, fy, fz, fnorm, iterations."""
    d = work / tag
    d.mkdir(parents=True, exist_ok=True)
    build_single(d / "data.tube", xyz, seg)
    cx, cy, cz = ("0.0" if c else "NULL" for c in constrain)
    n = len(xyz)
    lines = [f"fix             tipfix tip setforce {cx} {cy} {cz}",
             "thermo_style    custom step pe fnorm",
             "thermo          100000",
             "min_style       cg",
             "min_modify      line quadratic",
             "variable        DX equal 0.0", "variable        DY equal 0.0", "variable        DZ equal 0.0"]
    tot = np.zeros(3)
    for k, st in enumerate(steps):
        tot = tot + np.asarray(st, float)
        lines += [f"displace_atoms  tip move {st[0]:.10g} {st[1]:.10g} {st[2]:.10g}",
                  f"minimize        0.0 1.0e-10 {maxiter} {2 * maxiter}",
                  f'print           "{tot[0]:.10g} {tot[1]:.10g} {tot[2]:.10g} $(f_tipfix[1]:%.10g) '
                  f'$(f_tipfix[2]:%.10g) $(f_tipfix[3]:%.10g) $(fnorm:%.4g) $(step)" append tip.txt screen no']
    (d / "tip.txt").unlink(missing_ok=True)
    (d / "in.tube").write_text(single_tube_input(seg, "\n".join(lines)))
    old = ml.LMP
    try:
        if lmp:
            ml.LMP = lmp
        ml.run_lammps("in.tube", d, np_=1)
    finally:
        ml.LMP = old
    return np.atleast_2d(np.loadtxt(d / "tip.txt"))


def straight(L: float, seg: float, lateral: float = 0.0) -> np.ndarray:
    n = int(round(L / seg))
    z = np.arange(n + 1) * seg
    x = lateral * (z / L) ** 2  # tiny imperfection when lateral > 0
    return np.column_stack([x, np.zeros_like(z), z])


def wavy(L: float, seg: float, amp: float, seed: int, wl=(600.0, 2000.0)) -> np.ndarray:
    """The forest builder's centerline: per axis, two sines of amplitude amp/2, random phase."""
    rng = np.random.default_rng(seed)
    wls = rng.uniform(wl[0], wl[1], (2, 2))
    ph = rng.uniform(0, 2 * math.pi, (2, 2))
    zz = np.linspace(0.0, L * 1.3, 40000)
    dx = sum(amp / 2 * (np.sin(2 * np.pi * zz / wls[0, q] + ph[0, q]) - math.sin(ph[0, q])) for q in range(2))
    dy = sum(amp / 2 * (np.sin(2 * np.pi * zz / wls[1, q] + ph[1, q]) - math.sin(ph[1, q])) for q in range(2))
    return ml.resample_equal_arc(zz, dx, dy, seg, int(round(L / seg)))


def max_curvature(xyz: np.ndarray) -> float:
    """Largest discrete curvature (turning angle / segment length) along the chain, 1/A."""
    t = np.diff(xyz, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    ang = np.arccos(np.clip((t[1:] * t[:-1]).sum(axis=1), -1, 1))
    return float((ang / np.linalg.norm(np.diff(xyz, axis=0), axis=1)[1:]).max())


def castigliano(xyz: np.ndarray, seg: float) -> float:
    """Linear compliance (A/eV) of a clamped curved tube under a vertical tip load: moment at s is
    P |r_perp(tip) - r_perp(s)|, so c = int |dr|^2 ds / EI + L/EA. Clamp at node 1 (0-based)."""
    p = xyz[1:]
    tip = p[-1]
    mid = 0.5 * (p[1:] + p[:-1])          # segment midpoints
    ds = np.linalg.norm(np.diff(p, axis=0), axis=1)
    arm2 = ((tip[0] - mid[:, 0]) ** 2 + (tip[1] - mid[:, 1]) ** 2)
    cos2 = (np.diff(p[:, 2]) / ds) ** 2
    return float((arm2 * ds).sum() / ml.EI + (cos2 * ds).sum() / ml.EA)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "out" / "validation"))
    ap.add_argument("--work", default="/tmp/run9/validate")
    a = ap.parse_args()
    out, work = Path(a.out), Path(a.work)
    out.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    res = {"lammps": ml.lmp_version(), "EI_eV_A": ml.EI, "EA_eV_per_A": ml.EA, "R_A": ml.R_CNT}

    # V1
    seg = 20.0
    v1 = v1_lammps(work, seg)
    D = v1["D"]
    cont = v1_continuum(D)
    atom = v1_atomistic(D)
    seg10 = v1_lammps(work / "seg10", 10.0, d_list=D[::5])
    wl, wc, wa = well(D, v1["u"]), well(D, cont), well(D, atom)
    sel = cont < 0  # attractive branch and well, where forests live
    res["V1_adhesion"] = {
        "method": "two parallel (10,10) tubes; LAMMPS (E(8000 A) - E(4000 A)) / 4000 A, 20 A segments",
        "D_A": D.round(3).tolist(), "u_lammps_eV_per_A": v1["u"].round(6).tolist(),
        "u_continuum_eV_per_A": cont.round(6).tolist(), "u_atomistic_eV_per_A": atom.round(6).tolist(),
        "u_lammps_seg10_eV_per_A": seg10["u"].round(6).tolist(), "D_seg10_A": seg10["D"].round(3).tolist(),
        "well_lammps": {"D_A": wl[0], "u_eV_per_A": wl[1]},
        "well_continuum": {"D_A": wc[0], "u_eV_per_A": wc[1]},
        "well_atomistic": {"D_A": wa[0], "u_eV_per_A": wa[1]},
        "max_abs_diff_lammps_vs_continuum_attractive_eV_per_A": float(np.abs(v1["u"] - cont)[sel].max()),
        "well_depth_rel_diff_lammps_vs_continuum": (wl[1] - wc[1]) / abs(wc[1]),
        "well_depth_rel_diff_lammps_vs_atomistic": (wl[1] - wa[1]) / abs(wa[1]),
    }
    print("V1 wells (D, u):", wl, wc, wa, flush=True)

    # V2: cantilever by displacement control: tip moved 15 A sideways, free axially
    L, dx = 2000.0, 15.0
    v2 = []
    for s_, binary in ((40.0, PATCHED), (20.0, PATCHED), (10.0, PATCHED), (20.0, STOCK)):
        r = tip_reaction(work / "v2", straight(L, s_), s_, [(dx, 0.0, 0.0)], constrain=(True, True, False),
                         lmp=binary, tag=f"seg{int(s_)}_{Path(binary).name}")[-1]
        Lc = L - s_
        k_th = 3 * ml.EI / Lc ** 3
        k_th_half = 3 * ml.EI / (Lc + s_ / 2) ** 3
        v2.append({"seg_A": s_, "binary": Path(binary).name, "reaction_eV_per_A": float(-r[3]), "fnorm": float(r[6]),
                   "theory_eV_per_A": k_th * dx, "rel_err": float(-r[3] / (k_th * dx) - 1),
                   "rel_err_vs_clamp_half_segment_low": float(-r[3] / (k_th_half * dx) - 1)})
        print("V2", v2[-1], flush=True)
    res["V2_cantilever"] = {"L_A": L, "tip_dx_A": dx, "note": "clamp = nodes 1 and 2 held; Lc = L - seg",
                            "cases": v2}

    # V3: Euler buckling, clamped-free column, tip pushed down in steps, free sideways; 0.01 A imperfection
    s_ = 20.0
    Lc = L - s_
    pcr = math.pi ** 2 * ml.EI / (4 * Lc ** 2)
    pcr_half = math.pi ** 2 * ml.EI / (4 * (Lc + s_ / 2) ** 2)
    steps = [(0.0, 0.0, -0.005)] * 4 + [(0.0, 0.0, -0.05)] * 4 + [(0.0, 0.0, -0.5)] * 4 + [(0.0, 0.0, -2.0)] * 9
    v3 = {}
    for binary in (PATCHED, STOCK):
        rows = tip_reaction(work / "v3", straight(L, s_, lateral=0.01), s_, steps, constrain=(False, False, True),
                            lmp=binary, tag=f"col_{Path(binary).name}")
        v3[Path(binary).name] = {"shortening_A": (-rows[:, 2]).round(4).tolist(),
                                 "force_eV_per_A": (-rows[:, 5]).round(7).tolist(),
                                 "fnorm": rows[:, 6].tolist()}
    plateau = np.array(v3["lmp_patched"]["force_eV_per_A"])[-5:]
    sh = np.array(v3["lmp_patched"]["shortening_A"])[-5:]
    elastica = pcr_half * (1 + sh / (2 * (Lc + s_ / 2)))  # P/Pcr = 1 + shortening/(2L), small post-buckling
    res["V3_euler"] = {"Lc_A": Lc, "Pcr_theory_eV_per_A": pcr, "Pcr_theory_clamp_half_segment_low": pcr_half,
                       "patched_last5_over_elastica": (plateau / elastica).round(4).tolist(),
                       "stock_last5_over_elastica": (np.array(v3["lmp_stock"]["force_eV_per_A"])[-5:] / elastica).round(4).tolist(),
                       "curves": v3}
    print("V3 patched/elastica", res["V3_euler"]["patched_last5_over_elastica"],
          "stock", res["V3_euler"]["stock_last5_over_elastica"], flush=True)

    # V4: axial stiffness, tip pulled 1 A
    r = tip_reaction(work / "v4", straight(L, s_), s_, [(0.0, 0.0, 1.0)], constrain=(False, False, True),
                     lmp=PATCHED, tag="tension")[-1]
    res["V4_axial"] = {"dz_A": 1.0, "reaction_eV_per_A": float(-r[5]), "theory_eV_per_A": ml.EA / Lc,
                       "rel_err": float(-r[5] / (ml.EA / Lc) - 1)}
    print("V4", res["V4_axial"], flush=True)

    # V5: wavy tubes (the builder's shapes) under a small tip shortening, free sideways
    v5 = []
    for amp in (10.0, 20.0, 40.0):
        for seed in (1, 2, 3):
            xyz = wavy(L, s_, amp, seed)
            c = castigliano(xyz, s_)
            kappa = max_curvature(xyz)
            dz = 0.02 * pcr * c        # load about 2 % of the straight column's Euler load
            rows = tip_reaction(work / "v5", xyz, s_, [(0.0, 0.0, -dz)], constrain=(False, False, True),
                                lmp=PATCHED, tag=f"a{int(amp)}_s{seed}")
            P = float(-rows[-1, 5])
            csim = dz / P
            v5.append({"amp_A": amp, "seed": seed, "max_curvature_per_A": kappa,
                       "pre_kinked": bool(kappa > 1 / ml.R_KINK), "dz_A": dz, "P_eV_per_A": P,
                       "c_sim_A_per_eV": csim, "c_castigliano_A_per_eV": c, "rel_err": csim / c - 1,
                       "fnorm": float(rows[-1, 6])})
            print("V5", v5[-1], flush=True)
    res["V5_wavy"] = v5
    res["wall_s"] = round(time.time() - t0, 1)
    (out / "validation.json").write_text(json.dumps(res, indent=1, default=float))

    # figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(2, 2, figsize=(11.5, 8.4))
    ax = axs.ravel()
    ax[0].plot(D, v1["u"], "o", ms=4, label="LAMMPS mesocnt (20 A segments)")
    ax[0].plot(seg10["D"], seg10["u"], "s", ms=6, mfc="none", label="LAMMPS mesocnt (10 A segments)")
    ax[0].plot(D, cont, "-", label="surface integral of the same LJ (this script)")
    ax[0].plot(D, atom, "--", label="atomistic sum, two (10,10) tubes (ASE)")
    ax[0].set(xlabel="center distance (A)", ylabel="energy per length (eV/A)", ylim=(-0.12, 0.08),
              title="V1: adhesion of two parallel (10,10) tubes")
    ax[0].legend(fontsize=7)
    pat = [c for c in v2 if c["binary"] == "lmp_patched"]
    stk = [c for c in v2 if c["binary"] == "lmp_stock"]
    ax[1].plot([c["seg_A"] for c in pat], [100 * c["rel_err"] for c in pat], "o-", label="V2 cantilever, patched")
    ax[1].plot([c["seg_A"] for c in pat], [100 * c["rel_err_vs_clamp_half_segment_low"] for c in pat], "o--",
               label="V2, clamp taken half a segment low")
    ax[1].axhline(100 * res["V4_axial"]["rel_err"], color="C2", ls=":", label="V4 axial (20 A), patched")
    for c in stk:
        ax[1].annotate(f"stock LAMMPS: {100 * c['rel_err']:+.0f} %", (c["seg_A"], 0), fontsize=7,
                       xytext=(5, 8), textcoords="offset points")
    ax[1].set(xlabel="segment length (A)", ylabel="reaction vs beam theory (%)",
              title="V2, V4: cantilever and axial stiffness", ylim=(-6, 6))
    ax[1].legend(fontsize=7)
    for name, sty in (("lmp_patched", "o-"), ("lmp_stock", "x--")):
        cv = res["V3_euler"]["curves"][name]
        ax[2].plot(cv["shortening_A"], np.array(cv["force_eV_per_A"]) / res["V3_euler"]["Pcr_theory_clamp_half_segment_low"],
                   sty, ms=4, label=name.replace("lmp_", "LAMMPS ") )
    ax[2].axhline(1.0, color="k", lw=0.8)
    ax[2].set(xscale="symlog", xlabel="tip shortening (A)", ylabel="force / Euler load",
              title="V3: clamped-free column, 0.01 A imperfection", ylim=(0, 1.6))
    ax[2].legend(fontsize=7)
    ax[3].plot([c["c_castigliano_A_per_eV"] for c in v5], [c["c_sim_A_per_eV"] for c in v5], "o")
    lim = [0, 1.1 * max(c["c_castigliano_A_per_eV"] for c in v5)]
    ax[3].plot(lim, lim, "k-", lw=0.8)
    ax[3].set(xlabel="Castigliano compliance (A/eV)", ylabel="LAMMPS compliance (A/eV)",
              title="V5: wavy tubes under a small tip load")
    fig.suptitle("Simulation: validation of LAMMPS mesocnt (run 9)", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "validation.png", dpi=130)
    print(f"wrote {out / 'validation.json'} in {res['wall_s']} s")


if __name__ == "__main__":
    main()
