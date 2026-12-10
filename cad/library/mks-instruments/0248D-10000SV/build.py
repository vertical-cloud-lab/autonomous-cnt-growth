"""MKS Instruments 0248D-10000SV: 248D proportional solenoid control valve, 10,000 sccm N2 full scale, 1/4 in.
Swagelok tube ends, Viton seals.

Reconstruction run 13 (2026-12-10), by feature. Sources (cited in part.yaml, none committed):
- 248A/B/C manual (MKS, same file as the Internet Archive copy): Figure 3 (p. 10, a 586 x 505 px raster at about
  115 dpi) with Table 1 (A, B), the mounting text (p. 11), the parts list (p. 17: 8-32 x 0.50 socket-head screws,
  7/16-14 hex nut, 1/4 in. Swagelok fittings with size 3-902 O-rings) and Figure 4 (exploded view, p. 16).
  Figure 3 is to scale: 3.596 px/mm from the 1.50 in. footprint in both views (137 px), and its A spans 308 px,
  85.65 mm, which is the 4 VCR row of Table 1 (3.37 in.), so the figure draws the VCR version. Heights are
  scaled with B (304 px = 3.38 in., 3.539 px/mm; the drawn height is 1.6 % short at the footprint scale).
- 248D data sheet (248D_04/22): the same product photo (VCR version), fittings and seal codes; no dimensions.
- Photos with fitted weak-perspective cameras: MKS's 248D photo (coil diameter, body silhouette) and a reseller's
  four photos of a used Swagelok-version 0248A-00050SV without nuts (A over the bodies 70.7, hex 5.9 long, C 12.65,
  block 33.8, the coil leads leaving on the IN side).
- Swagelok MS-01-140: a 3-902 O-ring fits the 5/16-24 SAE/MS straight thread, so each end is an SS-400-1-2ST
  male connector (1/2 in. body hex, A 1.27 in., D 0.60 in.) with an SS-402-1 nut (9/16 in. hex x 0.50 in.);
  the tube-port geometry comes from cad/library/swagelok/_swagelok.py so the library's 1/4 in. ports agree.

Table 1 gives A = 2.76 in. for the Swagelok version. A stock SS-400-1-2ST seated on the block (stud about
8.7 mm, scaled from the MS-01-140 figure) puts its body ends about 70.7 mm apart (within the +/-0.06 in. on A)
and its finger-tight nuts about 85 mm apart, and the 248A photo measures 70.7 over the bodies, so A is taken as
over the fitting bodies (nuts excluded): A_OVER = "bodies". reconstruction(a_over="nuts") puts the nut back
faces at +/-A/2 instead (the literal reading, which needs a non-stock 3 mm hex). Measure the delivered valve.

Frame (mm): base (mounting face) at z = 0 facing -z, centered; flow along +x (IN at -x, OUT at +x); coil on
top; the FLOW arrow on the -y face. Growth BOM row G46 is an option (qty 0): in the library, not placed.
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "swagelok"))
import _swagelok as S  # noqa: E402

VENDOR, PN = "mks-instruments", "0248D-10000SV"
IN = 25.4

# ---- stated (manual Figure 3, Table 1, p. 10-11)
BASE = 38.1          # footprint 1.50 x 1.50 in.
H = 85.9             # B: base to the top of the center shaft above the coil nut, 3.38 in.
A = 70.1             # A: 2.76 in. (+/-0.06 in.) for 1/4 in. Swagelok; taken over the fitting bodies (see above)
HOLES = dict(dy=0.50 * IN, d=0.1495 * IN, depth=0.31 * IN)   # 2 x 10-24 UNC-2B x 0.31 DP, 1.00 in. apart; #25 tap drill
ACCESS_D = 0.62 * IN  # minimum clearance hole under the orifice in a mounting plate (15.7)

# ---- scaled from Figure 3 (x at 3.596 px/mm, z at 3.539 px/mm; line centers +/-0.5 px)
BLOCK_H = 33.9       # base to the collar (120 px)
PLATE_T = 4.0        # collar (14 px); block plus collar 37.9, a 1.50 in. cube within the scatter
COIL_D = 26.4        # 248D photo: 4 px (0.87) wider than 25.6 at 4.60 px/mm, less 0.13 dark edge; Figure 3 draws 25.6
LEADS = dict(z=55.0, d=5.0, proud=2.0)   # coil-lead grommet on the IN (-x) side: 248A photos, low confidence
COIL_TOP = 74.0      # 262 px above the base; coil from the collar up to the nut
COIL_R = 2.0         # rounded top edge (about 7 px)
SCREW_XY = 14.2      # head centers at x = +/-14.2 (front view; 4 at the corners in the photo)
PORT_Z = 12.7        # C, shown but not dimensioned: the fitting axis 45 px above the base (0.50 in.)
ORIFICE = dict(d_bore=12.6, d_head=9.5, slot_w=1.2, slot_d=1.0, slot_deg=-45.0)  # bottom view circles (45, 34 px)
ARROW = dict(x0=-12.6, x1=7.2, tip=12.9, zc=15.8, shaft_h=2.3, head_h=7.0, line=0.35, depth=0.15)

# ---- standard hardware named in the parts list (p. 17)
NUT = dict(af=11 / 16 * IN, h=3 / 8 * IN)                        # 7/16-14 hex nut, ASME B18.2.2 regular
STUB_D = 7 / 16 * IN                                             # center-shaft end through the nut (7/16-14)
SHCS = dict(d=0.270 * IN, h=0.164 * IN, socket=9 / 64 * IN)       # 8-32 socket-head cap screw, ASME B18.3
FIT = dict(body_hex=0.50 * IN, hex_l=5.9)   # SS-400-1-2ST: F 1/2 in. (MS-01-140); hex 5.9 long (248A photo, 24 px)
A_OVER = "bodies"


def _ends(a_over: str = A_OVER) -> dict:
    """x of the fitting features on the +x side (mirror for -x): block face, hex face, tube stop, body end, nut
    back face (finger-tight; tube stop to nut back face is MS-01-140's D, 0.60 in.)."""
    face = BASE / 2
    end = A / 2 if a_over == "bodies" else A / 2 - S.INSERT_D + S.SOCKET_L
    stop = end - S.SOCKET_L
    hex_top = face + min(FIT["hex_l"], stop - face + S.HEX_TOP)      # "nuts" needs a shorter, non-stock hex
    return dict(face=face, hex_top=hex_top, stop=stop, end=end, nut_back=stop + S.INSERT_D)


def _datums(a_over: str = A_OVER) -> dict:
    e = _ends(a_over)
    out = dict(base=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0],
                         note="mounting face: 2 x 10-24 UNC x 7.9 deep at y = +/-12.7 (across the flow); a 15.7 mm "
                              "(0.62 in.) minimum clearance hole centered under the orifice"))
    for name, sg in (("port_in", -1), ("port_out", 1)):
        out[name] = dict(origin=[round(sg * e["nut_back"], 2), 0, PORT_Z], normal=[sg, 0, 0], xref=[0, 0, 1],
                         note=f"1/4 in. Swagelok nut back face ({'IN' if sg < 0 else 'OUT'}), finger-tight; "
                              f"tube stop at x = {sg * e['stop']:.2f}, fitting body end at x = {sg * e['end']:.2f}; "
                              "tube OD 6.35")
    return out


DATUMS = _datums()


def _fitting(sign: int, a_over: str) -> list:
    """SS-400-1-2ST on the +x (sign 1) or -x face: [body solid, nut-and-ferrules solid] in the part frame.
    Built along +z from the block face (z = 0), then turned onto the x axis at the port height."""
    e = _ends(a_over)
    s, h, L = e["stop"] - e["face"], e["hex_top"] - e["face"], e["end"] - e["face"]
    hexb = S.hex_prism(FIT["body_hex"], 0.0, h)                  # bears on the block face (3-902 O-ring inside)
    thread = S.zcyl(S.THREAD_D, h - 0.01, L - h + 0.01)          # 7/16-20 male tube-fitting end
    body = S.fuse([hexb, thread]).cut(S.port_bore(s))
    nut = S.nut_and_ferrules(s)
    out = []
    for shp in (body, nut):
        q = S._rot_to(shp, (sign, 0, 0)).translate(cq.Vector(sign * e["face"], 0, PORT_Z))
        out.append(q)
    return out


def _arrow() -> cq.Workplane:
    """FLOW arrow outline (as engraved; Figure 3 and the photo), a groove ARROW['line'] wide on the -y face."""
    a = ARROW
    pts = [(a["x0"], a["zc"] - a["shaft_h"] / 2), (a["x1"], a["zc"] - a["shaft_h"] / 2),
           (a["x1"], a["zc"] - a["head_h"] / 2), (a["tip"], a["zc"]), (a["x1"], a["zc"] + a["head_h"] / 2),
           (a["x1"], a["zc"] + a["shaft_h"] / 2), (a["x0"], a["zc"] + a["shaft_h"] / 2)]
    wp = cq.Workplane("XZ", origin=(0, -BASE / 2, 0))
    outer = wp.polyline(pts).close().extrude(-a["depth"])
    inner = wp.polyline(pts).close().offset2D(-a["line"]).extrude(-a["depth"] - 0.01)
    return outer.cut(inner)


def reconstruction(a_over: str = A_OVER, nuts: bool = True, text: bool = True) -> cq.Workplane:
    # body block and collar (separate parts on the real valve; fused here, the joint kept as a fine groove)
    block = cq.Workplane("XY").box(BASE, BASE, BLOCK_H, centered=(True, True, False)).edges("|Z").fillet(0.3)
    plate = (cq.Workplane("XY").box(BASE, BASE, PLATE_T, centered=(True, True, False)).faces(">Z").edges()
             .chamfer(0.5).translate((0, 0, BLOCK_H)))
    body = block.union(plate)
    seam = (cq.Workplane("XY").rect(BASE + 2, BASE + 2).rect(BASE - 0.5, BASE - 0.5).extrude(0.3)
            .translate((0, 0, BLOCK_H - 0.15)))
    body = body.cut(seam)
    # coil (black housing), 7/16-14 hex nut and the center-shaft end above it
    top = BLOCK_H + PLATE_T
    coil = (cq.Workplane("XY").circle(COIL_D / 2).extrude(COIL_TOP - top + 0.02).faces(">Z").edges().fillet(COIL_R)
            .translate((0, 0, top - 0.02)))
    ac = NUT["af"] / 0.8660254
    nut = cq.Workplane("XY").polygon(6, ac).extrude(NUT["h"])
    r0, r1 = NUT["af"] / 2, ac / 2 + 1
    cham = (cq.Workplane("XZ").polyline([(r0, 0), (r1, 0), (r1, (r1 - r0) * 0.577)]).close()
            .revolve(360, (0, 0, 0), (0, 1, 0)))                           # 30-degree chamfer on both faces
    nut = nut.cut(cham).cut(cham.mirror("XY").translate((0, 0, NUT["h"]))).translate((0, 0, COIL_TOP))
    stub = (cq.Workplane("XY").circle(STUB_D / 2).extrude(H - COIL_TOP - NUT["h"] + 0.01)
            .faces(">Z").edges().chamfer(0.4).faces(">Z").workplane().hole(3.0, 2.0)
            .translate((0, 0, COIL_TOP + NUT["h"] - 0.01)))
    grommet = (cq.Workplane("YZ").circle(LEADS["d"] / 2).extrude(LEADS["proud"] + 1.0)
               .translate((-COIL_D / 2 - LEADS["proud"], 0, LEADS["z"])))
    body = body.union(coil).union(grommet).union(nut).union(stub)
    # 4 x 8-32 socket-head cap screws through the collar
    for sx in (-1, 1):
        for sy in (-1, 1):
            head = (cq.Workplane("XY").circle(SHCS["d"] / 2).extrude(SHCS["h"]).faces(">Z").edges().fillet(0.3)
                    .faces(">Z").workplane().polygon(6, SHCS["socket"] / 0.8660254).cutBlind(-2.0)
                    .translate((sx * SCREW_XY, sy * SCREW_XY, top - 0.01)))
            body = body.union(head)
    # base: orifice assembly flush in a chamfered bore, its slot, and the two 10-24 mounting holes
    o = ORIFICE
    cb = (o["d_bore"] - o["d_head"]) / 2
    chamfer = cq.Workplane("XY").circle(o["d_bore"] / 2).workplane(offset=cb).circle(o["d_head"] / 2).loft()
    chamfer = chamfer.cut(cq.Workplane("XY").circle(o["d_head"] / 2).extrude(cb + 0.1).translate((0, 0, -0.05)))
    body = body.cut(chamfer.translate((0, 0, -0.001)))                     # 45-degree lead-in around the head
    ring = cq.Workplane("XY").circle(o["d_head"] / 2 + 0.01).circle(o["d_head"] / 2 - 0.25).extrude(0.6)
    slot = (cq.Workplane("XY").rect(o["d_head"] - 0.8, o["slot_w"]).extrude(o["slot_d"])
            .rotate((0, 0, 0), (0, 0, 1), o["slot_deg"]))
    body = body.cut(ring).cut(slot)
    for sy in (-HOLES["dy"], HOLES["dy"]):
        h = (cq.Workplane("XY").circle(HOLES["d"] / 2).extrude(HOLES["depth"])
             .faces("<Z").edges().chamfer(0.4).translate((0, sy, 0)))
        body = body.cut(h)
    # FLOW arrow and lettering on the -y face (the photo; lettering not in Figure 3)
    body = body.cut(_arrow())
    if text:
        try:
            letters = (cq.Workplane("XZ", origin=(-9.2, -BASE / 2, 20.6))
                       .text("FLOW", 4.2, -ARROW["depth"], halign="left", valign="bottom"))
            body = body.cut(letters)
        except Exception:  # noqa: BLE001  (no font on the machine: skip the lettering)
            pass
    # Swagelok ends: body hex and thread stub fused to the block; nuts with ferrules kept as separate solids
    solids = [body.val()]
    for sign in (-1, 1):
        fb, fn = _fitting(sign, a_over)
        solids[0] = solids[0].fuse(fb).clean()
        if nuts:
            solids.append(fn)
    flat = []
    for s_ in solids:
        flat.extend(s_.Solids() if hasattr(s_, "Solids") else [s_])
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(flat)])


def build(source: str = "auto", **kw):
    """(Workplane, source used): MKS's model from cad/vendor-cache/ if part.yaml ever lists one, else the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    w = build()[0]
    bb = w.val().BoundingBox()
    print(PN, round(bb.xmin, 2), round(bb.xmax, 2), round(bb.ymin, 2), round(bb.ymax, 2), round(bb.zmin, 2),
          round(bb.zmax, 2), "valid", w.val().isValid(), "solids", len(w.solids().vals()))
