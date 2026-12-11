#!/usr/bin/env python3
"""Render every robotics library part and drawn part to its folder's render.png (the fidelity table is fidelity.py's).

    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/robotics/cad/render_library.py
        [--only <rel> ...]

Each render.png shows the reconstruction (left, committed geometry) next to the maker's own geometry where the
maker's license allows publishing it (right, fetched to cad/vendor-cache/: UR and DFKI BSD-3, Intel Apache-2.0),
at the same view and scale. Robotiq parts show the reconstruction only. Units mm.
"""
from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("robotics_cadlib", HERE / "cadlib.py")
cl = importlib.util.module_from_spec(spec)
sys.modules["robotics_cadlib"] = cl
spec.loader.exec_module(cl)


def side_by_side(recon, vendor, gap: float):
    """Shift the vendor mesh to the right of the reconstruction along x."""
    if vendor is None:
        return [(recon, "#9aa4ad", 1.0)]
    v = vendor.copy()
    v.apply_translation((recon.bounds[1][0] - v.bounds[0][0] + gap, 0, 0))
    return [(recon, "#9aa4ad", 1.0), (v, "#5d8aa8", 1.0)]


def commit() -> str:
    r = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, cwd=HERE)
    return r.stdout.strip() or "uncommitted"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    a = ap.parse_args()
    c = commit()
    jobs = []

    def job(rel, title, items_fn, view=(1.0, -1.3, 0.9), zoom=1.0):
        jobs.append((rel, title, items_fn, view, zoom))

    def ur_items():
        m = cl.load("universal-robots/ur12e-1300")
        fl = cl.to_trimesh(m.build("flange"))
        fl.apply_translation((0, 0, 200))
        w3 = m.link_mesh("wrist3", "visual")
        if w3 is not None:
            w3 = w3.copy()
            w3.apply_translation((0, 0, 200))
        base = cl.to_trimesh(m.build("base"))
        return side_by_side(fl, w3, 40.0) + side_by_side(base, m.link_mesh("base", "visual"), 40.0)[0:1] + \
            ([(m.link_mesh("base", "visual").copy().apply_translation((230, 0, 0)), "#5d8aa8", 1.0)]
             if m.link_mesh("base", "visual") is not None else [])
    job("universal-robots/ur12e-1300", "UR12e-1300: tool flange (top) and base (bottom); reconstruction gray, UR mesh blue",
        ur_items, view=(0.35, -1.0, 0.55))

    def mir_items():
        m = cl.load("mobile-industrial-robots/mir250")
        return side_by_side(cl.to_trimesh(m.build(), 1.0), m.vendor_mesh("visual"), 120.0)
    job("mobile-industrial-robots/mir250", "MiR250: reconstruction (gray) and DFKI's mesh (blue), wheels at the URDF positions",
        mir_items)

    def d405_items():
        m = cl.load("intel-realsense/82635dsd405")
        return side_by_side(cl.to_trimesh(m.build(), 0.1), m.vendor_mesh(), 12.0)
    job("intel-realsense/82635dsd405", "RealSense D405: reconstruction (gray) and Intel's mesh (blue), back face toward the viewer",
        d405_items, view=(0.6, -0.8, -1.2))

    def robotiq_items(rel):
        # reconstruction only: Robotiq's site terms forbid publishing its materials, so its STEP files feed only
        # the numbers in out/fidelity.md (fidelity.py), not a committed image
        def fn():
            m = cl.load(rel)
            return [(cl.to_trimesh(m.build("drawing")[0], 0.2), "#9aa4ad", 1.0)]
        return fn
    job("robotiq/grp-es-cpl-077", "Robotiq GRP-ES-CPL-077 from the manual's drawings, flange side down",
        robotiq_items("robotiq/grp-es-cpl-077"), view=(0.8, -1.2, -0.6))
    job("robotiq/hnd-grp", "Robotiq Hand-E (HND-GRP) from the manual's drawings",
        robotiq_items("robotiq/hnd-grp"), view=(1.0, -1.3, 0.5))

    def erf_items():
        e = cl.load("enabled-robotics/102450")
        mir = cl.load("mobile-industrial-robots/mir250")
        base = mir.vendor_mesh("visual")
        out = [(cl.to_trimesh(e.build(detail=True), 1.0), "#5b6770", 1.0)]
        if base is not None:
            out.append((base, "#3d3d3d", 1.0))
        return out
    job("enabled-robotics/102450", "ER-FLEX 250 top module (reconstruction) on the MiR250 (DFKI mesh): tower 836, deck 357",
        erf_items, view=(1.0, -1.4, 0.8))

    def chg_items():
        k = cl.load("mobile-industrial-robots/mir-charge-48v")
        return [(cl.to_trimesh(k.build(), 0.5), "#4a4a4a", 1.0)]
    job("mobile-industrial-robots/mir-charge-48v", "MiR Charge 48V: wall unit 237 x 622 x 287 and floor plate (reconstruction)",
        chg_items, view=(1.2, -1.0, 0.7))

    def ee_assembly(with_cam=True):
        import trimesh
        cpl = cl.load("robotiq/grp-es-cpl-077")
        hnd = cl.load("robotiq/hnd-grp")
        fing = cl.load("fingers")
        car = cl.load("carrier")
        brk = cl.load("camera_bracket")
        cam = cl.load("intel-realsense/82635dsd405")
        seat = np.eye(4)
        seat[2, 3] = cpl.C["seat_z"]
        s0 = fing.F["grip_stroke"]
        out = [(cl.to_trimesh(cpl.build("drawing")[0], 0.3), "#2b2b2b", 1.0)]
        g = cl.to_trimesh(hnd.drawing(s0), 0.3)
        g.apply_transform(seat)
        out.append((g, "#1c1c1c", 1.0))
        for side in (1, -1):
            f = cl.to_trimesh(fing.build(side, s0), 0.15)
            f.apply_transform(seat)
            out.append((f, "#d35400", 1.0))
        c = cl.to_trimesh(car.build(), 0.1)
        rot = np.eye(4)
        rot[:3, :3] = np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1]])  # width on X (the stroke), up = -Z
        c.apply_transform(rot)
        c.apply_translation((0, 0, cpl.C["seat_z"] + fing.F["tip_z"] - 2.0))  # blades reach 2 mm past the carrier
        out.append((c, "#f7dc6f", 1.0))
        if with_cam:
            b = cl.to_trimesh(brk.build(), 0.2)
            b.apply_transform(seat)
            out.append((b, "#7f8c8d", 1.0))
            org, xd, zd = brk.camera_pose()
            t = np.eye(4)
            t[:3, :3] = np.column_stack([xd, np.cross(zd, xd), zd])
            t[:3, 3] = org
            cm = cam.vendor_mesh()
            cm = cm.copy() if cm is not None else cl.to_trimesh(cam.build(), 0.2)
            cm.apply_transform(seat @ t)
            out.append((cm, "#222222", 1.0))
        return out
    job("fingers", "End effector: coupling, Hand-E, custom fingers holding a carrier, D405 on its bracket",
        ee_assembly, view=(1.0, -0.75, 0.3), zoom=0.78)
    job("camera_bracket", "Camera bracket on the Hand-E's M4 accessory holes, D405 looking along the fingers",
        ee_assembly, view=(-0.55, 1.0, 0.25), zoom=0.78)

    def single(rel, color, which=None, tol=0.2):
        def fn():
            m = cl.load(rel)
            shp = m.build(which) if which else m.build()
            return [(cl.to_trimesh(shp, tol), color, 1.0)]
        return fn
    job("carrier", "Sample carrier (fused quartz): 60 x 30 x 3, 90 deg side notches, 25.6 mm substrate pocket",
        single("carrier", "#f7dc6f", tol=0.05))
    job("fiducial_plate", "Station fiducial plate: AprilTag 36h11 (40 mm) on 6061, two M4 flat-head screws",
        single("fiducial_plate", "#7f8c8d", tol=0.1))
    job("vl_marker", "MiR VL-marker: 120 deg V with 150 mm sides and a 350 mm plate, 300 mm tall, bent 1/8 in. sheet",
        single("vl_marker", "#d4ac0d", tol=0.5))

    def hotel_items():
        h = cl.load("hotel_rack")
        car = cl.load("carrier")
        out = [(cl.to_trimesh(h.build("plate"), 0.3), "#5dade2", 1.0), (cl.to_trimesh(h.build("lid"), 0.5), "#d6eaf8", 0.5)]
        c = cl.to_trimesh(car.build(), 0.1)
        for k, (x, y) in enumerate(h.pockets()):
            if k % 5 == 2:
                continue
            m = c.copy()
            m.apply_translation((x, y, h.carrier_floor_z()))
            out.append((m, "#f7dc6f", 1.0))
        return out
    job("hotel_rack", "Sample hotel: 24 pockets (75 x 66 pitch), finger reliefs, lid open; some pockets empty",
        hotel_items, view=(1.0, -0.8, 1.1))

    def pod_items():
        pod = cl.load("transport_pod")
        car = cl.load("carrier")
        out = [(cl.to_trimesh(pod.build("plate"), 0.3), "#2e86c1", 1.0), (cl.to_trimesh(pod.build("lid"), 0.5), "#d6eaf8", 0.4)]
        c = cl.to_trimesh(car.build(), 0.1)
        for (x, y) in pod.pockets()[:4]:
            m = c.copy()
            m.apply_translation((x, y, 11.2))
            out.append((m, "#f7dc6f", 1.0))
        return out
    job("transport_pod", "Transport pod: 6 pockets on the ER-FLEX deck's 100 mm M6 grid (holes at +/-100, +/-100), lid closed",
        pod_items, view=(1.0, -0.9, 1.0))

    for rel, title, fn, view, zoom in jobs:
        if a.only and rel not in a.only:
            continue
        items = fn()
        folder = (cl.LIB / rel) if (cl.LIB / rel).exists() else (cl.PARTS / rel)
        cl.render_parts(items, folder / "render.png", title,
                        f"Render, not a photo. {rel} at {c}; units mm. Reconstruction from the sources in part.yaml.",
                        view=view, zoom=zoom)
        print("rendered", folder / "render.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
