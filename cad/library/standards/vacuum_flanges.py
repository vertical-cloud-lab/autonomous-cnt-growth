"""Vacuum flange geometry for the part library: CF (ConFlat) knife-edge flanges and copper gaskets, KF (ISO-KF)
flanges, centering rings and clamps, and ISO-K / ISO-F (ISO 1609) flanges, claws and centering rings.

Units: mm. Every function builds one part in its own frame: the sealing face lies in the plane z = 0 and
the part's body is behind it (z < 0), so the face's outward normal (toward the mating part) is +z.
Mating datums use the same convention (see each part's part.yaml).

Where the numbers come from (each part's part.yaml repeats the ones it uses, with the page and date):
- CF (ConFlat): everything comes from cad/library/kurt-j-lesker/_cf.py (reconstruction 11: Lesker's own models
  measured, checked against ISO/TS 3669-2), so every caller shares one knife profile, gasket and hole pattern:
  2.720 in. (DN40CF) and 4.470 in. (DN63CF) OD, 0.500 / 0.680 in. thick, #3 (5.367) and I (6.909) tap drills.
  The CF dict below keeps its old keys for the callers; cf_flange(), cf_gasket() and rotatable_cf_flange() wrap
  _cf.fixed(), _cf.gasket() and _cf.rotatable(). (Until the PR 40 integration pass this module drew its own
  agent-proposed knife edge and the 2.75 / 4.50 in. catalog OD.)
- KF flange OD, face counterbore, 0.12 in. rim and 15-degree back taper: Lesker KF technical note,
  Figure 6C (https://www.lesker.com/newweb/flanges/flanges_technicalnotes_kf_1.cfm), 2026-12-10.
- KF centering-ring bore (Dim A) and lip OD (Dim B): Lesker QFxx-SRV pages. The clamped face gap (3.937 mm, the
  rings' 0.155 in. web) and the 2.667 mm (0.105 in.) counterbore depth are the Lesker rings' and flanges' as
  measured in reconstruction 12 (kurt-j-lesker/_kf.py GAP, CB_DEPTH; was 4.0 and 2.0, agent-proposed).
- ISO63-K OD 95.00 mm and thickness 11.938 mm: Lesker QF63-BK page; ISO63-F OD 130.05 mm and M8 thread:
  Lesker AGV0250PVIF page; ISO63-F bolt circle 110 mm and 4 holes: ISO 1609 (from memory, not checked
  against the standard), confidence medium. ISO63 face gap 3.914 mm: the QF63-SAVR ring's web (reconstruction
  12; was 8.0, agent-proposed).
"""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path

import cadquery as cq

IN = 25.4
_LESKER = Path(__file__).resolve().parents[1] / "kurt-j-lesker"


def _load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, _LESKER / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


_cf = _load("lesker_cf_std", "_cf.py")     # Lesker CF geometry (reconstruction 11)
_kf = _load("lesker_kf_std", "_kf.py")     # Lesker KF geometry (reconstruction 12)

# ------------------------------------------------------------------------------------------- CF (ConFlat)
def _cf_entry(size: str) -> dict:
    c = _cf.SIZES[size]
    god, gid, gt = c["gasket"]
    return dict(od=c["od"], nominal_od=c["nominal_od"], t=c["t"], bc=c["bc"], n=c["n"], hole=c["hole"],
                thread=c["thread"], tap_drill=c["tap_drill"], gasket_od=god, gasket_id=gid, gasket_t=gt,
                tube_od=c["tube"][0])


CF = {k: _cf_entry(k) for k in ("DN40CF", "DN63CF")}    # kurt-j-lesker/_cf.py SIZES, under this module's old keys


def cf_hole_angles(size: str, clock_deg: float = 0.0) -> list[float]:
    """Bolt-hole angles (degrees from +x). CF holes straddle the centerlines (half a pitch off the axes)."""
    return [clock_deg + a for a in _cf.hole_angles(size)]


def cf_hole_points(size: str, clock_deg: float = 0.0) -> list[tuple[float, float]]:
    r = CF[size]["bc"] / 2
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in cf_hole_angles(size, clock_deg)]


def _clocked(wp: cq.Workplane, clock_deg: float) -> cq.Workplane:
    return wp.rotate((0, 0, 0), (0, 0, 1), clock_deg) if clock_deg else wp


def cf_flange(size: str, bore: float = 0.0, thickness: float | None = None, tapped: bool = False,
              blind_tap_depth: float | None = None, clock_deg: float = 0.0, od: float | None = None,
              knife: bool = True) -> cq.Workplane:
    """One fixed CF flange (Lesker's, _cf.fixed()): face at z = 0, body from z = -t to 0. bore 0 = blank.
    tapped: blind holes from the face at the tap drill to Lesker's drill depth (blind_tap_depth is ignored:
    _cf.py sets the depth per size). knife=False draws the flat recess floor (_cf.fixed(simplified=True)), only
    for comparisons."""
    wp = _cf.fixed(size, bore=bore if bore > 0 else None, t=thickness, od=od, blank=bore <= 0,
                   holes="tapped" if tapped else "clear", simplified=not knife)
    return _clocked(wp, clock_deg)


def cf_gasket(size: str, grooved: bool = True, kinds=("fixed", "fixed")) -> cq.Workplane:
    """Copper gasket as installed in a made-up joint whose faces meet at z = 0 (_cf.gasket(installed=True)): the two
    flanges' knife edges (kinds: the flange above and below, _cf.knife()) pressed in, the displaced copper out to the
    recess wall. grooved=False: the flat gasket centered on the joint plane."""
    f = CF[size]
    if not grooved:
        return _cf.gasket(f["gasket_od"], f["gasket_id"], f["gasket_t"])
    ka, kb = (_cf.knife(size, k) for k in kinds)
    return _cf.gasket(f["gasket_od"], f["gasket_id"], f["gasket_t"], installed=True, knives=(ka, kb),
                      recess_d=min(ka["recess_d"], kb["recess_d"]))


def cf_gasket_free(size: str) -> cq.Workplane:
    """Gasket as sold (flat ring), z from 0 to t, for the library render."""
    f = CF[size]
    return cq.Workplane("XY").circle(f["gasket_od"] / 2).circle(f["gasket_id"] / 2).extrude(f["gasket_t"])


# -------------------------------------------------------------------------------------------------- KF
KF = {
    # Lesker KF technical note Figure 6C (in.): flange OD and face counterbore; Lesker SRV pages: ring Dim A, B
    "KF16": dict(od=1.18 * IN, cb=0.69 * IN, ring_id=16.1, ring_lip=17.0, rim_t=0.12 * IN),
    "KF25": dict(od=1.57 * IN, cb=1.04 * IN, ring_id=23.6, ring_lip=26.0, rim_t=0.12 * IN),
    "KF40": dict(od=2.16 * IN, cb=1.63 * IN, ring_id=38.4, ring_lip=40.9, rim_t=0.12 * IN),
}
KF_GAP = _kf.JOINT_GAP      # 3.937: clamped face-to-face gap, the Lesker rings' 0.155 in. web (_kf.GAP; was 4.0)
KF_CB_DEPTH = _kf.CB_DEPTH  # 2.667: face counterbore depth that takes the ring's lip (0.105 in., Lesker; was 2.0)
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
                  ring_id=65.0, ring_lip=70.5, gap=3.914),
}
# gap: the QF63-SAVR's 3.914 web (kurt-j-lesker/QF63-SAVR WEB, reconstruction 12; was 8.0, which left each QF-SSC-ALM
# claw's heel 4.64 mm off the valve face). ring_id, ring_lip and the claw groove: agent-proposed (ISO 1609 not
# consulted), confidence low; the growth cell uses Lesker's QF63-SAVR and QF-SSC-ALM, not iso_centering_ring().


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
    """Rotatable CF flange made up (Lesker's, _cf.rotatable()): the knife ring seated in the bolt ring, two solids."""
    br, ring = _cf.rotatable(size, bore=bore)
    wp = cq.Workplane("XY").newObject([cq.Compound.makeCompound(br.solids().vals() + ring.solids().vals())])
    return _clocked(wp, clock_deg)
