"""Write, run and read CalculiX (ccx 2.21) jobs: an independent check on the in-house solvers.

Pitfalls handled (simulation skill, section 3C): one thread (OMP_NUM_THREADS=1), and the .dat/.sta
output is checked for *ERROR because ccx can exit 0 after one. Axisymmetric CAX8 reaction forces are
read with TOTALS=ONLY; their convention (per radian, per 2 degrees or per 360 degrees) is measured
in calibrate_axisym_force() on a cylinder in uniform compression rather than assumed.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np

from . import mesh as M

CCX = shutil.which("ccx") or "ccx"


def ccx_version() -> str:
    try:
        out = subprocess.run([CCX, "-v"], capture_output=True, text=True, timeout=30).stdout
        m = re.search(r"Version\s+([\d.]+)", out)
        return m.group(1) if m else out.strip()[:40]
    except Exception as e:  # noqa: BLE001
        return f"unknown ({e})"


def _nset(name: str, nodes) -> str:
    nodes = list(map(int, nodes))
    lines = [f"*NSET, NSET={name}"]
    for i in range(0, len(nodes), 12):
        lines.append(", ".join(str(n + 1) for n in nodes[i:i + 12]) + ",")
    return "\n".join(lines)


def _elset(name: str, els) -> str:
    els = list(map(int, els))
    lines = [f"*ELSET, ELSET={name}"]
    for i in range(0, len(els), 12):
        lines.append(", ".join(str(n + 1) for n in els[i:i + 12]) + ",")
    return "\n".join(lines)


def run(inp_text: str, workdir: Path, job: str = "job", timeout: int = 3600) -> Path:
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / f"{job}.inp").write_text(inp_text)
    env = dict(os.environ, OMP_NUM_THREADS="1", CCX_NPROC_STIFFNESS="1", CCX_NPROC_EQUATION_SOLVER="1")
    p = subprocess.run([CCX, "-i", job], cwd=workdir, capture_output=True, text=True, timeout=timeout, env=env)
    (workdir / f"{job}.stdout").write_text(p.stdout + p.stderr)
    txt = p.stdout + p.stderr
    for f in (workdir / f"{job}.dat", workdir / f"{job}.sta"):
        if f.exists():
            txt += f.read_text(errors="ignore")
    if "*ERROR" in txt or p.returncode != 0:
        raise RuntimeError(f"ccx failed in {workdir}: rc={p.returncode}; " + "; ".join(
            l for l in txt.splitlines() if "*ERROR" in l)[:500])
    return workdir / f"{job}.dat"


def read_totals(dat: Path) -> list[np.ndarray]:
    """All 'total force' blocks of a .dat file (TOTALS=ONLY prints one line per set and step)."""
    out = []
    lines = dat.read_text().splitlines()
    for i, l in enumerate(lines):
        if "total force" in l.lower():
            for k in range(i + 1, min(i + 4, len(lines))):
                vals = lines[k].split()
                if len(vals) >= 2:
                    try:
                        out.append(np.array([float(v) for v in vals]))
                        break
                    except ValueError:
                        continue
    return out


def axisym_punch_inp(r_lines, z_lines, a: float, delta: float, mat: dict, bonded: bool = False,
                     element: str = "CAX8") -> tuple[str, dict]:
    """Rigid flat punch of radius a on a forest block (r_lines x z_lines), base clamped.

    mat: {"E_t", "E_z", "G_zt", "nu_tt", "nu_zt"} (directions 1 = r, 2 = z, 3 = theta).
    """
    x, conn, idx, rr, zz = M.q8_from_lines(np.asarray(r_lines), np.asarray(z_lines))
    tol = 1e-9 * max(rr[-1], zz[-1])
    bottom = np.where(np.abs(x[:, 1]) < tol)[0]
    top = np.where(np.abs(x[:, 1] - zz[-1]) < tol)[0]
    axis = np.where(np.abs(x[:, 0]) < tol)[0]
    punch = top[x[top, 0] <= a * (1 + 1e-9)]
    lines = ["*HEADING", "forest-mechanics run 6: flat punch on a transversely isotropic forest block", "*NODE"]
    lines += [f"{i + 1}, {xi[0]:.12e}, {xi[1]:.12e}, 0.0" for i, xi in enumerate(x)]
    lines.append(f"*ELEMENT, TYPE={element}, ELSET=EALL")
    lines += [f"{e + 1}, " + ", ".join(str(n + 1) for n in c) for e, c in enumerate(conn)]
    lines += [_nset("BOTTOM", bottom), _nset("AXIS", axis), _nset("PUNCH", punch)]
    E_t, E_z, G = mat["E_t"], mat["E_z"], mat["G_zt"]
    nu_tt, nu_zt = mat.get("nu_tt", 0.0), mat.get("nu_zt", 0.0)
    # nu_ij = -eps_j / eps_i under stress in i (Abaqus/CalculiX). i = 2 (z) is the axis.
    nu12 = nu_zt * E_t / E_z  # r loaded, z contraction: nu_rz = nu_tz = nu_zt E_t / E_z
    nu13 = nu_tt              # r loaded, theta contraction
    nu23 = nu_zt              # z loaded, theta contraction
    G13 = E_t / (2 * (1 + nu_tt))
    lines += ["*MATERIAL, NAME=FOREST", "*ELASTIC, TYPE=ENGINEERING CONSTANTS",
              f"{E_t:.9e}, {E_z:.9e}, {E_t:.9e}, {nu12:.9e}, {nu13:.9e}, {nu23:.9e}, {G:.9e}, {G13:.9e},",
              f"{G:.9e}, 0.0",
              "*SOLID SECTION, ELSET=EALL, MATERIAL=FOREST",
              "*STEP", "*STATIC", "*BOUNDARY", "BOTTOM, 1, 2, 0.0", "AXIS, 1, 1, 0.0",
              f"PUNCH, 2, 2, {-delta:.12e}"]
    if bonded:
        lines.append("PUNCH, 1, 1, 0.0")
    lines += ["*NODE PRINT, NSET=PUNCH, TOTALS=ONLY", "RF", "*NODE PRINT, NSET=BOTTOM, TOTALS=ONLY", "RF",
              "*END STEP"]
    return "\n".join(lines) + "\n", {"n_nodes": len(x), "n_el": len(conn)}


def calibrate_axisym_force(workdir: Path) -> float:
    """Factor that turns CalculiX's axisymmetric total reaction into the force over 360 degrees.

    A cylinder of radius 1 mm and height 1 mm, E = 1 MPa, nu = 0, compressed by 1 um over its whole
    top: the exact force is E (delta / H) pi R^2.
    """
    r_lines = np.linspace(0, 1e-3, 5)
    z_lines = np.linspace(0, 1e-3, 5)
    mat = {"E_t": 1e6, "E_z": 1e6, "G_zt": 0.5e6}
    inp, _ = axisym_punch_inp(r_lines, z_lines, a=1e-3, delta=1e-6, mat=mat)
    dat = run(inp, workdir, "calib")
    F_ccx = -read_totals(dat)[0][1]
    F_exact = 1e6 * 1e-3 * np.pi * 1e-6
    return F_exact / F_ccx


def bilayer_bend_inp(L: float, L_in: float, t_f: float, h_c: float, patch: float, mat_c: dict,
                     E_s: float, nu_s: float, n_x: int, n_tf: int, n_hc: int, delta: float,
                     width: float = 5e-3, element: str = "CPS8", thermal: dict | None = None) -> tuple[str, dict]:
    """Four-point bending of a foil strip (thickness t_f) with a forest layer (height h_c) on top over
    a centered patch of length `patch`, plane stress (CPS8, thickness = strip width).

    Supports at x = +-L/2 on the foil bottom (pinned at one, roller at the other through symmetry is
    not used: the full span is meshed); the two loading noses at x = +-L_in/2 press the foil's top
    surface (outside the patch, which must satisfy patch <= L_in). The noses are modeled as prescribed
    vertical displacement delta on one node each (a line contact in plane stress). The forest layer is
    orthotropic: E_x (in plane, along the strip), E_z (along the tubes), G_xz.
    thermal: optional {"dT": ..., "alpha_s": ..., "alpha_c": ...} for a free cool-down (no noses).
    """
    xs = np.linspace(-L / 2, L / 2, n_x + 1)
    # snap node lines onto the patch edges and noses
    extra = [-patch / 2, patch / 2, -L_in / 2, L_in / 2]
    xs = np.unique(np.round(np.concatenate([xs, extra]), 12))
    zf = np.linspace(0, t_f, n_tf + 1)
    zc = np.linspace(t_f, t_f + h_c, n_hc + 1)[1:]
    z_lines = np.concatenate([zf, zc])
    x, conn, idx, rr, zz = M.q8_from_lines(xs, z_lines)
    n_ex = len(xs) - 1
    centers_x = 0.5 * (xs[:-1] + xs[1:])
    els_foil, els_forest = [], []
    for j in range(len(z_lines) - 1):
        for i in range(n_ex):
            e = j * n_ex + i
            if j < n_tf:
                els_foil.append(e)
            elif abs(centers_x[i]) < patch / 2:
                els_forest.append(e)
    used = np.unique(conn[els_foil + els_forest])
    keep_el = els_foil + els_forest
    tol = 1e-12
    bottom = np.where(np.abs(x[:, 1]) < tol)[0]
    top_f = np.where(np.abs(x[:, 1] - t_f) < tol)[0]
    sup_l = bottom[np.argmin(np.abs(x[bottom, 0] + L / 2))]
    sup_r = bottom[np.argmin(np.abs(x[bottom, 0] - L / 2))]
    nose_l = top_f[np.argmin(np.abs(x[top_f, 0] + L_in / 2))]
    nose_r = top_f[np.argmin(np.abs(x[top_f, 0] - L_in / 2))]
    mid_b = bottom[np.argmin(np.abs(x[bottom, 0]))]
    lines = ["*HEADING", "forest-mechanics run 6: four-point bend of a forest-coated foil strip", "*NODE"]
    lines += [f"{i + 1}, {x[i, 0]:.12e}, {x[i, 1]:.12e}, 0.0" for i in used]
    lines.append(f"*ELEMENT, TYPE={element}, ELSET=EALL")
    lines += [f"{e + 1}, " + ", ".join(str(n + 1) for n in conn[e]) for e in keep_el]
    lines += [_elset("FOIL", els_foil)]
    if els_forest:
        lines += [_elset("FOREST", els_forest)]
    lines += [_nset("SUPL", [sup_l]), _nset("SUPR", [sup_r]), _nset("NOSES", [nose_l, nose_r]),
              _nset("MIDB", [mid_b])]
    lines += ["*MATERIAL, NAME=STEEL", "*ELASTIC", f"{E_s:.9e}, {nu_s:.6f}"]
    if thermal:
        lines += ["*EXPANSION, ZERO=0.0", f"{thermal['alpha_s']:.9e}"]
    lines += ["*SOLID SECTION, ELSET=FOIL, MATERIAL=STEEL", f"{width:.9e}"]
    if els_forest:
        Ex, Ez, G = mat_c["E_x"], mat_c["E_z"], mat_c["G_xz"]
        nu_xz, nu_xy = mat_c.get("nu_xz", 0.0), mat_c.get("nu_xy", 0.0)
        lines += ["*MATERIAL, NAME=FOREST", "*ELASTIC, TYPE=ENGINEERING CONSTANTS",
                  f"{Ex:.9e}, {Ez:.9e}, {Ex:.9e}, {nu_xz:.9e}, {nu_xy:.9e}, {nu_xz * Ez / Ex:.9e}, {G:.9e}, {Ex / 2:.9e},",
                  f"{G:.9e}, 0.0"]
        if thermal:
            lines += ["*EXPANSION, ZERO=0.0", f"{thermal['alpha_c']:.9e}"]
        lines += ["*SOLID SECTION, ELSET=FOREST, MATERIAL=FOREST", f"{width:.9e}"]
    lines += ["*INITIAL CONDITIONS, TYPE=TEMPERATURE", "NALL, 0.0"] if thermal else []
    lines += ["*STEP", "*STATIC", "*BOUNDARY", "SUPL, 1, 2, 0.0", "SUPR, 2, 2, 0.0"]
    if thermal:
        lines += ["*TEMPERATURE", f"NALL, {thermal['dT']:.6f}"]
    else:
        lines += [f"NOSES, 2, 2, {-delta:.12e}"]
    lines += ["*NODE PRINT, NSET=NOSES, TOTALS=ONLY", "RF", "*NODE PRINT, NSET=MIDB", "U",
              "*NODE PRINT, NSET=SUPL", "U", "*END STEP"]
    inp = "\n".join(lines) + "\n"
    if thermal:
        inp = inp.replace("*INITIAL CONDITIONS", _nset("NALL", used) + "\n*INITIAL CONDITIONS", 1)
    return inp, {"n_nodes": int(len(used)), "n_el": len(keep_el), "x": x, "used": used}
