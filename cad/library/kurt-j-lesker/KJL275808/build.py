"""Kurt J. Lesker KJL275808: KJLC 275i convection gauge with integrated controller and Torr/mTorr display, KF40,
non-linear output.

Reconstruction from the KJLC 275i instruction manual (section 1.3 dimensions, DE-9P connector) and a calibrated
silhouette fit to Lesker's three product photos of the 275i (run 13: SAM 2.1 masks, one pinhole camera per photo,
shared shape parameters). Every dimension's source, uncertainty and confidence is in part.yaml, and the method is
in RECONSTRUCTION.md. Lesker's own STEP is behind a login, so it is not used: a person can save it in
cad/vendor-cache/kurt-j-lesker/KJL275808/, list it in part.yaml `vendor_cad.files` (file and sha256), and
build() will return it instead.

Frame (mm): KF40 sealing face at z = 0 facing -z, port stem along +z. The 29.0 mm sensor tube lies horizontal
at z = ZA along x, display face toward -x, tube end toward +x; the knurled thumbwheel is on the -y side (right of
the display as you face it). The gauge is meant to be mounted this way: the manual recommends the tube axis
horizontal, port down.
"""
import math
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "standards"))
import vacuum_flanges as V  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "KJL275808"

# ---- published (KJLC 275i manual, section 1.3) ----
L = 4.12 * 25.4       # display face to tube end, 4.12 in. (104.648; was 104.7, 0.052 long: issue 48 dimension check)
D_HEAD = 48.3        # display head, 1.9 in. (stated to 0.1 in.; the photo fit gives 47.9 +/- 0.6)
D_TUBE = 29.0        # sensor tube, 1.14 in.
A_KF40 = 33.0        # tube bottom to the KF40 sealing face, 1.30 in. (NW40KF row of the fitting table)
ZA = A_KF40 + D_TUBE / 2   # tube axis above the sealing face: 47.5

# ---- fitted to the three product photos (run 13; uncertainties in part.yaml) ----
X_PORT = 68.1        # display face to the port axis
H_CYL = 20.1         # display face to the (virtual) corner where the head cylinder meets the cone
R_FILLET = 6.6       # blend between head cylinder and cone
X_CONE = 47.1        # display face to the cone's small end, where it steps down to the tube
D_CONE = 31.5        # cone small-end diameter
D_STEM = 12.4        # port stem tube
CAP_L = 8.0          # front cap (display bezel) length, from the seam in the side photo
RIM_R = 1.0          # front rim round (the face-on photo shows the flat blue face out to r = 23.3)
FACE_D = 46.6        # blue face inside the black rim (photo 1)
END_R = 0.8          # tube end edge round (agent-proposed)

# ---- display face features (photo 1 back-projected onto the face plane with the fitted camera) ----
WINDOW = dict(w=21.8, h=9.3, z=13.6)          # LED display window, center above the axis
LEDS = [(7.9, 5.05), (7.9, 2.8)]              # (y, z) of the mTorr and Torr unit LEDs; +y is left as you face it
LED_D = 2.0
DSUB_Z = -8.95                                 # DE-9P center below the axis (standoff centers, photo 1)
# DE-9P, shell size E (EIA/IEC D-subminiature standard values; the manual names a 9-pin D-sub male, DE-9P)
DSUB = dict(fl_w=30.81, fl_h=12.55, fl_t=0.8, top=16.9, bot=14.6, sh_h=8.4, sh_l=6.0, wall=0.5,
            pitch=2.77, row=2.84, pin_d=1.0, pin_l=4.0, holes=24.99, hex_af=4.8, hex_l=4.8)
WHEEL = dict(d=13.0, t=1.7, x=4.3, proud=2.5, slot_w=3.1, slot_h=12.9, teeth=40)   # knurled thumbwheel

KF_HUB_D, KF_HUB_L, BORE = 20.0, 4.0, 9.4      # KF40 collar on the 12.4 stem: agent-proposed (no KF40 photo)

DATUMS = dict(
    kf_face=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0],
                 note="KF40 sealing face; port stem along +z, tube horizontal at z = 47.5 along x, display toward -x"),
    display=dict(origin=[-X_PORT, 0, ZA], normal=[-1, 0, 0], xref=[0, -1, 0], note="display face center"),
    connector=dict(origin=[-X_PORT - DSUB["fl_t"] - DSUB["sh_l"], 0, ZA + DSUB_Z], normal=[-1, 0, 0], xref=[0, -1, 0],
                   note="DE-9P mating face; the cable plug moves along +x onto it"),
    tube_end=dict(origin=[L - X_PORT, 0, ZA], normal=[1, 0, 0], xref=[0, 1, 0], note="closed end of the sensor tube"),
)


def _head_tube() -> cq.Workplane:
    """Body of revolution about the tube axis, built along +x from the display face at x = 0."""
    R, rc, rt = D_HEAD / 2, D_CONE / 2, D_TUBE / 2
    a = math.atan2(R - rc, X_CONE - H_CYL)                  # cone half angle
    t = R_FILLET * math.tan(a / 2)
    cx, cy = H_CYL - t, R - R_FILLET                        # fillet center
    mid = (cx + R_FILLET * math.sin(a / 2), cy + R_FILLET * math.cos(a / 2))
    end = (cx + R_FILLET * math.sin(a), cy + R_FILLET * math.cos(a))
    s45 = math.sqrt(0.5)
    w = (cq.Workplane("XY").moveTo(0, 0).lineTo(0, R - RIM_R)
         .threePointArc((RIM_R * (1 - s45), R - RIM_R * (1 - s45)), (RIM_R, R))
         .lineTo(H_CYL - t, R).threePointArc(mid, end)
         .lineTo(X_CONE, rc).lineTo(X_CONE, rt).lineTo(L - END_R, rt)
         .threePointArc((L - END_R * (1 - s45), rt - END_R * (1 - s45)), (L, rt - END_R))
         .lineTo(L, 0).close())
    body = w.revolve(360, (0, 0, 0), (1, 0, 0))
    seam = (cq.Workplane("YZ").workplane(offset=CAP_L - 0.2).circle(R + 1).circle(R - 0.3).extrude(0.4))
    return body.cut(seam)


def _face_features(body: cq.Workplane) -> cq.Workplane:
    R = D_HEAD / 2
    yz = cq.Workplane("YZ")
    # flat blue face sits 0.2 mm below the black rim; LED window and unit LEDs recessed further
    body = body.cut(yz.circle(FACE_D / 2).extrude(0.2))
    body = body.cut(yz.center(0, WINDOW["z"]).rect(WINDOW["w"], WINDOW["h"]).extrude(0.6))
    for y, z in LEDS:
        body = body.cut(yz.center(-y, z).circle(LED_D / 2).extrude(0.5))   # YZ workplane local x is -y
    # thumbwheel slot through the front cap's side wall (-y)
    sl = cq.Workplane("XY").box(WHEEL["slot_w"], 5.0, WHEEL["slot_h"]).translate((WHEEL["x"], -R + 1.5, 0))
    body = body.cut(sl)
    return body


def _dsub() -> cq.Workplane:
    """DE-9P on the display face, mating face toward -x; built at the face (x = 0) and centered on y = 0, z = 0."""
    d = DSUB
    yz = cq.Workplane("YZ")
    fl = yz.rect(d["fl_w"], d["fl_h"]).extrude(-d["fl_t"]).edges("|X").fillet(1.0)
    hole_y = d["holes"] / 2
    fl = fl.cut(yz.pushPoints([(-hole_y, 0), (hole_y, 0)]).circle(1.55).extrude(-d["fl_t"]))
    # D-shaped shell, wider row (5 pins) on top; YZ local (u, v) = (-y, z)
    ht, hb, hh = d["top"] / 2, d["bot"] / 2, d["sh_h"] / 2
    outer = [(-ht, hh), (ht, hh), (hb, -hh), (-hb, -hh)]
    sh = yz.workplane(offset=-d["fl_t"]).polyline(outer).close().extrude(-d["sh_l"])
    sh = sh.edges("|X").fillet(1.2)
    w_ = d["wall"]
    inner = [(-ht + w_, hh - w_), (ht - w_, hh - w_), (hb - w_, -hh + w_), (-hb + w_, -hh + w_)]
    cav = (yz.workplane(offset=-d["fl_t"] - 1.5).polyline(inner).close().extrude(-d["sh_l"] + 1.5 - 0.01)
           .edges("|X").fillet(0.8))
    sh = sh.cut(cav)
    con = fl.union(sh)
    pins = [((i - 2) * d["pitch"], d["row"] / 2) for i in range(5)] + [((i - 1.5) * d["pitch"], -d["row"] / 2) for i in range(4)]
    con = con.union(yz.workplane(offset=-d["fl_t"] - 1.5).pushPoints(pins).circle(d["pin_d"] / 2).extrude(-d["pin_l"] + 0.5))
    hexes = (yz.workplane(offset=-d["fl_t"]).pushPoints([(-hole_y, 0), (hole_y, 0)])
             .polygon(6, d["hex_af"] / math.cos(math.pi / 6)).extrude(-d["hex_l"]))
    hexes = hexes.cut(yz.workplane(offset=-d["fl_t"]).pushPoints([(-hole_y, 0), (hole_y, 0)]).circle(1.2).extrude(-d["hex_l"]))
    return con.union(hexes)


def _wheel() -> cq.Workplane:
    n, r_o, r_i = WHEEL["teeth"], WHEEL["d"] / 2, WHEEL["d"] / 2 - 0.3
    pts = []
    for k in range(2 * n):
        r = r_o if k % 2 == 0 else r_i
        a = math.pi * k / n
        pts.append((r * math.cos(a), r * math.sin(a)))
    yc = -(D_HEAD / 2 + WHEEL["proud"] - r_o)
    return (cq.Workplane("YZ").workplane(offset=WHEEL["x"] - WHEEL["t"] / 2).polyline(pts).close()
            .extrude(WHEEL["t"]).translate((0, yc, 0)))


def reconstruction(part: str = "all") -> cq.Workplane:
    """part: 'all' (default), 'head' (head, tube, display face, connector, wheel) or 'flange' (KF40 and stem)."""
    from libload import place
    head = _face_features(_head_tube()).union(_dsub().translate((0, 0, DSUB_Z))).union(_wheel())
    head = head.translate((-X_PORT, 0, ZA))
    f0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
    kd = V.kf_flange_depth("KF40", KF_HUB_D)
    fl = place(V.kf_flange("KF40", KF_HUB_D, BORE, hub_len=KF_HUB_L), f0, at=(0, 0, 0), normal=(0, 0, -1), xref=(1, 0, 0))
    stem = (cq.Workplane("XY").workplane(offset=kd + KF_HUB_L - 0.5).circle(D_STEM / 2).circle(BORE / 2 - 0.6)
            .extrude(ZA - (kd + KF_HUB_L - 0.5)))
    base = fl.union(stem)
    if part == "head":
        return head
    if part == "flange":
        return base
    return base.union(head)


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
