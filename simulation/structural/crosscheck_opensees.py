#!/usr/bin/env python3
"""Independent cross-check of the in-house FE solver (fe/core.py) with OpenSees (OpenSeesPy), on the bench itself.

    /tmp/sv/bin/python simulation/structural/crosscheck_opensees.py        # writes out/crosscheck_opensees.{json,md}

Question: does a second, independently written solver give the same modes and static stiffness for the same
model? Run on a coarse mesh (h = 120 mm): OpenSees' band ARPACK is too slow at the converged 30 mm, and the
comparison is solver against solver on one mesh. It checks the solver (element formulations, assembly, constraints, eigen solution), not the model's
assumptions, which are the same in both by construction.

The model from bench_model.build() is translated item by item:
  - beams (Timoshenko, shear areas from the section) -> ElasticTimoshenkoBeam with a Linear transformation whose
    x-z plane holds the same local z axis (local y in the plane of the axis and vref, as in fe/core.py);
    consistent mass ('-cMass')
  - shells (MITC4 with a small drilling stiffness) -> ShellMITC4 with ElasticMembranePlateSection
  - 6-DOF springs (global or local axes R; grounded ones to a fixed copy of the node) -> zeroLength with elastic
    uniaxial materials and '-orient' R[0], R[1]
  - rigid links 'all' -> rigidLink('beam'); 'trans' (slave translations follow the master's rigid motion, slave
    rotations free) -> rigidLink('beam') to an auxiliary node, tied to the slave in translation by a penalty
    zeroLength (1e11 N/m; agent-proposed, 4 to 6 orders stiffer than the connections it ties)
  - point masses -> nodal mass with the diagonal of the inertia tensor. OpenSees nodal masses take no products of
    inertia, so the in-house run here also drops them (like-for-like); the full model keeps them.
  - fixed DOFs -> fix

Not translated: nothing else is in the model. Differences expected from formulation details: the shells' drilling
stiffness and rotary mass (fe/core.py lumps t^2/12 rotary inertia; ShellMITC4 has none), the beams' torsional
mass, and the penalty ties. Agreement within 2 % on the modes and the static stiffness is the pass mark
(agent-proposed); a larger difference on a mode is reported with the parts that move in it.
"""
from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("CNT_VENDOR_CAD", "off")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "fe"))
import core  # noqa: E402
from bench_model import build, BenchParams  # noqa: E402
import study  # noqa: E402

import openseespy.opensees as ops  # noqa: E402

N_MODES = 12
H_MM = 120.0          # mesh size for the cross-check: the comparison is solver against solver on the same mesh;
                      # OpenSees' band ARPACK took 98 s at h = 120 mm (1691 nodes) and did not finish in 25 min at 30 mm
PENALTY = 1e11
F_PUSH = 150.0          # N at the gate face along +Y (the hand-off push of study.py)


def diag_inertia(m):
    """Drop products of inertia from the point masses (OpenSees nodal mass is diagonal)."""
    m.masses = [(n, mm, np.diag(np.diag(I)), tag) for (n, mm, I, tag) in m.masses]
    m._cache = None


def inhouse(m, info):
    f, Phi, _ = m.modes(n=N_MODES)
    F = np.zeros(6 * m.nn)
    g = info["nodes"]["gate_face"]
    F[6 * g + 1] = F_PUSH
    U = m.solve_static(F)
    return f, U[6 * g + 1]


def to_opensees(m, info):
    ops.wipe()
    ops.model("basic", "-ndm", 3, "-ndf", 6)
    X = np.asarray(m.X)
    nn = m.nn
    for i in range(nn):
        ops.node(i + 1, *X[i])
    nxt = [nn + 1]

    def new_node(x):
        t = nxt[0]
        nxt[0] += 1
        ops.node(t, *x)
        return t

    slaves = {s for s, _, _ in m.links}
    for n, dl in m.fixed.items():
        if n in slaves:
            raise ValueError(f"node {n} is both fixed and a link slave")
        ops.fix(n + 1, *[1 if d in dl else 0 for d in range(6)])
    et = [1]

    def etag():
        t = et[0]
        et[0] += 1
        return t
    # beams
    tt = 1
    for (a, b, mat, sec, vref, _) in m.beams:
        L, R = core.beam_axes(X[a], X[b], vref)
        ops.geomTransf("Linear", tt, *R[2])
        if sec.Asy and sec.Asz:
            ops.element("ElasticTimoshenkoBeam", etag(), a + 1, b + 1, mat.E, mat.G, sec.A, sec.J, sec.Iy, sec.Iz,
                        sec.Asy, sec.Asz, tt, "-mass", mat.rho * sec.A, "-cMass")
        else:
            ops.element("elasticBeamColumn", etag(), a + 1, b + 1, sec.A, mat.E, mat.G, sec.J, sec.Iy, sec.Iz, tt,
                        "-mass", mat.rho * sec.A, "-cMass")
        tt += 1
    # shells
    stags = {}
    for (a, b, c, d, mat, t, _) in m.shells:
        key = (mat.E, mat.nu, t, mat.rho)
        if key not in stags:
            stags[key] = len(stags) + 1
            ops.section("ElasticMembranePlateSection", stags[key], mat.E, mat.nu, t, mat.rho)
        ops.element("ShellMITC4", etag(), a + 1, b + 1, c + 1, d + 1, stags[key])
    # springs
    mt = {}

    def umat(k):
        if k not in mt:
            mt[k] = 100000 + len(mt)
            ops.uniaxialMaterial("Elastic", mt[k], float(k))
        return mt[k]
    for (a, b, k6, R, _) in m.springs:
        dirs = [d for d in range(6) if k6[d] != 0.0]
        if not dirs:
            continue
        if b is None:
            j = new_node(X[a])
            ops.fix(j, 1, 1, 1, 1, 1, 1)
            ni, nj = j, a + 1
        else:
            ni, nj = a + 1, b + 1
        args = ["-mat", *[umat(k6[d]) for d in dirs], "-dir", *[d + 1 for d in dirs]]
        if R is not None:
            args += ["-orient", *R[0], *R[1]]
        ops.element("zeroLength", etag(), ni, nj, *args)
    # rigid links
    kp = umat(PENALTY)
    for (s, mst, dofs) in m.links:
        if dofs == "all":
            ops.rigidLink("beam", mst + 1, s + 1)
        else:
            aux = new_node(X[s])
            ops.rigidLink("beam", mst + 1, aux)
            ops.element("zeroLength", etag(), aux, s + 1, "-mat", kp, kp, kp, "-dir", 1, 2, 3)
    # point masses (summed per node; diagonal inertia)
    acc = {}
    for (n, mm, I, _) in m.masses:
        v = acc.setdefault(n, np.zeros(6))
        v[:3] += mm
        v[3:] += np.diag(I)
    for n, v in acc.items():
        ops.mass(n + 1, *v)


def opensees_run(m, info):
    to_opensees(m, info)
    ops.constraints("Transformation")
    ops.numberer("RCM")
    ops.system("BandGeneral")
    t0 = time.time()
    lam = ops.eigen("-genBandArpack", N_MODES)
    t_eig = time.time() - t0
    f = np.sqrt(np.maximum(lam, 0.0)) / (2 * np.pi)
    # static push at the gate face
    g = info["nodes"]["gate_face"]
    ops.timeSeries("Linear", 1)
    ops.pattern("Plain", 1, 1)
    ops.load(g + 1, 0.0, F_PUSH, 0.0, 0.0, 0.0, 0.0)
    ops.constraints("Transformation")
    ops.numberer("RCM")
    ops.system("UmfPack")
    ops.test("NormDispIncr", 1e-10, 10)
    ops.algorithm("Linear")
    ops.integrator("LoadControl", 1.0)
    ops.analysis("Static")
    ok = ops.analyze(1)
    uy = ops.nodeDisp(g + 1, 2) if ok == 0 else float("nan")
    return np.asarray(f), uy, t_eig


def mac_free(f1, f2):
    return [float(b / a - 1) for a, b in zip(f1, f2)]


def main():
    t0 = time.time()
    cases = [("as designed", {}), ("recommended", study.REC)]
    out = dict(script="crosscheck_opensees.py", h_mm=H_MM, n_modes=N_MODES, penalty_N_per_m=PENALTY, push_N=F_PUSH, cases=[])
    for name, kw in cases:
        m, info = build(BenchParams(h=H_MM, **kw))
        diag_inertia(m)
        f_ih, uy_ih = inhouse(m, info)
        f_os, uy_os, t_eig = opensees_run(m, info)
        d = mac_free(f_ih, f_os)
        row = dict(case=name, params=kw and {k: (list(v) if isinstance(v, tuple) else v) for k, v in kw.items()},
                   nodes=m.nn, beams=len(m.beams), shells=len(m.shells), springs=len(m.springs),
                   links=len(m.links), f_inhouse_hz=[round(float(x), 4) for x in f_ih],
                   f_opensees_hz=[round(float(x), 4) for x in f_os], rel_diff=[round(x, 5) for x in d],
                   max_abs_rel_diff=round(max(abs(x) for x in d), 5),
                   gate_push_uy_mm_inhouse=round(uy_ih * 1e3, 5), gate_push_uy_mm_opensees=round(uy_os * 1e3, 5),
                   gate_rel_diff=round(uy_os / uy_ih - 1, 5), opensees_eigen_s=round(t_eig, 1))
        out["cases"].append(row)
        print(name, "max |df/f| =", row["max_abs_rel_diff"], "gate", row["gate_push_uy_mm_inhouse"],
              row["gate_push_uy_mm_opensees"], flush=True)
    out["run_s"] = round(time.time() - t0, 1)
    try:
        commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=HERE, capture_output=True,
                                text=True).stdout.strip()
    except Exception:
        commit = ""
    import importlib.metadata as md
    out["versions"] = dict(python=platform.python_version(), numpy=np.__version__,
                           openseespy=md.version("openseespy"), scipy=md.version("scipy"))
    out["commit_at_run"] = commit
    passed = all(c["max_abs_rel_diff"] < 0.02 and abs(c["gate_rel_diff"]) < 0.02 for c in out["cases"])
    out["pass_2pct"] = passed
    (HERE / "out" / "crosscheck_opensees.json").write_text(json.dumps(out, indent=1))
    L = ["# Cross-check of the in-house solver with OpenSees (crosscheck_opensees.py)", "",
         f"Simulation; both solvers run the same model (h = {H_MM:.0f} mm, diagonal point-mass inertia in both). "
         "This checks the solver, not the model's assumptions.", "",
         f"Pass mark 2 % on every mode and on the gate push: **{'pass' if passed else 'fail'}**. "
         f"OpenSeesPy {out['versions']['openseespy']}, Python {out['versions']['python']}, run {out['run_s']} s.", ""]
    for c in out["cases"]:
        L += [f"## {c['case']}", "", f"{c['nodes']} nodes, {c['beams']} beams, {c['shells']} shells, "
              f"{c['springs']} springs, {c['links']} rigid links.", "",
              "| Mode | In-house (Hz) | OpenSees (Hz) | Difference |", "|---|---|---|---|"]
        for i, (a, b, r) in enumerate(zip(c["f_inhouse_hz"], c["f_opensees_hz"], c["rel_diff"])):
            L.append(f"| {i + 1} | {a:.3f} | {b:.3f} | {r * 100:+.2f} % |")
        L += ["", f"Gate face under {F_PUSH:.0f} N along Y: in-house {c['gate_push_uy_mm_inhouse']:.4f} mm, "
              f"OpenSees {c['gate_push_uy_mm_opensees']:.4f} mm ({c['gate_rel_diff'] * 100:+.2f} %).", ""]
    (HERE / "out" / "crosscheck_opensees.md").write_text("\n".join(L) + "\n")
    print(f"done in {out['run_s']} s, pass_2pct={passed}")


if __name__ == "__main__":
    main()
