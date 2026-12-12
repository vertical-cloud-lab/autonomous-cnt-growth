"""Thorlabs CS165MU/M Zelux 1.6 MP monochrome CMOS camera, USB 3.0, M6 taps: our reconstruction and the vendor STEP.

Sources: the maker's drawing itn004443-e0w.pdf (rev A, "ZELUX CAMERA, MONO, METRIC") for the 43.7 x 47.2 x
15.0 mm housing, the SM1 (1.035"-40) internal thread, the four 4-40 cage taps on a 30 mm square, the M6
post taps 6.0 mm behind the front face, the USB 3.0 Micro-B port (8.7 mm behind the front, 10.0 mm above
the axis) and the image plane 9.0 mm behind the front face; the maker's STEP itn004443-e0w.step (cached,
not committed) for the domed front, the corner radii, the bore, the retaining ring and window, and the
side the second M6 tap is on; the family page for what ships with the camera (see part.yaml).

The camera has no C-mount of its own: its front is an SM1 internal thread. A C-mount lens needs Thorlabs'
SM1A10Z adapter (external SM1, internal C-mount, 9.1 mm spacer; sold separately), which puts the lens
seat 9.1 mm in front of the housing. own(adapter=True) adds it; the default is the camera alone, as
bought and as the vendor STEP shows it.

Frame: z along the optical axis, out of the camera toward the scene; origin on the axis at the C-mount
lens seat, that is the front face of the SM1A10Z adapter threaded fully in (housing front face at
z = -9.1); y up (the label face, away from the bottom M6 tap); x toward the USB port side.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
STEP = ROOT / "cad" / "vendor-cache" / "thorlabs" / "CS165MU_M" / "itn004443-e0w.step"

# housing (drawing 43.7 x 47.2 x 15.0 mm; the STEP's exact values used), high
W, H, DEPTH = 43.688, 47.244, 14.986
ADAPTER = 9.1                    # SM1A10Z drawing itn004669: 0.36 in [9.1 mm] spacer in front of the housing, high
FRONT = -ADAPTER                 # housing front face (where the SM1A10Z shoulder seats)
BACK = FRONT - DEPTH
IMAGE = FRONT - 9.0              # drawing: "0.35 in [9.0 mm] nominal distance to image plane", high
STEP_DZ = -(11.049 + ADAPTER)    # vendor frame -> ours: the STEP's front face is at z = 11.049
CROWN = 0.76                     # STEP: the front is domed, 0.76 mm lower at the rim than at the bore seat, medium
R_SEAT = 15.5                    # STEP: flat annulus around the bore where the adapter seats, medium
R_CORNER = 1.5                   # STEP/render: vertical edge radius, medium
D_SM1 = 26.289                   # SM1 1.035"-40 internal thread, modeled at the major diameter, high
SM1_DEPTH = 3.6                  # STEP: thread open to the SM1RR retaining ring, high
D_RING_AP = 22.91                # STEP: SM1RR retaining ring aperture, high
RING_DEPTH = 5.631               # STEP: window face below the housing front, high
CAGE = 30.0                      # drawing: 4-40 taps on a 30 mm square (ER cage rods), high
D_440, D_440_CB = 2.26, 6.604    # STEP: 4-40 tap drill and the 0.76 mm deep relief around each tap, high
D_M6, M6_DEPTH = 5.0, 6.6        # STEP: M6 tap drill and depth (modeled at the drill diameter, as the STEP), high
M6_Z = FRONT - 6.0               # drawing: 0.24 in [6.0 mm] behind the front face, high
USB_Y, USB_Z = 10.04, -18.024    # STEP (drawing: 10.0 mm above the axis, 8.7 mm behind the front), high
USB_W, USB_H, USB_DEPTH = 12.2, 3.0, 5.0   # USB 3.0 Micro-B receptacle opening, medium
USB_SCREW_DY, D_USB_SCREW = 9.0, 1.6       # STEP: cable retention screw taps 9.0 mm above and below the port, high
WALL, CAV_Z0, CAV_Z1 = 1.5, BACK + 1.6, FRONT - 7.112   # STEP: back plate 1.6 mm, front plate 7.11 mm; wall assumed, low
PCB_Z0, PCB_T = -20.65, 1.524    # STEP: main board inside the housing (volume only), high


def _adapter():
    """SM1A10Z: knurled ring 31.0 mm x 9.1 mm, internal C-mount, SM1 external thread 3.1 mm (drawing itn004669)."""
    ring = cq.Workplane("XY").workplane(offset=FRONT).circle(31.0 / 2).extrude(ADAPTER)
    thread = cq.Workplane("XY").workplane(offset=FRONT).circle(D_SM1 / 2).extrude(-3.1)
    a = ring.union(thread)
    a = a.cut(cq.Workplane("XY").workplane(offset=0.0).circle(25.4 / 2).extrude(-7.0))      # C-mount 1.000"-32, major
    a = a.cut(cq.Workplane("XY").workplane(offset=FRONT - 3.1).circle(23.4 / 2).extrude(ADAPTER + 3.1))  # 23.4 clear aperture
    return a


def own(adapter: bool = False):
    body = (cq.Workplane("XY").workplane(offset=BACK).rect(W, H).extrude(DEPTH)
            .edges("|Z").fillet(R_CORNER))
    # crowned front: outside the flat adapter seat the face falls CROWN to the corners (STEP: a shallow
    # dome; drawn here as a cone, which keeps the bounding box exact)
    r_c, r_out = 32.2, 40.0
    drop = CROWN * (r_out - R_SEAT) / (r_c - R_SEAT)
    crown = (cq.Workplane("XZ").polyline([(R_SEAT, FRONT), (r_out, FRONT - drop), (r_out, FRONT + 1.0), (R_SEAT, FRONT + 1.0)])
             .close().revolve(360, (0, 0, 0), (0, 1, 0)))
    body = body.cut(crown)
    # SM1 bore, retaining-ring aperture down to the window
    body = body.cut(cq.Workplane("XY").workplane(offset=FRONT).circle(D_SM1 / 2).extrude(-SM1_DEPTH))
    body = body.cut(cq.Workplane("XY").workplane(offset=FRONT).circle(D_RING_AP / 2).extrude(-RING_DEPTH))
    # 4-40 cage taps with their reliefs
    pts = [(sx * CAGE / 2, sy * CAGE / 2) for sx in (-1, 1) for sy in (-1, 1)]
    body = body.cut(cq.Workplane("XY").workplane(offset=FRONT).pushPoints(pts).circle(D_440_CB / 2).extrude(-0.762))
    body = body.cut(cq.Workplane("XY").workplane(offset=FRONT).pushPoints(pts).circle(D_440 / 2).extrude(-5.0))
    # hollow interior (front plate, side walls and back plate stay), bosses kept under the two M6 taps
    cav = cq.Workplane("XY").workplane(offset=CAV_Z0).rect(W - 2 * WALL, H - 2 * WALL).extrude(CAV_Z1 - CAV_Z0)
    cav = cav.cut(cq.Workplane("XY").workplane(offset=CAV_Z0).center(0, -H / 2 + 4).rect(10, 8).extrude(CAV_Z1 - CAV_Z0))
    cav = cav.cut(cq.Workplane("XY").workplane(offset=CAV_Z0).center(-W / 2 + 4, 0).rect(8, 10).extrude(CAV_Z1 - CAV_Z0))
    cav = cav.cut(cq.Workplane("XY").workplane(offset=CAV_Z0).center(W / 2 - 4, USB_Y).rect(8, 22).extrude(CAV_Z1 - CAV_Z0))
    body = body.cut(cav)
    body = body.union(cq.Workplane("XY").workplane(offset=PCB_Z0).rect(W - 2 * WALL, H - 2 * WALL).extrude(PCB_T))
    # M6 post taps: bottom face (-y) and left side (-x), 6.0 mm behind the front face
    body = body.cut(cq.Workplane("XZ").workplane(offset=H / 2).center(0, M6_Z).circle(D_M6 / 2).extrude(-M6_DEPTH))
    body = body.cut(cq.Workplane("YZ").workplane(offset=-W / 2).center(0, M6_Z).circle(D_M6 / 2).extrude(M6_DEPTH))
    # USB 3.0 Micro-B port on the +x side, with the two cable retention screw taps
    port = cq.Workplane("YZ").workplane(offset=W / 2).center(USB_Y, USB_Z).slot2D(USB_W, USB_H).extrude(-USB_DEPTH)
    body = body.cut(port)
    body = body.cut(cq.Workplane("YZ").workplane(offset=W / 2).pushPoints(
        [(USB_Y - USB_SCREW_DY, USB_Z + 0.25), (USB_Y + USB_SCREW_DY, USB_Z + 0.25)]).circle(D_USB_SCREW / 2).extrude(-3.0))
    if adapter:
        body = body.union(_adapter())
    return body


_cache: dict = {}


def vendor():
    if not STEP.exists():
        return None
    if "v" not in _cache:      # 15 MB STEP: about 6 s to load, so load it once per process
        raw = cq.importers.importStep(str(STEP))
        comp = cq.Compound.makeCompound(raw.vals())
        # maker's frame: optical axis +z, front face at z = 11.049, USB port on +x, label (top) on +y.
        # Ours differs only by the move that puts the lens seat (front + 9.1 mm adapter) at z = 0.
        _cache["v"] = comp.translate(cq.Vector(0, 0, STEP_DZ))
    return cq.Workplane("XY").newObject([_cache["v"]])


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: the maker's CAD from the cache
    for "auto" or "vendor" when it is there, otherwise own(), the reconstruction ("drawing")."""
    import libcad as _L          # the render guard: renders and CNT_VENDOR_CAD=off keep the reconstruction (issue 48)
    if source == "vendor" or (source == "auto" and _L.vendor_allowed()):
        v = vendor()
        if v is not None:
            _L.VENDOR_USED.add(_L.ref_of(HERE))   # arms libcad's write guard in this process
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError("vendor CAD not cached: run cad/library/fetch_vendor_cad.py")
    return own(**kw), "drawing"


DATUMS = {
    # C-mount lens seat: the front face of the SM1A10Z adapter (there only with the adapter fitted)
    "c_mount_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1), thread='C-mount 1.000"-32 UN-2B (in SM1A10Z)'),
    # image plane: drawing, 9.0 mm behind the housing front, 18.1 mm behind the lens seat (17.526 mm C-mount
    # flange focal distance in air plus the focus shift of the 1.1 mm window and the sensor cover glass)
    "sensor_plane": dict(origin=(0.0, 0.0, IMAGE), normal=(0, 0, 1)),
    "housing_front": dict(origin=(0.0, 0.0, FRONT), normal=(0, 0, 1), thread='SM1 1.035"-40 internal'),
    "back_face": dict(origin=(0.0, 0.0, BACK), normal=(0, 0, -1)),
    "mount_holes": dict(origin=(0.0, -H / 2, M6_Z), normal=(0, -1, 0), thread="M6 x 1.0, 6.6 mm deep",
                        points=[(0.0, -H / 2, M6_Z), (-W / 2, 0.0, M6_Z)],
                        normals=[(0, -1, 0), (-1, 0, 0)]),
    "mount_hole_bottom": dict(origin=(0.0, -H / 2, M6_Z), normal=(0, -1, 0)),
    "mount_hole_side": dict(origin=(-W / 2, 0.0, M6_Z), normal=(-1, 0, 0)),
    "cage_holes": dict(origin=(CAGE / 2, CAGE / 2, FRONT), normal=(0, 0, 1), thread="4-40 UNC",
                       points=[(sx * CAGE / 2, sy * CAGE / 2, FRONT) for sx in (-1, 1) for sy in (-1, 1)]),
    "usb_connector": dict(origin=(W / 2, USB_Y, USB_Z), normal=(1, 0, 0)),
}
