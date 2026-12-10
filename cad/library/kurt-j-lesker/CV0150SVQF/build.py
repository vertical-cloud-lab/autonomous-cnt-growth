"""Kurt J. Lesker CV0150SVQF: EXHAUST CHECK VALVE, 316L SS, KF40 (1.5 IN.), VITON SEAL, 7 MBAR MINIMUM RELIEF.

Reconstruction run 13 (2026-12-10). Outer profile from Lesker's to-scale vector drawing CV0150SVQF.svg (one side
view; 80 mm face to face and 66 mm OD stated) at 0.28551 mm per drawing unit (80 mm between the extension lines at
x = 71.9 and 352.1; the stated 66 mm OD then reads 66.01). Checked against, and completed from, the mesh behind
Lesker's product-page 3D viewer (the maker's CAD; decoded in /tmp, check only, not committed): flow arrow and
"KF40" marks, four wrench flats on the thin ring, port bores and the 32 mm seat hole. The CAD's arrow points from
the six-pad end to the 66 mm nut end, so the six-pad end is the inlet: the drawing-frame profile below (nut end at
z' = 0) is turned end for end by _flip(). Chambers, poppet and spring stay agent-proposed (the CAD is an open
shell inside), sized so the solid weighs what Lesker states. part.yaml gives each number's source and confidence.
Lesker's STEP is behind a login, so it is not used here: a person can save it in
cad/vendor-cache/kurt-j-lesker/<part number>/, list it in part.yaml `vendor_cad.files` (file and sha256), and
build() will return it instead.
Frame: mm; axis along z, inlet KF40 face (six-pad end) at z = 0 facing +z, outlet face (66 mm nut end) at z = -L
facing -z, flow along -z; one of the six wrench pads points along +x. See DATUMS.
"""
import math
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "CV0150SVQF"
S = 80.0 / 280.2       # mm per drawing unit (0.28551)

L = 80.0               # flange face to flange face, 3.15 in. / 80 mm (drawing, stated)
BODY_D = 66.0          # largest body section, 2.60 in. / 66 mm (drawing, stated; reads 66.01)
KF_OD = 54.99          # KF40 flange OD as drawn (Lesker spec table: 54.86, 2.16 in.)
NECK_OD_DRAWN = 42.60  # where the 15-degree flange taper meets the neck, as drawn
# Kept at 41.0 (not the drawn 42.6) so the shared QF40-150-C clamp model (lip 41.2) clears it; build(neck_od=42.6)
# gives the drawing-true neck for checks.
NECK_OD = 41.0
FLOW = "inlet_face -> outlet_face"
TAPER = 15.0           # KF back taper, degrees from the face plane (drawing: 14.95)

# outer sections in the DRAWING frame (z' from the 66 mm nut end, negative into the valve), radii in mm, read off the
# drawing; _flip() turns them end for end into the part frame
RIM = dict(face_r=26.981, od_z=(-0.485, -2.198), taper_r=26.752, taper_z=-3.198,
           face_arc=(27.323, -0.200), back_arc=(27.266, -2.798))          # flange rim with its two edge rounds
NECK_Z = -9.993                       # inlet neck ends at the thin ring
RING = dict(r=32.784, z=(-9.993, -14.989))                               # thin ring, 65.57 dia x 5.0
NUT = dict(r=33.005, z=(-15.475, -29.979), cham_r=32.491)               # 66.0 section, 0.5 chamfer at the parting line
CH45_Z = -31.635                      # 45-degree chamfer from 66.0 down to the 62.7 body
BODY_R = 31.349                       # 62.70 dia body
CONE = dict(z0=-68.009, z1=-70.007, r1=27.866)                           # 60-degree end cone, end face at z1
# six raised wrench pads (a hex seat, 64.70 across flats) on the body's far end in the drawing frame (the inlet end
# in the part frame), 10.0 wide, 60-degree ends
PADS = dict(n=6, flat_r=32.348, half_w=4.996, z0=-60.414, z_flat0=-60.985, z_flat1=-67.409)
KF_CB = (41.40, 2.0)                  # face counterbore for the centering ring lip (Lesker KF note Fig. 6C; depth proposed)

# four wrench flats on the thin ring (CAD: 64.50 across flats, 15.5 wide, over the ring's full 5.0 height); phi0 is
# the first flat's angle in the drawing frame
RING_FLATS = dict(flat_r=32.25, half_w=7.74, phi0=22.5)

# raised marks on the body (CAD), part frame: a flow arrow pointing to the outlet and "KF40" reading along the flow
MARK = dict(arrow_theta=-90.0, arrow_z=(-25.75, -35.75, -40.0), shaft_w=2.41, head_w=4.8, arrow_top=31.65,
            text="KF40", text_theta=-79.55, text_z=-32.875, text_len=11.75, base_r=31.30)

# flow path, part frame (inlet = six-pad end at z = 0). Ports from the CAD's mesh; chambers agent-proposed (the
# CAD's body is an open shell inside), sized so the solid weighs what Lesker states
PORT_IN = dict(cb=(41.1, 2.6), bore=38.8, cone_z=(-6.0, -9.0), seat_d=32.0)    # seat hole 32 dia to z = -12.5
PORT_OUT = dict(cb=(42.0, 2.3), bore=38.4)                                      # nut piece, outlet end
BORE = 35.0                           # legacy name: KF40 tube ID class (no longer cut)
POPPET_CHAMBER = dict(d=52.0, z=(-12.5, -31.0))    # seat at z = -12.5 (end of the 32 mm hole), CAD
SPRING_CHAMBER = dict(d=50.7, z=(-31.0, -66.0))
POPPET = dict(d=46.0, t=3.0, stem_d=10.0, stem_len=22.0, oring_cs=2.5)
SPRING = dict(d=44.0, wire=1.0, turns=6, z=(-15.0, -66.0))
STROKE = 8.0         # poppet lift when fully open (agent-proposed: the curtain pi x 32 x L equals the 32 mm seat
                     # hole's area at L = d / 4 = 8; flow pushes the poppet toward -z, away from the seat)

DATUMS = dict(inlet_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0], note="KF40, flow enters here"),
              outlet_face=dict(origin=[0, 0, -L], normal=[0, 0, -1], xref=[1, 0, 0], note="KF40, flow leaves here"))


def _taper_z(neck_r: float) -> float:
    return RIM["taper_z"] - (RIM["taper_r"] - neck_r) * math.tan(math.radians(TAPER))


def _outer(neck_od: float) -> cq.Workplane:
    """Solid of revolution of the outer profile (no bore), from the drawing's top half."""
    nr = neck_od / 2
    zt = _taper_z(nr)
    w = (cq.Workplane("XZ").moveTo(0, 0).lineTo(RIM["face_r"], 0)
         .threePointArc(RIM["face_arc"], (KF_OD / 2, RIM["od_z"][0])).lineTo(KF_OD / 2, RIM["od_z"][1])
         .threePointArc(RIM["back_arc"], (RIM["taper_r"], RIM["taper_z"])).lineTo(nr, zt).lineTo(nr, NECK_Z)
         .lineTo(RING["r"], RING["z"][0]).lineTo(RING["r"], RING["z"][1]).lineTo(NUT["cham_r"], RING["z"][1])
         .lineTo(NUT["r"], NUT["z"][0]).lineTo(NUT["r"], NUT["z"][1]).lineTo(BODY_R, CH45_Z)
         .lineTo(BODY_R, CONE["z0"]).lineTo(CONE["r1"], CONE["z1"]).lineTo(nr, CONE["z1"])
         # outlet flange: mirror of the inlet flange about z = -L/2
         .lineTo(nr, -L - zt).lineTo(RIM["taper_r"], -L - RIM["taper_z"])
         .threePointArc((RIM["back_arc"][0], -L - RIM["back_arc"][1]), (KF_OD / 2, -L - RIM["od_z"][1]))
         .lineTo(KF_OD / 2, -L - RIM["od_z"][0])
         .threePointArc((RIM["face_arc"][0], -L - RIM["face_arc"][1]), (RIM["face_r"], -L))
         .lineTo(0, -L).close())
    return w.revolve(360, (0, 0, 0), (0, 1, 0))


def _pads() -> cq.Workplane:
    p = PADS
    big = p["flat_r"] + 2.0
    t60 = math.tan(math.radians(60))
    env = libcad.revolve_profile([
        (0, p["z0"]), (BODY_R, p["z0"]), (big, p["z0"] - (big - BODY_R) / t60),
        (big, p["z_flat1"] + (big - p["flat_r"]) / t60), (CONE["r1"], CONE["z1"]), (0, CONE["z1"])])
    pads = None
    for i in range(p["n"]):
        b = (libcad.box(0, p["flat_r"], -p["half_w"], p["half_w"], CONE["z1"], p["z0"])
             .rotate((0, 0, 0), (0, 0, 1), 360.0 * i / p["n"]))
        pads = b if pads is None else pads.union(b)
    return pads.intersect(env)


def _cavity() -> cq.Workplane:
    """Flow path in the part frame (inlet, the six-pad end, at z = 0): the CAD's inlet port (face counterbore,
    bore, cone down to the 32 mm seat hole), then the agent-proposed poppet and spring chambers, then the CAD's
    outlet bore through the nut piece."""
    pi, po = PORT_IN, PORT_OUT
    c = libcad.revolve_profile([(0, 1.0), (pi["cb"][0] / 2, 1.0), (pi["cb"][0] / 2, -pi["cb"][1]), (pi["bore"] / 2, -pi["cb"][1]),
                                (pi["bore"] / 2, pi["cone_z"][0]), (pi["seat_d"] / 2, pi["cone_z"][1]),
                                (pi["seat_d"] / 2, POPPET_CHAMBER["z"][0] + 0.01), (0, POPPET_CHAMBER["z"][0] + 0.01)])
    c = c.union(libcad.cyl(POPPET_CHAMBER["d"] / 2, POPPET_CHAMBER["z"][1], POPPET_CHAMBER["z"][0]))
    c = c.union(libcad.cyl(SPRING_CHAMBER["d"] / 2, SPRING_CHAMBER["z"][1], SPRING_CHAMBER["z"][0] + 0.01))
    c = c.union(libcad.cyl(po["bore"] / 2, -L + po["cb"][1] - 0.01, SPRING_CHAMBER["z"][1] + 0.01))
    c = c.union(libcad.cyl(po["cb"][0] / 2, -L - 1.0, -L + po["cb"][1]))
    return c


def _ring_flats() -> tuple:
    """Four wrench flats on the thin ring (the CAD's; they are the drawing's three 'unexplained' line pairs):
    (cut, add) in the drawing frame."""
    f = RING_FLATS
    z0, z1 = RING["z"][1], RING["z"][0]
    cut = add = None
    for i in range(4):
        a = f["phi0"] + 90.0 * i
        c = libcad.box(f["flat_r"] - 8.0, f["flat_r"] + 8.0, -f["half_w"], f["half_w"], z0, z1).rotate((0, 0, 0), (0, 0, 1), a)
        d = libcad.box(f["flat_r"] - 8.0, f["flat_r"], -f["half_w"], f["half_w"], z0, z1).rotate((0, 0, 0), (0, 0, 1), a)
        cut = c if cut is None else cut.union(c)
        add = d if add is None else add.union(d)
    return cut, add


def _flip(w: cq.Workplane) -> cq.Workplane:
    """Drawing frame (66 mm nut end at z = 0) to the part frame (six-pad end, the inlet, at z = 0): 180 degrees
    about x through z = -L/2."""
    return w.rotate((0, 0, -L / 2), (1, 0, -L / 2), 180)


def _tangent_plane(theta_deg: float, z: float) -> cq.Plane:
    """Plane tangent to the body at angle theta, origin at MARK base radius; x toward -z (the flow), y toward +theta."""
    t = math.radians(theta_deg)
    r0 = MARK["base_r"]
    return cq.Plane(origin=(r0 * math.cos(t), r0 * math.sin(t), z), xDir=(0, 0, -1), normal=(math.cos(t), math.sin(t), 0))


def marks() -> cq.Workplane:
    """Flow arrow and "KF40", raised to one flat top 0.30 above the body on the arrow's center line (the CAD
    extrudes both to the same plane, so the text stands 0.5 to 1.25 proud as the body curves away)."""
    m = MARK
    z0, z1, z2 = m["arrow_z"]
    a, b, hw, sw = z0 - z1, z0 - z2, m["head_w"] / 2, m["shaft_w"] / 2
    arrow = (cq.Workplane(_tangent_plane(m["arrow_theta"], z0))
             .polyline([(0, -sw), (a, -sw), (a, -hw), (b, 0), (a, hw), (a, sw), (0, sw)]).close()
             .extrude(m["arrow_top"] - m["base_r"]))
    t = math.radians(m["arrow_theta"])
    n = (math.cos(t), math.sin(t), 0.0)                    # arrow plane normal
    tang = (-math.sin(t), math.cos(t), 0.0)                # +theta direction on that plane
    off = m["arrow_top"] * math.tan(math.radians(m["text_theta"] - m["arrow_theta"]))
    base = 29.5                                            # text base inside the body, top on the arrow's plane
    org = (n[0] * base + tang[0] * off, n[1] * base + tang[1] * off, m["text_z"])
    fs = 5.02   # font size giving the CAD's 11.75 mm text length with the runner's fallback sans font
    try:
        text = cq.Workplane(cq.Plane(origin=org, xDir=(0, 0, -1), normal=n)).text(
            m["text"], fs, m["arrow_top"] - base, halign="center", valign="center")
        return arrow.union(text)
    except Exception:          # no font available: arrow only
        return arrow


def body(neck_od: float = NECK_OD, with_marks: bool = True) -> cq.Workplane:
    cut, add = _ring_flats()
    outer = _flip(_outer(neck_od).cut(cut).union(add).union(_pads()))
    if with_marks:
        outer = outer.union(marks())
    return outer.cut(_cavity())


def poppet_pose(open_frac: float) -> dict:
    """Poppet lift and spring length for an opening fraction (0 closed, 1 fully open at STROKE)."""
    f = max(0.0, min(1.0, open_frac))
    z0 = POPPET_CHAMBER["z"][0] - POPPET["t"] - STROKE * f
    return dict(lift_mm=round(STROKE * f, 3), spring_length_mm=round(z0 - SPRING["z"][1], 3))


def poppet(open_frac: float = 0.0) -> cq.Workplane:
    """Poppet: a disc on the seat at the end of the inlet bore, Viton O-ring on its face, guide stem toward the
    outlet (agent-proposed); open_frac 0 (closed) to 1 lifts it STROKE away from the seat, toward -z."""
    p, z = POPPET, POPPET_CHAMBER["z"][0] - STROKE * max(0.0, min(1.0, open_frac))
    disc = libcad.cyl(p["d"] / 2, z - p["t"], z - 0.3)
    stem = libcad.cyl(p["stem_d"] / 2, z - p["t"] - p["stem_len"], z - p["t"] + 0.01)
    r_or, cs = PORT_IN["seat_d"] / 2 + 2.5, p["oring_cs"] / 2   # O-ring just touching the seat face at z
    ring = cq.Workplane("XY").newObject([cq.Solid.makeTorus(r_or, cs, pnt=cq.Vector(0, 0, z - 0.05 - cs),
                                                            dir=cq.Vector(0, 0, 1))])
    return disc.union(stem).union(ring)


def spring(open_frac: float = 0.0) -> cq.Workplane:
    """Compression spring between the poppet and the outlet end wall (agent-proposed: 1.0 wire, 44 coil dia, bearing on the
    step into the 38.4 outlet bore); open_frac shortens it with the poppet's lift."""
    s = SPRING
    z0 = POPPET_CHAMBER["z"][0] - POPPET["t"] - STROKE * max(0.0, min(1.0, open_frac))   # poppet back face
    h = z0 - s["z"][1] - 1.2 * s["wire"]                # wire centerline clear of both seats
    helix = cq.Wire.makeHelix(pitch=h / s["turns"], height=h, radius=s["d"] / 2)
    prof = cq.Workplane("XZ").center(s["d"] / 2, 0).circle(s["wire"] / 2)
    coil = prof.sweep(cq.Workplane("XY").newObject([helix]), isFrenet=True)
    return coil.translate((0, 0, s["z"][1] + 0.6 * s["wire"]))


def reconstruction(part: str = "valve", neck_od: float = NECK_OD, poppet_at: float = 0.0) -> cq.Workplane:
    """part: 'valve' (the stainless body with both flanges, one solid), 'poppet' or 'spring' (internals,
    agent-proposed) or 'assembly' (all three as separate solids); poppet_at 0 (closed, the default) to 1 (open,
    STROKE). neck_od: 41.0 by default (clamp clearance); 42.6 as drawn."""
    if part == "valve":
        return body(neck_od)
    if part == "poppet":
        return poppet(poppet_at)
    if part == "spring":
        return spring(poppet_at)
    if part == "assembly":
        return cq.Workplane("XY").newObject([body(neck_od).val(), poppet(poppet_at).val(), spring(poppet_at).val()])
    raise ValueError(part)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    v = build()[0].val().Volume() / 1000
    pp, sp = poppet().val().Volume() / 1000, spring().val().Volume() / 1000
    print(PN, round(v, 2), "cm3 body;", round(8.0 * (v + pp + sp) / 1000, 3), "kg with poppet and spring at 8.0 g/cm3")
