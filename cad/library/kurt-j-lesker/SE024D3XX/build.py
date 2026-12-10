"""Kurt J. Lesker SE024D3XX: HUMPHREY 310 SOLENOID VALVE, 3-WAY, 24 VDC, 4.5 W, 1/8 NPSF PORTS (pilot for the
pneumatic angle valve).

Reconstruction run 13 (2026-12-10) from Lesker's to-scale vector drawing Dwg-VA-31024VDC.svg (four views, every
dimension in in. [mm]) and Humphrey's 310/410 catalog (pages 8, 11 to 13: mounting holes, manifold holes, bracket
screws, 24 in. leads, manual override). The drawing is to scale at 0.32070 mm per drawing unit: all 18 stated
dimensions come back within 0.01 mm at that one scale, so every outline below is read from the drawing's own
coordinates (third-party file, not committed; part.yaml gives each number's source and confidence).
Lesker's STEP is behind a login, so it is not used here: a person can save it in
cad/vendor-cache/kurt-j-lesker/<part number>/, list it in part.yaml `vendor_cad.files` (file and sha256), and
build() will return it instead.

Drawing frame (used inside this file): X across the 0.75 in. width (left to right in the front view), Y through
the 1.25 in. depth (port 2 face at Y = 0, ports 1 and 3 face at Y = 31.75), Z up from the body bottom (coil and
override on top). Part frame (DATUMS): the valve lies on its right side face (X = 19.05), the face the two #6-32
bracket screws clamp: that face is z = 0 facing -z, x runs toward the coil, y from port 2 toward ports 1 and 3,
origin at the center of the body's side face.
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "SE024D3XX"
S = 0.32070            # mm per drawing unit (least squares over the 18 stated dimensions, spread 0.05 %)

# --- aluminum body (anodized): 0.75 x 1.25 in., 30.86 tall (drawing)
W, D, H = 19.05, 31.75, 30.86
# --- molded coil: 18.92 x 31.62 (Lesker 0.75 [18.92] is the coil width), top 61.58 above the body bottom;
# a 1.92 mm lip on the port 2 side carries the lead wires; vertical edges rounded 0.38
COIL_X, COIL_Y, COIL_TOP = (0.064, 18.985), (0.064, 31.689), 61.577
LIP_Y, LIP_Z0, COIL_R = -1.918, 32.509, 0.382
# corner notch with a molded post, top front right; the same notch turned 180 degrees at the top back left (rear view)
NOTCH = dict(x=(12.498, 18.985), y=(LIP_Y, 8.078), z=56.309)
POST = dict(x=(13.043, 17.690), y=(2.883, 7.533), top=59.153, chamfer=0.25)
# --- non-locking manual override (red in Humphrey's photos): boss, bezel and dome on the coil top, centered
OVR = dict(x=9.525, y=15.878, boss_d=10.160, boss_t=0.253, bezel_d=10.795, bezel_t=0.635, dome_d=4.612, dome_h=1.847)
# --- 24 in. lead wires (two), drawn cut short as the drawing shows them: insulated 2.36 x 5.44, conductor 1.1 x 3.17
LEADS = dict(x=(7.620, 11.430), z=47.775, d=2.364, len=5.439, cond_d=1.10, cond_len=3.175)
# --- three 1/8-27 NPSF ports: 90-degree countersink to 10.29 (0.405 in.), thread zone, 11/32 tap drill 8.71 with a
# flat bottom, orifice 3.58. Depths from the maker's CAD (check mesh, run 13 second pass): the modeled thread runs
# 5.1 deep (drawn here as the 9.49 NPSF pitch diameter), the drill stops flat at 9.12, and each orifice ends blind
# at its own depth (where it meets the valve's inner passages, which are not modeled)
PORT_CSK, PORT_DRILL, PORT_DEPTH, ORIFICE = 10.288, 8.713, 9.12, 3.582
PORT_THREAD = dict(d=9.49, depth=5.1)
PORTS = {  # name: (x, z, face y, outward sign along y, orifice z offset, orifice end depth from the face)
    "port_1": (12.065, 22.151, D, +1, -2.033, 16.3),   # IN (supply), nearest the coil (Humphrey page 11)
    "port_2": (9.525, 15.644, 0.0, -1, 0.0, 11.85),    # OUT (to the angle valve's pilot)
    "port_3": (6.985, 7.241, D, +1, +2.030, 21.5),     # EXH
}
# --- 0.11 in. manifold holes (Humphrey: counterbored, for the 410M manifold): through along y, 2.87 drawn,
# counterbore 4.78 wide x 4.32 deep on the port 2 face, open to the side face (U-slot in the front view)
MANIFOLD_HOLES = [(2.033, 24.152, -1), (17.016, 5.231, +1)]   # (x, z, side the slot opens to)
MH_D, MH_CB_R, MH_CB_DEPTH = 2.870, 2.388, 4.32
# --- 0.16 in. (4.04) mounting holes, through along x, for the 8-288A bracket's two #6-32 x 1 in. screws
MOUNT_HOLES = [(9.627, 23.825), (7.113, 7.110)]   # (y, z); 0.66 [16.71] and 0.10 [2.51] apart (drawing, catalog)
MOUNT_D = 4.039

PORT_NOTE = {"port_1": "IN, supply air (port nearest the coil)", "port_2": "OUT, to the angle valve's pilot port",
             "port_3": "EXH, exhaust"}

# part frame: origin at the center of the right side face (x = W), x along +Z, y along +Y, z along -X
YC, ZC = D / 2, H / 2


def _to_part(x, y, z):
    return [round(z - ZC, 3), round(y - YC, 3), round(W - x, 3)]


DATUMS = dict(
    base=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0],
              note="right side face of the body, clamped by the two #6-32 bracket screws (holes along z); coil toward +x"),
    **{k: dict(origin=_to_part(x, fy, z), normal=[0, s, 0], xref=[1, 0, 0],
               note=f"{PORT_NOTE[k]}; 1/8-27 NPSF, origin at the port center on the face")
       for k, (x, z, fy, s, _, _e) in PORTS.items()},
    leads=dict(origin=_to_part(W / 2, LIP_Y, LEADS["z"]), normal=[0, -1, 0], xref=[1, 0, 0],
               note="two 24 in. lead wires leave the coil lip here, 3.81 apart along z"),
    screw_1=dict(origin=_to_part(W, *MOUNT_HOLES[0]), normal=[0, 0, -1], xref=[1, 0, 0],
                 note="4.04 through hole for a #6-32 screw, axis along z"),
    screw_2=dict(origin=_to_part(W, *MOUNT_HOLES[1]), normal=[0, 0, -1], xref=[1, 0, 0],
                 note="4.04 through hole for a #6-32 screw, axis along z"),
)


def _box(x0, x1, y0, y1, z0, z1):
    return libcad.box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))


def _cyl_y(x, z, r, y0, y1):
    lo, hi = min(y0, y1), max(y0, y1)
    return cq.Workplane("XZ").center(x, z).circle(r).extrude(-(hi - lo)).translate((0, lo, 0))


def _cyl_x(y, z, r, x0, x1):
    lo, hi = min(x0, x1), max(x0, x1)
    return cq.Workplane("YZ").center(y, z).circle(r).extrude(hi - lo).translate((lo, 0, 0))


def _port(x, z, fy, s, dz_orifice, orifice_end):
    """Cutter for one port, opening at y = fy and going into the body (outward direction s along y)."""
    rc, rd, rt = PORT_CSK / 2, PORT_DRILL / 2, PORT_THREAD["d"] / 2
    csk = rc - rt                                    # 90-degree countersink down to the thread zone
    # one 45-degree cone from outside the face down to the thread zone: it crosses the face at the 10.29 rim (a vertex on
    # the face between two collinear cones makes OCC drop the countersink from the face's boundary)
    prof = [(0, -1.0), (rc + 1.0, -1.0), (rt, csk), (rt, PORT_THREAD["depth"]), (rd, PORT_THREAD["depth"]),
            (rd, PORT_DEPTH), (0, PORT_DEPTH)]
    cut = cq.Workplane("XY").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))   # about y, depth along +y
    cut = cut.union(_cyl_y(0, dz_orifice, ORIFICE / 2, PORT_DEPTH - 0.5, orifice_end))
    if s > 0:                                        # back face: into the body is -y
        cut = cut.mirror("XZ")
    return cut.translate((x, fy, z))


def body() -> cq.Workplane:
    b = _box(0, W, 0, D, 0, H)
    for k, p in PORTS.items():
        b = b.cut(_port(*p))
    for x, z, side in MANIFOLD_HOLES:
        b = b.cut(_cyl_y(x, z, MH_D / 2, -1, D + 1))
        slot = _cyl_y(x, z, MH_CB_R, -1, MH_CB_DEPTH).union(
            _box(x, W + 1 if side > 0 else -1, -1, MH_CB_DEPTH, z - MH_CB_R, z + MH_CB_R))
        b = b.cut(slot)
    for y, z in MOUNT_HOLES:
        b = b.cut(_cyl_x(y, z, MOUNT_D / 2, -1, W + 1))
    return b


def _notch_and_post(rot: bool):
    n = _box(NOTCH["x"][0], COIL_X[1] + 1, NOTCH["y"][0] - 1, NOTCH["y"][1], NOTCH["z"], COIL_TOP + 1)
    p = (_box(POST["x"][0], POST["x"][1], POST["y"][0], POST["y"][1], NOTCH["z"] - 0.01, POST["top"])
         .edges(">Z").chamfer(POST["chamfer"]))
    if rot:   # 180 degrees about the coil's vertical axis
        c = cq.Vector(W / 2, (COIL_Y[0] + COIL_Y[1]) / 2, 0)
        n, p = (w.rotate(c, c + cq.Vector(0, 0, 1), 180) for w in (n, p))
    return n, p


def coil() -> cq.Workplane:
    c = _box(COIL_X[0], COIL_X[1], COIL_Y[0], COIL_Y[1], H, COIL_TOP).edges("|Z").fillet(COIL_R)
    lip = _box(COIL_X[0], COIL_X[1], LIP_Y, COIL_Y[0] + 3.0, LIP_Z0, COIL_TOP).edges("|Z").edges("<Y").fillet(COIL_R)
    c = c.union(lip)
    for rot in (False, True):
        n, p = _notch_and_post(rot)
        c = c.cut(n).union(p)
    return c


def override() -> cq.Workplane:
    o, z0 = OVR, COIL_TOP
    boss = libcad.cyl(o["boss_d"] / 2, z0 - 0.01, z0 + o["boss_t"], o["x"], o["y"])
    z1 = z0 + o["boss_t"]
    bezel = libcad.cyl(o["bezel_d"] / 2, z1 - 0.01, z1 + o["bezel_t"], o["x"], o["y"])
    z2 = z1 + o["bezel_t"]
    a, h = o["dome_d"] / 2, o["dome_h"]
    rs = (a * a + h * h) / (2 * h)                   # sphere radius of the cap
    sph = cq.Workplane("XY").sphere(rs).translate((o["x"], o["y"], z2 + h - rs))
    dome = sph.intersect(libcad.box(o["x"] - rs, o["x"] + rs, o["y"] - rs, o["y"] + rs, z2 - 0.01, z2 + h + 1))
    return boss.union(bezel).union(dome)


def leads() -> cq.Workplane:
    L = LEADS
    out = None
    for x in L["x"]:
        y1 = LIP_Y - L["len"]
        w = _cyl_y(x, L["z"], L["d"] / 2, LIP_Y + 0.5, y1).union(
            _cyl_y(x, L["z"], L["cond_d"] / 2, y1 + 0.01, y1 - L["cond_len"]))
        out = w if out is None else out.union(w)
    return out


def _place(wp: cq.Workplane) -> cq.Workplane:
    """Drawing frame -> part frame (rotate +90 degrees about Y, then move the right side face to z = 0)."""
    return wp.rotate((0, 0, 0), (0, 1, 0), 90).translate((-ZC, -YC, W))


def reconstruction(part: str = "valve") -> cq.Workplane:
    """part: 'valve' (body, coil, override, lead stubs as one solid), 'body', 'coil', 'override' or 'leads'."""
    parts = dict(body=body, coil=coil, override=override, leads=leads)
    if part in parts:
        return _place(parts[part]())
    if part != "valve":
        raise ValueError(part)
    return _place(body().union(coil()).union(override()).union(leads()))


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction from Lesker's drawing. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
