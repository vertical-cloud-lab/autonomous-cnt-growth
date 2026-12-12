# Copied unchanged from simulation/thermal-fea/fea/ccx.py (run 1 of the simulation wave, branch
# claude/simulation-wave, commit f041611) for the coupled model's CalculiX side.
"""gmsh -> CalculiX helpers for the thermal FEA (run 1): mesh export with the C3D10 node order, element-face
surfaces, .inp blocks, a runner that refuses silent errors, and readers for .frd and .dat results.

Units are SI throughout (m, kg, s, K, W, Pa); geometry built in mm is scaled by 1e-3 on export.
Pitfalls handled (simulation skill, section 3C): gmsh's 10-node tet orders its last two edge nodes the
other way from C3D10, so they are swapped; ccx can exit 0 after an *ERROR, so the log is grepped.
"""
from __future__ import annotations

import os
import re
import subprocess
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

# C3D10 / C3D4 faces (CalculiX manual, section 6.2.6): face k -> corner nodes (0-based)
TET_FACES = {1: (0, 1, 2), 2: (0, 3, 1), 3: (1, 3, 2), 4: (2, 3, 0)}


def gmsh_tets(gmsh, scale=1e-3):
    """All second-order tets of the current gmsh model, grouped by physical volume name.
    Returns nodes {tag: xyz (m)}, elements {name: [(eid, [10 node tags in C3D10 order])]}, and
    a dict of physical surface name -> set of frozenset(corner node tags) for each triangle."""
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    nodes = dict(zip(tags.astype(int), xyz.reshape(-1, 3) * scale))
    elems = {}
    eid = 0
    for dim, ptag in gmsh.model.getPhysicalGroups(3):
        name = gmsh.model.getPhysicalName(dim, ptag)
        lst = []
        for ent in gmsh.model.getEntitiesForPhysicalGroup(dim, ptag):
            types, etags, enodes = gmsh.model.mesh.getElements(dim, ent)
            for t, et, en in zip(types, etags, enodes):
                npe = {4: 4, 11: 10}[int(t)]
                conn = en.astype(int).reshape(-1, npe)
                for c in conn:
                    eid += 1
                    c = list(c)
                    if npe == 10:
                        c[8], c[9] = c[9], c[8]
                    lst.append((eid, c))
        elems[name] = lst
    surfs = {}
    for dim, ptag in gmsh.model.getPhysicalGroups(2):
        name = gmsh.model.getPhysicalName(dim, ptag)
        tri = set()
        for ent in gmsh.model.getEntitiesForPhysicalGroup(dim, ptag):
            types, etags, enodes = gmsh.model.mesh.getElements(dim, ent)
            for t, et, en in zip(types, etags, enodes):
                npe = {2: 3, 9: 6}[int(t)]
                for c in en.astype(int).reshape(-1, npe):
                    tri.add(frozenset(c[:3]))
        surfs[name] = tri
    return nodes, elems, surfs


def face_index(elems: dict, names=None):
    """Map frozenset(corner nodes) -> list of (eid, face number, volume name)."""
    idx = defaultdict(list)
    for name, lst in elems.items():
        if names is not None and name not in names:
            continue
        for eid, c in lst:
            for f, (a, b, cc) in TET_FACES.items():
                idx[frozenset((c[a], c[b], c[cc]))].append((eid, f, name))
    return idx


def surface_faces(surf_tris: set, fidx: dict, side_of=None):
    """Element faces (eid, face) on a gmsh surface. side_of: restrict to faces of elements in these
    volume names (for an interface surface between two volumes, pick the side that carries the load)."""
    out = []
    for tri in surf_tris:
        for eid, f, name in fidx.get(tri, []):
            if side_of is None or name in side_of:
                out.append((eid, f))
    return out


def write_mesh(path: Path, nodes: dict, elems: dict, etype="C3D10"):
    with open(path, "w") as fh:
        fh.write("*NODE, NSET=NALL\n")
        for t in sorted(nodes):
            x, y, z = nodes[t]
            fh.write(f"{t}, {x:.9e}, {y:.9e}, {z:.9e}\n")
        for name, lst in elems.items():
            if not lst:
                continue
            fh.write(f"*ELEMENT, TYPE={etype}, ELSET=E_{name}\n")
            for eid, c in lst:
                s = ", ".join(str(n) for n in c)
                fh.write(f"{eid}, {s}\n")


def write_nset(fh, name: str, ids):
    fh.write(f"*NSET, NSET={name}\n")
    ids = sorted(set(int(i) for i in ids))
    for i in range(0, len(ids), 12):
        fh.write(", ".join(str(n) for n in ids[i:i + 12]) + ",\n")


def write_elset(fh, name: str, ids):
    fh.write(f"*ELSET, ELSET={name}\n")
    ids = sorted(set(int(i) for i in ids))
    for i in range(0, len(ids), 12):
        fh.write(", ".join(str(n) for n in ids[i:i + 12]) + ",\n")


def face_nodes(elems_by_id: dict, faces):
    """Corner and mid-side nodes of the listed element faces (for node sets on a surface)."""
    mid = {1: (4, 5, 6), 2: (7, 8, 4), 3: (8, 9, 5), 4: (9, 7, 6)}
    out = set()
    for eid, f in faces:
        c = elems_by_id[eid]
        out.update(c[i] for i in TET_FACES[f])
        if len(c) == 10:
            out.update(c[i] for i in mid[f])
    return out


def run_ccx(job: Path, threads: int = 1, timeout: float = 7200.0, vf_threads: int | None = None) -> dict:
    """Run ccx on job.inp in its folder; raise on *ERROR or a non-zero exit. Returns timing and log path."""
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), CCX_NPROC_EQUATION_SOLVER=str(threads),
               CCX_NPROC_RESULTS=str(threads), CCX_NPROC_VIEWFACTOR=str(vf_threads or threads))
    t0 = time.time()
    log = job.with_suffix(".log")
    with open(log, "w") as fh:
        p = subprocess.run(["ccx", "-i", job.stem], cwd=job.parent, stdout=fh, stderr=subprocess.STDOUT,
                           env=env, timeout=timeout)
    txt = log.read_text(errors="replace")
    if p.returncode != 0 or "*ERROR" in txt:
        tail = "\n".join(l for l in txt.splitlines() if "ERROR" in l)[:2000]
        raise RuntimeError(f"ccx failed on {job} (exit {p.returncode}):\n{tail}\n... see {log}")
    return dict(seconds=round(time.time() - t0, 1), log=str(log),
                warnings=sum(1 for l in txt.splitlines() if "*WARNING" in l))


def read_frd(path: Path, fields=("NDTEMP",)):
    """Read nodal result blocks from an ASCII .frd. Returns {field: [(step_time, {node: values})]}"""
    out = {f: [] for f in fields}
    cur = None
    t = None
    vals = None
    with open(path, errors="replace") as fh:
        for line in fh:
            if line.startswith("  100C"):
                try:
                    t = float(line[12:24])
                except ValueError:
                    t = None
                cur = None
            elif line.startswith(" -4"):
                name = line.split()[1]
                cur = name if name in fields else None
                if cur:
                    vals = {}
                    out[cur].append((t, vals))
            elif cur and line.startswith(" -1"):
                n = int(line[3:13])
                body = line[13:].rstrip("\n")
                v = [float(body[i:i + 12]) for i in range(0, len(body) - 11, 12)]
                vals[n] = v
            elif line.startswith(" -3"):
                cur = None
    return out


def read_dat_totals(path: Path):
    """Totals blocks from *NODE PRINT, TOTALS=ONLY (heat flux RFL), keyed by (set, time)."""
    res = []
    txt = Path(path).read_text(errors="replace").splitlines()
    i = 0
    while i < len(txt):
        line = txt[i]
        m = re.search(r"total\s+(\S+.*?)\s+for set\s+(\S+)\s+and time\s+([0-9.Ee+-]+)", line)
        if m:
            j = i + 1
            while j < len(txt) and not txt[j].strip():
                j += 1
            nums = [float(x) for x in txt[j].split()]
            res.append(dict(what=m.group(1), set=m.group(2), time=float(m.group(3)), values=nums))
            i = j
        i += 1
    return res
