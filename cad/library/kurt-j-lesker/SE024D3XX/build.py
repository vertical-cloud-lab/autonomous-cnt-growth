"""Kurt J. Lesker SE024D3XX: HUMPHREY SOLENOID VALVE, 3-WAY, 24 VDC, 1/8 NPSF PORTS (pilot for the pneumatic angle valve).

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

VENDOR, PN = "kurt-j-lesker", "SE024D3XX"

# Envelope only: 3-way 24 VDC, 1/8 NPSF, 4.5 W (Lesker spec table). Size agent-proposed (no drawing):
# a 25 mm square body with a 30 mm coil on top; confidence low.
DATUMS = dict(base=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0], note="mounting face"))


def reconstruction() -> cq.Workplane:
    body = cq.Workplane("XY").box(25, 25, 30).translate((0, 0, 15))
    coil = cq.Workplane("XY").circle(15).extrude(32).translate((0, 0, 30))
    ports = cq.Workplane("YZ").circle(4.8).extrude(40).translate((-20, 0, 12))
    return body.union(coil).union(ports)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
