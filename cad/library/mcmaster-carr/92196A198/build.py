"""McMaster-Carr 92196A198: 18-8 stainless steel socket head screw, 8-32 thread, 7/8 in. long. Drawn from the standard (ASME B18.3 No. 8: head 0.270 x 0.164 in., 9/64 in. hex); socket depth, countersink and edge breaks measured from McMaster's STEP (cached privately), which is otherwise used only to check it (issue 48)."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "thorlabs"))
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE.parents[1] / "standards"))
import _shcs  # noqa: E402
import libcad as L  # noqa: E402
import knurls as KN  # noqa: E402
import threads as TH  # noqa: E402

D, LEN, HEAD_D, HEAD_H, KEY = 4.166, 22.225, 6.858, 4.165, 3.572
# McMaster's STEP (issue 48): 0.556 mm x 45 degree point chamfer; head 0.270 x 0.164 in., 9/64 in. socket 2.679 deep
# with a flat floor and flats facing +-x, a 120 degree countersink 4.124 across at the top face, 45 degree chamfers
# 0.343 (top) and 0.171 (bearing edge); the knurl on the head's side is drawn with knurl=True
HEAD = dict(socket_depth=2.679, top_edge=("chamfer", 0.343), bearing_edge=("chamfer", 0.171),
            csk_d=4.124, key_turn=30.0, tip_chamfer=0.556)
# The thread (threads=True; cad/library/standards/THREADS.md): 8-32 UNC right hand in McMaster's form (crest and root flats P/8, depth 3H/4, 60 degrees); its phase and the run-out (a 0.298 mm plain neck, then the groove's floor along a 25 degree cone) fitted to McMaster's STEP
THREAD = TH.mcmaster_external(D, 25.4 / 32)
PHASE = 0.5461                       # mm along +Z: the middle of the crest flat where the thread crosses +X
RUNOUT = (4.765, 25.0, -1)   # the groove's floor under the head (z_apex, half angle, widens toward -Z)
# The knurl on the head's side (knurl=True): 45 straight V-grooves, 92.694 degrees included, to a 3.2576 mm root
# radius, the first centered 2.0 degrees from +X; measured from McMaster's STEP (the head's chamfers bound them)
KNURL = dict(n=45, root_r=3.2576, included_deg=92.694, first_deg=2.0)
DATUMS = _shcs.datums(LEN)


def drawing(threads: bool = False, knurl: bool = False):
    s = _shcs.shcs(D, LEN, HEAD_D, HEAD_H, KEY, **HEAD)
    if threads:
        s = TH.cut(s, TH.external_cutter(THREAD, 0.0, LEN, PHASE, "right", runout=RUNOUT, limit=False))
    if knurl:
        s = TH.cut(s, KN.straight_cutter(**KNURL, r_out=HEAD_D / 2 + 0.02, z0=-HEAD_H - 0.5, z1=0.5))
    return s


def build(source: str = "auto", threads: bool = False, knurl: bool = False):
    """threads=False, knurl=False (default): the shank at the major diameter and a plain head, light enough for
    assemblies; threads=True: the helical thread; knurl=True: the knurl on the head."""
    return L.choose(HERE, lambda: drawing(threads, knurl), source)
