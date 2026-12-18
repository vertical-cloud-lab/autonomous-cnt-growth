#!/usr/bin/env python3
"""checkMesh on the gas region of the mesh list's meshes, before the mesh list goes in (BRIEF.md, step 6).

    RUN_DIR=~/cnt_hpc/runs/<thread>-<run id> sbatch orc/meshcheck.sbatch [MESH ...]
    $PY orc/meshcheck.py medium_bare fine_bare medium fine        (inside a job: it builds and runs OpenFOAM)

For each mesh: builds it with mesh/make_mesh.py when out/mesh/<name>/cell.msh is missing, exactly as case.sbatch
would for the mesh list (so the list's tasks reuse it); splits it into regions in a scratch case with cht/case.py's
setup_mesh (gmshToFoam, splitMeshRegions -cellZonesOnly); runs checkMesh -region gas -allGeometry -allTopology; and
writes out/mesh_check/<name>.json and the log. The JSON has the checks that failed, the counts and maxima checkMesh
prints, and where the faces of every set it wrote lie: radius from the stage axis, angle (degrees, as POST_ANG) and
height below the coupon's top face, in mm. The runner's medium mesh ran away beside two stage posts (225 and 315
degrees, 38 to 48 mm below the coupon), so faces there show up by place.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

CC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CC / "cht"))
sys.path.insert(0, str(CC / "mesh"))
import case as C  # noqa: E402
import geometry as G  # noqa: E402

OUT = CC / "out" / "mesh_check"
Z_TOP = G.Z_FACE + G.CARRIER[2] + G.SUB[2]        # the coupon's top face, mm


def build(name: str) -> float:
    """out/mesh/<name>/cell.msh as case.sbatch's mesh_build makes it (medium, fine, with _bare for a bare coupon)."""
    if (CC / "out" / "mesh" / name / "cell.msh").exists():
        return 0.0
    level, bare = name.replace("_bare", ""), name.endswith("_bare")
    t0 = time.time()
    with open(Path(os.environ.get("WORK", "/tmp")) / f"mesh_{name}.log", "w") as fh:
        subprocess.run([sys.executable, str(CC / "mesh" / "make_mesh.py"), "--level", level] + (["--bare"] if bare
                       else []), cwd=CC, stdout=fh, stderr=subprocess.STDOUT, check=True)
    return time.time() - t0


def _labels(path: Path) -> list[int]:
    """An OpenFOAM set file (ascii): the labels between the outer parentheses."""
    txt = re.sub(r"/\*.*?\*/", "", path.read_text(), flags=re.S)
    txt = txt[txt.index("}") + 1:] if "FoamFile" in txt else txt
    m = re.search(r"(\d+)\s*\((.*)\)", txt, re.S)
    return [int(x) for x in m.group(2).split()] if m else []


def _where(case: Path, faces: list[int]) -> dict:
    """Radius, angle and depth below the coupon's top face (mm) of the faces' centers: counts by post and quantiles."""
    poly = case / "constant" / "gas" / "polyMesh"
    pts = C.read_points(poly) * 1e3                                        # m -> mm
    fl = C.read_faces(poly)
    ctr = np.array([pts[fl[f]].mean(axis=0) for f in faces])
    r = np.hypot(ctr[:, 0], ctr[:, 1])
    ang = np.degrees(np.arctan2(ctr[:, 1], ctr[:, 0])) % 360.0
    depth = Z_TOP - ctr[:, 2]
    near = {}
    for a in G.POST_ANG:
        d = np.abs((ang - a + 180.0) % 360.0 - 180.0)
        near[f"post_{a:g}"] = int(np.sum((d < 12.0) & (np.abs(r - G.POST_RC) < 8.0)))
    q = lambda v: [round(float(x), 1) for x in np.quantile(v, [0.0, 0.5, 1.0])]  # noqa: E731
    return dict(n=len(faces), radius_mm=q(r), angle_deg=q(ang), depth_below_coupon_mm=q(depth), beside_posts=near)


def check(name: str) -> dict:
    t_build = build(name)
    case = Path(os.environ.get("WORK", "/tmp")) / "meshcheck" / name
    if case.exists():
        subprocess.run(["rm", "-rf", str(case)], check=True)
    case.mkdir(parents=True)
    C.setup_mesh(case, name)
    rc = C.docker(case, "checkMesh -region gas -allGeometry -allTopology", "log.checkMesh.gas", check=False)
    log = (case / "log.checkMesh.gas").read_text()
    res = dict(mesh=name, build_s=round(t_build, 1), exit=rc,
               mesh_ok="Mesh OK." in log,
               failed=int(m.group(1)) if (m := re.search(r"Failed (\d+) mesh checks", log)) else 0,
               errors=[ln.strip() for ln in log.splitlines() if ln.strip().startswith("***")],
               cells=int(m.group(1)) if (m := re.search(r"^\s*cells:\s+(\d+)", log, re.M)) else None,
               max_non_ortho=float(m.group(1)) if (m := re.search(r"Mesh non-orthogonality Max: ([\d.eE+-]+)", log))
               else None,
               max_skewness=float(m.group(1)) if (m := re.search(r"Max skewness = ([\d.eE+-]+)", log)) else None,
               max_aspect=float(m.group(1)) if (m := re.search(r"Max aspect ratio = ([\d.eE+-]+)", log)) else None,
               sets={})
    sets_dir = case / "constant" / "gas" / "polyMesh" / "sets"
    for s in sorted(sets_dir.glob("*")) if sets_dir.exists() else []:
        labels = _labels(s)
        if labels and "Faces" in s.name:
            res["sets"][s.name] = _where(case, labels)
        elif labels:
            res["sets"][s.name] = dict(n=len(labels))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / f"{name}.checkMesh.log").write_text(log)
    return res


def main(argv) -> int:
    names = argv or ["medium_bare", "medium", "fine_bare", "fine"]
    bad = 0
    for n in names:
        try:
            r = check(n)
        except Exception as e:  # noqa: BLE001 (report and go on to the next mesh)
            print(json.dumps(dict(mesh=n, error=f"{type(e).__name__}: {e}"[:400])), flush=True)
            bad += 1
            continue
        print(json.dumps({k: r[k] for k in ("mesh", "cells", "mesh_ok", "failed", "max_non_ortho", "max_skewness",
                                            "build_s")} | dict(sets={k: v.get("beside_posts", v.get("n"))
                                                                     for k, v in r["sets"].items()})), flush=True)
        bad += 0 if r["mesh_ok"] else 1
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
