"""Kurt J. Lesker QF63-SAVR: ISO63 (ISO-K/ISO-F) centering ring with Viton O-ring and outer ring.

Reconstruction 12 (KF and ISO hardware). Measured on Lesker's own CAD (the product page's 3D viewer model, decoded and
measured in /tmp; never committed or rendered) and checked against Lesker's ISO technical note Table 1 (lip ID 66.8,
web 0.154 in.). Three pieces: the inner ring (a 7.925 long lip, ID 66.388 with lead-in tapers to 66.80 at the ends,
OD 69.59 with a 0.21 deep relief beside the web, and a 3.914 web), the O-ring (Lesker O-V336, AS568-336:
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
# inner ring (r, z), from the model's section (z from the mid-plane)
INNER = [(33.399, -H2), (33.194, -2.3855), (33.194, 3.1815), (33.242, 3.2845), (33.399, H2),
         (34.796, H2), (34.632, 3.7905), (34.583, 3.7645), (34.583, 2.3545), (34.663, 2.1115), (34.797, T2)]
WEB_R = 37.90        # web OD radius (rule: hidden in Lesker's merged model)
OUTER_ID_R = 43.80   # outer ring ID radius (rule)
OUTER_OD = 94.996    # (model)
GROOVE = dict(center_r=47.503, radius=0.978)   # semicircular groove round the outer ring's OD (model)
ORING = dict(center_r=40.843, cord=0.210 * 25.4)   # free cord as Lesker draws it: center diameter 81.69
DATUMS = dict(mid_plane=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                             note="installed between ISO63 faces at z = -gap/2 and +gap/2"),
              face_a=dict(origin=[0, 0, -T2], normal=[0, 0, -1], xref=[1, 0, 0], note="web face (closed joint)"),
              face_b=dict(origin=[0, 0, T2], normal=[0, 0, 1], xref=[1, 0, 0], note="web face (closed joint)"))


def _inner():
    top = INNER + [(WEB_R, T2), (WEB_R, -T2)]
    bottom = [(34.797, -T2), (34.660, -2.1095), (34.583, -2.1535), (34.583, -3.5635), (34.796, -H2)]   # model, -z side
    pts = top + bottom
    return kf._rev(pts)


def _outer():
    ro = OUTER_OD / 2
    c, g = GROOVE["center_r"], GROOVE["radius"]
    zg = math.sqrt(g ** 2 - (c - 47.498) ** 2)              # groove edges at r = 47.498
    th0, th1 = math.atan2(-zg, 47.498 - c), math.atan2(zg, 47.498 - c)
    n = 14                                                  # lower edge, through the bottom (r = c - g), upper edge
    groove = [(c + g * math.cos(th0 + (th1 - 2 * math.pi - th0) * i / n),
               g * math.sin(th0 + (th1 - 2 * math.pi - th0) * i / n)) for i in range(n + 1)]
    pts = ([(OUTER_ID_R, -T2), (47.495, -T2), (47.204, -1.7615), (47.204, -1.0745)] + groove
           + [(47.210, 1.0745), (47.204, 1.1725), (47.204, 1.8595), (47.272, 1.8725), (47.463, 1.9355), (ro - 0.002, T2),
              (OUTER_ID_R, T2)])
    return kf._rev(pts)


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


def reconstruction(installed: bool = True) -> cq.Workplane:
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
