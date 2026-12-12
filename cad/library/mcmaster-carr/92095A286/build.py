"""McMaster-Carr 92095A286 (and 92095A290): 18-8 stainless button head hex-drive screw, M8 x 1.25 mm.

ISO 7380 shape with McMaster's table values for M8 (listing read 2026-12-10): head 14 mm diameter, 4.4 mm
high, fully threaded; 5 mm hex socket (ISO 7380); length measured from under the head (McMaster). The head's rim,
dome and flat top, the socket's depth and corner countersink and the point chamfer are measured from McMaster's STEP
(cached privately, otherwise used only to check the drawing; issue 48) and drawn by mcmaster-carr/_bhcs.py.

    92095A286  M8 x 25 (pack of 10)    92095A290  M8 x 30 (pack of 10, its own folder, same builder)

By default the thread is drawn as an 8.0 mm cylinder (major diameter), so it touches the 8.0 mm tapped holes drawn in
the rail ends without overlapping them.

Local frame: head on top, bearing face at z = 0, shank along -Z to z = -length.

    build(source="auto", length=25.0) -> (cq.Workplane, source used); solid(length) -> cq.Solid
"""
from __future__ import annotations

import cadquery as cq

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE.parents[1] / "standards"))
import _bhcs  # noqa: E402
import libcad  # noqa: E402
import threads as TH  # noqa: E402

HEAD_D, HEAD_H, SOCKET_AF, D = 14.0, 4.4, 5.0, 8.0   # McMaster table (head, length) and ISO 7380 (socket)
# McMaster's STEP (issue 48): a 0.66 mm cylindrical rim, then a spherical dome to an 8.0 mm flat top; the socket 3.08
# deep to a flat floor, with a 90 degree countersink to its corners; a 0.9375 mm x 45 degree point chamfer
RIM_H, TOP_D, SOCKET_DEPTH, TIP_CHAMFER = 0.66, 8.0, 3.08, 0.9375
LENGTHS = {"92095A286": 25.0, "92095A290": 30.0}
_CACHE: dict = {}


def solid(length: float = 25.0) -> cq.Solid:
    key = round(length, 3)
    if key not in _CACHE:
        _CACHE[key] = _bhcs.bhcs(D, length, HEAD_D, HEAD_H, RIM_H, TOP_D, SOCKET_AF, SOCKET_DEPTH, TIP_CHAMFER)
    return _CACHE[key]


# The thread (threads=True; cad/library/standards/THREADS.md): M8 x 1.25 right hand in McMaster's form (crest and root
# flats P/8, depth 3H/4, 60 degrees), its phase (the same in every length's STEP) and the run-out fitted to McMaster's
# STEP: a plain neck 0.625 mm long under the head, then the groove's floor along a 45 degree cone
THREAD = TH.mcmaster_external(D, 1.25)
PHASE = 0.078125                       # mm along +Z: the middle of the crest flat where the thread crosses +X
NECK = 0.625
RUNOUT = (-(NECK + D / 2), 45.0, 1)    # (z_apex, half angle, widens toward +Z)


def drawing(length: float = 25.0, threads: bool = False) -> cq.Workplane:
    s = solid(length)
    if threads:
        s = TH.cut(s, TH.external_cutter(THREAD, -length, 0.0, PHASE, "right", runout=RUNOUT, limit=False))
    return cq.Workplane("XY").newObject([s])


def build(source: str = "auto", length: float = 25.0, threads: bool = False):
    """threads=False (default): the shank at the major diameter, light enough for assemblies; True: the helical
    thread."""
    return libcad.choose(HERE, lambda: drawing(length, threads), source)


def datums(length: float = 25.0) -> dict:
    return {"bearing_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
            "tip": {"origin": (0.0, 0.0, -length)},
            "drive": {"origin": (0.0, 0.0, HEAD_H), "hex_af": SOCKET_AF, "axis": (0.0, 0.0, -1.0)}}


DATUMS = datums(25.0)

if __name__ == "__main__":
    for pn, L in LENGTHS.items():
        s = solid(L)
        bb = s.BoundingBox()
        print(f"{pn}: M8 x {L:g}, volume {s.Volume():.0f} mm3, overall {bb.zlen:.1f} mm, head {bb.xlen:.1f} mm")
