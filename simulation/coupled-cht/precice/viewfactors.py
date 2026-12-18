# Copied from simulation/thermal-fea/fea/viewfactors.py (run 1 of the simulation wave, branch claude/simulation-wave,
# commit f041611) for the coupled model's CalculiX side. One addition (coupled-cht): --open, for a cavity with real
# openings (the gas inlet at the preheat tube's cut and the outlet at the tee's end). The rows are then scaled to each
# face's traced hit fraction instead of 1, keeping reciprocity, and CalculiX sends the rest (fenv) to the sink.
"""Monte Carlo view factors for a closed cavity of flat triangular faces, written as a CalculiX .vwf file.

Why: CalculiX 2.21 integrates view factors face by face: it projects each triangle's corners onto the hemisphere
base, fills the straight-edged triangle between them, and skips a triangle whose projected center is already
covered (calcview.f). On the cell's coarse mesh its view factors fell short of 1 by 11 % (area-weighted; median 3 %,
95th percentile 19 %; out/cell/coarse/vf_diag_ccx_open.json), mostly on the concave walls of the cross, nipples and
tee (12 to 16 %), though the cavity is watertight (every edge shared by two faces) and every traced ray hits a face.
CalculiX sends the shortfall to the sink; with walls of emissivity 0.25 that took 34 W of the heater's 129 W.
Scaling its rows to 1 (a negative sink temperature, postview.f) closes the balance to 1 % but breaks reciprocity.

Method: for each face, M rays start at stratified random points on the face with cosine-weighted directions (Nusselt
analog), and the first face each ray hits is counted (Embree through trimesh). F_ij = hits / M. Reciprocity and
closure are then enforced together: G = A F is symmetrized and scaled symmetrically (G' = D G D) until every row
sums to its face's area, so A_i F_ij = A_j F_ji and sum_j F_ij = 1 (energy is conserved in the radiosity solve).

The file is read by CalculiX with *VIEWFACTOR, READ, INPUT=<file>. Its layout (writeview.f): version (80 characters),
adview(ntr), auview(2 nzsrad) with the lower triangle by columns then the upper triangle by rows, fenv(ntr) = 1 - sum.
Faces must be in CalculiX's order of cavity loads: by element number, then by label.

    python fea/viewfactors.py --faces faces.npz --out cell.vwf --rays 2000 [--version-from other.vwf]
    python fea/viewfactors.py --validate          # V6: unit cube, analytic adjacent and opposite factors

Needs Python 3.12 with trimesh and embreex (README, "Versions").
"""
from __future__ import annotations

import argparse
import json
import struct
import time
from pathlib import Path

import numpy as np
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector


def mc_view_factors(verts: np.ndarray, faces: np.ndarray, normals_into_cavity: np.ndarray, rays: int,
                    seed: int = 1, batch: int = 400_000) -> tuple[np.ndarray, dict]:
    """verts (K,3), faces (N,3) vertex indices, normals (N,3) unit vectors pointing into the cavity.
    Returns hit fractions F (N,N) (rows not yet normalized) and statistics."""
    rng = np.random.default_rng(seed)
    mesh = trimesh.Trimesh(vertices=verts, faces=faces, process=False)
    ray = RayMeshIntersector(mesh)
    N = len(faces)
    p0, p1, p2 = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
    u = p1 - p0
    u /= np.linalg.norm(u, axis=1)[:, None]
    n = normals_into_cavity
    v = np.cross(n, u)
    scale = np.sqrt(np.linalg.norm(np.cross(p1 - p0, p2 - p0), axis=1).mean())
    eps = 2e-4 * scale         # about 1 um for the cell (mm); Embree works in float32
    counts = np.zeros((N, N), dtype=np.float32)
    miss = self_hit = 0
    per = max(1, batch // rays)
    # stratified samples on the unit square for points and directions
    k = int(np.ceil(np.sqrt(rays)))
    for s in range(0, N, per):
        idx = np.arange(s, min(N, s + per))
        src = np.repeat(idx, rays)
        g = rng.permutation(np.tile(np.arange(k * k)[:rays], len(idx)).reshape(len(idx), rays), axis=1).ravel()
        a = ((g // k) + rng.random(g.size)) / k
        b = ((g % k) + rng.random(g.size)) / k
        sw = a + b > 1
        a[sw], b[sw] = 1 - a[sw], 1 - b[sw]
        org = p0[src] + a[:, None] * (p1 - p0)[src] + b[:, None] * (p2 - p0)[src]
        r1 = rng.random(src.size)
        r2 = rng.random(src.size)
        st, ph = np.sqrt(r1), 2 * np.pi * r2
        d = (st * np.cos(ph))[:, None] * u[src] + (st * np.sin(ph))[:, None] * v[src] + np.sqrt(1 - r1)[:, None] * n[src]
        hit = np.full(src.size, -1)
        todo = np.arange(src.size)
        for off in (eps, 10 * eps, 100 * eps):     # rays that hit their own face (float32 in Embree) start further off
            hit[todo] = ray.intersects_first(ray_origins=org[todo] + off * n[src[todo]], ray_directions=d[todo])
            todo = todo[hit[todo] == src[todo]]
            if todo.size == 0:
                break
        bad = hit < 0
        miss += int(bad.sum())
        sh = hit == src
        self_hit += int(sh.sum())
        ok = ~bad & ~sh
        np.add.at(counts, (src[ok], hit[ok]), 1.0)
    stats = dict(faces=N, rays_per_face=rays, missed_rays=miss, self_hits=self_hit,
                 missed_fraction=miss / (N * rays))
    return counts / rays, stats


def enforce_reciprocity_closure(F: np.ndarray, area: np.ndarray, iters=500, tol=1e-10,
                                target=None) -> tuple[np.ndarray, dict]:
    """Symmetrize G = A F and scale it symmetrically so that each row sums to the face area.

    The two estimates of G_ij (from face i's rays, A_i F_ij, and from face j's, A_j F_ji) are combined with weights
    inverse to their variance. With the same number of rays per face, var(A_i F_ij) is about A_i G_ij / M, so the
    weights are 1/A_i and 1/A_j: G_ij = (F_ij + F_ji) A_i A_j / (A_i + A_j). The smaller face, which sends more
    rays per unit of exchange, counts for more."""
    F = F.astype(np.float64)
    goal = area if target is None else area * np.clip(target, 1e-6, 1.0)
    G = F + F.T
    G *= area[:, None]
    G *= area[None, :]
    G /= area[:, None] + area[None, :]
    del F
    d = np.ones(len(area))
    for it in range(iters):
        rs = d * (G @ d)
        err = np.max(np.abs(rs / goal - 1.0))
        if err < tol:
            break
        d *= np.sqrt(goal / rs)
    G *= d[:, None]
    G *= d[None, :]
    Fs = G / area[:, None]
    return Fs, dict(scaling_iterations=it, closure_error=float(np.max(np.abs(Fs.sum(1) - goal / area))),
                    scale_min=float(d.min()), scale_max=float(d.max()))


def write_vwf(path: Path, F: np.ndarray, version: bytes):
    N = F.shape[0]
    assert len(version) == 80
    def rec(fh, payload_len, writer):
        fh.write(struct.pack("<i", payload_len))
        writer(fh)
        fh.write(struct.pack("<i", payload_len))
    nbytes_au = 8 * N * (N - 1)
    assert nbytes_au < 2 ** 31 - 1, "record too long for a single Fortran record"
    with open(path, "wb") as fh:
        rec(fh, 80, lambda f: f.write(version))
        rec(fh, 8 * N, lambda f: f.write(np.ascontiguousarray(np.diag(F), dtype="<f8").tobytes()))
        def au(f):
            Ft = np.ascontiguousarray(F.T)
            for c in range(N - 1):                     # lower triangle, by columns: F(r, c), r > c
                f.write(np.ascontiguousarray(Ft[c, c + 1:], dtype="<f8").tobytes())
            del Ft
            for c in range(N - 1):                     # upper triangle, by rows: F(c, r), r > c
                f.write(np.ascontiguousarray(F[c, c + 1:], dtype="<f8").tobytes())
        rec(fh, nbytes_au, au)
        rec(fh, 8 * N, lambda f: f.write(np.ascontiguousarray(1.0 - F.sum(1), dtype="<f8").tobytes()))


def ccx_version_record(template: Path | None, version: str = "2.21") -> bytes:
    if template and template.exists():
        with open(template, "rb") as fh:
            (n,) = struct.unpack("<i", fh.read(4))
            return fh.read(n)
    return f"Version {version}".encode().ljust(80)


def cube(nd=8):
    """Unit cube surface, each face split into 2 nd^2 triangles, normals into the cube; group id per triangle."""
    verts, faces, groups, normals = [], [], [], []
    def add_face(origin, e1, e2, normal, gid):
        base = len(verts)
        for i in range(nd + 1):
            for j in range(nd + 1):
                verts.append(origin + e1 * i / nd + e2 * j / nd)
        for i in range(nd):
            for j in range(nd):
                a = base + i * (nd + 1) + j
                b, c, dd = a + (nd + 1), a + 1, a + nd + 2
                for tri in ((a, b, dd), (a, dd, c)):
                    faces.append(tri)
                    groups.append(gid)
                    normals.append(normal)
    I = np.eye(3)
    for ax in range(3):
        e1, e2 = I[(ax + 1) % 3], I[(ax + 2) % 3]
        add_face(np.zeros(3), e1, e2, I[ax], 2 * ax)              # face at 0, normal +ax (into the cube)
        add_face(I[ax], e1, e2, -I[ax], 2 * ax + 1)               # face at 1, normal -ax
    return np.array(verts), np.array(faces), np.array(groups), np.array(normals, dtype=float)


def validate(out: Path | None):
    """V6: view factors inside a unit cube. Exact values (Howell's catalog, C-11 and C-14):
    opposite faces 0.1998244, adjacent faces 0.2000438 (four adjacent + one opposite = 1)."""
    res = {}
    for nd, rays in ((4, 2000), (8, 2000), (8, 8000)):
        verts, faces, groups, nrm = cube(nd)
        t0 = time.time()
        F, st = mc_view_factors(verts, faces, nrm, rays)
        area = 0.5 * np.linalg.norm(np.cross(verts[faces[:, 1]] - verts[faces[:, 0]], verts[faces[:, 2]] - verts[faces[:, 0]]), axis=1)
        Fs, st2 = enforce_reciprocity_closure(F, area)
        opp, adj = [], []
        for gi in range(6):
            rows = groups == gi
            for gj in range(6):
                if gi == gj:
                    continue
                Fg = (area[rows, None] * Fs[np.ix_(rows, groups == gj)]).sum() / area[rows].sum()
                (opp if gj // 2 == gi // 2 else adj).append(Fg)
        res[f"nd{nd}_rays{rays}"] = dict(triangles=len(faces), seconds=round(time.time() - t0, 1),
                                         opposite_mean=float(np.mean(opp)), opposite_exact=0.1998244,
                                         adjacent_mean=float(np.mean(adj)), adjacent_exact=0.2000438,
                                         worst_rel_error=float(max(max(abs(x / 0.1998244 - 1) for x in opp),
                                                                   max(abs(x / 0.2000438 - 1) for x in adj))),
                                         **st, **st2)
        print(json.dumps(res[f"nd{nd}_rays{rays}"]), flush=True)
    res["pass"] = bool(all(r["worst_rel_error"] < 0.02 and r["missed_fraction"] < 1e-4 for r in res.values()
                           if isinstance(r, dict)))
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(res, indent=1) + "\n")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--faces")
    ap.add_argument("--out")
    ap.add_argument("--rays", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--version-from")
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--json")
    ap.add_argument("--ccx-version", default="2.21", help="2.20 for ccx_preCICE (coupled-cht)")
    ap.add_argument("--open", action="store_true", help="keep each face's traced miss fraction as its opening")
    a = ap.parse_args()
    if a.validate:
        validate(Path(a.json) if a.json else None)
        return
    z = np.load(a.faces)
    verts, faces, normals, area = z["verts"], z["faces"], z["normals"], z["area"]
    t0 = time.time()
    F, st = mc_view_factors(verts, faces, normals, a.rays, seed=a.seed)
    st["trace_s"] = round(time.time() - t0, 1)
    raw_sum = F.sum(1)
    Fs, st2 = enforce_reciprocity_closure(F, area, target=raw_sum if a.open else None)
    del F
    st.update(st2)
    if a.open:
        st["open_area_fraction"] = float(np.sum(area * (1 - Fs.sum(1))) / area.sum())
    st["raw_row_sum_min"] = float(raw_sum.min())
    write_vwf(Path(a.out), Fs, ccx_version_record(Path(a.version_from) if a.version_from else None, a.ccx_version))
    st["total_s"] = round(time.time() - t0, 1)
    print(json.dumps(st))
    if a.json:
        Path(a.json).write_text(json.dumps(st, indent=1) + "\n")


if __name__ == "__main__":
    main()
