"""Kurt J. Lesker RF450X275: REDUCING FLANGE, 4-1/2" OD X 2-3/4" FLANGE.

Reconstruction from Lesker's public part page (spec table and dimensional drawing RF450X275.svg); every dimension's source and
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

VENDOR, PN = "kurt-j-lesker", "RF450X275"

T = 17.272           # thickness 0.68 in. (Lesker spec table)
BORE = 39.878        # 1.57 in. (Lesker spec table)
TAP_DEPTH = 9.5      # blind 1/4-28 holes in the 2.75 in. face: depth agent-proposed (3/8 in.)
DATUMS = dict(large_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                              note="DN63CF face, 8 clearance holes 8.433 on 92.151"),
              small_face=dict(origin=[0, 0, -T], normal=[0, 0, -1], xref=[1, 0, 0],
                              note="DN40CF face, 6 blind tapped 1/4-28 on 58.725"))


def reconstruction() -> cq.Workplane:
    big = V.cf_flange("DN63CF", bore=BORE)
    small = V.flip(V.cf_flange("DN40CF", bore=BORE, thickness=T, tapped=True, blind_tap_depth=TAP_DEPTH,
                               od=V.CF["DN63CF"]["od"]), -T)
    out = big.intersect(small.union(cq.Workplane("XY").workplane(offset=-T + 4.0).circle(60).extrude(T)))
    holes = (cq.Workplane("XY").pushPoints(V.cf_hole_points("DN40CF")).circle(V.CF["DN40CF"]["tap_drill"] / 2)
             .extrude(TAP_DEPTH).translate((0, 0, -T)))                 # blind 1/4-28, from the small face
    return out.cut(holes)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
