#!/usr/bin/env python3
"""Starter for parametric CAD with checks and headless renders (CadQuery + pyvista).

FORMAT EXAMPLE ONLY: a hot-wall CVD tube concept with agent-proposed placeholder dimensions. It is
not a design decision. Copy it to design/<subsystem>/cad/, replace every parameter with a sourced
value, and keep the checks.

    python cad_starter.py --out /tmp/cad-out
        build, export STEP and STL, run the checks; exit 1 on any failed check
    xvfb-run -a -s "-screen 0 1920x1080x24" python cad_starter.py --out /tmp/cad-out --render
        also write still.png, exploded.gif (and exploded.mp4 with imageio-ffmpeg)
    python cad_starter.py --out /tmp/cad-out --no-sight-hole
        shows a failing check: the furnace blocks the in-situ sensor's line of sight

Checks: (1) pairwise interference by exact OpenCascade booleans, (2) minimum clearance where a part
must slide in, (3) line of sight from the in-situ sensor to the substrate through opaque parts.
Writes report.md with the parts, masses, check results, package versions and the git commit.

Environment: Python 3.12 venv with cadquery==2.8.0 (cadquery-ocp 7.9), pyvista, pillow, numpy,
imageio, imageio-ffmpeg. Do not install build123d 0.14 in the same venv: it needs OCP 8.0.
"""
from __future__ import annotations

import argparse
import itertools
import subprocess
import sys
from dataclasses import asdict, dataclass
from importlib import metadata
from pathlib import Path

import cadquery as cq


@dataclass
class Params:
    """Every dimension in mm, with its source. 'agent-proposed' means nobody has chosen it yet."""
    tube_od: float = 50.8        # agent-proposed: a common 2 in. quartz tube; use the chosen tube's datasheet
    tube_wall: float = 2.0       # agent-proposed
    tube_len: float = 600.0      # agent-proposed
    furnace_len: float = 300.0   # agent-proposed: heated length of a clamshell furnace
    furnace_w: float = 200.0     # agent-proposed
    furnace_h: float = 200.0     # agent-proposed
    furnace_bore: float = 60.0   # agent-proposed: must clear tube_od
    sight_hole_d: float = 12.0   # agent-proposed: viewing hole in the furnace top for the height sensor
    cap_od: float = 75.0         # agent-proposed: about a KF-50 flange; replace with the vendor STEP
    cap_len: float = 30.0        # agent-proposed
    cap_recess: float = 20.0     # agent-proposed: depth the tube end sits in the cap
    cap_clear: float = 0.3       # agent-proposed: radial clearance of the tube in the cap recess
    window_d: float = 25.0       # agent-proposed: axial port in each cap
    boat_l: float = 60.0         # agent-proposed
    boat_w: float = 20.0         # agent-proposed
    boat_h: float = 8.0          # agent-proposed
    chip: float = 10.0           # agent-proposed: 10 mm square substrate
    chip_t: float = 0.5          # agent-proposed
    sensor_gap: float = 30.0     # agent-proposed: sensor face above the furnace top
    min_boat_clearance: float = 0.1  # agent-proposed: the boat must not touch the tube wall


# Densities in g/cm^3 for the mass table (fused quartz about 2.2, 304 stainless about 8.0).
DENSITY = {"fused quartz": 2.2, "stainless 304": 8.0, "silicon": 2.33}
# Parts light passes through (excluded from the line-of-sight check).
TRANSPARENT = {"process_tube"}
# Pairs allowed to overlap on purpose (press fits); none here.
ALLOWED_OVERLAP: set[frozenset[str]] = set()


def build(p: Params, sight_hole: bool = True) -> dict[str, dict]:
    """Return named parts. Each carries its solid, material, color, BOM line and explode offset."""
    r_o, r_i = p.tube_od / 2, p.tube_od / 2 - p.tube_wall
    parts: dict[str, dict] = {}

    tube = (cq.Workplane("YZ").circle(r_o).circle(r_i).extrude(p.tube_len)
            .translate((-p.tube_len / 2, 0, 0)))
    parts["process_tube"] = dict(shape=tube, material="fused quartz", color="#cfe8f3",
                                 opacity=0.35, bom="G1 (placeholder)", explode=(0, 0, 0))

    furnace = cq.Workplane("XY").box(p.furnace_len, p.furnace_w, p.furnace_h)
    furnace = furnace.cut(cq.Workplane("YZ").circle(p.furnace_bore / 2).extrude(p.furnace_len + 2)
                          .translate((-(p.furnace_len + 2) / 2, 0, 0)))
    if sight_hole:
        furnace = furnace.cut(cq.Workplane("XY").circle(p.sight_hole_d / 2)
                              .extrude(p.furnace_h).translate((0, 0, 0)))
    parts["furnace"] = dict(shape=furnace, material=None, color="#8d8d8d", opacity=0.30,
                            bom="G2 (placeholder)", explode=(0, 0, 260))

    for side, sign in (("cap_left", -1), ("cap_right", 1)):
        recess_bottom = p.tube_len / 2 + 0.5          # tube end stops 0.5 mm short of the bottom
        x_in = recess_bottom - p.cap_recess          # inner face of the cap
        cap = cq.Workplane("YZ").circle(p.cap_od / 2).extrude(p.cap_len)
        cap = cap.cut(cq.Workplane("YZ").circle(r_o + p.cap_clear).extrude(p.cap_recess))
        cap = cap.cut(cq.Workplane("YZ").circle(p.window_d / 2).extrude(p.cap_len))
        if sign > 0:
            cap = cap.translate((x_in, 0, 0))
        else:
            cap = cap.mirror("YZ").translate((-x_in, 0, 0))
        parts[side] = dict(shape=cap, material="stainless 304", color="#b8c4ce", opacity=1.0,
                           bom="G4 (placeholder)", explode=(sign * 160, 0, 0))

    z_b = -((r_i ** 2 - (p.boat_w / 2) ** 2) ** 0.5) + 0.2   # corners 0.2 mm above the wall
    boat = cq.Workplane("XY").box(p.boat_l, p.boat_w, p.boat_h).translate((0, 0, z_b + p.boat_h / 2))
    parts["boat"] = dict(shape=boat, material="fused quartz", color="#e9f1f5", opacity=1.0,
                         bom="G3 (placeholder)", explode=(-420, 0, 0))

    z_top = z_b + p.boat_h
    chip = cq.Workplane("XY").box(p.chip, p.chip, p.chip_t).translate((0, 0, z_top + p.chip_t / 2))
    parts["substrate"] = dict(shape=chip, material="silicon", color="#3a4a8a", opacity=1.0,
                              bom="G5 (placeholder)", explode=(-420, 0, 0))

    z_sensor = p.furnace_h / 2 + p.sensor_gap
    sensor = cq.Workplane("XY").box(40, 40, 60).translate((0, 0, z_sensor + 30))
    parts["height_sensor"] = dict(shape=sensor, material=None, color="#d9822b", opacity=1.0,
                                  bom="C1 (placeholder)", explode=(0, 0, 420))
    return parts


def volume(wp: cq.Workplane) -> float:
    return sum(s.Volume() for s in wp.vals())


def check(parts: dict[str, dict], p: Params) -> list[tuple[str, bool, str]]:
    results = []
    names = list(parts)
    for a, b in itertools.combinations(names, 2):
        v = volume(parts[a]["shape"].intersect(parts[b]["shape"]))
        ok = v < 1e-3 or frozenset((a, b)) in ALLOWED_OVERLAP
        if v >= 1e-3 or not ok:
            results.append((f"interference {a} / {b}", ok, f"{v:.3f} mm^3 overlap"))
    if not any(r[0].startswith("interference") for r in results):
        results.append(("interference, all pairs", True, f"{len(names) * (len(names) - 1) // 2} pairs, no overlap"))

    d = parts["boat"]["shape"].val().distance(parts["process_tube"]["shape"].val())
    results.append(("boat clears the tube wall", d >= p.min_boat_clearance,
                    f"min distance {d:.3f} mm (limit {p.min_boat_clearance} mm)"))

    z0 = p.furnace_h / 2 + p.sensor_gap
    z1 = parts["substrate"]["shape"].val().BoundingBox().zmax
    ray = cq.Workplane("XY").circle(1.5).extrude(z0 - z1).translate((0, 0, z1))
    blocked = [n for n in names if n not in TRANSPARENT | {"height_sensor", "substrate"}
               and volume(ray.intersect(parts[n]["shape"])) > 1e-3]
    results.append(("sensor line of sight to substrate", not blocked,
                    "clear" if not blocked else "blocked by " + ", ".join(blocked)))
    return results


def export(parts: dict[str, dict], out: Path) -> None:
    assy = cq.Assembly(name="cvd_concept")
    for n, d in parts.items():
        cq.exporters.export(d["shape"], str(out / f"{n}.stl"), tolerance=0.05, angularTolerance=0.2)
        assy.add(d["shape"], name=n, color=cq.Color(d["color"]))
    assy.export(str(out / "assembly.step"))


def render(parts: dict[str, dict], out: Path, frames: int = 36) -> list[str]:
    import imageio.v2 as imageio
    import numpy as np
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont

    meshes = {n: pv.read(str(out / f"{n}.stl")) for n in parts}
    caption = "Concept placeholder: agent-proposed dimensions, not a design"

    def frame(t: float, size=(1280, 720)):
        pl = pv.Plotter(off_screen=True, window_size=size)
        pl.set_background("white")
        for n, d in parts.items():
            m = meshes[n].translate([t * c for c in d["explode"]], inplace=False)
            pl.add_mesh(m, color=d["color"], opacity=d["opacity"], smooth_shading=True,
                        split_sharp_edges=True)
        pl.camera_position = [(700, -900, 650), (0, 0, 40), (0, 0, 1)]
        pl.camera.zoom(1.5)
        pl.enable_anti_aliasing("ssaa")
        img = pl.screenshot(return_img=True)
        pl.close()
        im = Image.fromarray(img)
        font = ImageFont.load_default(size=max(14, size[1] // 30))
        ImageDraw.Draw(im).text((20, size[1] - size[1] // 18), caption, fill=(60, 60, 60), font=font)
        return np.asarray(im)

    written = []
    imageio.imwrite(out / "still.png", frame(0.0))
    written.append("still.png")
    ts = [0.5 - 0.5 * np.cos(2 * np.pi * i / frames) for i in range(frames)]
    imgs = [frame(t, (960, 540)) for t in ts]
    imageio.mimsave(out / "exploded.gif", imgs, duration=120, loop=0)  # duration in ms
    written.append("exploded.gif")
    try:
        with imageio.get_writer(out / "exploded.mp4", fps=12, codec="libx264", quality=7) as w:
            for im in imgs:
                w.append_data(im)
        written.append("exploded.mp4")
    except Exception as exc:  # imageio-ffmpeg missing
        print(f"MP4 skipped: {exc}")
    return written


def report(parts, results, p, out: Path, files: list[str], sight_hole: bool) -> None:
    try:
        commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True,
                                text=True, check=True).stdout.strip()
    except Exception:
        commit = "unknown"
    versions = []
    for pkg in ("cadquery", "cadquery-ocp", "pyvista", "vtk", "numpy", "imageio", "imageio-ffmpeg"):
        try:
            versions.append(f"{pkg} {metadata.version(pkg)}")
        except metadata.PackageNotFoundError:
            pass
    lines = [f"# CAD report: {out.name}", "",
             f"Built from commit `{commit}` by `cad_starter.py` (sight hole: {sight_hole}).",
             "Concept placeholder: every dimension is agent-proposed until replaced by a sourced value.", "",
             "| Part | Material | Volume (cm^3) | Mass (g) | BOM line |", "|---|---|---|---|---|"]
    for n, d in parts.items():
        v = volume(d["shape"]) / 1000
        rho = DENSITY.get(d["material"])
        mass = f"{v * rho:.1f}" if rho else "not modeled"
        lines.append(f"| {n} | {d['material'] or 'not modeled'} | {v:.1f} | {mass} | {d['bom']} |")
    lines += ["", "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {c} | {'pass' if ok else 'FAIL'} | {msg} |" for c, ok, msg in results]
    lines += ["", "Parameters: " + ", ".join(f"{k}={v}" for k, v in asdict(p).items()), "",
              "Files: " + ", ".join(sorted({"assembly.step", *[f"{n}.stl" for n in parts], *files})), "",
              "Versions: " + ", ".join(versions), ""]
    (out / "report.md").write_text("\n".join(lines))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path("cad-out"))
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--no-sight-hole", action="store_true")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    p = Params()
    parts = build(p, sight_hole=not a.no_sight_hole)
    results = check(parts, p)
    export(parts, a.out)
    files = render(parts, a.out) if a.render else []
    report(parts, results, p, a.out, files, not a.no_sight_hole)
    for c, ok, msg in results:
        print(f"{'pass' if ok else 'FAIL'}  {c}: {msg}")
    print(f"wrote {a.out / 'report.md'}")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
