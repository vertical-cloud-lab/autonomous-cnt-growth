"""MKS Instruments AA01A13TGAS3B00000: alpha-Baratron AA01A capacitance manometer, 1000 Torr, KF16 (NW-KF-16),
0.25 % of reading, 15-30 VDC in, 0-10 VDC out, 15-pin D-sub with screw locks (sold by Kurt J. Lesker under the
same number).

Reconstruction run 13 (2026-12-10), by feature, from MKS's public dimensional drawing a-baratron-AA01-DIM.pdf (the
same vector drawing as Lesker's DWG-IG-a-baratron-AA01.svg and the data sheet's page 2). Every printed dimension
is used as printed; features the drawing shows but does not dimension are measured on the vector paths at each
view's own scale (end view 0.8047 mm per unit, from the 2.56 in. diameter and the 1.312 in. D-sub jack-screw
pitch; NW-KF-16 side view 0.8134 mm per unit, from 2.94 + 1.59 in. and the 30.0 mm KF16 flange). Neither MKS
nor Lesker lists a 3D model for the AA01A (checked 2026-12-10). See RECONSTRUCTION.md and part.yaml.

Frame (mm): KF16 sealing face at z = 0 facing -z; port, body and connector along +z. +y points to the D-sub
side of the rear face (12 o'clock in MKS's end view); +x is to the right in that end view (seen from behind,
from +z), so the RUN LED is at -x and the ZERO button at +x.
Growth BOM row G45 is an option (qty 0): this part is in the library, not placed in the model.
"""
import math
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "standards"))
import vacuum_flanges as V  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "mks-instruments", "AA01A13TGAS3B00000"
IN = 25.4

# ---- printed on the drawing
BODY_D, BODY_L = 65.0, 74.7      # 2.56 in. [65], 2.94 in. [74.7]
PORT_TUBE_END = 40.4             # 1.59 in. [40.4]: body face to the tube end (the extension line lands on the
                                 # tube end inside the KF16 flange, as in the straight-tube and NW-KF-25 views)
CONN_PROUD = 0.20 * IN           # .20 in. [5]: D-sub shell proud of the rear face (5.08: the drawing gives
                                 # inches, mm referenced, so [5] is the rounded reference; issue 48)
TUBE_OD = 0.50 * IN              # STRAIGHT TUBE .50 O.D. (data sheet: 1/2 in. (12.7 mm) OD tube)
# ---- measured on the drawing's NW-KF-16 view (0.8134 mm/unit)
FACE_BEYOND_TUBE = 2.5           # drawn KF16 sealing face 3.1 units beyond the tube end (see part.yaml)
PORT_L = PORT_TUBE_END + FACE_BEYOND_TUBE   # 42.9: body face to the KF16 sealing face
TUBE_WALL = 0.89                 # hatched wall 1.1 units (0.035 in. tube wall)
KF_HUB_D = 14.9                  # flange taper ends at 9.15 units from the axis
KF_CB = dict(d=17.2, depth=3.2, lip_r=7.12, lip_depth=2.5)  # face recess and the tube's weld lip (section)
BOSS = dict(d=14.2, h=0.8)       # boss on the body face where the tube enters (17.4 x 1.0 units)
FRONT_CH = 0.6                   # front outer edge chamfer (0.8 units)
# ---- measured on the drawing's end view (0.8047 mm/unit) and the side view
REAR_R = 2.1                     # rear edge round: tangent line 2.6 units in (both views)
LABEL = dict(d=59.9, t=0.15)     # rear label disc (circle r = 37.2 units; side view 0.2 units proud)
RIB = dict(a=11.59, b=14.81, end_from_rear=15.3)  # flat-topped ribs at +-y: top half-width a (14.4 units),
                                 # half-width b where the sloped sides meet the cylinder (18.4 units), flat top
                                 # tangent to the 65 mm cylinder; rounded end centered 18.8 units (side view)
                                 # from the rear face, so the base reaches the rear edge round
SPLIT = dict(w=0.9, depth=1.9)   # half-shell joint at +-x (3 and 9 o'clock): 1.1 units wide, marks 2.4 deep
DSUB = dict(y=9.9, w=27.42, h=9.25, wall=0.45, r_top=3.45, r_bot=2.96, side_deg=10.0,
            pitch=0.109 * IN, row_top=1.3, row_bot=-1.5, pin_d=1.0, insul=0.8, pin_tip=4.3)
# male DA-15 shell, narrow side (7 pins) toward +y: base trapezoid w x h before the corner rounds, 10-degree
# sides (MIL-DTL-24308), fitted to the drawn outline at 92 heights (rms width error 0.05 mm, max 0.10 mm)
FLANGE = dict(w=27.8, h=10.9, r=1.3, ear_h=5.87, ear_r=2.96, t=0.0, groove=0.25)  # connector flange outline,
                                 # flush with the label (no step in the side view): drawn as a 0.25 mm engraved line
JACK = dict(pitch=1.312 * IN, af=3 / 16 * IN, top=5.2, tap_d=2.26, tap_l=4.0)  # 4-40 hex jack screws
LED = dict(x=-12.1, y=-1.25, bezel_d=3.9, d=2.8, h=0.5)       # RUN LED: bezel and lens circles (end view),
                                                              # dome 3.4 x 0.6 units (side view)
ZERO = dict(x=7.56, y=-15.4, d=1.6, depth=2.0, button=1.2)    # recessed ZERO push button (pin hole)

Z_FACE = PORT_L                  # body front face
Z_REAR = PORT_L + BODY_L         # 117.6
R = BODY_D / 2

DATUMS = dict(kf_face=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0],
                           note="KF16 sealing face; body along +z; +y toward the D-sub (12 o'clock)"),
              rear=dict(origin=[0, 0, round(Z_REAR, 2)], normal=[0, 0, 1], xref=[1, 0, 0],
                        note="rear face: D-sub (center y = +9.9), RUN LED, ZERO button; the D-sub shell and "
                             "jack screws stand 5.0 to 5.2 mm proud; leave about 60 mm for the plug and cable bend"))


def _body() -> cq.Workplane:
    """65 mm shell: front chamfer, rear round, label disc; the two flat-topped ribs; the half-shell joints."""
    zf, zr, rr, c = Z_FACE, Z_REAR, REAR_R, FRONT_CH
    w = (cq.Workplane("XZ").moveTo(0, zf).lineTo(R - c, zf).lineTo(R, zf + c).lineTo(R, zr - rr)
         .threePointArc((R - rr + rr * math.cos(math.radians(45)), zr - rr + rr * math.sin(math.radians(45))),
                        (R - rr, zr))
         .lineTo(0, zr).close())
    body = w.revolve(360, (0, 0, 0), (0, 1, 0))
    body = body.union(libcad.cyl(LABEL["d"] / 2, zr - 0.01, zr + LABEL["t"]))
    # ribs: the top outline (half-width a, rounded end) on the plane tangent to the cylinder, extruded toward
    # the axis with the draft that brings the sides to half-width b where they meet the cylinder
    a, b = RIB["a"], RIB["b"]
    zc = zr - RIB["end_from_rear"]
    h_meet = R - math.sqrt(R * R - b * b)
    draft = math.degrees(math.atan((b - a) / h_meet))
    pl = cq.Plane(origin=(0, R, 0), xDir=(1, 0, 0), normal=(0, -1, 0))   # local y = +z (part)
    top = (cq.Workplane(pl).moveTo(-a, zf - 2).lineTo(a, zf - 2).lineTo(a, zc)
           .threePointArc((0, zc + a), (-a, zc)).close()
           .extrude(7.0, taper=-draft))
    clip = libcad.box(-R - 5, R + 5, 0, R + 5, zf, zr - rr)
    rib = top.intersect(clip)
    for ang in (0, 180):
        body = body.union(rib.rotate((0, 0, 0), (0, 0, 1), ang))
    for sx in (-1, 1):                              # joint between the two half-shells at 3 and 9 o'clock
        x0 = R - SPLIT["depth"] if sx > 0 else -R - 1
        x1 = R + 1 if sx > 0 else -R + SPLIT["depth"]
        body = body.cut(libcad.box(x0, x1, -SPLIT["w"] / 2, SPLIT["w"] / 2, zf - 1, zr + 1))
    return body


def _dsub_outline(wp: cq.Workplane, grow: float = 0.0) -> cq.Workplane:
    """Closed D outline (narrow side toward +y) on a workplane centered on the D."""
    hw_b = DSUB["w"] / 2 + grow
    h = DSUB["h"] / 2 + grow
    hw_t = hw_b - DSUB["h"] * math.tan(math.radians(DSUB["side_deg"]))
    return wp.polyline([(-hw_b, -h), (hw_b, -h), (hw_t, h), (-hw_t, h)]).close()


def _dsub_solid(z0: float, z1: float, grow: float = 0.0) -> cq.Workplane:
    s = _dsub_outline(cq.Workplane("XY").workplane(offset=z0).center(0, DSUB["y"]), grow).extrude(z1 - z0)
    try:
        s = s.edges("|Z and <Y").fillet(max(DSUB["r_bot"] + grow, 0.2))
        s = s.edges("|Z and >Y").fillet(max(DSUB["r_top"] + grow, 0.2))
    except Exception:  # noqa: BLE001 - keep the sharp D if a fillet fails
        pass
    return s


def _flange_outline(z0: float, z1: float, grow: float = 0.0) -> cq.Workplane:
    """Connector flange outline: central rounded rectangle and two ears that end in half circles around the
    jack screws (39.3 mm overall, the DA shell's flange width)."""
    f, xs, g = FLANGE, JACK["pitch"] / 2, grow
    out = (cq.Workplane("XY").workplane(offset=z0).center(0, DSUB["y"])
           .rect(f["w"] + 2 * g, f["h"] + 2 * g).extrude(z1 - z0).edges("|Z").fillet(f["r"] + g))
    for sx in (-1, 1):
        ear = (cq.Workplane("XY").workplane(offset=z0).center(sx * (xs + f["w"] / 2) / 2, DSUB["y"])
               .rect(xs - f["w"] / 2 + 0.02, f["ear_h"] + 2 * g).extrude(z1 - z0))
        out = out.union(ear).union(libcad.cyl(f["ear_r"] + g, z0, z1, sx * xs, DSUB["y"]))
    return out


def _connector() -> cq.Workplane:
    """DA-15 male shell with its insulator and 15 pins, and the two hex jack screws."""
    zr = Z_REAR + LABEL["t"]
    f, xs = FLANGE, JACK["pitch"] / 2
    zt = Z_REAR + CONN_PROUD
    out = _dsub_solid(zr - 0.01, zt).cut(_dsub_solid(zr + DSUB["insul"], zt + 1, grow=-DSUB["wall"]))
    pins = []
    for row_y, n in ((DSUB["row_top"], 7), (DSUB["row_bot"], 8)):
        for i in range(n):
            px = (i - (n - 1) / 2) * DSUB["pitch"]
            pins.append(libcad.cyl(DSUB["pin_d"] / 2, zr + DSUB["insul"] - 0.01, Z_REAR + DSUB["pin_tip"],
                                   px, DSUB["y"] + row_y))
    for p in pins:
        out = out.union(p)
    for sx in (-1, 1):                               # 4-40 hex jack screws (3/16 in. hex) with tapped holes
        hx = (cq.Workplane("XY").workplane(offset=zr + f["t"] - 0.01).center(sx * xs, DSUB["y"])
              .polygon(6, JACK["af"] / math.cos(math.radians(30))).extrude(Z_REAR + JACK["top"] - zr - f["t"] + 0.01))
        hx = hx.rotate((sx * xs, DSUB["y"], 0), (sx * xs, DSUB["y"], 1), 30)   # flats vertical (end view)
        hx = hx.edges(">Z").chamfer(0.3)
        hx = hx.cut(libcad.cyl(JACK["tap_d"] / 2, Z_REAR + JACK["top"] - JACK["tap_l"], Z_REAR + JACK["top"] + 1,
                               sx * xs, DSUB["y"]))
        out = out.union(hx)
    return out


def _panel(body: cq.Workplane) -> cq.Workplane:
    """RUN LED in its bezel hole and the recessed ZERO button."""
    zr = Z_REAR + LABEL["t"]
    body = body.cut(libcad.cyl(LED["bezel_d"] / 2, zr - 0.3, zr + 1, LED["x"], LED["y"]))
    rd, hd = LED["d"] / 2, LED["h"]
    rs = (rd * rd + hd * hd) / (2 * hd)              # sphere radius of the dome cap
    dome = cq.Workplane("XY").newObject([cq.Solid.makeSphere(rs, cq.Vector(LED["x"], LED["y"], zr + hd - rs))])
    dome = dome.intersect(libcad.cyl(rd, zr - 0.3, zr + hd + 0.01, LED["x"], LED["y"]))
    body = body.union(dome).union(libcad.cyl(rd, zr - 0.3, zr, LED["x"], LED["y"]))
    body = body.cut(libcad.cyl(ZERO["d"] / 2, zr - ZERO["depth"], zr + 1, ZERO["x"], ZERO["y"]))
    body = body.union(libcad.cyl(ZERO["d"] / 2 - 0.15, zr - ZERO["depth"] - 0.01, zr - ZERO["button"],
                                 ZERO["x"], ZERO["y"]))
    return body


def _port() -> cq.Workplane:
    """KF16 flange (face at z = 0, facing -z) as drawn, the 1/2 in. tube and the boss on the body face."""
    fl = V.flip(V.kf_flange("KF16", KF_HUB_D, TUBE_OD - 2 * TUBE_WALL), 0.0)
    cb = KF_CB
    fl = fl.cut(libcad.ring(cb["d"] / 2, cb["lip_r"], -0.01, cb["depth"]))          # ring recess
    fl = fl.cut(libcad.ring(cb["lip_r"], TUBE_OD / 2 - TUBE_WALL, -0.01, cb["lip_depth"]))  # to the tube end
    tube = libcad.ring(TUBE_OD / 2, TUBE_OD / 2 - TUBE_WALL, cb["lip_depth"], Z_FACE - BOSS["h"] + 0.01)
    boss = libcad.ring(BOSS["d"] / 2, TUBE_OD / 2 - TUBE_WALL, Z_FACE - BOSS["h"], Z_FACE + 0.01)
    return fl.union(tube).union(boss)


def reconstruction() -> cq.Workplane:
    body = _panel(_body())
    zr, g = Z_REAR + LABEL["t"], FLANGE["groove"] / 2        # flange outline engraved 0.1 mm into the label
    body = body.cut(_flange_outline(zr - 0.1, zr + 0.1, g).cut(_flange_outline(zr - 0.2, zr + 0.2, -g)))
    return body.union(_port()).union(_connector())


def build(source: str = "auto", **kw):
    """(Workplane, source used): MKS's model from cad/vendor-cache/ if part.yaml ever lists one, else the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    wp = build()[0]
    bb = wp.val().BoundingBox()
    print(PN, "x", round(bb.xmin, 2), round(bb.xmax, 2), "y", round(bb.ymin, 2), round(bb.ymax, 2),
          "z", round(bb.zmin, 2), round(bb.zmax, 2), "valid", wp.val().isValid(), "solids", len(wp.solids().vals()))
