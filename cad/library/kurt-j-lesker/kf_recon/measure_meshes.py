"""Measure Lesker's KF/ISO viewer meshes (reconstruction 12, stage S2). Check-only: the meshes stay in /tmp.

Lesker's product pages serve each part's 3D viewer model at https://www.lesker.com/inline3d/<pn>.iv3d (FinalMesh
format, no sign-in). The decoder is a port of the viewer's public loader script and is **not committed** (it is
derived from Lesker's viewer code); pass its path with --decoder. It must provide world(path) -> (json, parts) with
parts = [(name, vertices (n, 3) in the file's units, faces (m, 3), material)].

What this script derives automatically (written to --out as JSON):
  * centering rings: lip ID/OD, lip length, web OD, web-OD O-ring groove, O-ring center diameter and cord
  * revolved flanges, tubes, the blank, the quick-connect and the ISO63 ring: radius and axial levels from vertex
    clusters (vertices lie on the true surface, so these are free of chord sag)
  * the bellows: crest count and pitch, crest and root radii, skin radii from the axial wall positions
  * the clamps: the ring's radial section at -90 deg (Douglas-Peucker simplified)
and it prints the plane sections that the clamp mechanisms and the claw were read from (--sections).
Units: mm. Two files are not in mm: MH-QF-B24 is in meters and QF25-100-C in inches (both checked against the
published flange OD and length).

    python measure_meshes.py --iv3d /tmp/lesker/iv3d --decoder /tmp/kfwork/iv3d.py --out /tmp/kf_measured.json
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
import trimesh

SCALE = {"mh-qf-b24": 1000.0, "qf25-100-c": 25.4}
_DEC = None
_DIR = None


def load(pn: str, per_body: bool = False):
    js, parts = _DEC.world(str(Path(_DIR) / f"{pn.lower()}.iv3d"))
    s = SCALE.get(pn.lower(), 1.0)
    ms = []
    for name, v, f, mtl in parts:
        m = trimesh.Trimesh(np.asarray(v) * s, f, process=True)
        m.metadata["name"] = name
        ms.append(m)
    return ms if per_body else trimesh.util.concatenate(ms)


def rz(m, axis):
    a = np.asarray(axis, float)
    a /= np.linalg.norm(a)
    z = m.vertices @ a
    r = np.linalg.norm(m.vertices - np.outer(z, a), axis=1)
    return r, z


def levels(vals, tol=0.003, min_count=8):
    v = np.sort(np.asarray(vals))
    if v.size == 0:
        return []
    out, cur = [], [v[0]]
    for x in v[1:]:
        if x - cur[-1] <= tol:
            cur.append(x)
        else:
            out.append((float(np.mean(cur)), len(cur)))
            cur = [x]
    out.append((float(np.mean(cur)), len(cur)))
    return [(round(a, 4), c) for a, c in out if c >= min_count]


def simplify(p, tol):
    pts = [p[0]]
    for q in p[1:]:
        if np.linalg.norm(q - pts[-1]) > 1e-4:
            pts.append(q)
    pts = np.array(pts)
    if len(pts) < 3:
        return pts

    def dp(a, b):
        if b <= a + 1:
            return [a, b]
        d = pts[b] - pts[a]
        L = np.linalg.norm(d)
        seg = pts[a + 1:b] - pts[a]
        dist = np.linalg.norm(seg, axis=1) if L < 1e-9 else np.abs(seg[:, 0] * d[1] - seg[:, 1] * d[0]) / L
        i = int(np.argmax(dist))
        if dist[i] > tol:
            k = a + 1 + i
            return dp(a, k)[:-1] + dp(k, b)
        return [a, b]
    return pts[dp(0, len(pts) - 1)]


def section(m, origin, normal, xi, yi, tol=0.01):
    s = m.section(plane_origin=origin, plane_normal=normal)
    if s is None:
        return []
    return [simplify(np.c_[e[:, xi], e[:, yi]], tol) for e in (ent.discrete(s.vertices) for ent in s.entities)
            if len(e) >= 3]


def radial(m, axis_i, ang_deg, tol=0.002):
    a = np.eye(3)[axis_i]
    others = [i for i in range(3) if i != axis_i]
    u = np.zeros(3)
    u[others[0]], u[others[1]] = np.cos(np.radians(ang_deg)), np.sin(np.radians(ang_deg))
    n = np.cross(a, u)
    s = m.section(plane_origin=(0, 0, 0), plane_normal=n)
    out = []
    for ent in s.entities:
        e = ent.discrete(s.vertices)
        r, z = e @ u, e @ a
        if np.all(r < 1e-6):
            continue
        out.append(simplify(np.c_[r, z], tol).round(3).tolist())
    return out


def ring(pn):
    ms = load(pn, per_body=True)
    metal = [m for m in ms if np.ptp(m.vertices[:, 1]) > 7][0]
    oring = [m for m in ms if np.ptp(m.vertices[:, 1]) < 7][0]
    r, y = rz(metal, (0, 1, 0))
    y = np.abs(y)
    lip_od = r[(y > 2.4) & (y < 3.7)].max()
    groove = r[(y < 0.3) & (r > lip_od + 0.6)]
    ro, yo = rz(oring, (0, 1, 0))
    sel = ro > ro.max() - np.ptp(yo) / 2
    A = np.c_[2 * ro[sel], 2 * yo[sel], np.ones(sel.sum())]
    cr, cy, c = np.linalg.lstsq(A, ro[sel] ** 2 + yo[sel] ** 2, rcond=None)[0]
    web = levels(y[(r > lip_od + 0.25) & (r < r.max() - 0.25)], tol=0.004, min_count=8)
    return dict(lip_id=2 * r.min(), lip_od=2 * lip_od, lip_length=2 * y.max(), web_od=2 * r.max(),
                web_half_thickness_levels=web[:4], groove_bottom_d=2 * groove.min() if len(groove) else None,
                oring_od=2 * ro.max(), oring_center_d=2 * cr, oring_cord=2 * float(np.sqrt(c + cr ** 2 + cy ** 2)))


def revolved(pn, body=None, axis=(0, 0, 1)):
    m = load(pn, per_body=True)[body] if body is not None else load(pn)
    r, z = rz(m, axis)
    return dict(r_levels=levels(r, min_count=20), axial_levels=levels(z, min_count=20))


def bellows():
    ms = load("MH-QF-B24", per_body=True)
    v = np.vstack([ms[2].vertices, ms[3].vertices])
    r, z = np.hypot(v[:, 0], v[:, 1]), v[:, 2]
    cz = np.sort(z[r > r.max() - 0.3])
    crests = np.array([g.mean() for g in np.split(cz, np.where(np.diff(cz) > 1.0)[0] + 1)])
    p = np.polyfit(np.arange(len(crests)), crests, 1)
    return dict(crests=len(crests), pitch=float(p[0]), first_crest_z=float(p[1]), crest_r=float(r.max()),
                root_r=float(r.min()), wall_axial_levels=levels(z[(r > 14.0) & (r < 16.8) & (z < 30)], tol=0.004),
                flange_r=levels(rz(ms[1], (0, 0, 1))[0]), flange_z=levels(rz(ms[1], (0, 0, 1))[1]))


def main():
    global _DEC, _DIR
    ap = argparse.ArgumentParser()
    ap.add_argument("--iv3d", required=True)
    ap.add_argument("--decoder", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sections", action="store_true", help="print the clamp and claw sections read by hand")
    a = ap.parse_args()
    spec = importlib.util.spec_from_file_location("iv3d", a.decoder)
    _DEC = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(_DEC)
    _DIR = a.iv3d
    out = {}
    for pn in ("QF16-075-SRV", "QF25-100-SRV", "QF40-150-SRV", "QF50-200-SRV"):
        out[pn] = ring(pn)
    out["QF63-SAVR"] = revolved("QF63-SAVR", axis=(1, 0, 0))
    out["QF40-150-SB"] = revolved("QF40-150-SB")
    for pn in ("QF25XQF16", "QF40XQF25", "QF50XQF40", "QF40XVC100"):
        out[pn] = {f"body{i}": revolved(pn, i) for i in range(len(load(pn, per_body=True)))}
    out["QF40-150-6X"] = {f"body{i}": revolved("QF40-150-6X", i) for i in range(2)}
    out["QF50-200-T"] = {"flange": revolved("QF50-200-T", 0, (0, 1, 0)), "tube": revolved("QF50-200-T", 3, (0, 1, 0))}
    out["MH-QF-B24"] = bellows()
    for pn, ax in (("QF16-075-C", 2), ("QF25-100-C", 1), ("QF40-150-C", 2), ("QF50-200-C", 2)):
        out[pn] = dict(radial_minus90=radial(load(pn), ax, -90), radial_plus90=radial(load(pn), ax, 90))
    Path(a.out).write_text(json.dumps(out, indent=1, default=float))
    print("wrote", a.out)
    if a.sections:
        plans = {"QF16-075-C": [((0, 0, 7.0), (0, 0, 1), 0, 1), ((0, 0, 0), (0, 0, 1), 0, 1), ((0, 7.0, 0), (0, 1, 0), 0, 2),
                                ((-27.0, 0, 0), (1, 0, 0), 1, 2), ((-36.0, 0, 0), (1, 0, 0), 1, 2)],
                 "QF40-150-C": [((0, 0, 8.0), (0, 0, 1), 0, 1), ((0, 0, 0), (0, 0, 1), 0, 1), ((0, 6.54, 0), (0, 1, 0), 0, 2),
                                ((40.62, 0, 0), (1, 0, 0), 1, 2), ((30.5, 0, 0), (1, 0, 0), 1, 2)],
                 "QF50-200-C": [((0, 0, 6.5), (0, 0, 1), 0, 1), ((0, 0, 8.0), (0, 0, 1), 0, 1), ((0, 0, 0), (0, 0, 1), 0, 1),
                                ((0, 8.5, 0), (0, 1, 0), 0, 2), ((-50.7, 0, 0), (1, 0, 0), 1, 2), ((-61.5, 0, 0), (1, 0, 0), 1, 2)],
                 "QF-SSC-ALM": [((0, 0, 0.0), (0, 0, 1), 0, 1), ((0, 0, 4.0), (0, 0, 1), 0, 1), ((0, 0, 7.5), (0, 0, 1), 0, 1)]}
        for pn, pl in plans.items():
            m = load(pn)
            for o, n, xi, yi in pl:
                for poly in section(m, o, n, xi, yi):
                    print(pn, o, n, " ".join(f"({x:.3f},{y:.3f})" for x, y in poly[:80]))


if __name__ == "__main__":
    main()
