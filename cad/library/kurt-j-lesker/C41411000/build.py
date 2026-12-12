"""Kurt J. Lesker C41411000: VALVE,RIGHT-ANGLE,PVPK,PV40PKA AL,EP,BELLOWS SEALED, KF40.

This is the Edwards PV40PKA (Edwards item C414-11-000), a pneumatic right-angle valve: single acting (air opens,
spring closes), bellows-sealed shaft, aluminum body, a visual position indicator (a pin under a transparent
cover on the top cap) and an electrical one (a microswitch in the top cap, single-pole changeover contacts at a
plug-in connector). Lesker sells it without the optional solenoid control valve ("Solenoid Kit Included: No")
and the pneumatic inlet is Rp 1/8 (1/8 in. BSP), not NPT.

Reconstruction, run 13 (2026-12-10):
- Edwards manual C411-11-885 Issue H, Table 2 and Figure 3: A 65, B 200.6, C 76.2, D 57.8, E 41, F 183 mm for
  the PV40PK right-angled valve. These are used exactly (TABLE below).
- Every other size is measured on Lesker's public product-page 3D viewer mesh of this part (c41411000.iv3d,
  tessellated from Edwards' CATIA STEP of 2018), which was decoded in /tmp as a check reference only: never
  committed, rendered or published. Planar levels and radii are read to about 0.01 mm (16-bit quantized).
- Where the mesh and Table 2 disagree (B: the connector top reads 202.29; F: the indicator top reads 186.27;
  D 58.13; E 41.20), `heights="table"` (default) follows Table 2 and `heights="cad"` follows the mesh.

The CAD has no internals: `poppet_at` (0 closed to 1 open) and `part="poppet"` add a guessed pad, bellows and shaft.
Not modeled: the cap's molded lettering, the indicator pin and microswitch inside the cap, the piston and spring, the
plug's terminal block. RECONSTRUCTION.md has the method and the check against the CAD.
Lesker's own STEP is behind a login, so it is not used here: a person can save it in
cad/vendor-cache/kurt-j-lesker/<part number>/, list it in part.yaml `vendor_cad.files` (file and sha256), and
build() will return it instead.
Frame: mm. Axial KF40 face at z = 0 facing -z (the seat side); body axis = z; side KF40 face at x = 65, axis
z = 65, facing +x; pneumatic inlet on the -x face; connector on the cap's -x side with its cable gland toward +y.
"""
import math
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "standards"))
import libcad  # noqa: E402
import threads as TH  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "C41411000"

# Edwards C411-11-885 Table 2, PV40PK right-angled valve (mm), used exactly
TABLE = dict(A=65.0, B=200.6, C=76.2, D=57.8, E=41.0, F=183.0)
A, H, W = TABLE["A"], TABLE["B"], TABLE["C"]
FL = "KF40"
# Lesker's mesh, same quantities (mm; our frame): where the CAD differs from Table 2
CAD = dict(B=202.29, D=58.13, E=41.20, F=186.27)

# KF40 flanges, both ports (mesh radial profiles)
KF_OD = 55.0           # Lesker's page says 2.16 in. (54.86); the mesh rim is 55.00
KF_RIM = 3.0           # rim thickness at the OD
KF_TAPER = 15.0        # back taper, degrees from the face plane
KF_BORE = 38.0         # flange bore
KF_CB = (41.3, 2.6)    # ring-lip counterbore, diameter x depth
NECK_OD_CAD = 45.0     # cast neck behind both flanges (mesh)
# Kept at 41.0 (not the mesh's 45.0) so the shared QF40-150-C clamp model (lip 41.2) clears it, as for CV0150SVQF;
# build(neck_od=45.0) gives the CAD-true neck for checks.
NECK_OD = 41.0
SIDE_BORE = 37.75      # side neck bore
NECK_FILLET = 3.0      # where the side neck meets the block

# body levels (z from the axial face) and plan sizes, from the mesh
Z_BLOCK = 27.75        # block underside
Z_PART = 97.10         # body top: parting line to the actuator (0.25 mm gap)
Z_ACT = (97.35, 158.50)  # actuator block
ACT_R = 0.5            # actuator block vertical edge round
Z_CAP = (156.95, 176.57)  # top cap (it overlaps the actuator block's top by 1.55 mm, a skirt)
# cap faces are drafted and carry 12 grip ribs each (pitch 6.4); outward distance from the axis vs z, linear:
CAP_BASE = (39.047, 38.865)   # face at the bottom and at the top of the cap
CAP_RIB = dict(top=(39.598, 39.003), flat=(3.62, 2.08), side=0.92, pitch=6.4, n=12)  # rib top, flat width, wall run/rise
CAP_CORNER_R = 1.16
CAP_NOTCH = dict(inner=24.76, floor=163.55, r=6.0, hole_d=8.0)   # four corner notches over the cylinder screws
SCREW_XY = 30.75       # actuator cylinder screws, on a 61.5 square: dia 6.0 through the actuator, tapped dia 4.12 in the body
BODY_TAP = (4.124, 80.1)  # tapped hole diameter and its bottom (z)
IND = dict(flange_d=12.9, flange_z=(173.15, 174.15), ring=(15.13, 11.15, 0.61), cover_d=11.0, top_r=1.0)
# valve chamber (seat plane z0), its 60 degree cone, and the bore of the bellows boss up to the actuator's floor
CHAMBER = dict(d=69.7, z0=38.15, z1=86.12, cone=(57.12, 96.78), boss_d=55.64, top_z=103.5)

# pneumatic inlet: Rp 1/8 in a hex bushing on the -x face (mesh), placed by Table 2 D and E
HEX = dict(af=15.86, t=2.6, gap=0.50)   # hex 2.6 thick, 0.5 clear of the body face (mesh)
# fitting shank (radius, x from the hex inner face toward the body): plain, then thread, then a 45 degree chamfer
SHANK = dict(r_plain=6.275, l_plain=2.3, r_thread=6.125, l_thread=11.2, r_tip=5.1, l_tip=1.05)
RP18_PD = 9.147        # Rp 1/8 (BSP 28 TPI) pitch diameter: the CAD's bore, through the fitting
PORT_CB = (13.2, 1.45)  # counterbore in the body face around the fitting, diameter x depth

# connector (plug with cable gland) on the cap, -x side; the gland points +y (mesh)
CONN = dict(x=-28.30, half=7.75, top_far=199.77, top_gland=202.29, slope_y=4.9, gland_z=194.79,
            gland=((7.75, 17.8, 7.5), (17.8, 19.75, 5.0), (19.75, 24.25, 6.43)), cable_d=7.5,
            screw=(3.5, 6.0, 2.0), socket=(4.9, 2.97))   # screw bore, counterbore dia x depth; pocket under it in the cap

STROKE = 10.0          # pad lift, open (not published; about a quarter of the 38 mm bore: low confidence)

DATUMS = dict(port_axial=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0],
                              note=FL + " face, bottom; the pad seals on the seat above it (inlet in the usual install)"),
              port_side=dict(origin=[A, 0, A], normal=[1, 0, 0], xref=[0, 1, 0], note=FL + " face, side"),
              actuator_up=dict(origin=[0, 0, H], normal=[0, 0, 1], xref=[1, 0, 0],
                               note="overall height B (connector top), Table 2"),
              pilot_port=dict(origin=[-TABLE["E"], 0, A + TABLE["D"]], normal=[-1, 0, 0], xref=[0, 1, 0],
                              note="Rp 1/8 (BSP) pneumatic inlet, outer face of its hex; 2.8 to 4.2 bar(g) opens"),
              indicator=dict(origin=[0, 0, TABLE["F"]], normal=[0, 0, 1], xref=[1, 0, 0],
                             note="transparent cover of the visual position indicator (Table 2 F)"),
              connector=dict(origin=[CONN["x"], CONN["gland"][-1][1], round(CONN["gland_z"] + TABLE["B"] - CONN["top_gland"], 2)],
                             normal=[0, 1, 0],
                             xref=[1, 0, 0], note="cable gland end of the microswitch plug; the plug can be turned "
                                                  "in 90 degree steps (manual 3.4)"),
              seat=dict(origin=[0, 0, CHAMBER["z0"]], normal=[0, 0, 1], xref=[1, 0, 0],
                        note="seat plane: the pad's O-ring seals here when closed"))


def _revolve(pts, axis="z"):
    """Closed (r, z) profile revolved about the z axis."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def kf40(neck_od: float, neck_len: float) -> cq.Workplane:
    """KF40 flange with its neck, face at z = 0, body toward -z (outward normal +z)."""
    r_rim, r_neck = KF_OD / 2, neck_od / 2
    z_t = KF_RIM + (r_rim - r_neck) * math.tan(math.radians(KF_TAPER))
    pts = [(KF_BORE / 2, 0), (r_rim, 0), (r_rim, -KF_RIM), (r_neck, -z_t), (r_neck, -neck_len),
           (KF_BORE / 2, -neck_len)]
    f = _revolve(pts)
    cb = cq.Workplane("XY").circle(KF_CB[0] / 2).extrude(-KF_CB[1]).translate((0, 0, 0.01))
    return f.cut(cb)


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def _lin(pair, z):
    """Linear in z over the cap height."""
    z0, z1 = Z_CAP
    return pair[0] + (pair[1] - pair[0]) * (z - z0) / (z1 - z0)


def cap(heights: str = "table") -> cq.Workplane:
    z0, z1 = Z_CAP
    h = z1 - z0
    taper = math.degrees(math.atan((CAP_BASE[0] - CAP_BASE[1]) / h))
    c = (cq.Workplane("XY", origin=(0, 0, z0)).sketch().rect(2 * CAP_BASE[0], 2 * CAP_BASE[0]).vertices()
         .fillet(CAP_CORNER_R).finalize().extrude(h, taper=taper))
    # grip ribs: trapezoid section (flat top, sloped walls), height and width both shrink upward
    ribs = []
    k = CAP_RIB["n"]
    for i in range(k):
        u = (i - (k - 1) / 2) * CAP_RIB["pitch"]
        secs = []
        for z in (z0, z1):
            b, t, w = _lin(CAP_BASE, z), _lin(CAP_RIB["top"], z), _lin(CAP_RIB["flat"], z)
            wb = w / 2 + CAP_RIB["side"] * (t - b)
            secs.append([(u - wb, b - 0.3, z), (u + wb, b - 0.3, z), (u + wb, b, z), (u + w / 2, t, z),
                         (u - w / 2, t, z), (u - wb, b, z)])
        wires = [cq.Wire.makePolygon([cq.Vector(*p) for p in sec], close=True) for sec in secs]
        rib = cq.Solid.makeLoft(wires, True)
        for ang in (0, 90, 180, 270):
            ribs.append(rib.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), ang))
    c = c.union(cq.Workplane("XY").add(cq.Compound.makeCompound(ribs)))
    # corner notches over the four cylinder screws: square to the corner, rounded about the screw axis
    n = CAP_NOTCH["inner"]
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * SCREW_XY, sy * SCREW_XY
            outer = 45.0
            notch = _box(min(sx * n, sx * outer), max(sx * n, sx * outer), min(sy * SCREW_XY, sy * outer),
                         max(sy * SCREW_XY, sy * outer), CAP_NOTCH["floor"], z1 + 1)
            notch = notch.union(_box(min(sx * SCREW_XY, sx * outer), max(sx * SCREW_XY, sx * outer),
                                     min(sy * n, sy * outer), max(sy * n, sy * outer), CAP_NOTCH["floor"], z1 + 1))
            notch = notch.union(cq.Workplane("XY").circle(CAP_NOTCH["r"]).extrude(z1 + 1 - CAP_NOTCH["floor"])
                                .translate((cx, cy, CAP_NOTCH["floor"])))
            c = c.cut(notch)
            c = c.cut(cq.Workplane("XY").circle(CAP_NOTCH["hole_d"] / 2).extrude(CAP_NOTCH["floor"] - z0 + 1)
                      .translate((cx, cy, z0 - 0.5)))
    # indicator seat: raised ring and the recess the cover's flange sits in
    ro, ri, rh = IND["ring"]
    c = c.union(cq.Workplane("XY").circle(ro / 2).circle(ri / 2).extrude(rh).translate((0, 0, z1 - 0.01)))
    c = c.cut(cq.Workplane("XY").circle(ri / 2).extrude(z1 + 1 - IND["flange_z"][0]).translate((0, 0, IND["flange_z"][0])))
    # pocket under the connector's fixing screw
    sd, sdep = CONN["socket"]
    c = c.cut(cq.Workplane("XY").circle(sd / 2).extrude(sdep + 0.5).translate((CONN["x"], 0, z1 - sdep)))
    return c


def indicator(heights: str = "table") -> cq.Workplane:
    top = TABLE["F"] if heights == "table" else CAD["F"]
    f0, f1 = IND["flange_z"]
    fl = cq.Workplane("XY").circle(IND["flange_d"] / 2).extrude(f1 - f0).translate((0, 0, f0))
    cov = cq.Workplane("XY").circle(IND["cover_d"] / 2).extrude(top - f1).translate((0, 0, f1))
    cov = cov.faces(">Z").edges().fillet(IND["top_r"])
    return fl.union(cov)


def connector(heights: str = "table") -> cq.Workplane:
    """Microswitch plug: square body on the cap, cable gland along +y; 'table' lowers its top to B."""
    dz = 0.0 if heights == "cad" else TABLE["B"] - CONN["top_gland"]
    h, x0, zc = CONN["half"], CONN["x"], Z_CAP[1]
    # body side profile in the y-z plane: flat top on the far side, rising toward the gland side
    top_f, top_g = CONN["top_far"] + dz, CONN["top_gland"] + dz
    prof = [(-h, zc), (h, zc), (h, top_g), (CONN["slope_y"], top_f), (-h, top_f)]
    body = cq.Workplane("YZ").polyline(prof).close().extrude(2 * h).translate((x0 - h, 0, 0))
    bd, cbd, cbh = CONN["screw"]
    body = body.cut(cq.Workplane("XY").circle(bd / 2).extrude(top_f - zc + 2).translate((x0, 0, zc - 1)))
    body = body.cut(cq.Workplane("XY").circle(cbd / 2).extrude(cbh + 2).translate((x0, 0, top_f - cbh)))
    zg = CONN["gland_z"] + dz
    gl = None
    for y0, y1, r in CONN["gland"]:
        seg = cq.Workplane("XZ").circle(r).extrude(-(y1 - y0)).translate((x0, y0, zg))
        gl = seg if gl is None else gl.union(seg)
    body = body.union(gl)
    y_end = CONN["gland"][-1][1]
    return body.cut(cq.Workplane("XZ").circle(CONN["cable_d"] / 2).extrude(-(y_end - h + 0.5)).translate((x0, h, zg)))


def pneumatic_fitting(heights: str = "table") -> cq.Workplane:
    """Hex fitting with the Rp 1/8 inlet on the -x face, axis along x at z = A + D, face at x = -E."""
    D_, E_ = (TABLE["D"], TABLE["E"]) if heights == "table" else (CAD["D"], CAD["E"])
    zc, xo = A + D_, -E_
    t = HEX["t"]
    hx = cq.Workplane("YZ").polygon(6, HEX["af"] / math.cos(math.radians(30))).extrude(t).translate((xo, 0, zc))
    # polygon() puts corners on local x (global y): flats top and bottom, as in the CAD
    x = xo + t
    S = SHANK
    pts = [(0, 0), (S["r_plain"], 0), (S["r_plain"], S["l_plain"]), (S["r_thread"], S["l_plain"]),
           (S["r_thread"], S["l_plain"] + S["l_thread"]), (S["r_tip"], S["l_plain"] + S["l_thread"] + S["l_tip"]),
           (0, S["l_plain"] + S["l_thread"] + S["l_tip"])]
    shank = (cq.Workplane("XZ").polyline([(r, l) for r, l in pts]).close().revolve(360, (0, 0, 0), (0, 1, 0))
             .rotate((0, 0, 0), (0, 1, 0), 90).translate((x - 0.01, 0, zc)))
    f = hx.union(shank)
    return f.cut(cq.Workplane("YZ").circle(RP18_PD / 2).extrude(W / 2 - PORT_CB[1] - E_ + 0.02 + 2 * 0)
                 .translate((xo - 0.01, 0, zc)))


# Threads (cad/library/standards/THREADS.md). threads=True: the four actuator-screw holes in the body get a right-hand
# M5 x 0.8 thread (the size follows from the 4.12 tap-drill bore, as part.yaml says), ISO 68-1 basic internal profile
# (crest flat P/4 at the minor diameter, root flat P/8 at the 5.000 major), cut as a helical groove from the drawn bore
# (Edwards' 4.124, 0.01 under the basic minor) over the hole's whole drawn depth to its flat floor (the thread depth is
# not published). Nothing fixes the phase (the file draws the holes plain): the root flat's middle crosses +X at z = 0.
# The Rp 1/8 inlet stays a plain bore: its Whitworth form has rounded crests and roots, which threads.py does not draw.
M5_INT = TH.iso_basic(5.0, 0.8, external=False)


def body(neck_od: float = NECK_OD, heights: str = "table", threads: bool = False) -> cq.Workplane:
    blk = _box(-W / 2, W / 2, -W / 2, W / 2, Z_BLOCK, Z_PART)
    act = _box(-W / 2, W / 2, -W / 2, W / 2, Z_ACT[0], Z_ACT[1]).edges("|Z").fillet(ACT_R)
    spig = _box(-36.1, 36.1, -36.1, 36.1, Z_PART - 0.01, Z_ACT[0] + 0.01)
    b = blk.union(spig).union(act)
    # axial port: flange face at z = 0, outward -z
    ax = kf40(neck_od, Z_BLOCK + 0.5).mirror("XY")
    # side port: flange face at x = A, outward +x
    sl = A - W / 2 + 0.5
    sd = kf40(neck_od, sl).rotate((0, 0, 0), (0, 1, 0), 90).translate((A, 0, A))
    b = b.union(ax).union(sd)
    # R3 where each neck meets the block (the circle edges: neck radius, centered on the port axis)
    for ctr in ((W / 2, 0, A), (0, 0, Z_BLOCK)):
        sel = [e for e in b.edges().vals() if e.geomType() == "CIRCLE" and abs(e.radius() - neck_od / 2) < 0.05
               and (e.Center() - cq.Vector(*ctr)).Length < 0.1]
        if sel:
            b = b.newObject(sel).fillet(NECK_FILLET)
    # flow path: chamber with its cone to the actuator, axial bore, side bore
    ch = cq.Workplane("XY").circle(CHAMBER["d"] / 2).extrude(CHAMBER["z1"] - CHAMBER["z0"]).translate((0, 0, CHAMBER["z0"]))
    cd, cz = CHAMBER["cone"]
    cone = cq.Workplane("XY").circle(CHAMBER["d"] / 2).workplane(offset=cz - CHAMBER["z1"]).circle(cd / 2).loft() \
        .translate((0, 0, CHAMBER["z1"] - 0.01))
    boss = cq.Workplane("XY").circle(CHAMBER["boss_d"] / 2).extrude(CHAMBER["top_z"] - cz + 0.01).translate((0, 0, cz - 0.01))
    b = b.cut(ch).cut(cone).cut(boss)
    b = b.cut(cq.Workplane("XY").circle(KF_BORE / 2).extrude(CHAMBER["z0"] + 1).translate((0, 0, -0.5)))
    b = b.cut(cq.Workplane("YZ").circle(SIDE_BORE / 2).extrude(A - 20).translate((20, 0, A)))
    # actuator screws: clearance holes through the actuator, tapped holes in the body (no screws in the CAD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b = b.cut(cq.Workplane("XY").circle(3.0).extrude(Z_ACT[1] - Z_PART + 0.5).translate((sx * SCREW_XY, sy * SCREW_XY, Z_PART - 0.01)))
            b = b.cut(cq.Workplane("XY").circle(BODY_TAP[0] / 2).extrude(Z_PART - BODY_TAP[1] + 0.02)
                      .translate((sx * SCREW_XY, sy * SCREW_XY, BODY_TAP[1])))
    if threads:
        g = TH.internal_cutter(M5_INT, BODY_TAP[1], Z_PART + 0.5, 0.0, "right")   # above Z_PART: the 6.0 hole
        b = b.newObject([b.val().cut(cq.Compound.makeCompound(
            [g.translate(cq.Vector(sx * SCREW_XY, sy * SCREW_XY, 0)) for sx in (-1, 1) for sy in (-1, 1)])).clean()])
    # counterbore around the pneumatic fitting
    D_ = TABLE["D"] if heights == "table" else CAD["D"]
    b = b.cut(cq.Workplane("YZ").circle(PORT_CB[0] / 2).extrude(PORT_CB[1] + 0.01).translate((-W / 2 - 0.01, 0, A + D_)))
    return b


def poppet(open_frac: float = 0.0) -> cq.Workplane:
    """Pad (O-ring seal on the seat), bellows and its top flange, shaft; open_frac 0 closed to 1 open.
    Not in Edwards' CAD: sized to fit the measured chamber, the pad lift STROKE is a guess (low confidence)."""
    lift = STROKE * max(0.0, min(1.0, open_frac))
    z0 = CHAMBER["z0"] + 0.2 + lift
    pad = cq.Workplane("XY").circle(25.0).extrude(8.0).translate((0, 0, z0))
    top = CHAMBER["top_z"] - 1.6                      # bellows top flange, clamped under the actuator floor
    flange = cq.Workplane("XY").circle(CHAMBER["boss_d"] / 2 - 0.2).circle(8.0).extrude(1.5).translate((0, 0, top))
    zz, n = z0 + 8.0, 12
    pitch = (top - zz) / n
    pts = [(14.0, zz)]
    for i in range(n):
        pts += [(23.5, zz + pitch * (i + 0.2)), (23.5, zz + pitch * (i + 0.5)), (18.0, zz + pitch * (i + 0.7)),
                (18.0, zz + pitch * (i + 1.0))]
    pts += [(14.0, top + 0.01), (12.0, top + 0.01), (12.0, zz)]
    bel = _revolve(pts)
    shaft = cq.Workplane("XY").circle(5.0).extrude(Z_ACT[0] + 20 - z0).translate((0, 0, z0 + 4))
    return pad.union(bel).union(flange).union(shaft)


def poppet_pose(open_frac: float) -> dict:
    """Pad lift and indicator state for an opening fraction (the microswitch closes at fully open)."""
    f = max(0.0, min(1.0, open_frac))
    return dict(lift_mm=round(STROKE * f, 3), microswitch_open_contact=(f >= 1.0))


def reconstruction(neck_od: float = NECK_OD, heights: str = "table", part: str = "valve",
                   poppet_at: float | None = None, threads: bool = False) -> cq.Workplane:
    """part "valve": the envelope as in Edwards' CAD (no internals); poppet_at 0 (closed) to 1 (open) adds the
    guessed pad and bellows inside it. part "poppet": the moving parts alone at poppet_at (default closed).
    threads=True: the four M5 actuator-screw holes' threads (M5_INT)."""
    if part == "poppet":
        return poppet(poppet_at or 0.0)
    v = body(neck_od, heights, threads).union(cap(heights)).union(indicator(heights)).union(connector(heights))
    v = v.union(pneumatic_fitting(heights))
    if poppet_at is not None:
        v = v.union(poppet(poppet_at))
    return v


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    import time
    t = time.time()
    w = build()[0]
    bb = w.val().BoundingBox()
    print(PN, round(w.val().Volume() / 1000, 2), "cm3; bbox", [round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax,
                                                                                       bb.zmin, bb.zmax)],
          "valid", w.val().isValid(), round(time.time() - t, 1), "s")
