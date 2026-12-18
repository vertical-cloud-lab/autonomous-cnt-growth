#!/usr/bin/env python3
"""Mode-shape animation of the growth bench, as designed and as recommended (Run 4).

    CNT_VENDOR_CAD=off /tmp/sv/bin/python simulation/structural/render_meshes.py          # once: /tmp/run4_meshes.npz
    CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/sv/bin/python simulation/structural/animate_modes.py
        # writes /tmp/run4_modes.mp4 (uploaded, not committed) and out/mode_stills/*.png (one still per mode)

The parts are the growth model's own reconstruction (render_meshes.py; never vendor CAD). Each part rides on the
FE model: the cell, furnace, pump, controls box and the shelf instruments move rigidly with their body node
(translation and rotation); rails, plates, posts and screws follow the translations of the nearest FE nodes of
their own member group (inverse-distance weights over four nodes). The camera train (not in the growth CAD) is drawn
from the FE model. Members that the recommended bench adds (diagonals, knee braces, rails under the stands, anchor
plates) are drawn in orange. Motion is exaggerated (stated on screen). Simulation, not measured.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

os.environ["CNT_VENDOR_CAD"] = "off"
import numpy as np  # noqa: E402
import pyvista as pv  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "fe"))
from bench_model import build, BenchParams, GEO, MM  # noqa: E402
from modes import analyze  # noqa: E402
import study  # noqa: E402

pv.OFF_SCREEN = True
W, H = 1280, 720
FPS = 24
NCYC, NPER = 2, 30
PEAK_MM = 30.0
ORANGE = "#f47230"
SUPPORT = {q["name"]: q["support"] for q in GEO["parts"]}
# cameras chosen for visibility: the camera train sits behind the cell (y 180..365 mm), so its modes are seen from
# the back left, where neither the cell cross nor the exhaust drop is in the line of sight
VIEWS = {
    "default": ([(-2350.0, -2700.0, 1100.0), (-300.0, 0.0, -420.0), (0.0, 0.0, 1.0)], 1.25),
    "camera": ([(-1250.0, 1700.0, 350.0), (0.0, 250.0, -250.0), (0.0, 0.0, 1.0)], 0.9),
}


def load_meshes(path="/tmp/run4_meshes.npz", max_tri=25000):
    z = np.load(path, allow_pickle=False)
    names = [str(s) for s in z["names"]]
    out = []
    for i, n in enumerate(names):
        V, F = z[f"v_{i}"].astype(float), z[f"f_{i}"]
        faces = np.hstack([np.full((len(F), 1), 3), F]).ravel()
        mesh = pv.PolyData(V, faces)
        if len(F) > max_tri:
            mesh = mesh.decimate(1 - max_tri / len(F))
        out.append((n, mesh, str(z["colors"][i]), float(z["opacity"][i])))
    return out


def node_sets(m, info):
    beams_by = {}
    for (a, b, mat, sec, vref, tag) in m.beams:
        beams_by.setdefault(tag, set()).update((a, b))
    shells_by = {}
    for sh in m.shells:
        shells_by.setdefault(sh[6], set()).update(sh[:4])
    frame = set()
    for t in ("leg", "top_x", "top_y", "shelf_x", "shelf_y", "stem", "brace", "knee"):
        frame |= beams_by.get(t, set())
    return dict(frame=frame, deck=shells_by.get("deck", set()), shelf=shells_by.get("shelf", set()),
                gas_panel=shells_by.get("gas_panel", set()) | beams_by.get("gas_post", set()),
                gas_post=beams_by.get("gas_post", set()), stand=beams_by.get("stand", set()),
                hanger=beams_by.get("hanger", set()), camera_shelf=shells_by.get("camera_shelf", set()))


def carrier(name, info, sets):
    s = SUPPORT.get(name, "deck")
    nodes = info["nodes"]
    if s in ("cell_stands", "exhaust_drop"):
        return ("rigid", nodes["cell_com"])
    if s == "furnace_platform" or name.startswith(("furnace_riser", "furnace_shims")):
        return ("rigid", nodes["furnace_com"])
    if s == "shelf":
        if name.startswith("pump"):
            return ("rigid", nodes["pump_com"]) if "pump_com" in nodes else ("fixed", None)
        return ("rigid", nodes["heater_supply_com"])
    if s == "controls_hangers":
        return ("rigid", nodes["controls_com"])
    if s == "gas_panel":
        return ("field", "gas_panel")
    if name.startswith(("deck",)):
        return ("field", "deck")
    if name.startswith(("shelf",)):
        return ("field", "shelf")
    if name.startswith(("gas_panel_posts",)):
        return ("field", "gas_post")
    if name.startswith(("gas_panel",)):
        return ("field", "gas_panel")
    if name.startswith(("cell_stand",)):
        return ("field", "stand")
    if name.startswith(("controls_hanger",)):
        return ("field", "hanger")
    if s == "deck":
        return ("field", "deck")
    return ("field", "frame")


class Scene:
    def __init__(self, p, meshes):
        self.p = p
        self.m, self.info = build(p)
        self.X = np.asarray(self.m.X) / MM
        self.sets = node_sets(self.m, self.info)
        self.items = []
        trees = {k: (cKDTree(self.X[sorted(v)]), np.asarray(sorted(v))) for k, v in self.sets.items() if v}
        for (name, mesh, color, op) in meshes:
            kind, ref = carrier(name, self.info, self.sets)
            P0 = np.asarray(mesh.points, float)
            if kind == "field":
                tree, ids = trees[ref]
                d, j = tree.query(P0, k=4)
                w = 1.0 / np.maximum(d, 1.0) ** 2
                w /= w.sum(axis=1, keepdims=True)
                self.items.append(dict(mesh=mesh, P0=P0, kind=kind, nodes=ids[j], w=w, color=color, op=op, name=name))
            elif kind == "rigid":
                self.items.append(dict(mesh=mesh, P0=P0, kind=kind, node=ref, color=color, op=op, name=name))
            else:
                self.items.append(dict(mesh=mesh, P0=P0, kind=kind, color=color, op=op, name=name))
        # FE-drawn items: camera post (beams ph6/tr6), lens, camera shelf; added members in orange
        self.lines = []
        for (a, b, mat, sec, vref, tag) in self.m.beams:
            if tag in ("ph6", "tr6"):
                self.lines.append((a, b, 12.7 if tag == "ph6" else 6.35 if p.camera_post == "TR6" else 12.7, "#3a3a3a"))
            elif tag in ("brace", "knee"):
                self.lines.append((a, b, 13.0, ORANGE))
            elif tag == "top_y" and p.stand_rail and abs(abs(self.X[a][0]) - 104.775) < 1e-3:
                self.lines.append((a, b, 16.0, ORANGE))
        self.lens = self.info["nodes"].get("lens_com")

    def displaced(self, U):
        """Per-item points for a full displacement vector U (m, rad), in mm."""
        u = U.reshape(-1, 6)
        t = u[:, :3] / MM
        r = u[:, 3:]
        out = []
        for it in self.items:
            if it["kind"] == "field":
                out.append(it["P0"] + np.einsum("ij,ijk->ik", it["w"], t[it["nodes"]]))
            elif it["kind"] == "rigid":
                n = it["node"]
                dp = it["P0"] - self.X[n]
                out.append(it["P0"] + t[n] + np.cross(r[n], dp))
            else:
                out.append(it["P0"])
        return out, t, r


def mode_list(rows, which):
    pick = []
    used = set()

    def add(k, why):
        if k is not None and k not in used:
            used.add(k)
            pick.append((k, why))
    for w in which:
        if isinstance(w, int):
            add(w, None)
        else:
            main, d = w
            k = next((i for i, r in enumerate(rows) if r["main"] == main and (d is None or r["direction"] == d) and i not in used), None)
            add(k, None)
    return pick


def describe(r):
    parts = ", ".join(f"{k} {v * 100:.0f} %" for k, v in list(r["energy"].items())[:2])
    eff = max(r["eff_x"], r["eff_y"], r["eff_z"])
    return f"{r['f_hz']:.1f} Hz: mostly {parts}; {r['direction']} effective mass {eff * 100:.0f} %"


def render(path="/tmp/run4_modes.mp4", only=None, still_only=False):
    """only: list of (case index, mode number) to render (default all); still_only: write the stills, no movie."""
    t0 = time.time()
    meshes = load_meshes()
    cases = [
        ("Growth bench as designed", BenchParams(h=30.0), [0, 1, 2, 3, ("camera", None), ("cell", "Z")]),
        ("Recommended: braced, anchored, stand rails, pump isolation, pedestal post", BenchParams(h=30.0, **study.REC),
         [("gas panel", None), ("cell", "Y"), ("cell", "X"), ("pump", None)]),
    ]
    stills = HERE / "out" / "mode_stills"
    stills.mkdir(exist_ok=True)
    pl = pv.Plotter(off_screen=True, window_size=(W, H))
    if not still_only:
        pl.open_movie(path, framerate=FPS, quality=8)
    log = []
    for ci, (title, p, which) in enumerate(cases):
        S = Scene(p, meshes)
        f, Phi, rows, mtot = analyze(S.m, S.info, n=16)
        picks = mode_list(rows, which)
        for (k, _) in picks:
            if only is not None and (ci, k + 1) not in only:
                continue
            phi = Phi[:, k]
            # scale: the largest translation of any drawn FE node reaches PEAK_MM
            tmax = np.max(np.linalg.norm(phi.reshape(-1, 6)[:, :3], axis=1)) / MM
            sc = PEAK_MM / tmax
            pl.clear()
            pl.set_background("white")
            actors = []
            for it in S.items:
                mesh = it["mesh"].copy()
                op = min(it["op"], 0.35 if it["name"] in ("deck",) else 0.55 if it["name"] in ("shelf", "gas_panel") else 1.0)
                pl.add_mesh(mesh, color=it["color"], opacity=op, smooth_shading=False, specular=0.2)
                actors.append(mesh)
            tubes = []
            for (a, b, rad, col) in S.lines:
                ln = pv.Line(S.X[a], S.X[b])
                tb = ln.tube(radius=rad, n_sides=12)
                pl.add_mesh(tb, color=col)
                tubes.append((a, b, rad, tb))
            lens = None
            if S.lens is not None:
                c0 = S.X[S.lens]
                lens = pv.Cylinder(center=c0, direction=(0, 1, 0), radius=25.0, height=175.0)
                lens_P0 = np.asarray(lens.points).copy()
                pl.add_mesh(lens, color="#202020")
            floor = pv.Plane(center=(-315, 0, S.X[:, 2].min() - 1), direction=(0, 0, 1), i_size=2600, j_size=1600)
            pl.add_mesh(floor, color="#f0f0f0")
            r = rows[k]
            pl.add_text(f"{title}\nMode {k + 1}: {describe(r)}", position="upper_left", font_size=11, color="#191919")
            pl.add_text(f"Simulation (Run 4 FE model), not measured. Motion exaggerated: the largest displacement is drawn as {PEAK_MM:.0f} mm.",
                        position="lower_left", font_size=8, color="#666666")
            cpos, zoom = VIEWS["camera" if r["main"] == "camera" else "default"]
            pl.camera_position = cpos
            # vtkCamera.Zoom changes the view angle, which setting camera_position does not reset,
            # so reset it first or the zoom compounds from mode to mode
            pl.camera.view_angle = 30.0
            pl.camera.zoom(zoom)
            for fr in (range(NPER // 4, NPER // 4 + 1) if still_only else range(NCYC * NPER)):
                s = sc * np.sin(2 * np.pi * fr / NPER)
                U = phi * s
                pts, t, rr = S.displaced(U)
                for mesh, P in zip(actors, pts):
                    mesh.points = P
                for (a, b, rad, tb) in tubes:
                    new = pv.Line(S.X[a] + t[a] / 1.0 * 1.0, S.X[b] + t[b]).tube(radius=rad, n_sides=12)
                    tb.points = new.points
                if lens is not None:
                    n = S.lens
                    lens.points = lens_P0 + t[n] + np.cross(rr[n], lens_P0 - S.X[n])
                if not still_only:
                    pl.write_frame()
                if fr == NPER // 4:
                    pl.screenshot(str(stills / f"{'designed' if ci == 0 else 'recommended'}_mode{k + 1}.png"))
            log.append(f"{title}: mode {k + 1} {describe(r)}")
            print(log[-1], f"{time.time() - t0:.0f} s", flush=True)
    pl.close()
    if only is not None:
        print(f"partial render ({only}) in {time.time() - t0:.0f} s -> {path}")
        return
    (HERE / "out" / "mode_stills" / "README.md").write_text(
        "# Mode-shape stills (animate_modes.py)\n\nSimulation, not measured; motion exaggerated. Frames at the peak of "
        "each mode from the video.\n\n" + "\n".join(f"- {l}" for l in log) + "\n")
    print(f"done in {time.time() - t0:.0f} s -> {path}")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/run4_modes.mp4")
    ap.add_argument("--only", nargs="*", default=None, help="case:mode pairs, e.g. 0:7 (0 = as designed, 1 = recommended)")
    ap.add_argument("--still-only", action="store_true")
    a = ap.parse_args()
    only = None if a.only is None else [tuple(int(v) for v in q.split(":")) for q in a.only]
    render(a.out, only=only, still_only=a.still_only)
