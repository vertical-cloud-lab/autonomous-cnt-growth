"""McMaster-Carr 5537T983: antislip leveling mount for 30 and 40 mm T-slotted rail, M8 x 1.25 stem, 25 mm base.

Reconstruction from McMaster's drawing (52 mm overall, 25 mm base, 12 mm hex, M8 x 1.25 stem 32 mm above the hex,
7.5 degree swivel), with the rest measured on McMaster's STEP (issue 48): four solids as the file has them, the
rubber pad, the steel base (a chamfer, a cylinder, three cones and a spherical socket), the stud (the ball, the
chamfered hex and the stem) and the jam nut. The stem threads into the rail end, tapped M8 x 1.25 in the rail's 7 mm
center hole, as McMaster's listing says ("tap a hole in the end of the rail").

Local frame: floor at z = 0, axis +Z. `gap` is the exposed thread between the hex and the jam nut, which sets the
height of the rail end: rail_end_z(gap) = HEX_TOP + gap + NUT_H.

    build(source="auto", gap=5.5) -> (cq.Workplane, source used)   mount with its jam nut snug against
                                      the rail end; solid(gap) -> cq.Compound (cached)
"""
from __future__ import annotations

import math

import cadquery as cq

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE.parents[1] / "standards"))
import libcad  # noqa: E402
import threads as TH  # noqa: E402

OVERALL = 52.0      # drawing
BASE_D = 25.0       # drawing
# measured on McMaster's STEP (issue 48): four solids, the rubber pad, the steel base with a spherical socket, the stud
# (ball, hex and stem) and the jam nut
PAD_H = 3.175       # rubber pad, 1/8 in.
BASE_CH = 0.762     # 45 deg chamfer on the base's bottom edge (the V between pad and base)
BASE_H = 7.62       # top of the base's 25 mm cylinder
BASE_PROFILE = [(8.0645, 11.557), (7.62, 13.589), (6.35, 15.113)]   # (r, z): three cones up to the base's top face
BALL_R, BALL_Z = 5.492, 13.589        # the stud's ball and the base's socket (the socket opens at r 5.28)
HEX_AF, HEX_BOT, HEX_TOP = 12.0, 16.0, 20.0   # 12 mm hex (drawing), 30 deg chamfers; top 52 - 32 (drawing)
STEM_D, TIP_CH = 8.0, 0.947           # M8 (drawing); 45 deg tip chamfer
NUT_AF, NUT_H, NUT_CSK = 13.0, 6.5, 0.156     # M8 jam nut, 30 deg chamfers, 45 deg countersinks
STEP_GAP = 25.0 / 6                   # the STEP draws the jam nut 4.17 mm above the hex
# The stem's thread (threads=True; cad/library/standards/THREADS.md): M8 x 1.25 right hand in McMaster's form (crest and
# root flats P/8, depth 3H/4, 60 degrees), its phase and run-out fitted to McMaster's STEP: a plain neck 1.25 mm above
# the hex, then the groove's floor along a 45 degree cone (r = 25.25 - z). The jam nut's bore stays plain, as drawn.
THREAD = TH.mcmaster_external(STEM_D, 1.25)
PHASE = 0.3594                       # mm along +Z: the middle of the crest flat where the thread crosses +X
RUNOUT = (HEX_TOP + 1.25 + STEM_D / 2, 45.0, -1)   # (z_apex, half angle, widens toward -Z)


def _hex(af, z0, h):
    """A hex prism with 30 deg chamfers at both ends (the chamfer circle = the width across flats)."""
    r = af / 2 / math.cos(math.pi / 6)
    pts = [(r * math.cos(math.pi / 3 * k), r * math.sin(math.pi / 3 * k)) for k in range(6)]
    prism = cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(h).val()
    rise = (r - af / 2) * math.tan(math.radians(30))
    prof = [(0, z0), (af / 2, z0), (r + 0.01, z0 + rise + 0.01 * math.tan(math.radians(30))),
            (r + 0.01, z0 + h - rise - 0.01 * math.tan(math.radians(30))), (af / 2, z0 + h), (0, z0 + h)]
    cham = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
    return prism.intersect(cham)


def _revolve(prof, down: bool = False) -> cq.Shape:
    """Revolve (r, z) about z. down: the outline walked the other way, so its cones' axes point -z with positive
    half-angles, as in McMaster's file (the fidelity census pairs knife-edge cone angles by their signed values)."""
    pts = list(reversed(prof)) if down else prof
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()


def rail_end_z(gap: float = 5.5) -> float:
    return HEX_TOP + gap + NUT_H


_CACHE: dict = {}


def solid(gap: float = 5.5) -> cq.Shape:
    key = round(gap, 3)
    if key not in _CACHE:
        _CACHE[key] = drawing(gap).val()
    return _CACHE[key]


def build(source: str = "auto", gap: float = 5.5, threads: bool = False):
    """threads=False (default): the stem at the major diameter, light enough for assemblies; True: its helical
    thread."""
    return libcad.choose(HERE, lambda: drawing(gap, threads), source)


def drawing(gap: float = 5.5, threads: bool = False) -> cq.Workplane:
    """Pad, base, stud and jam nut as four solids, as McMaster's STEP draws them (issue 48)."""
    pad = cq.Solid.makeCylinder(BASE_D / 2, PAD_H)
    base = _revolve([(0, PAD_H), (BASE_D / 2 - BASE_CH, PAD_H), (BASE_D / 2, PAD_H + BASE_CH), (BASE_D / 2, BASE_H)]
                    + BASE_PROFILE + [(0, BASE_PROFILE[-1][1])], down=True)
    ball = cq.Solid.makeSphere(BALL_R, cq.Vector(0, 0, BALL_Z), angleDegrees1=-90, angleDegrees2=90)
    base = base.cut(ball)
    ball = ball.cut(cq.Solid.makeCylinder(BALL_R + 1, 10, cq.Vector(0, 0, HEX_BOT)))
    stem = _revolve([(0, HEX_TOP - 0.5), (STEM_D / 2, HEX_TOP - 0.5), (STEM_D / 2, OVERALL - TIP_CH),
                     (STEM_D / 2 - TIP_CH, OVERALL), (0, OVERALL)])
    stud = ball.fuse(_hex(HEX_AF, HEX_BOT, HEX_TOP - HEX_BOT)).fuse(stem).clean()
    if threads:
        stud = TH.cut(stud, TH.external_cutter(THREAD, HEX_TOP, OVERALL, PHASE, "right", runout=RUNOUT, limit=False))
    z0 = HEX_TOP + gap
    nut = _hex(NUT_AF, z0, NUT_H).cut(_revolve([(0, z0 - 0.01), (STEM_D / 2 + NUT_CSK + 0.01, z0 - 0.01),
                                                 (STEM_D / 2, z0 + NUT_CSK), (STEM_D / 2, z0 + NUT_H - NUT_CSK),
                                                 (STEM_D / 2 + NUT_CSK + 0.01, z0 + NUT_H + 0.01), (0, z0 + NUT_H + 0.01)]))
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([pad, base, stud, nut])])


if __name__ == "__main__":
    s = build()[0].val()
    bb = s.BoundingBox()
    print(f"volume {s.Volume():.0f} mm3 (viewer model 8154 including its thread form); height {bb.zlen:.1f}; "
          f"base {bb.xlen:.1f}; rail end at {rail_end_z():.1f} mm above the floor")


# mating datums in the mount frame (part.yaml `datums`)
DATUMS = {
    "floor": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
    "stem": {"origin": (0.0, 0.0, HEX_TOP), "axis": (0.0, 0.0, 1.0), "thread": "M8 x 1.25", "length": OVERALL - HEX_TOP},
    "rail_end": {"origin": (0.0, 0.0, HEX_TOP + 5.5 + NUT_H), "normal": (0.0, 0.0, 1.0),
                 "note": "jam nut top at the default 5.5 mm gap; rail_end_z(gap) for others"},
}
