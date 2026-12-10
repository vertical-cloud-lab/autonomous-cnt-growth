"""Kurt J. Lesker C41411000: VALVE,RIGHT-ANGLE,PVPK,PV40PKA AL,EP,BELLOWS SEALED (Pfeiffer Vacuum PV 40 PKA), KF40.

Reconstruction from Lesker's public part page (spec table and dimensional drawing C41411000.svg); every dimension's source and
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

VENDOR, PN = "kurt-j-lesker", "C41411000"

# Stated on the drawing: axial face to side-port axis A, side-port face to body axis A, overall height H.
# Body block width W stated (76.2 mm); block height split, neck and cap read off the drawing to scale.
A, H, W = 65.0, 200.6, 76.2
FL = "KF40"
NECK_OD = 41.0         # port tubes: the drawing reads 41.3 +- 0.4; drawn at 41.0 so the shared QF40-150-C clamp lip (41.2) clears it
NECK_L = 0.15 * H        # axial neck below the block (drawing proportion 21/171)
CAP_H = 0.15 * H         # actuator cap above the block (drawing proportion 26/171)
DATUMS = dict(port_axial=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0],
                              note=FL + " face, bottom; the poppet seals here (valve seat side)"),
              port_side=dict(origin=[A, 0, A], normal=[1, 0, 0], xref=[0, 1, 0], note=FL + " face, side"),
              actuator_up=dict(origin=[0, 0, H], normal=[0, 0, 1], xref=[1, 0, 0], note="top of the actuator"))


def reconstruction() -> cq.Workplane:
    from libload import place
    kd = V.kf_flange_depth(FL, NECK_OD)
    f0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
    bore = NECK_OD - 3.2
    axial = place(V.kf_flange(FL, NECK_OD, bore), f0, at=(0, 0, 0), normal=(0, 0, -1), xref=(1, 0, 0))
    axial = axial.union(V.tube(NECK_OD, bore, kd - 0.01, NECK_L + 0.01))
    block = cq.Workplane("XY").box(W, W, H - NECK_L - CAP_H).translate((0, 0, NECK_L + (H - NECK_L - CAP_H) / 2))
    cap = cq.Workplane("XY").circle(W * 0.42).extrude(CAP_H).translate((0, 0, H - CAP_H))
    side = place(V.kf_flange(FL, NECK_OD, bore), f0, at=(A, 0, A), normal=(1, 0, 0), xref=(0, 1, 0))
    side = side.union(cq.Workplane("YZ").circle(NECK_OD / 2).extrude(A - kd - W / 2 + 0.02).translate((W / 2 - 0.01, 0, A)))
    body = axial.union(block).union(cap).union(side)
    body = body.cut(cq.Workplane("XY").circle(bore / 2).extrude(A).translate((0, 0, -1)))
    return body.cut(cq.Workplane("YZ").circle(bore / 2).extrude(A + 1).translate((0, 0, A)))


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
