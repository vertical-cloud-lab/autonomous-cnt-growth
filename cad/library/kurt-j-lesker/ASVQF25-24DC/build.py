"""Kurt J. Lesker ASVQF25-24DC: vent valve / foreline shutoff, aluminum, KF25 ports, 24 VDC solenoid.

The valve is the HPS/MKS Series 145 Vacuum Sentry design: an extruded hexagonal aluminum body, a bonnet
(hex plate, cone and boss) held by six socket-head screws, and two KF25 ports on bolted square plates, one on
the end and one on a hex flat. Reconstruction from Lesker's dimensional drawing (stated sizes, matched exactly)
and a calibrated two-frame silhouette fit to MKS's Series 145 service video (run 13); every dimension's source,
uncertainty and confidence is in part.yaml and the method in RECONSTRUCTION.md. Lesker's own STEP is behind
a login, so it is not used: a person can save it in cad/vendor-cache/kurt-j-lesker/ASVQF25-24DC/, list it in
part.yaml `vendor_cad.files` (file and sha256), and build() will return it instead.

Frame (mm): axial KF25 face at z = 0 facing -z, main axis +z; side KF25 face at x = 70.104 facing +x, its axis at
z = 70.104; hex flats face +-x (side port on +x, solenoid over -x), corners on +-y; bonnet boss top at z = 144.272.
"""
import math
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "standards"))
import vacuum_flanges as V  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "ASVQF25-24DC"

# ---- stated on Lesker's drawing (in. and mm). The inch is its primary unit: five of its six mm labels are the inch
# values rounded to whole mm (2.92 in. reads 74, 1.29 in. 33, 4.27 in. 108), so the model takes the inch values
# (issue 48; it took the mm labels before, up to 0.46 mm off) ----
A = 70.104                     # side-port face to the main axis, and side-port axis above the axial face (2.76 in.)
BODY_H = 74.168                # side-port axis to the top of the bonnet boss (2.92 in.)
HEAD_H = 32.766                # bonnet boss top to the top of the solenoid (1.29 in.)
HEX_AF = 93.98                 # 2 x 46.99, flat to axis (1.85 in.)
HEX_AC = 108.458               # across corners (4.27 in.): a regular 93.98 hexagon is 108.519, so the corners carry a
HEX_CH = HEX_AF / math.cos(math.pi / 6) - HEX_AC   # 0.061 mm chamfer (a chamfer of leg c takes c off the width)
SOL_REACH = 30.48              # solenoid connector beyond the -x flat (1.20 in.; its mm label, 31, is not 1.20 in.)
TOP = A + BODY_H               # 144.272

# ---- fitted to two frames of MKS's service video (run 13; uncertainties in part.yaml) ----
BODY_Z0, BODY_Z1 = 22.5, 102.1        # extruded hex body
BONNET_T = 19.3                       # bonnet hex plate, z 102.1 to 121.4
CONE = dict(d0=89.0, d1=43.0, z1=138.5)   # bonnet cone, then the boss (d1) up to TOP
AX_PLATE = dict(s=81.2, t=6.9, chamfer=2.0)    # axial-port square plate under the body (video fit)
SADDLE = dict(w=80.6, x0=24.7)          # the extrusion's +x boss: a full-length 80.6 wide flat face at x = 47 (the hex
                                        # flat's level), meeting the hex's diagonal faces at x = 24.7 (rebuild video 3:54)
SIDE_PAD = dict(w=73.2, h=73.2, x0=HEX_AF / 2, t=6.9)  # side-port plate on that face: 73.2 wide (video 3:54, 73.3; the
                                        # run 13 fit, 73.2), 6.9 thick like the axial plate (video 3:54, 7.0), square
PORT_CONE = dict(d0=48.0, h=6.1)      # cone from each port plate down to the neck (video, low confidence)
NECK_OD = 28.6                        # port neck (agent-proposed, as before)
BORE = 22.0
SCREW = dict(head_d=8.5, head_h=5.0, hex_s=4.0)  # M5 socket-head cap screws (bonnet heads are brass colored)
BONNET_SCREW_R = 46.8                 # bonnet screws on the hex corners (video)
LABEL = dict(w=57.0, h=18.5, t=0.15, z=68.5, x=37.0)   # part-number label on the boss's +y side face, long side along z (video 9:43 fit)
# ---- inside and the actuator (run 13 second pass, MKS's rebuild video; diameters measured, heights agent-proposed) ----
# Body chamber: diaphragm-flange counterbore, a 75 bore, an annular seat lip and a funnel down to the 22 orifice
CHAMBER = dict(cb_d=84.0, cb_depth=1.5, bore_d=75.0, floor_z=60.0, lip_od=59.0, lip_id=55.5, lip_z=84.0, funnel_z=55.0)
BONNET_CAV = dict(d=75.0, z1=112.0, spring_d=46.0, spring_z1=133.0)   # piston travel space, then the spring pocket
DIAPHRAGM = dict(flat_od=89.5, flange_od=84.0, flange_t=1.5, t=1.0)   # molded flange clamped by the bonnet
PISTON = dict(d=61.0, h=15.0, cup_d=47.0, cup_depth=12.0, boss_d=20.0, boss_h=6.0)
PLATE = dict(d=54.0, t=3.0)                                            # clamps the diaphragm to the piston, faces the seat
SPRING = dict(od=42.7, wire=1.6, free_len=147.0, turns=10.0)           # free length 147, about 10 turns (14.6 pitch free)
STROKE = 10.0                                                          # lift from the seat (agent-proposed)

# ---- solenoid assembly (Lesker's drawing at about 5.45 px/mm; the video unit has its coil removed) ----
SOL = dict(coil_x=(-53.4, -20.9), coil_z=(144.9, 174.3), coil_w=29.0,
           din_x=(-(HEX_AF / 2 + SOL_REACH), -53.4), din_z=(146.2, 172.0), din_w=27.0,
           bump_x=(-47.5, -37.2), bump_top=TOP + HEAD_H,
           tube_x=(-20.9, 0.0), tube_z=159.0, tube_d=12.0,
           elbow_x=14.0, elbow_d=10.0, elbow_top=164.0,
           gland_x=(-72.5, -59.4), gland_z=(140.3, 146.2), gland_d=11.0)

DATUMS = dict(
    port_axial=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0], note="KF25 face, end of the body"),
    port_side=dict(origin=[A, 0, A], normal=[1, 0, 0], xref=[0, 1, 0], note="KF25 face on the +x flat"),
    bonnet_top=dict(origin=[0, 0, TOP], normal=[0, 0, 1], xref=[1, 0, 0], note="top of the bonnet boss"),
    seat=dict(origin=[0, 0, CHAMBER["lip_z"]], normal=[0, 0, 1], xref=[1, 0, 0],
              note="top of the annular seat lip; the actuator lifts along +z by actuator_pose(f), STROKE when open"),
    solenoid_connector=dict(origin=[SOL["din_x"][0], 0, sum(SOL["din_z"]) / 2], normal=[-1, 0, 0], xref=[0, 1, 0],
                            note="DIN connector face; the cable leaves through the gland below it"),
)


def _hex(z0: float, z1: float) -> cq.Workplane:
    """Regular hexagon, flats facing +-x, corners on +-y."""
    rc = HEX_AF / math.sqrt(3)
    return (cq.Workplane("XY").polygon(6, 2 * rc).extrude(z1 - z0).rotate((0, 0, 0), (0, 0, 1), 30)
            .translate((0, 0, z0)))


def _shcs(at, normal) -> cq.Workplane:
    """M5 socket-head cap screw head standing on a face at `at` with outward `normal` (axis along normal)."""
    s = cq.Workplane("XY").circle(SCREW["head_d"] / 2).extrude(SCREW["head_h"]).faces(">Z").edges().fillet(0.5)
    s = s.cut(cq.Workplane("XY").workplane(offset=SCREW["head_h"] - 2.8).polygon(6, SCREW["hex_s"] / math.cos(math.pi / 6))
              .extrude(3.0))
    n = cq.Vector(*normal)
    if abs(n.z - 1) > 1e-9:
        ax = cq.Vector(0, 0, 1).cross(n)
        ang = math.degrees(math.acos(max(-1, min(1, n.z))))
        if ax.Length < 1e-9:
            ax = cq.Vector(1, 0, 0)
        s = s.rotate((0, 0, 0), tuple(ax), ang)
    return s.translate(tuple(at))


def _port(axis: str) -> cq.Workplane:
    """KF25 flange + neck + cone for one port, built for the axial port (face at z = 0 facing -z) and turned
    onto the side port when axis == 'x'."""
    from libload import place
    f0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
    kd = V.kf_flange_depth("KF25", NECK_OD)
    fl = place(V.kf_flange("KF25", NECK_OD, BORE), f0, at=(0, 0, 0), normal=(0, 0, -1), xref=(1, 0, 0))
    z_plate = BODY_Z0 - AX_PLATE["t"] if axis == "z" else A - (HEX_AF / 2 + SIDE_PAD["t"])
    z_cone = z_plate - PORT_CONE["h"]
    neck = V.tube(NECK_OD, BORE, kd - 0.01, z_cone + 0.01)
    cone = (cq.Workplane("XZ").polyline([(BORE / 2, z_cone), (NECK_OD / 2, z_cone), (PORT_CONE["d0"] / 2, z_plate),
                                         (BORE / 2, z_plate)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
    p = fl.union(neck).union(cone)
    if axis == "x":   # face at x = A, axis at z = A
        p = p.rotate((0, 0, 0), (0, 1, 0), -90).translate((A, 0, A))
    return p


def _solenoid() -> cq.Workplane:
    s = SOL
    cw = s["coil_w"]
    coil = cq.Workplane("XY").box(s["coil_x"][1] - s["coil_x"][0], cw, s["coil_z"][1] - s["coil_z"][0]).translate(
        (sum(s["coil_x"]) / 2, 0, sum(s["coil_z"]) / 2)).edges("|X").fillet(2.0)
    din = cq.Workplane("XY").box(s["din_x"][1] - s["din_x"][0], s["din_w"], s["din_z"][1] - s["din_z"][0]).translate(
        (sum(s["din_x"]) / 2, 0, sum(s["din_z"]) / 2)).edges("|Y").fillet(1.5)
    din = din.cut(cq.Workplane("YZ").workplane(offset=s["din_x"][0] - 0.01).circle(2.5).extrude(4.0)
                  .translate((0, 0, sum(s["din_z"]) / 2)))                       # DIN connector center screw
    bump_r = (s["bump_x"][1] - s["bump_x"][0]) / 2
    bump = (cq.Workplane("XY").circle(bump_r).extrude(s["bump_top"] - s["coil_z"][1] + 0.01)
            .translate((sum(s["bump_x"]) / 2, 0, s["coil_z"][1] - 0.01)))
    bump = bump.faces(">Z").edges().fillet(bump_r * 0.45)
    tube = (cq.Workplane("YZ").circle(s["tube_d"] / 2).extrude(s["tube_x"][1] - s["tube_x"][0] + 0.02)
            .translate((s["tube_x"][0] - 0.01, 0, s["tube_z"])))
    hexn = (cq.Workplane("YZ").polygon(6, 17.0 / math.cos(math.pi / 6)).extrude(9.0)
            .translate((s["tube_x"][1] - 9.0, 0, s["tube_z"])))                  # fitting hex at the elbow
    ex = s["elbow_x"]
    leg_v = cq.Workplane("XY").circle(s["elbow_d"] / 2).extrude(s["elbow_top"] - TOP + 0.01).translate((ex, 0, TOP - 0.01))
    leg_h = (cq.Workplane("YZ").circle(s["elbow_d"] / 2).extrude(ex + 0.01)
             .translate((-0.01, 0, s["tube_z"])))
    corner = cq.Workplane("XY").box(s["elbow_d"] * 1.2, s["elbow_d"] * 1.2, s["elbow_top"] - s["tube_z"] + s["elbow_d"] * 0.6).translate(
        (ex, 0, (s["elbow_top"] + s["tube_z"]) / 2)).edges("|Y").fillet(2.5)
    gland = cq.Workplane("XY").circle(s["gland_d"] / 2).extrude(s["gland_z"][1] - s["gland_z"][0] + 0.01).translate(
        (sum(s["gland_x"]) / 2, 0, s["gland_z"][0]))
    return coil.union(din).union(bump).union(tube).union(hexn).union(leg_v).union(leg_h).union(corner).union(gland)


def actuator_pose(f: float) -> float:
    """Lift of the piston, diaphragm center and plate above the closed position, mm: f = 0 closed, 1 open."""
    return STROKE * min(1.0, max(0.0, f))


def _rev(profile) -> cq.Workplane:
    """Solid of revolution about z from an (r, z) polygon."""
    return cq.Workplane("XZ").polyline(profile).close().revolve(360, (0, 0, 0), (0, 1, 0))


def _chamber() -> cq.Workplane:
    """Inside of the body and bonnet (cut from the default build): the 84 counterbore for the diaphragm flange, the
    75 bore above the seat lip and the annulus around it down to the floor, the funnel inside the lip to the 22
    orifice and the axial port, the side passage from the side plate into the annulus, the bonnet's piston space
    and spring pocket."""
    c, b = CHAMBER, BONNET_CAV
    rb, rlo, rli = c["bore_d"] / 2, c["lip_od"] / 2, c["lip_id"] / 2
    cut = _rev([(0, c["lip_z"]), (rb, c["lip_z"]), (rb, BODY_Z1 - c["cb_depth"]), (c["cb_d"] / 2, BODY_Z1 - c["cb_depth"]),
                (c["cb_d"] / 2, BODY_Z1 + 0.01), (rb, BODY_Z1 + 0.01), (b["d"] / 2, b["z1"]), (b["spring_d"] / 2, b["z1"]),
                (b["spring_d"] / 2, b["spring_z1"]), (0, b["spring_z1"])])
    cut = cut.union(_rev([(rlo, c["floor_z"]), (rb, c["floor_z"]), (rb, c["lip_z"] + 0.01), (rlo, c["lip_z"] + 0.01)]))
    cut = cut.union(_rev([(0, c["funnel_z"]), (BORE / 2, c["funnel_z"]), (rli, c["lip_z"] - PLATE["t"] - 1.5),
                          (rli, c["lip_z"] + 0.01), (0, c["lip_z"] + 0.01)]))   # straight entry clears the plate
    cut = cut.union(cq.Workplane("XY").circle(BORE / 2).extrude(c["funnel_z"] - BODY_Z0 + 2).translate((0, 0, BODY_Z0 - 1)))
    x_in = rlo + 1.5                            # side passage ends in the annulus, clear of the lip
    cut = cut.union(cq.Workplane("YZ").circle(BORE / 2).extrude(HEX_AF / 2 + SIDE_PAD["t"] + 1 - x_in).translate((x_in, 0, A)))
    return cut


def _actuator(lift: float = 0.0) -> list:
    """Moving parts at `lift` mm above closed: the plate (seat side), the diaphragm (center clamped between plate and
    piston, its exposed ring between them sealing on the lip; molded flange clamped in the counterbore; a conical
    membrane between, drawn straight), the piston with its spring cup and guide boss, and the spring."""
    c, d, pi, pl, sp = CHAMBER, DIAPHRAGM, PISTON, PLATE, SPRING
    z0 = c["lip_z"] + lift                      # diaphragm underside (the seal ring) at the lip when closed
    plate = cq.Workplane("XY").circle(pl["d"] / 2).extrude(pl["t"]).translate((0, 0, z0 - pl["t"]))
    zf0 = BODY_Z1 - c["cb_depth"]
    t = d["t"]
    diaph = _rev([(0, z0), (pi["d"] / 2 + t, z0), (c["bore_d"] / 2 - 0.3, zf0), (d["flange_od"] / 2, zf0),
                  (d["flange_od"] / 2, BODY_Z1), (c["bore_d"] / 2 - 0.3 - t, BODY_Z1), (c["bore_d"] / 2 - 0.3 - t, zf0 + t * 0.5),
                  (pi["d"] / 2, z0 + t), (0, z0 + t)])
    zp = z0 + t                                 # piston bottom
    piston = (cq.Workplane("XY").circle(pi["d"] / 2).extrude(pi["h"]).translate((0, 0, zp))
              .cut(cq.Workplane("XY").circle(pi["cup_d"] / 2).extrude(pi["cup_depth"] + 1).translate((0, 0, zp + pi["h"] - pi["cup_depth"]))))
    z_seat = zp + pi["h"] - pi["cup_depth"]     # spring seat (cup floor)
    piston = piston.union(cq.Workplane("XY").circle(pi["boss_d"] / 2).extrude(pi["boss_h"]).translate((0, 0, z_seat - 0.01)))
    h = BONNET_CAV["spring_z1"] - z_seat - 1.2 * sp["wire"]
    helix = cq.Wire.makeHelix(pitch=h / sp["turns"], height=h, radius=(sp["od"] - sp["wire"]) / 2)
    prof = cq.Workplane("XZ").center((sp["od"] - sp["wire"]) / 2, 0).circle(sp["wire"] / 2)
    spring = prof.sweep(cq.Workplane("XY").newObject([helix]), isFrenet=True).translate((0, 0, z_seat + 0.6 * sp["wire"]))
    return [plate, diaph, piston, spring]


def reconstruction(part: str = "all", actuator_at: float = 0.0) -> cq.Workplane:
    """part: 'all' (default: body, bonnet, plates, ports and solenoid; hollow inside), 'body' (without the solenoid
    assembly), 'solenoid', 'actuator' (diaphragm, piston, plate and spring) or 'assembly' (all plus the actuator).
    actuator_at: 0 closed (spring holds the diaphragm's seal ring on the seat lip; power off) to 1 open (lifted by
    STROKE); see actuator_pose()."""
    if part == "solenoid":
        return _solenoid()
    if part == "actuator":
        return cq.Workplane("XY").newObject([a.val() for a in _actuator(actuator_pose(actuator_at))])
    rc = HEX_AF / math.sqrt(3)
    body = _hex(BODY_Z0, BODY_Z1).edges("|Z").chamfer(HEX_CH)
    sd = SADDLE                                # the extrusion's +x boss, full length
    body = body.union(cq.Workplane("XY").box(HEX_AF / 2 - sd["x0"], sd["w"], BODY_Z1 - BODY_Z0)
                      .translate(((HEX_AF / 2 + sd["x0"]) / 2, 0, (BODY_Z0 + BODY_Z1) / 2)).edges("|Z").chamfer(0.25))
    bon_z1 = BODY_Z1 + BONNET_T
    bonnet = _hex(BODY_Z1, bon_z1).edges("|Z").chamfer(HEX_CH)
    cone = cq.Workplane("XY").workplane(offset=bon_z1 - 0.01).circle(CONE["d0"] / 2).workplane(
        offset=CONE["z1"] - bon_z1 + 0.01).circle(CONE["d1"] / 2).loft()
    boss = cq.Workplane("XY").circle(CONE["d1"] / 2).extrude(TOP - CONE["z1"] + 0.01).translate((0, 0, CONE["z1"] - 0.01))
    out = body.union(bonnet).union(cone).union(boss)
    for k in range(6):                         # bonnet screws on the hex corners
        a = math.radians(30 + 60 * k)
        out = out.union(_shcs((BONNET_SCREW_R * math.cos(a), BONNET_SCREW_R * math.sin(a), bon_z1), (0, 0, 1)))
    # axial-port plate (square, chamfered corners) and its four screws from below
    s, t, c = AX_PLATE["s"], AX_PLATE["t"], AX_PLATE["chamfer"]
    plate = cq.Workplane("XY").rect(s, s).extrude(t).edges("|Z").chamfer(c).translate((0, 0, BODY_Z0 - t))
    out = out.union(plate)
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = (sx * (s / 2 - 8.0), sy * (s / 2 - 8.0), BODY_Z0 - t)
            out = out.cut(cq.Workplane("XY").circle(SCREW["head_d"] / 2 + 0.4).extrude(SCREW["head_h"]).translate(at))
            out = out.union(_shcs((at[0], at[1], at[2] + SCREW["head_h"] - 0.2), (0, 0, -1)))   # counterbored, flush
    # side-port pad saddling the +x flat, four screws on its face
    pw, ph, x0, pt = SIDE_PAD["w"], SIDE_PAD["h"], SIDE_PAD["x0"], SIDE_PAD["t"]
    x1 = HEX_AF / 2 + pt
    zc = SIDE_PAD.get("zc", A)                 # plate center along the axis (the port axis is at A)
    pad = cq.Workplane("XY").box(x1 - x0, pw, ph).translate(((x0 + x1) / 2, 0, zc)).edges("|X").chamfer(AX_PLATE["chamfer"])
    out = out.union(pad)
    for sy in (-1, 1):
        for sz in (-1, 1):
            at = (x1, sy * (pw / 2 - 7.5), zc + sz * (ph / 2 - 7.5))
            out = out.cut(cq.Workplane("YZ").circle(SCREW["head_d"] / 2 + 0.4).extrude(-SCREW["head_h"]).translate(at))
            out = out.union(_shcs((x1 - SCREW["head_h"] + 0.2, at[1], at[2]), (1, 0, 0)))   # counterbored, flush
    out = out.union(_port("z")).union(_port("x"))
    # bores
    out = out.cut(cq.Workplane("XY").circle(BORE / 2).extrude(BODY_Z0 + 1).translate((0, 0, -1)))
    out = out.cut(cq.Workplane("YZ").circle(BORE / 2).extrude(A - HEX_AF / 2 + 1).translate((HEX_AF / 2, 0, A)))
    # part-number label on the boss's +y side face, its 52 mm length along the axis (video 1:50: a face about 21 wide)
    lab = cq.Workplane("XY").box(LABEL["h"], LABEL["t"] + 0.05, LABEL["w"]).translate(
        (LABEL["x"], SADDLE["w"] / 2 + LABEL["t"] / 2 - 0.05, LABEL["z"]))
    out = out.union(lab)
    out = out.cut(_chamber())
    del rc
    if part == "body":
        return out
    out = out.union(_solenoid())
    if part == "assembly":
        lift = actuator_pose(actuator_at)
        return cq.Workplane("XY").newObject([out.val(), *[a.val() for a in _actuator(lift)]])
    return out


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    wp = build()[0]
    bb = wp.val().BoundingBox()
    print(PN, round(wp.val().Volume() / 1000, 2), "cm3", "bbox x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" %
          (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
