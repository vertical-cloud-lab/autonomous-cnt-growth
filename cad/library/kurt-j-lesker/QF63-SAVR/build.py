"""Kurt J. Lesker QF63-SAVR: ISO63 (ISO-K/ISO-F) centering ring with Viton O-ring and outer ring.

Reconstruction 12 (KF and ISO hardware). Measured on Lesker's own CAD (the product page's 3D viewer model, decoded and
measured in /tmp; never committed or rendered) and checked against Lesker's ISO technical note Table 1 (lip ID 66.8,
web 0.154 in.). Three pieces: the inner ring (a 7.925 long lip, ID 66.802 and OD 69.596 as Lesker's DXF and STEP draw it (the
viewer model's lead-in tapers and relief are gone, issue 48), and a 3.914 web), the O-ring (Lesker O-V336, AS568-336:
2.850 x 0.210 in.) and the outer ring (OD 94.996, a 0.98 radius groove round its OD). Lesker's model is one merged
shell, so the web's OD and the outer ring's ID lie inside the O-ring and cannot be measured: they are set (rule) so
the O-ring, squeezed to the web thickness, fills 98 % of the gland between them.
Every dimension's source, uncertainty and the measured-versus-rule split are in part.yaml and
../kf_recon/measured.yaml; ../RECONSTRUCTION-KF-ISO.md has the method and the fit to Lesker's own model.
Frame: joint axis z, joint plane z = 0 (the ring's mid-plane).
"""
from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import cadquery as cq

_s = importlib.util.spec_from_file_location("lesker_kf", Path(__file__).resolve().parent.parent / "_kf.py")
kf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(kf)
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "QF63-SAVR"

WEB = 3.914          # 0.154 in. (Table 1; model): the closed ISO63 joint's face-to-face gap
LIP_LEN = 7.925      # 0.312 in. (model)
LIP_ID, LIP_OD = 66.802, 69.596     # at the lip ends (Table 1 prints 66.8 and 70 nominal); fits F0450XQF63's 70.004
T2, H2 = WEB / 2, LIP_LEN / 2
# inner ring (r, z): Lesker's DXF and VacuCAD STEP (issue 48) draw a plain lip, ID 2.630 in. and OD 2.740 in. over its
# whole length; the 3D viewer's model had lead-in tapers (ID 66.388 between them) and a 0.21 relief beside the web
WEB_R = 37.90        # web OD radius (rule: hidden in Lesker's merged model)
OUTER_ID_R = 43.80   # outer ring ID radius (rule)
OUTER_OD = 94.996    # (model)
GROOVE = dict(center_r=OUTER_OD / 2, radius=0.978)   # semicircular groove round the OD (DXF arc 0.0385 in.; STEP)
ORING = dict(center_r=40.843, cord=0.210 * 25.4)   # free cord as Lesker draws it: center diameter 81.69
DATUMS = dict(mid_plane=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                             note="installed between ISO63 faces at z = -gap/2 and +gap/2"),
              face_a=dict(origin=[0, 0, -T2], normal=[0, 0, -1], xref=[1, 0, 0], note="web face (closed joint)"),
              face_b=dict(origin=[0, 0, T2], normal=[0, 0, 1], xref=[1, 0, 0], note="web face (closed joint)"))


def _inner():
    ri, ro = LIP_ID / 2, LIP_OD / 2
    return kf._rev([(ri, -H2), (ri, H2), (ro, H2), (ro, T2), (WEB_R, T2), (WEB_R, -T2), (ro, -T2), (ro, -H2)])


def _outer():
    """Outer ring: plain OD 94.996 with a semicircular groove (r 0.978, centered on the OD) round it (DXF and STEP)."""
    ro, g = OUTER_OD / 2, GROOVE["radius"]
    n = 14
    groove = [(ro - g * math.sin(math.pi * i / n), -g * math.cos(math.pi * i / n)) for i in range(n + 1)]
    return kf._rev([(OUTER_ID_R, -T2), (ro, -T2)] + groove + [(ro, T2), (OUTER_ID_R, T2)])


def _oring(installed: bool):
    if not installed:
        return cq.Workplane("XY").newObject([cq.Solid.makeTorus(ORING["center_r"], ORING["cord"] / 2,
                                                                cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))])
    # squeezed to the web: a rounded rectangle filling the gland, its area the free cord's
    r0, r1, h2 = WEB_R + 0.02, OUTER_ID_R - 0.02, T2 - 0.02
    a = math.pi * (ORING["cord"] / 2) ** 2
    c = math.sqrt(max((2 * h2 * (r1 - r0) - a) / (4 - math.pi), 0.05 ** 2))
    pts = (kf._arc(r1 - c, -h2 + c, c, -90, 0, 4) + kf._arc(r1 - c, h2 - c, c, 0, 90, 4)
           + kf._arc(r0 + c, h2 - c, c, 90, 180, 4) + kf._arc(r0 + c, -h2 + c, c, 180, 270, 4))
    return kf._rev(pts)


def own_parts(installed: bool = True) -> dict:
    return {"inner_ring": _inner(), "oring": _oring(installed), "outer_ring": _outer()}


def reconstruction(installed: bool = True, merged: bool = False) -> cq.Workplane:
    """merged: one solid with the web running unbroken from the lip to the OD under the O-ring, the way Lesker's
    STEP draws this ring (comparison only; the gland is hidden inside it)."""
    if merged:
        body = _inner().union(_outer()).union(kf._rev([(WEB_R - 0.1, -T2), (OUTER_ID_R + 0.1, -T2),
                                                       (OUTER_ID_R + 0.1, T2), (WEB_R - 0.1, T2)]))
        return body.union(_oring(installed))
    sol = []
    for w in own_parts(installed).values():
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
