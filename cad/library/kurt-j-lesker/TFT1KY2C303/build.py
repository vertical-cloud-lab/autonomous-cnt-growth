"""Kurt J. Lesker TFT1KY2C303: THERMOCOUPLE FEEDTHROUGH, SINGLE ENDED, 1 PAIR TYPE K, MINI PLUG STYLE ATM CONNECTOR, (2) 0.094" (2.4MM) COPPER CONDUCTORS, 30 AMPS PER PIN, ON A DN40CF (2.75" OD) FLANGE.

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

VENDOR, PN = "kurt-j-lesker", "TFT1KY2C303"

# Flange: DN40CF standard (Lesker F0275X000N spec table). Pins, insulators, connector housing and lengths:
# agent-proposed from the title (2 copper conductors 2.4 mm, 1 type K pair, mini plug); no drawing on the page.
PIN_D, PIN_L_VAC, PITCH = 2.39, 60.0, 9.5
DATUMS = dict(face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                        note="DN40CF vacuum face; conductors and the TC pair stand up along +z"),
              air_side=dict(origin=[0, 0, -12.7], normal=[0, 0, -1], xref=[1, 0, 0], note="connector side"))


def reconstruction() -> cq.Workplane:
    t = V.CF["DN40CF"]["t"]
    fl = V.cf_flange("DN40CF", bore=0.0)
    out = fl
    pins = [(-PITCH, 0), (PITCH, 0)]                 # copper power conductors
    tcs = [(0, PITCH * 0.8), (0, -PITCH * 0.8)]       # type K pair
    for (x, y) in pins + tcs:
        d = PIN_D if (x, y) in pins else 1.3
        ins = cq.Workplane("XY").circle(3.2).extrude(8.0).translate((x, y, -1.0))       # ceramic insulator
        pin = cq.Workplane("XY").circle(d / 2).extrude(PIN_L_VAC + t + 25).translate((x, y, -t - 25))
        out = out.union(ins).union(pin)
    housing = cq.Workplane("XY").circle(14.0).extrude(22.0).translate((0, 0, -t - 22.0))
    plug = cq.Workplane("XY").box(16, 7, 14).translate((0, 0, -t - 22.0 - 7.0))
    return out.union(housing).union(plug)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
