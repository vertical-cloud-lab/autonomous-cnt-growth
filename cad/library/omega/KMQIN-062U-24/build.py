"""Omega (DwyerOmega) KMQIN-062U-24: type K thermocouple probe, 0.062 in. (1.575 mm) Inconel 600 sheath,
24 in. (609.6 mm) long, ungrounded junction, miniature male connector molded to the probe.

Reconstructed 2026-12-10 (see RECONSTRUCTION.md and part.yaml for every number's source and confidence):
- sheath: diameter and length from the product page (exact); closed, rounded tip (shape visible in
  photos, radius assumed); bends follow the caller's route with fillets of at least BEND_R.
- molded plug, current design (yellow, glass-filled nylon): cross-section, over-rib size, pin set and
  through-hole from Omega's dimensioned molded-connector drawing (HGJMQIN sheet) and the SMPW drawing; body
  length, boss and edge radius fitted to silhouettes of three-quarter product photos (soft-silhouette fit,
  CAD IoU 0.967); panel frame, groove, rib and mark positions measured on two near-frontal box photos of a
  mated plug (scale from the drawings' clip-hole spacing); relief heights are visible-only details.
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
BEND_R = 3.0 * SHEATH_D          # 4.72 mm, agent choice: WIKA gives 5 x D as the minimum for sheathed
                                 # thermocouples; Omega's own figure (2.5 x D) is unverified. Pass bend_r to change it
JUNCTION_Z = 1.6                 # assumed: ungrounded junction about one diameter inside the tip (not published)

# ---- molded plug, current design --------------------------------------------------------------------
BODY_W = 16.662                  # HGJMQIN drawing: 0.656 in. over body
RIB_W = 17.018                   # HGJMQIN drawing: 0.670 in. over ribs
RIB_T = 8.280                    # HGJMQIN drawing: 0.326 in. over ribs (the ribs wrap onto the broad faces' edges)
BODY_T = 7.924                   # HGJMQIN drawing: 0.312 in. over body (SMPW drawing 7.9)
BODY_L = 19.6                    # fitted +-0.3 (P2a): CAD silhouette and groove agree at f = 2800 px
                                 # (recon/p2a_texture_check.py); the soft-fit profile alone gave 19.1 to 20.1
BOSS_D, BOSS_L = 7.5, 2.65       # fitted: 7.41 to 7.53 dia, 2.59 to 2.75 long over the focal-length profile
EDGE_R = 0.7                     # fitted 0.44 to 0.89 (b022): radius of the four long edges
BACK_R = 1.2                     # visible: rounded back edges (b021)
HOLE_D, HOLE_Z = 2.54, 4.826     # HGJMQIN drawing: 0.100 in. through-hole, 0.190 in. from the mating face
# Marking-face and side details, measured on two near-frontal photos of mated plugs (P5a, P5b) in mm back
# from the mating face, scaled by the 11.99 mm clip-hole spacing of the mated jack: about +-0.3 mm
PANEL_Z = (0.25, 7.1)            # frame round the marked panel, front and back edges
GROOVE_Z, GROOVE_D = (7.95, 9.1), 0.5     # groove across both narrow faces (depth guessed)
LABEL_Z0 = 9.45                  # front edge of the label recess and of the ribbed rear section
RIB_Z0, RIB_N, RIB_PITCH, RIB_TH = 10.40, 5, 1.21, 0.6   # first rib's center, count (P2a), pitch, width
RIB_WRAP = 1.2                   # ribs run this far onto the broad faces from each long edge (visible)
MARK_Z, MARK_X, MARK_S = 5.0, 3.7, 2.2    # "+" and "-": centers in line with the clip hole, size
LABEL_DEPTH = 0.25               # visible: recessed label panel on the back half of both broad faces
MARK_H = 0.12                    # visible: embossed "+", "-" and maker's mark height

# ---- pins (HGJMQIN drawing S4; ASTM E1684 limits, S6, except the negative pin's 3.048 vs 3.07 min) -----
PIN_PITCH = 7.924                # 0.312 in.
PIN_W_POS, PIN_W_NEG = 2.286, 3.048   # S4: 0.090 in. (chromel +), 0.120 in. (alumel -). The negative pin was
                                      # 3.175 until issue 48: S4's side-view 3.175 (0.125), the pin's offset from
                                      # a broad face, read as its width (S3 gives 3.3, ASTM E1684 3.07 to 3.27)
PIN_T = 0.793                    # 0.031 in.
PIN_L = 12.7                     # 0.500 in. beyond the mating face
PIN_Y = BODY_T / 2 - 3.175 - PIN_T / 2   # 0.3905. S4 side view: the pins' face 3.175 (0.125 in.) from a broad face,
                                 # taken as the marking face (low-medium); was 0.32, between S4 and S3 (3.3: 0.25)
PIN_CHISEL = (2.0, 0.35)         # visible: tip tapers over 2.0 mm to 0.35 mm thick (low)
NOTCH_Z, NOTCH_R = 4.2, 0.4      # SMPW drawing and V1/P2b photos: detent notches on the negative pin's edges,
                                 # 4.1 to 4.4 mm from its tip (radius by eye)

PLUG_FACE_Z = BOSS_L + BODY_L    # mating face in the plug frame
PLUG_L = PLUG_FACE_Z + PIN_L     # boss back face to pin tips
CONNECTOR_L = PLUG_L             # kept for older callers

# ---- SMPW-K-M field-installable plug, style="smpw" (SMPW/HMPW data sheet drawing) -----------------
SMPW_L, SMPW_W, SMPW_T = 20.6, 16.8, 7.9         # drawing: back face to mating face, width, thickness
SMPW_CAP = 5.75                  # drawing proportion: screw cap at the back (two cross-recessed screws)
SMPW_RIB = (6.3, 11.8)           # drawing proportion: rib grooves on the narrow faces, from the back
SMPW_HOLE_D, SMPW_HOLE_Z = 2.5, 4.8               # drawing: clip hole, from the mating face
SMPW_WIRE_D = 4.93               # drawing: wire hole in the back face (the sheath enters here)

# ---- SMPW-K-F jack (SMPW/HMPW data sheet drawing) -------------------------------------------------
JACK_L, JACK_W, JACK_T = 25.4, 16.8, 7.9
JACK_HOLE_Z = 7.16               # through-hole center from the mating face
JACK_WIRE_D = 4.93               # cable hole in the back face
JACK_CAP_L = 5.8                 # drawing proportion: screw cap at the back
JACK_SOCKET_DEPTH = 13.2         # assumed: deeper than the 12.7 mm pins


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def _pin(x, w, face=None, notch=False):
    """One flat prong in the plug frame: full-radius tip in plan, chisel taper in thickness, optional
    detent notches on both edges (the negative pin)."""
    face = PLUG_FACE_Z if face is None else face
    z0 = face - 4.0                             # embedded 4 mm in the body (hidden)
    z1 = face + PIN_L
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
    pin = plan.intersect(side)
    if notch:
        for sx in (-1, 1):
            pin = pin.cut(cq.Workplane("XZ").center(x + sx * r, z1 - NOTCH_Z).circle(NOTCH_R).extrude(1.0, both=True))
    return pin.translate((0, PIN_Y, 0))


def pin_set(face=None):
    """Both pins: positive (narrow) at -x, negative (wide, notched) at +x."""
    return _pin(-PIN_PITCH / 2, PIN_W_POS, face).union(_pin(PIN_PITCH / 2, PIN_W_NEG, face, notch=True))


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


def face_z(style="molded"):
    """Mating face's z in the plug frame (z = 0 where the sheath enters)."""
    return SMPW_L if style == "smpw" else PLUG_FACE_Z


def plug(style="molded"):
    """(body, pins) in the plug frame: style "molded" (as ordered, current design) or "smpw" (SMPW-K-M)."""
    if style == "smpw":
        return _plug_smpw()
    if style != "molded":
        raise ValueError(style)
    z0, z1 = BOSS_L, PLUG_FACE_Z
    body = (cq.Workplane("XY").workplane(offset=z0).rect(BODY_W, BODY_T).extrude(BODY_L)
            .edges("|Z").fillet(EDGE_R))
    try:
        body = body.faces("<Z").edges().fillet(BACK_R)
    except Exception:              # noqa: BLE001
        body = body.faces("<Z").edges().fillet(0.6)
    body = body.faces(">Z").edges().fillet(0.35)
    # groove across both narrow faces between the marked front block and the ribbed rear section
    for s in (-1, 1):
        xa, xb = sorted((s * (BODY_W / 2 - GROOVE_D), s * (BODY_W / 2 + 0.1)))
        body = body.cut(_box(xa, xb, -BODY_T, BODY_T, z1 - GROOVE_Z[1], z1 - GROOVE_Z[0]))
    # rib band: each rib runs round a narrow face and RIB_WRAP onto the broad faces, standing out to
    # RIB_W x RIB_T (S4's over-rib dimensions)
    rr = EDGE_R + (RIB_W - BODY_W) / 2
    mid = BODY_W / 2 - RIB_WRAP
    for i in range(RIB_N):
        zc = z1 - RIB_Z0 - i * RIB_PITCH
        rib = (cq.Workplane("XY").workplane(offset=zc - RIB_TH / 2).rect(RIB_W, RIB_T).extrude(RIB_TH)
               .edges("|Z").fillet(rr))
        rib = rib.cut(_box(-mid, mid, -RIB_T, RIB_T, zc - RIB_TH, zc + RIB_TH))
        body = body.union(rib)
    # recessed label panel on the back part of both broad faces
    za, zb = z0 + 1.4, z1 - LABEL_Z0
    for s in (-1, 1):
        y_out = s * BODY_T / 2
        ya, yb = sorted((y_out, y_out - s * LABEL_DEPTH))
        body = body.cut(_box(-BODY_W / 2 + 1.3, BODY_W / 2 - 1.3, ya, yb, za, zb))
    # front panel outline: a shallow groove frames the marked panel on the marking face
    g = 0.3
    xa, xb, zA, zB = -BODY_W / 2 + 1.0, BODY_W / 2 - 1.0, z1 - PANEL_Z[1], z1 - PANEL_Z[0]
    frame = _box(xa, xb, BODY_T / 2 - 0.12, BODY_T / 2 + 0.1, zA, zB).cut(
        _box(xa + g, xb - g, BODY_T / 2 - 0.2, BODY_T / 2 + 0.2, zA + g, zB - g))
    body = body.cut(frame)
    # through-hole for the safety clip, across the thickness
    hole = cq.Workplane("XZ").center(0, z1 - HOLE_Z).circle(HOLE_D / 2).extrude(BODY_T, both=True)
    body = body.cut(hole)
    # molded marks on the marking face (+y): "+" by the positive pin, "-" by the negative, maker's mark
    yt = BODY_T / 2
    body = body.union(_mark_plus(-MARK_X, z1 - MARK_Z, MARK_S).translate((0, yt - 0.02, 0)))
    body = body.union(_box(MARK_X - MARK_S / 2, MARK_X + MARK_S / 2, yt - 0.02, yt + MARK_H,
                           z1 - MARK_Z - 0.175, z1 - MARK_Z + 0.175))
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
    return body, pin_set()


def _plug_smpw():
    """Omega SMPW-K-M field-installable miniature plug from its drawing, sheath entering the wire hole."""
    z1, W, T = SMPW_L, SMPW_W, SMPW_T
    body = cq.Workplane("XY").rect(W, T).extrude(z1).edges("|Z").fillet(1.0)
    body = body.faces("<Z").edges().fillet(1.4)
    body = body.faces(">Z").edges().fillet(0.35)
    # cap seam all around, and the two cap screws (cross recess) on the marking face
    seam = _box(-W / 2 - 1, W / 2 + 1, -T / 2 - 1, T / 2 + 1, SMPW_CAP - 0.15, SMPW_CAP + 0.15).cut(
        _box(-W / 2 + 0.2, W / 2 - 0.2, -T / 2 + 0.2, T / 2 - 0.2, SMPW_CAP - 1, SMPW_CAP + 1))
    body = body.cut(seam)
    for x in (-4.8, 4.8):
        zc = SMPW_CAP / 2
        body = body.cut(cq.Workplane("XZ").center(x, zc).circle(1.45).extrude(-0.25).translate((0, T / 2 - 0.25, 0)))
        body = body.union(cq.Workplane("XZ").center(x, zc).circle(1.3).extrude(-0.2).translate((0, T / 2 - 0.25, 0)))
        for hx, hz in ((1.0, 0.18), (0.18, 1.0)):
            body = body.cut(_box(x - hx, x + hx, T / 2 - 0.3, T / 2 + 0.1, zc - hz, zc + hz))
    # rib grooves on both narrow faces
    for i in range(6):
        z = SMPW_RIB[0] + 0.45 + i * (SMPW_RIB[1] - SMPW_RIB[0] - 0.9) / 5
        for sx in (-1, 1):
            xa, xb = sorted((sx * (W / 2 - 0.25), sx * (W / 2 + 1)))
            body = body.cut(_box(xa, xb, -T / 2 + 1.0, T / 2 - 1.0, z - 0.2, z + 0.2))
    # label window between the cap and the front panel, marked front panel, clip hole, wire hole
    body = body.cut(_box(-6.0, 6.0, T / 2 - 0.25, T / 2 + 0.1, SMPW_RIB[0], SMPW_RIB[1]))
    g, xa, xb, zA, zB = 0.3, -W / 2 + 1.0, W / 2 - 1.0, z1 - 7.7, z1 - 0.6
    body = body.cut(_box(xa, xb, T / 2 - 0.12, T / 2 + 0.1, zA, zB).cut(
        _box(xa + g, xb - g, T / 2 - 0.2, T / 2 + 0.2, zA + g, zB - g)))
    body = body.cut(cq.Workplane("XZ").center(0, z1 - SMPW_HOLE_Z).circle(SMPW_HOLE_D / 2).extrude(T, both=True))
    body = body.cut(cq.Workplane("XY").circle(SMPW_WIRE_D / 2).extrude(8.0))
    yt = T / 2
    body = body.union(_mark_plus(-4.7, z1 - SMPW_HOLE_Z).translate((0, yt - 0.02, 0)))
    body = body.union(_box(3.2, 4.8, yt - 0.02, yt + MARK_H, z1 - SMPW_HOLE_Z - 0.175, z1 - SMPW_HOLE_Z + 0.175))
    txt = _text("OMEGA", 0.0, z1 - 1.9, 1.6)
    if txt is not None:
        try:
            body = body.union(txt.translate((0, yt - 0.02, 0)))
        except Exception:          # noqa: BLE001
            pass
    return body, pin_set(z1)


def jack(face=None):
    """Omega SMPW-K-F miniature jack in the plug frame, mated: its face on the plug's mating face."""
    zf = PLUG_FACE_Z if face is None else face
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


def own(path=None, bend_r=None, roll=0.0, mate=False, pins=True, style="molded"):
    """The whole probe in the caller's frame: sheath along `path` (bent at bend_r), plug at its end."""
    path = path or [(0.0, 0.0, 0.0), (0.0, 0.0, SHEATH_L)]
    segs, end, d = _route(path, BEND_R if bend_r is None else bend_r)
    sheath = _sheath(segs)
    body, pset = plug(style)
    shp = body.union(pset) if pins else body
    if mate:
        shp = shp.union(jack(face_z(style)))
    con = _orient(shp, d, roll, end)
    return cq.Workplane("XY").add(sheath).union(con)


def parts(path=None, bend_r=None, roll=0.0, style="molded"):
    """Named solids for renders: sheath, plug body, pins and the mated jack, in the caller's frame."""
    path = path or [(0.0, 0.0, 0.0), (0.0, 0.0, SHEATH_L)]
    segs, end, d = _route(path, BEND_R if bend_r is None else bend_r)
    body, pset = plug(style)
    return {"sheath": cq.Workplane("XY").add(_sheath(segs)),
            "plug": _orient(body, d, roll, end),
            "pins": _orient(pset, d, roll, end),
            "jack": _orient(jack(face_z(style)), d, roll, end)}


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
