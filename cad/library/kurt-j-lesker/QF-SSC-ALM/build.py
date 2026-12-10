"""Kurt J. Lesker QF-SSC-ALM: CLAMP, SINGLE CLAW FOR QF63- 100, 4REQ, METRIC BOLT M8.

Reconstruction from Lesker's public part page (spec table); every dimension's source and
confidence is in part.yaml. Lesker's own STEP is behind a login, so it is not used here: a person can save
it in cad/vendor-cache/kurt-j-lesker/<part number>/, list it in part.yaml `vendor_cad.files` (file and
sha256), and build() will return it instead.
Frame: mm; see DATUMS (origin, outward normal, xref) for the mating faces.
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "standards"))
import vacuum_flanges as V  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "QF-SSC-ALM"

import inch_fasteners as F  # noqa: E402

# Claw: aluminum, its tongue sits in the ISO-K flange's rim groove and an M8 screw into the tapped ISO-F face pulls
# the K flange onto the centering ring. Body size agent-proposed (no Lesker drawing), confidence low; M8 thread
# from the spec table. Frame: the joint's, with the ISO-F face at z = 0 and the screw axis at x = 0.
DATUMS = dict(f_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                          note="tapped ISO-F face; screw axis at x = 0, the claw reaches toward -x (flange center)"))
WIDTH, BODY_T, OUTER = 18.0, 10.0, 9.0      # claw width, body thickness, body end beyond the screw axis (agent-proposed)
SCREW_L = 30.0                              # M8 x 30 hex screw (agent-proposed; Lesker's bolted kit HBKM8X30-4 is 30 long)


def _box(x0, x1, z0, z1, w=WIDTH):
    return cq.Workplane("XY").box(x1 - x0, w, z1 - z0).translate(((x0 + x1) / 2, 0, (z0 + z1) / 2))


def groove_z(gap: float, k_t: float) -> float:
    """Claw-groove center above the ISO-F face (vacuum_flanges.iso_k_flange: k_t/2 + 1.0 behind the K face)."""
    return gap + k_t / 2 + 1.0


def reconstruction(gap: float = 8.0, k_t: float = 11.938, reach: float = 7.5) -> cq.Workplane:
    """Claw for a joint whose ISO-K face sits `gap` above the ISO-F face; the K flange's rim is `reach` mm
    inside the screw axis (ISO-F bolt circle radius minus ISO-K radius)."""
    zg = groove_z(gap, k_t)
    xk = -reach
    tongue = _box(xk - 0.8, xk + 0.5, zg - 1.5, zg + 1.5)          # in the groove (radius 2.2): 0.55 mm to spare
    body = _box(xk + 0.5, OUTER, zg - 1.5, zg - 1.5 + BODY_T)
    foot = _box(4.6, OUTER, 0.0, zg - 1.5)                          # rests on the ISO-F face outside the screw
    claw = tongue.union(body).union(foot).cut(cq.Workplane("XY").circle(4.5).extrude(60).translate((0, 0, -5)))
    z_head = zg - 1.5 + BODY_T
    engaged = SCREW_L - z_head                                       # thread length in the tapped hole
    screw = F.metric_hex_bolt("M8", z_head).translate((0, 0, z_head))
    screw = screw.union(cq.Workplane("XY").circle(6.8 / 2 - 0.01).extrude(-engaged))   # drawn at the tap drill
    return claw.union(screw)


def engagement(gap: float = 8.0, k_t: float = 11.938) -> float:
    """M8 thread engaged in the ISO-F face, mm."""
    return SCREW_L - (groove_z(gap, k_t) - 1.5 + BODY_T)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
