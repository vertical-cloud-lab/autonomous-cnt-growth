"""Vacuum flange geometry for the part library: CF (ConFlat) knife-edge flanges and copper gaskets, KF (ISO-KF)
flanges, centering rings and clamps, and ISO-K / ISO-F (ISO 1609) flanges, claws and centering rings.

Units: mm. Every function builds one part in its own frame: the sealing face lies in the plane z = 0 and
the part's body is behind it (z < 0), so the face's outward normal (toward the mating part) is +z.
Mating datums use the same convention (see each part's part.yaml).

Where the numbers come from (each part's part.yaml repeats the ones it uses, with the page and date):
- CF flange OD, thickness, bolt circle, hole size and count: Kurt J. Lesker part pages (spec tables),
  read 2026-12-10, e.g. F0450X000N (4.5 in.), F0275X000N (2.75 in.).
- CF gasket OD, ID and thickness: Lesker GA-0450 and GA-0275 pages, 2026-12-10.
- CF knife edge and gasket recess: NOT on any Lesker drawing. Lesker's CF technical note says the knife
  edge "is machined below the flange's flat surface" and bites "annular grooves on each side" of the
  gasket. The recess diameter (gasket OD + 0.3 mm), recess depth (1.0 mm, half the 2.0 mm gasket, so the
  faces meet when the joint is made up), knife-edge diameter (middle of the gasket land), height (0.5 mm)
  and 90-degree included angle are agent-proposed, confidence low.
- KF flange OD, face counterbore, 0.12 in. rim and 15-degree back taper: Lesker KF technical note,
  Figure 6C (https://www.lesker.com/newweb/flanges/flanges_technicalnotes_kf_1.cfm), 2026-12-10.
- KF centering-ring bore (Dim A) and lip OD (Dim B): Lesker QFxx-SRV pages. Ring web, O-ring cord and
  the 4.0 mm clamped face gap: agent-proposed (ISO 2861 not consulted), confidence low.
- ISO63-K OD 95.00 mm and thickness 11.938 mm: Lesker QF63-BK page; ISO63-F OD 130.05 mm and M8 thread:
  Lesker AGV0250PVIF page; ISO63-F bolt circle 110 mm and 4 holes: ISO 1609 (from memory, not checked
  against the standard), confidence medium.
"""
from __future__ import annotations

import math

import cadquery as cq

IN = 25.4

# ------------------------------------------------------------------------------------------- CF (ConFlat)
CF = {
    # Lesker spec tables, 2026-12-10 (F0275X000N, GA-0275; F0450X000N, RF450X275, GA-0450)
    "DN40CF": dict(od=69.85, t=12.700, bc=58.725, n=6, hole=6.731, thread="1/4-28", tap_drill=5.41,
                   gasket_od=1.895 * IN, gasket_id=1.450 * IN, gasket_t=2.03, tube_od=38.1),
    "DN63CF": dict(od=114.30, t=17.272, bc=92.151, n=8, hole=8.433, thread="5/16-24", tap_drill=6.91,
                   gasket_od=3.241 * IN, gasket_id=2.506 * IN, gasket_t=2.03, tube_od=63.5),
}
KNIFE = dict(recess_extra_d=0.30, recess_depth=1.0, knife_h=0.5, land_frac=0.5)  # agent-proposed, low confidence


def cf_hole_angles(size: str, clock_deg: float = 0.0) -> list[float]:
    """Bolt-hole angles (degrees from +x). CF holes straddle the centerlines (half a pitch off the axes)."""
    n = CF[size]["n"]
    return [clock_deg + (i + 0.5) * 360.0 / n for i in range(n)]


def cf_hole_points(size: str, clock_deg: float = 0.0) -> list[tuple[float, float]]:
    r = CF[size]["bc"] / 2
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in cf_hole_angles(size, clock_deg)]


def _knife_d(size: str) -> float:
    f = CF[size]
    return f["gasket_id"] + KNIFE["land_frac"] * (f["gasket_od"] - f["gasket_id"])


def cf_flange(size: str, bore: float = 0.0, thickness: float | None = None, tapped: bool = False,
              blind_tap_depth: float | None = None, clock_deg: float = 0.0, od: float | None = None,
              knife: bool = True) -> cq.Workplane:
    """One CF flange: face at z = 0, body from z = -t to 0. bore 0 = blank.
    tapped: holes drawn at the tap-drill diameter (#3 for 1/4-28, I for 5/16-24; threads not modeled),
    through, or blind from the face when blind_tap_depth is given."""
    f = CF[size]
    t = thickness or f["t"]
    R = (od or f["od"]) / 2
    body = cq.Workplane("XY").circle(R).extrude(-t)
    rr = (f["gasket_od"] + KNIFE["recess_extra_d"]) / 2
    body = body.cut(cq.Workplane("XY").workplane(offset=-KNIFE["recess_depth"]).circle(rr).extrude(KNIFE["recess_depth"] + 0.01))
    if knife:
        rk = _knife_d(size) / 2
        h = KNIFE["knife_h"]
        z0 = -KNIFE["recess_depth"]
        # 90-degree ridge: base 2h wide on the recess floor, tip h above it (still below the face)
        prof = (cq.Workplane("XZ").polyline([(rk - h, z0), (rk, z0 + h), (rk + h, z0)]).close()
                .revolve(360, (0, 0, 0), (0, 1, 0)))
        body = body.union(prof)
    if bore > 0:
        body = body.cut(cq.Workplane("XY").workplane(offset=-t - 1).circle(bore / 2).extrude(t + 2))
    d = f["tap_drill"] if tapped else f["hole"]
    depth = blind_tap_depth if (tapped and blind_tap_depth) else t + 2
    pts = cf_hole_points(size, clock_deg)
    holes = cq.Workplane("XY").workplane(offset=-depth if depth <= t else -t - 1).pushPoints(pts).circle(d / 2).extrude(depth + 1)
    return body.cut(holes)


def cf_gasket(size: str, grooved: bool = True) -> cq.Workplane:
    """Copper gasket as installed in a made-up joint whose faces meet at z = 0: occupies z = -t/2 .. t/2 with
    the knife edges' grooves pressed into both sides (Lesker CF technical note)."""
    f = CF[size]
    tt = 2 * KNIFE["recess_depth"]       # space between the two recess floors when the faces meet
    g = cq.Workplane("XY").workplane(offset=-tt / 2).circle(f["gasket_od"] / 2).circle(f["gasket_id"] / 2).extrude(tt)
    if grooved:
        rk, h = _knife_d(size) / 2, KNIFE["knife_h"]
        for sg in (1, -1):
            z0 = sg * tt / 2
            gr = (cq.Workplane("XZ").polyline([(rk - h, z0), (rk, z0 - sg * h), (rk + h, z0)]).close()
                  .revolve(360, (0, 0, 0), (0, 1, 0)))
            g = g.cut(gr)
    return g


def cf_gasket_free(size: str) -> cq.Workplane:
    """Gasket as sold (flat ring), for the library render."""
    f = CF[size]
    return cq.Workplane("XY").circle(f["gasket_od"] / 2).circle(f["gasket_id"] / 2).extrude(f["gasket_t"])


# -------------------------------------------------------------------------------------------------- KF
KF = {
    # Lesker KF technical note Figure 6C (in.): flange OD and face counterbore; Lesker SRV pages: ring Dim A, B
    "KF16": dict(od=1.18 * IN, cb=0.69 * IN, ring_id=16.1, ring_lip=17.0, rim_t=0.12 * IN),
    "KF25": dict(od=1.57 * IN, cb=1.04 * IN, ring_id=23.6, ring_lip=26.0, rim_t=0.12 * IN),
    "KF40": dict(od=2.16 * IN, cb=1.63 * IN, ring_id=38.4, ring_lip=40.9, rim_t=0.12 * IN),
}
KF_GAP = 4.0          # clamped face-to-face gap set by the centering ring (agent-proposed, low confidence)
KF_CB_DEPTH = 2.0     # face counterbore depth that takes the ring's lip (agent-proposed; drawn on QF40XQF25)
KF_TAPER = 15.0       # degrees, back taper the clamp bears on (Lesker Figure 6C)


def kf_flange(size: str, tube_od: float, bore: float, hub_len: float = 0.0) -> cq.Workplane:
    """KF flange welded to a tube: face at z = 0, rim thickness rim_t at the OD, 15-degree taper on the back
    down to the tube. hub_len extends the tube stub behind the taper (part of the flange body)."""
    k = KF[size]
    R, rt = k["od"] / 2, tube_od / 2
    zt = k["rim_t"] + (R - rt) * math.tan(math.radians(KF_TAPER))   # depth where the taper meets the tube
    pts = [(bore / 2, 0), (R, 0), (R, -k["rim_t"]), (rt, -zt)]
    pts += [(rt, -zt - hub_len), (bore / 2, -zt - hub_len)] if hub_len > 0 else [(bore / 2, -zt)]
    body = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    body = body.cut(cq.Workplane("XY").workplane(offset=-KF_CB_DEPTH).circle(k["cb"] / 2).extrude(KF_CB_DEPTH + 0.01))
    return body


def kf_flange_depth(size: str, tube_od: float) -> float:
    k = KF[size]
    return k["rim_t"] + (k["od"] / 2 - tube_od / 2) * math.tan(math.radians(KF_TAPER))


def kf_centering_ring(size: str) -> cq.Workplane:
    """Centering ring with FKM O-ring as installed between two KF faces at z = -KF_GAP/2 .. +KF_GAP/2."""
    k = KF[size]
    lip_len = KF_GAP + 2 * (KF_CB_DEPTH - 0.2)
    ring = cq.Workplane("XY").workplane(offset=-lip_len / 2).circle(k["ring_lip"] / 2 - 0.05).circle(k["ring_id"] / 2).extrude(lip_len)
    web_od = k["ring_lip"] + 3.0
    ring = ring.union(cq.Workplane("XY").workplane(offset=-1.2).circle(web_od / 2).circle(k["ring_lip"] / 2 - 0.5).extrude(2.4))
    cord = KF_GAP / 2 - 0.02
    oring = cq.Solid.makeTorus(web_od / 2 + cord, cord, pnt=cq.Vector(0, 0, 0), dir=cq.Vector(0, 0, 1))
    return ring.union(cq.Workplane("XY").newObject([oring]))


def kf_clamp(size: str) -> cq.Workplane:
    """Cast aluminum hinged clamp (Lesker QFxx-...-C) closed on a joint centered at z = 0: an inner V-groove
    that bears on both flanges' 15-degree tapers, and the wing-nut boss at +y. Envelope from the KF profile;
    body thickness and boss agent-proposed (no Lesker drawing), confidence low."""
    k = KF[size]
    R = k["od"] / 2
    half = KF_GAP / 2 + k["rim_t"]                     # rim back face of each flange
    ro = R + 7.0
    zw = half + 3.2                                     # clamp half-width
    rin = R - 3.0 * math.tan(math.radians(90 - KF_TAPER)) * 0 - 2.6   # groove floor reaches inside the rim
    pts = [(R + 0.4, -half + 0.0), (R + 0.4, half), (rin, half + (R + 0.4 - rin) * math.tan(math.radians(KF_TAPER))),
           (rin, zw), (ro, zw), (ro, -zw), (rin, -zw),
           (rin, -half - (R + 0.4 - rin) * math.tan(math.radians(KF_TAPER)))]
    body = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    boss = cq.Workplane("XY").box(14, 22, 2 * zw).translate((ro + 5, 0, 0))
    screw = cq.Workplane("YZ").circle(3.0).extrude(30).translate((ro + 2, 0, 0))
    wing = cq.Workplane("XY").box(4, 34, 12).translate((ro + 30, 0, 0))
    # turned so the wing nut is on +y, as the shared cad/library/kurt-j-lesker/_kf.py clamp (QF40-150-C)
    return body.union(boss).union(screw).union(wing).rotate((0, 0, 0), (0, 0, 1), 90)


# ------------------------------------------------------------------------------------------- ISO-K / ISO-F
ISO = {
    "ISO63": dict(k_od=95.00, k_t=11.938, f_od=130.05, f_bc=110.0, f_n=4, f_thread="M8", f_tap=6.8,
                  ring_id=65.0, ring_lip=70.5, gap=8.0),
}
# ring_id, ring_lip, gap and the claw groove: agent-proposed (ISO 1609 not consulted), confidence low


def iso_k_flange(size: str, tube_od: float, bore: float) -> cq.Workplane:
    """ISO-K (clamp) flange: face at z = 0, thickness k_t, claw groove around the rim at mid-thickness,
    face counterbore for the centering ring's lip (Lesker QF63-BK drawing shows both; sizes agent-proposed)."""
    s = ISO[size]
    t = s["k_t"]
    body = cq.Workplane("XY").circle(s["k_od"] / 2).extrude(-t)
    groove = cq.Solid.makeTorus(s["k_od"] / 2, 2.2, pnt=cq.Vector(0, 0, -t / 2 - 1.0), dir=cq.Vector(0, 0, 1))
    body = body.cut(cq.Workplane("XY").newObject([groove]))
    body = body.cut(cq.Workplane("XY").workplane(offset=-2.0).circle(s["ring_lip"] / 2 + 0.25).extrude(2.01))
    body = body.cut(cq.Workplane("XY").workplane(offset=-t - 1).circle(bore / 2).extrude(t + 2))
    return body


def iso_f_flange(size: str, bore: float, thickness: float = 12.0, tapped: bool = True) -> cq.Workplane:
    s = ISO[size]
    body = cq.Workplane("XY").circle(s["f_od"] / 2).circle(bore / 2).extrude(-thickness)
    body = body.cut(cq.Workplane("XY").workplane(offset=-2.0).circle(s["ring_lip"] / 2 + 0.25).extrude(2.01))
    r = s["f_bc"] / 2
    pts = [(r * math.cos(math.radians(45 + 90 * i)), r * math.sin(math.radians(45 + 90 * i))) for i in range(s["f_n"])]
    d = s["f_tap"] if tapped else 9.0
    return body.cut(cq.Workplane("XY").workplane(offset=-thickness - 1).pushPoints(pts).circle(d / 2).extrude(thickness + 2))


def iso_centering_ring(size: str) -> cq.Workplane:
    """ISO centering ring with stainless inner ring, aluminum outer support ring and FKM O-ring (Lesker
    QF63-SAVR), installed between faces at z = -gap/2 .. +gap/2. Sizes agent-proposed, confidence low."""
    s = ISO[size]
    g = s["gap"]
    lip = g + 2 * 1.8
    inner = cq.Workplane("XY").workplane(offset=-lip / 2).circle(s["ring_lip"] / 2).circle(s["ring_id"] / 2).extrude(lip)
    web_r = s["ring_lip"] / 2 + 1.5                   # O-ring seat (agent-proposed)
    web = cq.Workplane("XY").workplane(offset=-1.5).circle(web_r).circle(s["ring_lip"] / 2 - 0.5).extrude(3.0)
    cord = g / 2 - 0.02
    oring = cq.Solid.makeTorus(web_r + cord, cord, pnt=cq.Vector(0, 0, 0), dir=cq.Vector(0, 0, 1))
    # aluminum outer support ring, inside the ISO-K flange OD so the claws grip the flange rim, not the ring
    outer_r0 = web_r + 2 * cord + 0.3
    outer = cq.Workplane("XY").workplane(offset=-g / 2 + 0.02).circle(s["k_od"] / 2 - 0.5).circle(outer_r0).extrude(g - 0.04)
    return inner.union(web).union(cq.Workplane("XY").newObject([oring])).union(outer)


# ----------------------------------------------------------------------------------------- helpers
def flip(wp: cq.Workplane, z: float) -> cq.Workplane:
    """Turn a face-at-origin part to face -z, with its face at height z (rotate 180 degrees about x)."""
    return wp.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, z))


def tube(od: float, idia: float, z0: float, z1: float) -> cq.Workplane:
    lo, hi = min(z0, z1), max(z0, z1)
    return cq.Workplane("XY").workplane(offset=lo).circle(od / 2).circle(idia / 2).extrude(hi - lo)


def rotatable_cf_flange(size: str, bore: float, clock_deg: float = 0.0) -> cq.Workplane:
    """Rotatable CF flange (Lesker technical note Figure 3): an inner weld ring carrying the knife edge and a
    separate outer bolt ring, drawn as two solids with a 0.2 mm radial gap. The split diameter is
    agent-proposed (gasket recess + 6 mm), confidence low."""
    f = CF[size]
    full = cf_flange(size, bore=bore, clock_deg=clock_deg)
    rs = (f["gasket_od"] + KNIFE["recess_extra_d"]) / 2 + 3.0
    cutter = cq.Workplane("XY").workplane(offset=-f["t"] - 1).circle(rs + 0.2).circle(rs).extrude(f["t"] + 2)
    return full.cut(cutter)
