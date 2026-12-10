"""Kurt J. Lesker AGV0250PVIF: GATE VALVE, PNEUMATIC, ALUMINUM, 2.5 IN., ISO63-F FLANGES, 24 VDC SOLENOID, POSITION INDICATORS.

Reconstruction from Lesker's public part page (spec table and dimensional drawing AGV0250PVIF.svg); every dimension's source and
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

VENDOR, PN = "kurt-j-lesker", "AGV0250PVIF"

# Dimensions marked "drawing" are read off Lesker's to-scale drawing AGV0250PVIF.svg at 0.367 mm per pixel of
# a 1000 px render (scale from the stated 130 mm flange OD; the stated 425 mm height checks it to 0.3 %).
F2F = 60.0           # face to face, 2.36 in. (drawing, stated)
FLANGE_OD = 130.05   # ISO63-F (spec table)
H_TOTAL = 425.0      # flange bottom to the top of the actuator, 16.73 in. (drawing, stated)
BORE = 66.8          # through bore (drawing, measured)
BODY_TOP = 65.3      # top of the rectangular lower body above the bore axis (drawing)
BONNET = dict(y0=65.3, y_wide=124.0, y1=155.2, w0=130.0, w1=102.8, depth=38.5)   # tapered bonnet (drawing)
HOUSING = dict(y0=155.2, y1=201.0, w=94.0, depth=72.0)        # actuator housing block (drawing)
CYL = dict(y0=201.0, y1=337.6, d=72.0)                         # pneumatic cylinder (drawing, both views)
CAP = dict(y0=337.6, y1=H_TOTAL - FLANGE_OD / 2, d=72.0)      # top cap (drawing)
INDICATOR = dict(x0=-60.0, x1=-15.8, y0=346.0, d=13.0)         # position-indicator housing on the cap (drawing)
SOLENOID = dict(x0=47.0, x1=70.0, y0=159.0, y1=194.0, depth=30.0)  # solenoid valve block (drawing; depth assumed)
GATE_D, GATE_T, TRAVEL = 80.0, 9.0, 80.0   # gate disc and stroke: agent-proposed (internals not on the drawing)
TAP_DEPTH = 12.0     # M8 tapped holes in each face, 4 on 110 mm (ISO 1609): depth agent-proposed
DATUMS = dict(face_a=dict(origin=[0, 0, F2F / 2], normal=[0, 0, 1], xref=[1, 0, 0],
                          note="ISO63-F tapped face, 4 x M8 on 110 at 45 deg from xref; open side"),
              face_b=dict(origin=[0, 0, -F2F / 2], normal=[0, 0, -1], xref=[1, 0, 0],
                          note="ISO63-F tapped face, 4 x M8 on 110 at 45 deg from xref"),
              bonnet_up=dict(origin=[0, 0, 0], normal=[0, 1, 0], xref=[1, 0, 0],
                             note="bore axis is z; bonnet and actuator along +y"))


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def reconstruction(part: str = "body", open: bool = False) -> cq.Workplane:
    if part == "gate":
        lift = TRAVEL if open else 0.0
        return cq.Workplane("XY").circle(GATE_D / 2).extrude(GATE_T).translate((0, lift, -GATE_T / 2))
    R, h = FLANGE_OD / 2, F2F / 2
    body = cq.Workplane("XY").circle(R).extrude(F2F).translate((0, 0, -h))
    body = body.union(_box(-R, R, 0, BODY_TOP, -h, h))
    b = BONNET
    prof = (cq.Workplane("XY").polyline([(-b["w0"] / 2, b["y0"]), (b["w0"] / 2, b["y0"]), (b["w0"] / 2, b["y_wide"]),
                                         (b["w1"] / 2, b["y1"]), (-b["w1"] / 2, b["y1"]), (-b["w0"] / 2, b["y_wide"])])
            .close().extrude(b["depth"]).translate((0, 0, -b["depth"] / 2)))
    body = body.union(prof)
    hs = HOUSING
    body = body.union(_box(-hs["w"] / 2, hs["w"] / 2, hs["y0"], hs["y1"], -hs["depth"] / 2, hs["depth"] / 2))
    for c in (CYL, CAP):
        body = body.union(cq.Workplane("XZ").circle(c["d"] / 2).extrude(-(c["y1"] - c["y0"])).translate((0, c["y0"], 0)))
    i = INDICATOR
    body = body.union(cq.Workplane("YZ").circle(i["d"] / 2).extrude(i["x1"] - i["x0"]).translate((i["x0"], i["y0"] + i["d"] / 2, 0)))
    s = SOLENOID
    body = body.union(_box(s["x0"] - 0.5, s["x1"], s["y0"], s["y1"], -s["depth"] / 2, s["depth"] / 2))
    # bore, gate pocket (gate travels up into the bonnet), tapped holes
    body = body.cut(cq.Workplane("XY").circle(BORE / 2).extrude(F2F + 2).translate((0, 0, -h - 1)))
    body = body.cut(_box(-GATE_D / 2 - 1.5, GATE_D / 2 + 1.5, -GATE_D / 2 - 1.5, TRAVEL + GATE_D / 2 + 1.5,
                         -GATE_T / 2 - 0.75, GATE_T / 2 + 0.75))
    import math
    pts = [(55.0 * math.cos(math.radians(45 + 90 * k)), 55.0 * math.sin(math.radians(45 + 90 * k))) for k in range(4)]
    # face counterbores for the ISO63 centering ring's inner lip (as cad/library/standards iso_f_flange)
    cb_r, cb_d = V.ISO["ISO63"]["ring_lip"] / 2 + 0.25, 2.0
    body = body.cut(cq.Workplane("XY").circle(cb_r).extrude(cb_d + 0.01).translate((0, 0, h - cb_d)))
    body = body.cut(cq.Workplane("XY").circle(cb_r).extrude(cb_d + 0.01).translate((0, 0, -h - 0.01)))
    for zf, sgn in ((h, -1), (-h, 1)):
        holes = cq.Workplane("XY").pushPoints(pts).circle(6.8 / 2).extrude(TAP_DEPTH)
        body = body.cut(holes.translate((0, 0, zf - TAP_DEPTH)) if sgn < 0 else holes.translate((0, 0, zf)))
    return body


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
