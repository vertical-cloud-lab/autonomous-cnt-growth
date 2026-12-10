"""Kurt J. Lesker VPZL-450: VIEWPORT,ZERO-LENGTH,4-1/2"UHV.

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

VENDOR, PN = "kurt-j-lesker", "VPZL-450"

T = 17.272           # flange thickness: DN63CF standard (Lesker F0450X000N spec table); not on the VPZL page
VIEW = 65.0          # clear view, 2.56 in. (Lesker spec table)
GLASS_T = 3.5        # Kodial window 0.140 in. (Lesker spec table)
GLASS_D, SLEEVE_OD, GLASS_Z = 71.0, 75.0, -12.0   # window disc, Kovar sleeve, window depth: agent-proposed
DATUMS = dict(cf_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="DN63CF face (vacuum side)"),
              air_face=dict(origin=[0, 0, -T], normal=[0, 0, -1], xref=[1, 0, 0], note="air-side face, camera side"),
              window=dict(origin=[0, 0, GLASS_Z], normal=[0, 0, 1], xref=[1, 0, 0], note="vacuum face of the glass"))


def reconstruction(part: str = "both") -> cq.Workplane:
    fl = V.cf_flange("DN63CF", bore=VIEW)
    fl = fl.cut(cq.Workplane("XY").workplane(offset=-T - 1).circle(SLEEVE_OD / 2 + 0.3).extrude(T + 1 - 4.0))
    sleeve = V.tube(SLEEVE_OD, GLASS_D, -T + 0.5, -4.5)
    glass = cq.Workplane("XY").workplane(offset=GLASS_Z - GLASS_T).circle(GLASS_D / 2 - 0.05).extrude(GLASS_T)
    flange = fl.union(sleeve)
    if part == "flange":
        return flange
    if part == "glass":
        return glass
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(flange.solids().vals() + glass.solids().vals())])


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
