"""Kurt J. Lesker QF40XVC100: KF40 flange to 1 in. tube quick-connect (O-ring compression coupling).

Reconstruction 12 (KF and ISO hardware). Measured on Lesker's own CAD (the product page's 3D viewer model, decoded and
measured in /tmp; never committed or rendered) and checked against Lesker's spec table (Dim A 1.02 in. bore, Dim B
2.00 in.). Five pieces: a KF40 plate (0.200 in., bore 35.103), the body tube (1.375 in. OD, 25.781 bore) with its
thread and O-ring gland end, the backup ring, the O-ring (Lesker lists O-V120, AS568-120: 0.987 x 0.103 in.) and the
knurled nut (1.625 in. OD) that squeezes the backup ring onto the O-ring and the O-ring onto the tube.
Every dimension's source, uncertainty and the measured-versus-rule split are in part.yaml and
../kf_recon/measured.yaml; ../RECONSTRUCTION-KF-ISO.md has the method and the fit to Lesker's own model.
Frame: axis z, the KF40 face at z = 0 (normal +z), the body toward -z, the nut's end (tube entry) at z = -B.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import cadquery as cq

_s = importlib.util.spec_from_file_location("lesker_kf", Path(__file__).resolve().parent.parent / "_kf.py")
kf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(kf)
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "QF40XVC100"

B = 50.267           # KF face to the nut's end (Lesker's model; the spec table's Dim B rounds it to 2.00 in.)
B_CATALOG = 50.8
BORE = 25.781        # body, backup ring and nut bore (model; the spec table's Dim A is 1.02 in., 25.9)
TUBE_OD = 25.4       # the 1 in. tube it seals on
# (r, z) sections from the model, z from the KF face (negative into the body)
PLATE = [(27.4955, 0.0), (27.4955, -3.048), (19.912, -5.080), (17.5515, -5.080), (17.5515, -2.667), (20.701, -2.667),
         (20.701, 0.0)]
BODY = dict(od=34.927, z0=-3.429, thread=(-31.217, -39.853), chamfer_to=(33.400, -40.615), gland_od=33.020,
            end=-43.917)
NUT_MINOR = 33.693   # nut thread minor diameter (model); the body's thread zone is drawn at it (no overlap)
BACKUP = [(BORE / 2, -45.568), (15.087, -45.568), (15.087, -43.917), (16.510, -43.917), (16.510, -47.219),
          (BORE / 2, -47.219)]
NUT = [(16.846, -31.217), (19.621, -31.217), (20.6375, -32.233), (20.6375, -49.251), (19.621, -50.267),
       (BORE / 2, -50.267), (BORE / 2, -47.219), (16.846, -47.219)]
KNURL = dict(z=(-34.86, -45.86), r=20.547)    # the nut's knurl band, drawn at its root diameter (model)
ORING = dict(center_r=13.843, z=-44.806, cord=2.616)  # free cord as Lesker's STEP draws it (AS568-120; the mesh gave 13.757)
DATUMS = dict(kf_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="KF40 face"),
              tube_entry=dict(origin=[0, 0, -B], normal=[0, 0, -1], xref=[1, 0, 0],
                              note="end of the nut where the 1 in. tube enters"))


def _body(thread_overlap: bool = False):
    """thread_overlap: the thread zone at the full OD, overlapping the nut, the way Lesker's STEP draws it (comparison
    only; the models keep the zone at the nut's minor diameter so the two solids do not interfere)."""
    b = BODY
    ro, rn, rb = b["od"] / 2, NUT_MINOR / 2 - 0.01, BORE / 2
    zone = ([(ro, b["thread"][1])] if thread_overlap else
            [(ro, b["thread"][0]), (rn, b["thread"][0]), (rn, b["thread"][1] + 0.4)])
    pts = ([(rb, b["z0"]), (ro, b["z0"])] + zone +
           [(b["chamfer_to"][0] / 2, b["chamfer_to"][1]), (b["gland_od"] / 2, b["chamfer_to"][1]),
            (b["gland_od"] / 2, b["end"]), (rb, b["end"])])
    return kf._rev(pts)


def _nut():
    z0, z1 = KNURL["z"]
    return kf._rev(NUT).cut(kf._tube(25.0, KNURL["r"], z1, z0))


def _oring(installed: bool):
    if not installed:
        return cq.Workplane("XY").newObject([cq.Solid.makeTorus(ORING["center_r"], ORING["cord"] / 2,
                                                                cq.Vector(0, 0, ORING["z"]), cq.Vector(0, 0, 1))])
    # squeezed by the nut into the gland it fills: tube OD to the backup ring's recess, body end to the recess roof
    r0, r1, z0, z1, c = TUBE_OD / 2 + 0.02, 15.087 - 0.02, -43.917 - 0.02, -45.568 + 0.02, 0.4
    pts = (kf._arc(r1 - c, z0 - c, c, 0, 90, 4) + kf._arc(r0 + c, z0 - c, c, 90, 180, 4)
           + kf._arc(r0 + c, z1 + c, c, 180, 270, 4) + kf._arc(r1 - c, z1 + c, c, 270, 360, 4))
    return kf._rev(pts)


def own_parts(installed: bool = True, thread_overlap: bool = False) -> dict:
    """Plate, body, backup ring, O-ring and nut. installed=True draws the O-ring squeezed onto the 1 in. tube (the gland
    it fills is smaller than the free cord's section: Lesker's model shows the free cord overlapping the metal)."""
    return {"plate": kf._rev(PLATE), "body": _body(thread_overlap), "backup_ring": kf._rev(BACKUP), "oring": _oring(installed),
            "nut": _nut()}


def reconstruction(installed: bool = True, thread_overlap: bool = False) -> cq.Workplane:
    sol = []
    for w in own_parts(installed, thread_overlap).values():
        sol += list(w.solids().vals())
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(sol)])


own = reconstruction


def vendor():
    return None


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: Lesker's STEP from cad/vendor-cache/ when
    part.yaml lists it and the hash matches, otherwise the reconstruction ("drawing"). Options (kw) always use the
    reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 3), "cm3")
