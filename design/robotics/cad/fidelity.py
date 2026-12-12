#!/usr/bin/env python3
"""Fidelity check for the robotics cell's library parts: reconstruction against the maker's own geometry.

    /tmp/cadvenv/bin/python design/robotics/cad/fidelity.py [--out design/robotics/out/fidelity.md]

For every part whose maker publishes geometry (cached in cad/vendor-cache/ by the part's build.py), the
reconstruction that is committed (build.py's drawing) and the maker's file are compared in the same part frame:
bounding box per axis, volume where both are closed solids, and the surface deviation (points sampled on each
surface, distance to the nearest of 300,000 points sampled on the other; mean and 95th percentile, both ways).
Parts with no public geometry are listed with their key dimensions against the maker's drawing or data sheet,
from their part.yaml. Units mm. The check fails (exit 1) if a bounding-box axis differs by 2 % or more.
"""
from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location("robotics_cadlib", HERE / "cadlib.py")
cl = importlib.util.module_from_spec(spec)
sys.modules["robotics_cadlib"] = cl
spec.loader.exec_module(cl)
LIMIT_PCT = 2.0


def deviation(a, b, n=20000, dense=300000, seed=1):
    """Sampled surface deviation a -> b and b -> a: (mean, p95) each, mm."""
    import trimesh
    from scipy.spatial import cKDTree

    pa, _ = trimesh.sample.sample_surface(a, n, seed=seed)
    pb, _ = trimesh.sample.sample_surface(b, n, seed=seed + 1)
    da, _ = trimesh.sample.sample_surface(a, dense, seed=seed + 2)
    db, _ = trimesh.sample.sample_surface(b, dense, seed=seed + 3)
    ab = cKDTree(db).query(pa)[0]
    ba = cKDTree(da).query(pb)[0]
    return (float(ab.mean()), float(np.percentile(ab, 95))), (float(ba.mean()), float(np.percentile(ba, 95)))


def compare(name, recon, vendor, note="", vol=None):
    ra, va = recon.extents, vendor.extents
    pct = [abs(r - v) / v * 100.0 if v > 1e-9 else 0.0 for r, v in zip(ra, va)]
    if vol is None and recon.is_watertight and vendor.is_watertight:
        vol = (abs(recon.volume) / 1e3, abs(vendor.volume) / 1e3)
    (m1, p1), (m2, p2) = deviation(recon, vendor)
    diag = float(np.linalg.norm(va))
    return dict(name=name, recon=ra, vendor=va, pct=pct, vol=vol, dev=(m1, p1, m2, p2), diag=diag, note=note,
                ok=max(pct) < LIMIT_PCT)


def pairs():
    out = []
    # Robotiq: drawing reconstruction vs Robotiq's STEP, both in the part frame (part.yaml to_part_frame)
    for rel, kw, note in (("robotiq/grp-es-cpl-077", {}, "Robotiq STEP is hollow under the seat (pockets); "
                           "the reconstruction is solid there, so its volume is higher"),
                          ("robotiq/hnd-grp", {}, "racks at Robotiq's STEP position (22.01 mm stroke); Robotiq's STEP "
                           "is without fingertips; its four M5 screw tips (4.9 below the base) are cut off for the "
                           "bounding box and deviation, not for the volume")):
        m = cl.load(rel)
        dw = m.drawing(**kw)
        try:
            vw = m.build("vendor")[0]
        except FileNotFoundError:
            print(f"{rel}: vendor STEP not cached, skipped", file=sys.stderr)
            continue
        vol = (dw.val().Volume() / 1e3, vw.val().Volume() / 1e3)
        d, v = cl.to_trimesh(dw, 0.1), cl.to_trimesh(vw, 0.1)
        if rel.endswith("hnd-grp"):  # the M5 screw tips stand 4.9 below the base in Robotiq's STEP
            v = v.slice_plane((0, 0, -0.05), (0, 0, 1))
            d = d.slice_plane((0, 0, -0.05), (0, 0, 1))
        out.append(compare(rel, d, v, note, vol))
    m = cl.load("intel-realsense/82635dsd405")
    v = m.vendor_mesh()
    if v is not None:
        out.append(compare("intel-realsense/82635dsd405", cl.to_trimesh(m.build(), 0.05), v, "Intel's realsense-ros mesh"))
    m = cl.load("mobile-industrial-robots/mir250")
    v = m.vendor_mesh("visual")
    if v is not None:
        out.append(compare("mobile-industrial-robots/mir250", cl.to_trimesh(m.build(), 0.5), v,
                           "DFKI's mir_robot mesh plus wheels at the URDF positions; the reconstruction is the "
                           "collision envelope (banded body, solid wheels)"))
    m = cl.load("universal-robots/ur12e-1300")
    w3 = m.link_mesh("wrist3", "visual")
    if w3 is not None:
        f = cl.to_trimesh(m.build("flange"), 0.05).slice_plane((0, 0, -48.0), (0, 0, 1))
        w3 = w3.slice_plane((0, 0, -48.0), (0, 0, 1))
        out.append(compare("universal-robots/ur12e-1300 (tool flange and wrist 3)", f, w3,
                           "UR's wrist3.dae (UR10e mesh = UR12e) in tool0, the mesh has the older male M8 connector; "
                           "both cut at 48 mm behind the flange face, because UR's mesh is open where wrist 3 meets "
                           "wrist 2 and the reconstruction is closed there"))
    b = m.link_mesh("base", "visual")
    if b is not None:
        out.append(compare("universal-robots/ur12e-1300 (base)", cl.to_trimesh(m.build("base"), 0.1), b,
                           "UR's base.dae; reconstruction is the mounting interface (profile, seat, holes, pin and slot); "
                           "the mesh includes the cable exit"))
    return out


def key_dims():
    """Key dimensions recorded in part.yaml for the parts with no public geometry (or as a cross-check)."""
    import yaml

    rows = []
    for rel in ("enabled-robotics/102450", "mobile-industrial-robots/mir-charge-48v", "universal-robots/ur12e-1300",
                "mobile-industrial-robots/mir250", "intel-realsense/82635dsd405", "robotiq/hnd-grp",
                "robotiq/grp-es-cpl-077"):
        y = yaml.safe_load((cl.LIB / rel / "part.yaml").read_text())
        for k in y.get("key_dimensions") or []:
            model = k.get("model", k.get("drawing"))
            ref = k.get("reference", k.get("vendor"))
            rows.append((rel, k.get("name"), model, ref, k.get("difference", "")))
        fid = y.get("fidelity") or []
        if isinstance(fid, dict):          # issue 48: the old rows sit under fidelity.checks, beside dimension_checks
            fid = fid.get("checks") or []
        for k in fid:
            if isinstance(k, dict):
                rows.append((rel, k.get("feature"), k.get("model"), k.get("reference"), ""))
    return rows


def fmt(v):
    if isinstance(v, (list, tuple, np.ndarray)):
        return " x ".join(f"{float(x):.1f}" for x in v)
    return str(v)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "design/robotics/out/fidelity.md"))
    a = ap.parse_args()
    c = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, cwd=HERE).stdout.strip()
    res = pairs()
    L = ["# Robotics cell: fidelity of the library parts", "",
         f"Generated by `design/robotics/cad/fidelity.py` at {c} (run it again after changing a build.py). Units mm. "
         "Reconstruction = the geometry committed in the part's build.py; reference = the maker's own CAD or mesh "
         "(fetched to the gitignored `cad/vendor-cache/`, never committed). Pass = every bounding-box axis within "
         f"{LIMIT_PCT:.0f} %.", "",
         "## Reconstruction against the maker's geometry", "",
         "| Part | Reconstruction bbox | Maker's bbox | Largest axis difference | Volume recon / maker (cm³) | "
         "Surface deviation recon→maker, mean / p95 | maker→recon, mean / p95 | Pass |",
         "|---|---|---|---|---|---|---|---|"]
    ok = True
    for r in res:
        ok &= r["ok"]
        vol = f"{r['vol'][0]:.1f} / {r['vol'][1]:.1f}" if r["vol"] else "n/a (mesh not closed)"
        m1, p1, m2, p2 = r["dev"]
        L.append(f"| {r['name']} | {fmt(r['recon'])} | {fmt(r['vendor'])} | {max(r['pct']):.2f} % | {vol} | "
                 f"{m1:.2f} / {p1:.2f} | {m2:.2f} / {p2:.2f} | {'yes' if r['ok'] else 'NO'} |")
    L += ["", "Notes:"]
    for r in res:
        if r["note"]:
            L.append(f"- {r['name']}: {r['note']}.")
    L += ["", "The deviation is sampled (20,000 points per surface against 300,000 on the other), so it reads high by "
          "up to about half the sample spacing (0.1-0.5 mm on these parts). A large maker→recon p95 marks detail "
          "the reconstruction leaves out (cable exits, connector bodies, chamfers, text); a large recon→maker p95 "
          "marks material the reconstruction adds (solid where the maker's part is pocketed).", "",
          "## Key dimensions from part.yaml", "",
          "| Part | Dimension | Model | Reference | Difference |", "|---|---|---|---|---|"]
    for rel, name, model, ref, diff in key_dims():
        L.append(f"| {rel} | {name} | {fmt(model)} | {fmt(ref)} | {diff} |")
    L += ["", "Drawn parts (fingers, camera bracket, hotel rack, transport pod, carriers, fiducial plates, VL-markers) "
          "are this project's own designs: their check is the fit to the real parts they mate with, in "
          "`design/robotics/out/checks.md` (interference, grip, pocket reach) and in each part's build.py joints list.", ""]
    Path(a.out).write_text("\n".join(L))
    print("\n".join(L[:20 + len(res)]))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
