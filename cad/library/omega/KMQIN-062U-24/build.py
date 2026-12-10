"""Omega (DwyerOmega) KMQIN-062U-24: type K thermocouple probe, 0.062 in. (1.575 mm) Inconel 600 sheath,
24 in. (609.6 mm) long, ungrounded junction, miniature male connector molded to the probe.

Reconstructed 2026-12-10 (see RECONSTRUCTION.md and part.yaml for every number's source and confidence):
- sheath: diameter and length from the product page (exact); closed, rounded tip (shape visible in
  photos, radius assumed); bends follow the caller's route with fillets of at least BEND_R.
- molded plug, current design (yellow, glass-filled nylon): cross-section, pin set, through-hole and rib
  height from Omega's dimensioned molded-connector drawing (HGJMQIN sheet) and the SMPW drawing; body
  length, boss, rib band and edge radius fitted to silhouettes of three-quarter product photos
  (soft-silhouette fit, IoU 0.96); molded marks and recesses are visible-only details.
- the pins follow the published miniature (SMP) pin set, so the probe mates Omega's SMPW-K-F; jack()
  models that jack from the SMPW drawing for mating and envelope checks (not part of this BOM line).

Frames (mm):
- probe frame: the sheath along +z from the tip (z = 0) to the plug; the plug's pins point +z; the pins'
  plane is x-z, positive (chromel, narrow) pin at -x, negative (alumel, wide) pin at +x; the marking
  face ("+ o - OMEGA") faces +y.
- plug frame (plug()): z = 0 at the boss's back face where the sheath enters, the mating face at
  z = PLUG_FACE_Z, pin tips at PLUG_FACE_Z + PIN_L.
own(path=None, bend_r=BEND_R, roll=0, mate=False): path = [(x, y, z), ...] is the caller's polyline (first
point the tip, mm); corners are bent with radius bend_r and the plug sits where the 609.6 mm sheath
actually ends along that bent route (the last segment is extended by the length the bends save).
"""
from __future__ import annotations

import math

import cadquery as cq

IN = 25.4
# ---- sheath (product page, exact) ------------------------------------------------------------------
SHEATH_D = 0.062 * IN            # 1.575 mm
SHEATH_L = 24.0 * IN             # 609.6 mm, tip to the plug's boss
BEND_R = 3.0 * SHEATH_D          # 4.7 mm: agent rule, at least 2x the sheath diameter for MgO-insulated cable
JUNCTION_Z = 1.6                 # assumed: ungrounded junction about one diameter inside the tip (not published)

# ---- molded plug, current design --------------------------------------------------------------------
BODY_W = 16.662                  # HGJMQIN drawing: 0.656 in. over body
RIB_W = 17.018                   # HGJMQIN drawing: 0.670 in. over ribs
BODY_T = 7.924                   # HGJMQIN drawing: 0.312 in. over body (SMPW drawing 7.9)
BODY_L = 19.6                    # fitted (b022, 0.062 in. probe): 19.7 at the best focal length, 19.1 to 20.1 over its range
BOSS_D, BOSS_L = 7.5, 2.65       # fitted: 7.41 to 7.53 dia, 2.59 to 2.75 long over the focal-length profile
EDGE_R = 0.7                     # fitted 0.44 to 0.89 (b022): radius of the four long edges
BACK_R = 1.2                     # visible: rounded back edges (b021)
RIB_Z = (9.2, 12.2)              # fitted: side rib band, measured back from the mating face
RIB_N, RIB_PITCH, RIB_TH = 5, 0.6, 0.3    # visible: five ribs
HOLE_D, HOLE_Z = 2.54, 4.826     # HGJMQIN drawing: 0.100 in. through-hole, 0.190 in. from the mating face
LABEL_DEPTH = 0.25               # visible: recessed label panel on the back half of the marking face
MARK_H = 0.12                    # visible: embossed "+", "-" and maker's mark height

# ---- pins (HGJMQIN and SMPW drawings, inside the ASTM E1684 limits) ------------------------------
PIN_PITCH = 7.924                # 0.312 in.
PIN_W_POS, PIN_W_NEG = 2.286, 3.175   # 0.090 in. (chromel +), 0.125 in. (alumel -)
PIN_T = 0.793                    # 0.031 in.
PIN_L = 12.7                     # 0.500 in. beyond the mating face
PIN_Y = 0.32                     # drawings: pins sit 3.2 to 3.3 mm from the marking face side (low-medium)
PIN_CHISEL = (2.0, 0.35)         # visible: tip tapers over 2.0 mm to 0.35 mm thick (low)

PLUG_FACE_Z = BOSS_L + BODY_L    # mating face in the plug frame
PLUG_L = PLUG_FACE_Z + PIN_L     # boss back face to pin tips
CONNECTOR_L = PLUG_L             # kept for older callers

# ---- SMPW-K-F jack (SMPW/HMPW data sheet drawing) -------------------------------------------------
JACK_L, JACK_W, JACK_T = 25.4, 16.8, 7.9
JACK_HOLE_Z = 7.16               # through-hole center from the mating face
JACK_WIRE_D = 4.93               # cable hole in the back face
JACK_CAP_L = 5.8                 # drawing proportion: screw cap at the back
JACK_SOCKET_DEPTH = 13.2         # assumed: deeper than the 12.7 mm pins


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def _pin(x, w):
    """One flat prong in the plug frame: full-radius tip in plan, chisel taper in thickness."""
    z0 = PLUG_FACE_Z - 4.0                      # embedded 4 mm in the body (hidden)
    z1 = PLUG_FACE_Z + PIN_L
    r = w / 2
    plan = (cq.Workplane("XZ").center(x, 0)
            .moveTo(-r, z0).lineTo(r, z0).lineTo(r, z1 - r)
            .threePointArc((0, z1), (-r, z1 - r)).close()
            .extrude(PIN_T / 2, both=True))
    lc, tc = PIN_CHISEL
    side = (cq.Workplane("YZ")
            .polyline([(-PIN_T / 2, z0), (PIN_T / 2, z0), (PIN_T / 2, z1 - lc), (tc / 2, z1),
                       (-tc / 2, z1), (-PIN_T / 2, z1 - lc)]).close()
            .extrude(r + 0.5, both=True).translate((x, 0, 0)))
    return plan.intersect(side).translate((0, PIN_Y, 0))


def _mark_plus(x, z, s=1.6, t=0.35):
    a = _box(x - s / 2, x + s / 2, 0, MARK_H, z - t / 2, z + t / 2)
    return a.union(_box(x - t / 2, x + t / 2, 0, MARK_H, z - s / 2, z + s / 2))


def _text(txt, x, z, h):
    """Embossed text on the +y face (x along the width, reading from the pin end). Skipped if no font."""
    try:
        t = cq.Workplane("XZ").text(txt, h, MARK_H, kind="bold", halign="center", valign="center")
        # on XZ the text reads +x, up +z, raised toward -y; a half turn about x stands it on +y,
        # reading +x with its tops away from the pins (as molded)
        t = t.rotate((0, 0, 0), (1, 0, 0), 180)
        return t.translate((x, 0, z))
    except Exception:              # noqa: BLE001 - fonts are optional on the runner
        return None


def plug():
    """Molded plug, current design, with its pins, in the plug frame."""
    z0, z1 = BOSS_L, PLUG_FACE_Z
    body = (cq.Workplane("XY").workplane(offset=z0).rect(BODY_W, BODY_T).extrude(BODY_L)
            .edges("|Z").fillet(EDGE_R))
    try:
        body = body.faces("<Z").edges().fillet(BACK_R)
    except Exception:              # noqa: BLE001
        body = body.faces("<Z").edges().fillet(0.6)
    body = body.faces(">Z").edges().fillet(0.35)
    # side rib band (both narrow faces), ribs rise to RIB_W over the flat of the face
    for i in range(RIB_N):
        zc = z1 - RIB_Z[0] - RIB_TH / 2 - i * RIB_PITCH
        hy = BODY_T / 2 - EDGE_R + 0.2
        for s in (-1, 1):
            xa, xb = sorted((s * (BODY_W / 2 - 0.3), s * RIB_W / 2))
            body = body.union(_box(xa, xb, -hy, hy, zc - RIB_TH / 2, zc + RIB_TH / 2))
    # recessed label panel on the back part of both broad faces
    za, zb = z0 + 1.4, z1 - RIB_Z[0] - 0.4
    for s in (-1, 1):
        y_out = s * BODY_T / 2
        ya, yb = sorted((y_out, y_out - s * LABEL_DEPTH))
        body = body.cut(_box(-BODY_W / 2 + 1.3, BODY_W / 2 - 1.3, ya, yb, za, zb))
    # front panel outline: a shallow groove frames the marked panel on the marking face
    g = 0.3
    xa, xb, zA, zB = -BODY_W / 2 + 1.0, BODY_W / 2 - 1.0, z1 - RIB_Z[0] + 0.6, z1 - 0.9
    frame = _box(xa, xb, BODY_T / 2 - 0.12, BODY_T / 2 + 0.1, zA, zB).cut(
        _box(xa + g, xb - g, BODY_T / 2 - 0.2, BODY_T / 2 + 0.2, zA + g, zB - g))
    body = body.cut(frame)
    # through-hole for the safety clip, across the thickness
    hole = cq.Workplane("XZ").center(0, z1 - HOLE_Z).circle(HOLE_D / 2).extrude(BODY_T, both=True)
    body = body.cut(hole)
    # molded marks on the marking face (+y): "+" by the positive pin, "-" by the negative, maker's mark
    yt = BODY_T / 2
    body = body.union(_mark_plus(-4.9, z1 - 4.2).translate((0, yt - 0.02, 0)))
    body = body.union(_box(4.1, 5.9, yt - 0.02, yt + MARK_H, z1 - 5.6 - 0.175, z1 - 5.6 + 0.175))
    txt = _text("OMEGA", 0.0, z1 - 2.1, 1.7)
    if txt is not None:
        try:
            body = body.union(txt.translate((0, yt - 0.02, 0)))
        except Exception:          # noqa: BLE001
            pass
    # boss (strain relief) where the sheath enters, its back edge rounded
    boss = (cq.Workplane("XY").circle(BOSS_D / 2).extrude(z0 + 0.5).faces("<Z").edges().fillet(0.6))
    body = body.union(boss)
    # sheath entry bore (shows the sheath disappearing into the boss in cutaways)
    body = body.cut(cq.Workplane("XY").circle(SHEATH_D / 2 + 0.02).extrude(6.0))
    pins = _pin(-PIN_PITCH / 2, PIN_W_POS).union(_pin(PIN_PITCH / 2, PIN_W_NEG))
    return body, pins


def jack():
    """Omega SMPW-K-F miniature jack in the plug frame, mated: its face on the plug's mating face."""
    zf = PLUG_FACE_Z
    b = (cq.Workplane("XY").workplane(offset=zf).rect(JACK_W, JACK_T).extrude(JACK_L)
         .edges("|Z").fillet(1.0))
    b = b.faces(">Z").edges().fillet(0.8)
    # screw cap seam and two cap screws at the back
    zc = zf + JACK_L - JACK_CAP_L
    b = b.cut(_box(-JACK_W / 2 - 1, JACK_W / 2 + 1, -JACK_T / 2 - 1, JACK_T / 2 + 1, zc - 0.15, zc + 0.15)
              .cut(_box(-JACK_W / 2 + 0.3, JACK_W / 2 - 0.3, -JACK_T / 2 + 0.3, JACK_T / 2 - 0.3, zc - 1, zc + 1)))
    for x in (-5.0, 5.0):
        head = cq.Workplane("XZ").center(x, zf + JACK_L - JACK_CAP_L / 2).circle(1.5).extrude(-0.4).translate((0, JACK_T / 2, 0))
        slot = _box(x - 1.2, x + 1.2, JACK_T / 2 + 0.2, JACK_T / 2 + 0.5, zf + JACK_L - JACK_CAP_L / 2 - 0.2,
                    zf + JACK_L - JACK_CAP_L / 2 + 0.2)
        b = b.union(head).cut(slot)
    # side rib band under the cap
    for i in range(6):
        z = zc - 1.0 - i * 0.7
        for s in (-1, 1):
            xa, xb = sorted((s * (JACK_W / 2 - 0.3), s * (JACK_W / 2 + 0.18)))
            b = b.union(_box(xa, xb, -JACK_T / 2 + 1.2, JACK_T / 2 - 1.2, z - 0.15, z + 0.15))
    # sockets for the pins, the clip hole and the cable hole
    for x, w in ((-PIN_PITCH / 2, PIN_W_POS), (PIN_PITCH / 2, PIN_W_NEG)):
        b = b.cut(_box(x - w / 2 - 0.15, x + w / 2 + 0.15, PIN_Y - PIN_T / 2 - 0.15, PIN_Y + PIN_T / 2 + 0.15,
                       zf - 0.1, zf + JACK_SOCKET_DEPTH))
    b = b.cut(cq.Workplane("XZ").center(0, zf + JACK_HOLE_Z).circle(1.25).extrude(JACK_T, both=True))
    b = b.cut(cq.Workplane("XY").workplane(offset=zf + JACK_L - 8.0).circle(JACK_WIRE_D / 2).extrude(9.0))
    return b


# ---------------------------------------------------------------------------------- sheath and route
def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v), n


def bent_route(points, r=BEND_R):
    """Fillet a polyline's corners with radius r. Returns (segments, arc length), each segment
    ("line", a, b) or ("arc", a, mid, b, angle)."""
    P = [tuple(map(float, p)) for p in points]
    segs, start = [], P[0]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        u1, _ = _unit(tuple(b[k] - a[k] for k in range(3)))
        u2, _ = _unit(tuple(c[k] - b[k] for k in range(3)))
        cosang = max(-1.0, min(1.0, sum(u1[k] * u2[k] for k in range(3))))
        th = math.acos(cosang)                     # turning angle
        if th < 1e-6:
            continue
        tl = r * math.tan(th / 2)
        t1 = tuple(b[k] - u1[k] * tl for k in range(3))
        t2 = tuple(b[k] + u2[k] * tl for k in range(3))
        bis, _ = _unit(tuple(u2[k] - u1[k] for k in range(3)))
        cen = tuple(b[k] + bis[k] * r / math.cos(th / 2) for k in range(3))
        mdir, _ = _unit(tuple(b[k] - cen[k] for k in range(3)))
        mid = tuple(cen[k] + mdir[k] * r for k in range(3))
        segs.append(("line", start, t1))
        segs.append(("arc", t1, mid, t2, th))
        start = t2
    segs.append(("line", start, P[-1]))
    length = sum(math.dist(s[1], s[2]) if s[0] == "line" else r * s[4] for s in segs)
    return segs, length


def check_route(points, r=BEND_R):
    """(ok, notes): every bend fits its neighbors' straight lengths at radius r."""
    notes, ok = [], True
    P = [tuple(map(float, p)) for p in points]
    tls = [0.0]
    for i in range(1, len(P) - 1):
        u1, _ = _unit(tuple(P[i][k] - P[i - 1][k] for k in range(3)))
        u2, _ = _unit(tuple(P[i + 1][k] - P[i][k] for k in range(3)))
        th = math.acos(max(-1.0, min(1.0, sum(u1[k] * u2[k] for k in range(3)))))
        tls.append(r * math.tan(th / 2))
    tls.append(0.0)
    for i in range(len(P) - 1):
        seg = math.dist(P[i], P[i + 1])
        need = tls[i] + tls[i + 1]
        if need > seg + 1e-9:
            ok = False
            notes.append(f"segment {i} is {seg:.2f} mm, its bends need {need:.2f} mm at r = {r:.2f}")
    first = math.dist(P[0], P[1]) - tls[1] if len(P) > 2 else math.dist(P[0], P[1])
    notes.append(f"first bend starts {first:.1f} mm from the tip")
    return ok, notes


def _path_wire(segs):
    edges = []
    for s in segs:
        if s[0] == "line":
            if math.dist(s[1], s[2]) > 1e-6:
                edges.append(cq.Edge.makeLine(cq.Vector(*s[1]), cq.Vector(*s[2])))
        else:
            edges.append(cq.Edge.makeThreePointArc(cq.Vector(*s[1]), cq.Vector(*s[2]), cq.Vector(*s[3])))
    return cq.Wire.assembleEdges(edges)


def _sheath(segs):
    """Sheath solid along the bent route with a rounded tip whose apex is the route's first point."""
    a0, a1 = segs[0][1], segs[0][2]
    d, _ = _unit(tuple(a1[k] - a0[k] for k in range(3)))
    rr = SHEATH_D / 2
    # start the sweep one radius in from the tip; a hemisphere closes it
    s0 = tuple(a0[k] + d[k] * rr for k in range(3))
    segs = [("line", s0, a1)] + list(segs[1:])
    wire = _path_wire(segs)
    circ = cq.Wire.makeCircle(rr, cq.Vector(*s0), cq.Vector(*d))
    tube = cq.Solid.sweep(circ, [], wire, transitionMode="round")
    cap = cq.Solid.makeSphere(rr, cq.Vector(*s0), angleDegrees1=-90, angleDegrees2=90)
    return tube.fuse(cap).clean()


def _frame_at(segs, length, r=BEND_R):
    """Point and tangent at arc length `length` along the route (the last segment extended if short)."""
    acc = 0.0
    for s in segs:
        L = math.dist(s[1], s[2]) if s[0] == "line" else r * s[4]
        if s is segs[-1] or acc + L >= length:
            break
        acc += L
    a, b = s[1], s[2]
    d, _ = _unit(tuple(b[k] - a[k] for k in range(3)))
    rem = length - acc
    return tuple(a[k] + d[k] * rem for k in range(3)), d


def _orient(shape, d, roll=0.0, at=(0, 0, 0)):
    """Rotate a plug-frame shape so its +z lies along d (minimal rotation, then roll about d), move it."""
    if roll:
        shape = shape.rotate((0, 0, 0), (0, 0, 1), roll)
    z = (0.0, 0.0, 1.0)
    ax = (z[1] * d[2] - z[2] * d[1], z[2] * d[0] - z[0] * d[2], z[0] * d[1] - z[1] * d[0])
    if math.sqrt(sum(c * c for c in ax)) > 1e-9:
        ang = math.degrees(math.acos(max(-1.0, min(1.0, d[2]))))
        shape = shape.rotate((0, 0, 0), ax, ang)
    elif d[2] < 0:
        shape = shape.rotate((0, 0, 0), (1, 0, 0), 180)
    return shape.translate(at)


def _route(path, r):
    """Bent route whose arc length is SHEATH_L: the bends save length, so the last segment runs on."""
    segs, length = bent_route(path, r)
    a, b = segs[-1][1], segs[-1][2]
    d, n = _unit(tuple(b[k] - a[k] for k in range(3)))
    segs[-1] = ("line", a, tuple(a[k] + d[k] * (n + SHEATH_L - length) for k in range(3)))
    end, d = _frame_at(segs, SHEATH_L, r)
    return segs, end, d


def own(path=None, bend_r=None, roll=0.0, mate=False, pins=True):
    """The whole probe in the caller's frame: sheath along `path` (bent at bend_r), plug at its end."""
    path = path or [(0.0, 0.0, 0.0), (0.0, 0.0, SHEATH_L)]
    segs, end, d = _route(path, BEND_R if bend_r is None else bend_r)
    sheath = _sheath(segs)
    body, pin_set = plug()
    shp = body.union(pin_set) if pins else body
    if mate:
        shp = shp.union(jack())
    con = _orient(shp, d, roll, end)
    return cq.Workplane("XY").add(sheath).union(con)


def parts(path=None, bend_r=None, roll=0.0):
    """Named solids for renders: sheath, plug body, pins and the mated jack, in the caller's frame."""
    path = path or [(0.0, 0.0, 0.0), (0.0, 0.0, SHEATH_L)]
    segs, end, d = _route(path, BEND_R if bend_r is None else bend_r)
    body, pin_set = plug()
    return {"sheath": cq.Workplane("XY").add(_sheath(segs)),
            "plug": _orient(body, d, roll, end),
            "pins": _orient(pin_set, d, roll, end),
            "jack": _orient(jack(), d, roll, end)}


def vendor():
    return None                  # Omega offers no STEP for this probe on its page (checked 2026-12-10)


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention."""
    if source == "vendor":
        raise FileNotFoundError("no vendor CAD for KMQIN-062U-24")
    return own(**kw), "drawing"         # "drawing" = our reconstruction (libcad convention)


_FACE = SHEATH_L + PLUG_FACE_Z
DATUMS = {
    "junction": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, -1),
                     note="sheath tip apex; the ungrounded junction sits about JUNCTION_Z inside it (assumed)"),
    "junction_est": dict(origin=(0.0, 0.0, JUNCTION_Z), normal=(0, 0, -1), note="assumed junction position"),
    "sheath_end": dict(origin=(0.0, 0.0, SHEATH_L), normal=(0, 0, 1), note="sheath enters the plug's boss"),
    "mating_face": dict(origin=(0.0, 0.0, _FACE), normal=(0, 0, 1),
                        note="plug face; SMPW-K-F face seats here; pins at x = -3.962 (+) and +3.962 (-)"),
    "pins": dict(origin=(0.0, 0.0, _FACE + PIN_L), normal=(0, 0, 1),
                 note="pin tips; miniature male, mates SMPW-K-F"),
    "clip_hole": dict(origin=(0.0, 0.0, _FACE - HOLE_Z), normal=(0, 1, 0), note="2.54 mm through-hole axis"),
}
