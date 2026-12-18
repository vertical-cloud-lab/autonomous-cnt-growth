#!/usr/bin/env python3
"""Vibration response of the growth bench (Run 4): floor vibration and the scroll pump.

    /tmp/sv/bin/python simulation/structural/vib.py          # writes out/vib.json, out/vib.md (about 2 min)

Questions: does the in-situ camera see image motion that matters for REQ-401 (2 um, 1 sigma) and REQ-405
(0.5 um over the first 5 um)? Does the top port, where a hang-down balance (REQ-404) or a probe would hang, shake
enough to matter? Does the pump (Agilent IDP-3, 3200 rpm = 53.3 Hz at 60 Hz mains) excite the bench?

Floor vibration (base excitation). The floor spectra are the one-third-octave band RMS velocities of
literature/findings_A.md, section 2.2 (A: VC-A upper floor envelope; B: VC-B; C: VC-D slab on grade; D: NIST-A;
E: ISO operating theater, a poor upper floor). Each band's velocity v_b becomes a flat acceleration PSD
(2 pi f_c v_b)^2 / (0.2316 f_c) across the band, applied in X, Y and Z separately (the criteria are per axis).
Response: modal superposition of the bench's modes below 250 Hz with the mode-acceleration (static) correction for
the modes above, damping ratio zeta in every mode (2 % nominal; 0.5 and 5 % bounds, findings_A section 4.3).
The relative motion of two points cancels the floor's own rigid motion.

Image motion: the camera's aim point (a point of the object plane on the optical axis, carried rigidly by the camera
train, placed at the substrate) minus the substrate. Z is the height direction, X the other image axis, Y is
along the optical axis (focus; the telecentric lens's depth of field takes it).

Pump forcing. The IDP-3 manual gives inlet vibration of 1.5 mm/s or less (ISO 10816-1; RMS). Taken as the
free-body vibration of the 9.5 kg pump at 53.3 Hz, it is a rotating force of m w^2 x = 4.8 N RMS (6.7 N amplitude),
applied at the pump's center of mass along X, Y and Z in turn (a conservative bound; the true orbit direction is
not published), and the same at 2x (106.7 Hz) for the harmonics. Solved directly (complex stiffness K (1 + 2 i
zeta) - w^2 M, no modal truncation).
"""
from __future__ import annotations

import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "fe"))
from bench_model import build, BenchParams, MM  # noqa: E402

FC = [1, 1.25, 1.6, 2, 2.5, 3.15, 4, 5, 6.3, 8, 10, 12.5, 16, 20, 25, 31.5, 40, 50, 63, 80, 100]
FLOORS = {   # one-third-octave band RMS velocity (um/s), findings_A.md section 2.2 table
    "A: upper floor, VC-A envelope": [405.8, 324.6, 253.6, 202.9, 162.3, 128.8, 101.5, 81.2, 64.4] + [50.0] * 12,
    "B: upper floor, VC-B ambient": [202.9, 162.3, 126.8, 101.5, 81.2, 64.4, 50.7, 40.6, 32.2] + [25.0] * 12,
    "C: slab on grade, VC-D": [6.25] * 21,
    "D: slab on grade, NIST-A": [0.157, 0.196, 0.251, 0.314, 0.393, 0.495, 0.628, 0.785, 0.990, 1.257, 1.571, 1.963,
                                 2.513, 3.142, 3.100, 3.100, 3.100, 3.100, 3.100, 3.100, 3.100],
    "E: poor upper floor, ISO operating theater": [1592, 1139, 786, 563, 403, 285, 199, 159, 126] + [99.0] * 12,
}
D1 = ("diag_back_right", "diag_front_left", "diag_end_left", "diag_end_right")
ISO_K = 9.5 * (2 * np.pi * 10.0) ** 2 / 4
REC = dict(brace=D1 + ("gas_knee",), base="anchored", stand_rail="30x60", k_pump_foot=ISO_K, camera_post="pedestal")
CONFIGS = {
    "as designed": dict(),
    "braced and anchored bench, TR6 post as designed": dict(brace=D1 + ("gas_knee",), base="anchored", stand_rail="30x60"),
    "recommended: braced and anchored bench, pump isolation, pedestal post": REC,
    "as designed bench, pedestal post carried by the cell": dict(camera_post="pedestal", camera_mount="cell"),
    "recommended, with the pedestal post carried by the cell": dict(REC, camera_mount="cell"),
}
POINTS = ("substrate", "cam_aim", "top_port", "lens_front", "gate_face")
F_PUMP = 53.33
F0_PUMP = 9.5 * (2 * np.pi * F_PUMP) ** 2 * (1.5e-3 / (2 * np.pi * F_PUMP)) * np.sqrt(2)   # amplitude (N)


def band_psd(fc, v_um):
    """Acceleration PSD ((m/s2)^2/Hz) on a fine grid from one-third-octave band velocities."""
    f = np.geomspace(0.9, 112.0, 3000)
    S = np.zeros_like(f)
    for c, v in zip(fc, v_um):
        lo, hi = c * 2 ** (-1 / 6), c * 2 ** (1 / 6)
        a_rms = 2 * np.pi * c * v * 1e-6
        S[(f >= lo) & (f < hi)] = a_rms ** 2 / (hi - lo)
    return f, S


def dof(info, name, d):
    return 6 * info["nodes"][name] + d


def modal_setup(m, n_modes=60):
    c = m.system()
    K, M, T, Kr = c["K"], c["M"], c["T"], c["Kr"]
    Mr = (T.T @ M @ T).tocsc()
    w2, V = spla.eigsh(Kr, k=n_modes, M=Mr, sigma=-1.0, which="LM")
    o = np.argsort(w2)
    w2, V = w2[o], V[:, o]
    if c["lu"] is None:
        c["lu"] = spla.splu(Kr)
    return dict(K=K, M=M, T=T, Kr=Kr, Mr=Mr, w2=w2, V=V, lu=c["lu"])


def base_response(m, info, S, axis, zeta, f, Sa, pts):
    """RMS (m) of absolute and relative responses to floor acceleration PSD Sa along `axis` (0, 1, 2)."""
    T, Mr, V, w2, lu = S["T"], S["Mr"], S["V"], S["w2"], S["lu"]
    r = np.zeros(6 * m.nn)
    r[axis::6] = 1.0
    # rigid-body influence: translation of every node; rotational DOFs zero. Reduced: r_q with T r_q = r for the
    # independent DOFs (all slaves follow a translation exactly)
    Mfull = S["M"]
    Fr = T.T @ (Mfull @ r)                      # = Mr r_q
    gam = V.T @ Fr                              # modal participation (V mass-normalized)
    ustat = T @ lu.solve(Fr)                    # K^-1 M r  (per unit ground acceleration, sign below)
    w = 2 * np.pi * f
    # each point set: list of (dof, coef); the response is sum coef * u[dof]. Rows of T for the needed DOFs:
    need = sorted({d for sel in pts.values() for d, _ in sel})
    Tn = T[need, :]
    Phi_n = Tn @ V                              # (n_need, n_modes)
    us_n = ustat[need]
    idx = {d: i for i, d in enumerate(need)}
    H = 1.0 / (w2[None, :] - w[:, None] ** 2 + 2j * zeta * np.sqrt(w2)[None, :] * w[:, None])   # (nf, nm)
    corr = H - 1.0 / w2[None, :]
    res = {}
    for name, sel in pts.items():
        phi = sum(cf * Phi_n[idx[d]] for d, cf in sel)
        us = sum(cf * us_n[idx[d]] for d, cf in sel)
        # relative displacement per unit ground acceleration: -(sum phi gam (H - 1/w2) + us)
        Hu = -((corr * (phi * gam)[None, :]).sum(axis=1) + us)
        res[name] = Hu
    rms = {}
    for name, Hu in res.items():
        absolute = name.startswith("acc:")
        if absolute:
            # absolute acceleration = relative acceleration + ground: -w^2 Hu + 1 (unit ground acceleration)
            Ha = -w ** 2 * Hu + (1.0 if name.endswith(f"_{'xyz'[axis]}") else 0.0)
            rms[name] = float(np.sqrt(np.trapezoid(np.abs(Ha) ** 2 * Sa, f)))
        else:
            rms[name] = float(np.sqrt(np.trapezoid(np.abs(Hu) ** 2 * Sa, f)))
    return rms, res


def pump_response(m, info, S, zeta, freq, F0, pts):
    """Steady-state amplitudes (m, or m/s2 for acc:) at the points for a harmonic force F0 at the pump's center
    of mass along X, Y, Z (each separately); direct complex solve."""
    if "pump_com" not in info["nodes"]:
        return None
    K, M, T = S["K"], S["M"], S["T"]
    w = 2 * np.pi * freq
    A = (T.T @ (K * (1 + 2j * zeta) - w ** 2 * M) @ T).tocsc()
    lu = spla.splu(A)
    out = {}
    for ax in range(3):
        F = np.zeros(6 * m.nn, dtype=complex)
        F[6 * info["nodes"]["pump_com"] + ax] = F0
        u = T @ lu.solve(T.T @ F)
        r = {}
        for name, sel in pts.items():
            v = sum(cf * u[d] for d, cf in sel)
            r[name] = float(abs(v) * (w ** 2 if name.startswith("acc:") else 1.0))
        out["xyz"[ax]] = r
    return out


def point_set(info):
    P = {}
    for a, ax in enumerate("xyz"):
        P[f"image_{ax}"] = [(dof(info, "cam_aim", a), 1.0), (dof(info, "substrate", a), -1.0)]
        P[f"substrate_{ax}"] = [(dof(info, "substrate", a), 1.0)]
        P[f"acc:top_port_{ax}"] = [(dof(info, "top_port", a), 1.0)]
        P[f"acc:substrate_{ax}"] = [(dof(info, "substrate", a), 1.0)]
    return P


def run_config(name, kw, zetas=(0.02, 0.005, 0.05)):
    t0 = time.time()
    p = BenchParams(h=30.0, **kw)
    m, info = build(p)
    S = modal_setup(m, n_modes=80)
    fmax = float(np.sqrt(S["w2"][-1]) / (2 * np.pi))
    pts = point_set(info)
    out = dict(config=name, overrides={k: (list(v) if isinstance(v, tuple) else v) for k, v in kw.items()},
               modes_used=int(len(S["w2"])), f_max_mode_hz=fmax, floor={}, pump={})
    for zeta in zetas:
        for fl, v in FLOORS.items():
            f, Sa = band_psd(FC, v)
            per_axis = {}
            for ax in range(3):
                rms, _ = base_response(m, info, S, ax, zeta, f, Sa, pts)
                per_axis["xyz"[ax]] = rms
            out["floor"][f"{fl} | zeta {zeta}"] = per_axis
        for k, fr in (("1x", F_PUMP), ("2x", 2 * F_PUMP)):
            out["pump"][f"{k} {fr:.1f} Hz | zeta {zeta}"] = pump_response(m, info, S, zeta, fr, F0_PUMP, pts)
    out["run_s"] = round(time.time() - t0, 1)
    return out


def main():
    t0 = time.time()
    res = [run_config(n, kw) for n, kw in CONFIGS.items()]
    o = HERE / "out"
    (o / "vib.json").write_text(json.dumps(dict(configs=res, F0_pump_N=F0_PUMP, f_pump_hz=F_PUMP, fc=FC, floors=FLOORS,
                                                 run_s=round(time.time() - t0, 1)), indent=1))
    L = ["# Vibration response of the growth bench (vib.py)", "",
         "Simulation, not measured. Image motion = the camera's aim point minus the substrate (object space): Z is the "
         "forest-height direction, X the other image axis. RMS over 1 to 100 Hz for floor vibration (each floor spectrum "
         "applied along X, Y and Z separately; the table gives the worst axis and the root-sum-square of the three). "
         f"Pump: amplitude at 53.3 Hz (1x) and 106.7 Hz (2x) for a {F0_PUMP:.1f} N force (amplitude) at the pump's "
         "center of mass along X, Y or Z (worst axis). Damping 2 % unless stated.", ""]
    for r in res:
        L += [f"## {r['config']}", "", f"Modes used: {r['modes_used']} (to {r['f_max_mode_hz']:.0f} Hz) plus the static correction.", "",
              "| Floor | Damping | Image Z RMS (um) | Image X RMS (um) | Top port vertical accel. RMS (mm/s2) | Substrate Z RMS (um) |",
              "|---|---|---|---|---|---|"]
        for key, per in r["floor"].items():
            fl, z = key.split(" | ")
            def comb(q):
                vals = [per[a][q] for a in "xyz"]
                return max(vals), float(np.sqrt(sum(v * v for v in vals)))
            iz, izs = comb("image_z")
            ix, ixs = comb("image_x")
            az, azs = comb("acc:top_port_z")
            sz, szs = comb("substrate_z")
            L.append(f"| {fl} | {z.split()[1]} | {iz * 1e6:.3f} ({izs * 1e6:.3f}) | {ix * 1e6:.3f} ({ixs * 1e6:.3f}) | "
                     f"{az * 1e3:.2f} ({azs * 1e3:.2f}) | {sz * 1e6:.3f} ({szs * 1e6:.3f}) |")
        L += ["", "Pump forcing (amplitudes; worst of the three force directions):", "",
              "| Harmonic | Damping | Image Z (um) | Image X (um) | Top port vertical accel. (mm/s2) | Substrate (um), max axis |",
              "|---|---|---|---|---|---|"]
        for key, pr in r["pump"].items():
            if pr is None:
                L.append(f"| {key} | - | pump off the bench | | | |")
                continue
            h, z = key.split(" | ")
            mx = lambda q: max(pr[a][q] for a in "xyz")
            L.append(f"| {h} | {z.split()[1]} | {mx('image_z') * 1e6:.3f} | {mx('image_x') * 1e6:.3f} | "
                     f"{mx('acc:top_port_z') * 1e3:.2f} | {max(mx('substrate_x'), mx('substrate_y'), mx('substrate_z')) * 1e6:.3f} |")
        L.append("")
    L.append(f"Run time {time.time() - t0:.0f} s.")
    (o / "vib.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
