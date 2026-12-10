"""Kurt J. Lesker CV0150SVQF: EXHAUST CHECK VALVE, 316L SS, KF40 (1.5 IN.), VITON SEAL, 7 MBAR MINIMUM RELIEF.

Reconstruction run 13 (2026-12-10) from Lesker's to-scale vector drawing CV0150SVQF.svg (one side view; 80 mm
face to face and 66 mm OD stated) and the part page (316L, Viton, KF40, 0.75 kg, any orientation). The drawing
is to scale at 0.28551 mm per drawing unit (80 mm between the extension lines at x = 71.9 and 352.1; the stated
66 mm OD then reads 66.01), so every outer section below is read from the drawing's own coordinates (third-party
file, not committed; part.yaml gives each number's source and confidence). The drawing shows no internals:
the bores, the poppet and the spring are agent-proposed, sized so the solid weighs what Lesker states.
Lesker's STEP is behind a login, so it is not used here: a person can save it in
cad/vendor-cache/kurt-j-lesker/<part number>/, list it in part.yaml `vendor_cad.files` (file and sha256), and
build() will return it instead.
Frame: mm; axis along z, inlet KF40 face at z = 0 facing +z, outlet face at z = -L facing -z; the drawing's
"up" is +x (one of the six wrench pads points along +x). See DATUMS.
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

# outer sections, z from the inlet face (negative into the valve), radii in mm, read off the drawing
RIM = dict(face_r=26.981, od_z=(-0.485, -2.198), taper_r=26.752, taper_z=-3.198,
           face_arc=(27.323, -0.200), back_arc=(27.266, -2.798))          # flange rim with its two edge rounds
NECK_Z = -9.993                       # inlet neck ends at the thin ring
RING = dict(r=32.784, z=(-9.993, -14.989))                               # thin ring, 65.57 dia x 5.0
NUT = dict(r=33.005, z=(-15.475, -29.979), cham_r=32.491)               # 66.0 section, 0.5 chamfer at the parting line
CH45_Z = -31.635                      # 45-degree chamfer from 66.0 down to the 62.7 body
BODY_R = 31.349                       # 62.70 dia body
CONE = dict(z0=-68.009, z1=-70.007, r1=27.866)                           # 60-degree end cone, end face at z1
# six raised wrench pads (a hex seat, 64.70 across flats) on the body's outlet end, 10.0 wide, 60-degree ends
PADS = dict(n=6, flat_r=32.348, half_w=4.996, z0=-60.414, z_flat0=-60.985, z_flat1=-67.409)
KF_CB = (41.40, 2.0)                  # face counterbore for the centering ring lip (Lesker KF note Fig. 6C; depth proposed)

# internals (not on the drawing; agent-proposed, sized to the stated 0.75 kg)
BORE = 35.0                           # KF40 bore, 1.5 in. tube ID class
POPPET_CHAMBER = dict(d=52.0, z=(-12.0, -31.0))    # seat at z = -12 (end of the inlet bore)
SPRING_CHAMBER = dict(d=50.7, z=(-31.0, -66.0))
POPPET = dict(d=46.0, t=3.0, stem_d=10.0, stem_len=22.0, oring_cs=2.5)
SPRING = dict(d=36.0, wire=1.0, turns=6, z=(-15.0, -66.0))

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
    c = libcad.cyl(BORE / 2, -L - 1, 1)
    c = c.union(libcad.cyl(POPPET_CHAMBER["d"] / 2, POPPET_CHAMBER["z"][1], POPPET_CHAMBER["z"][0]))
    c = c.union(libcad.cyl(SPRING_CHAMBER["d"] / 2, SPRING_CHAMBER["z"][1], SPRING_CHAMBER["z"][0] + 0.01))
    c = c.union(libcad.cyl(KF_CB[0] / 2, -KF_CB[1], 1.0))              # inlet face counterbore
    c = c.union(libcad.cyl(KF_CB[0] / 2, -L - 1.0, -L + KF_CB[1]))      # outlet face counterbore
    return c


def body(neck_od: float = NECK_OD) -> cq.Workplane:
    return _outer(neck_od).union(_pads()).cut(_cavity())


def poppet() -> cq.Workplane:
    """Closed poppet: a disc on the seat at the end of the inlet bore, Viton O-ring on its face, guide stem
    toward the outlet (agent-proposed)."""
    p, z = POPPET, POPPET_CHAMBER["z"][0]
    disc = libcad.cyl(p["d"] / 2, z - p["t"], z - 0.3)
    stem = libcad.cyl(p["stem_d"] / 2, z - p["t"] - p["stem_len"], z - p["t"] + 0.01)
    r_or, cs = BORE / 2 + 2.5, p["oring_cs"] / 2      # O-ring just touching the seat face at z
    ring = cq.Workplane("XY").newObject([cq.Solid.makeTorus(r_or, cs, pnt=cq.Vector(0, 0, z - 0.05 - cs),
                                                            dir=cq.Vector(0, 0, 1))])
    return disc.union(stem).union(ring)


def spring() -> cq.Workplane:
    """Compression spring between the poppet and the outlet end wall (agent-proposed: 1.0 wire, 36 coil dia)."""
    s = SPRING
    z0 = POPPET_CHAMBER["z"][0] - POPPET["t"]          # poppet back face
    h = z0 - s["z"][1] - 1.2 * s["wire"]                # wire centerline clear of both seats
    helix = cq.Wire.makeHelix(pitch=h / s["turns"], height=h, radius=s["d"] / 2)
    prof = cq.Workplane("XZ").center(s["d"] / 2, 0).circle(s["wire"] / 2)
    coil = prof.sweep(cq.Workplane("XY").newObject([helix]), isFrenet=True)
    return coil.translate((0, 0, s["z"][1] + 0.6 * s["wire"]))


def reconstruction(part: str = "valve", neck_od: float = NECK_OD) -> cq.Workplane:
    """part: 'valve' (the stainless body with both flanges, one solid), 'poppet' or 'spring' (internals,
    agent-proposed, in their closed positions). neck_od: 41.0 by default (clamp clearance); 42.6 as drawn."""
    if part == "valve":
        return body(neck_od)
    if part == "poppet":
        return poppet()
    if part == "spring":
        return spring()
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
