#!/usr/bin/env python3
"""Provenance record of Run 4's outputs: hashes, the scripts that made them, inputs and versions.

    /tmp/sv/bin/python simulation/structural/provenance.py     # writes out/provenance.json

Run it after the other scripts. It records the commit the folder was at, whether the folder's scripts and the
growth model's inputs differ from that commit (so a reader can tell whether the outputs match the committed
code), the sha256 of every output, and the package versions of the environment.
"""
from __future__ import annotations

import hashlib
import importlib.metadata as md
import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MAKERS = {
    "geometry.json": "geometry.py", "masses.md": "geometry.py", "section_5537T902.json": "sections.py",
    "validation.json": "fe/validate.py", "validation.md": "fe/validate.py", "modes.json": "modes.py",
    "modes.md": "modes.py", "statics.json": "statics.py", "statics.md": "statics.py",
    "statics_recommended.json": "statics.py --recommended", "statics_recommended.md": "statics.py --recommended",
    "study.json": "study.py", "study.md": "study.py", "study_recommended.json": "study_recommended.py",
    "study_recommended.md": "study_recommended.py", "provenance.json": "provenance.py", "vib.json": "vib.py", "vib.md": "vib.py",
    "vib_convergence.json": "vib_convergence.py", "vib_convergence.md": "vib_convergence.py",
    "checks.json": "checks.py", "checks.md": "checks.py", "cam_bracket.json": "cam_bracket.py", "cam_bracket.md": "cam_bracket.py", "bolt_loads.json": "bolt_loads.py", "bolt_loads.md": "bolt_loads.py", "probe_vibration.json": "probe_vibration.py",
    "probe_vibration.md": "probe_vibration.py", "handcalc.json": "handcalc.py", "handcalc.md": "handcalc.py",
    "crosscheck_opensees.json": "crosscheck_opensees.py", "crosscheck_opensees.md": "crosscheck_opensees.py",
    "fig_image_spectrum.png": "fig_spectrum.py", "fig_image_spectrum.json": "fig_spectrum.py",
    "fig_options.png": "plots.py", "fig_joint_sweep.png": "plots.py", "fig_image_motion.png": "plots.py",
    "videos.md": "by hand (animate_modes.py run record)",
}
INPUTS = ["design/growth/cad/model.py", "design/growth/cad/groups/frame.py", "design/growth/cad/groups/cell.py",
          "design/growth/cad/groups/gas.py", "design/growth/cad/groups/controls.py",
          "design/growth/cad/groups/exhaust.py", "cad/library/mcmaster-carr/5537T902/build.py"]
PKGS = ["numpy", "scipy", "matplotlib", "pyvista", "vtk", "imageio", "imageio-ffmpeg", "sectionproperties",
        "cadquery", "cadquery-ocp", "gmsh", "meshio", "pyyaml", "openseespy", "trimesh"]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def main():
    commit = git("rev-parse", "--short=7", "HEAD")
    dirty_here = git("status", "--porcelain", "--", "simulation/structural").splitlines()
    dirty_in = git("status", "--porcelain", "--", *INPUTS).splitlines()
    outs = {}
    for p in sorted((HERE / "out").rglob("*")):
        if p.is_file() and p.name != "provenance.json":
            rel = p.relative_to(HERE / "out").as_posix()
            outs[rel] = dict(sha256=sha(p), bytes=p.stat().st_size,
                             made_by=MAKERS.get(rel, "animate_modes.py" if rel.startswith("mode_stills/") else "?"))
    vers = {}
    for k in PKGS:
        try:
            vers[k] = md.version(k)
        except md.PackageNotFoundError:
            vers[k] = None
    rec = dict(
        written_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        commit=commit,
        folder_differs_from_commit=[ln[3:] for ln in dirty_here if not ln.endswith("provenance.json")],
        inputs_differ_from_commit=[ln[3:] for ln in dirty_in],
        inputs_sha256={p: sha(ROOT / p) for p in INPUTS if (ROOT / p).exists()},
        scripts_sha256={p.relative_to(HERE).as_posix(): sha(p) for p in sorted(HERE.rglob("*.py"))
                        if "__pycache__" not in p.parts},
        python=platform.python_version(), packages=vers, outputs=outs,
        note="Simulation, not measured. Outputs were made by the scripts named in made_by during the 2026-12-11 "
             "session; rerun steps and run times are in README.md.",
    )
    (HERE / "out" / "provenance.json").write_text(json.dumps(rec, indent=1))
    print(f"{len(outs)} outputs recorded at {commit}; folder differs from commit: {len(rec['folder_differs_from_commit'])} "
          f"file(s); inputs differ: {len(rec['inputs_differ_from_commit'])}")


if __name__ == "__main__":
    main()
