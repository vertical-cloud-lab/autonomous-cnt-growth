"""McMaster-Carr 91292A113: 18-8 stainless steel socket head screw, M3 x 0.5 mm thread, 10 mm long, fully threaded. Drawn from the standard (ISO 4762 M3: head 5.5 x 3, 2.5 mm hex); socket depth, countersink and edge breaks measured from McMaster's STEP (cached privately), which is otherwise used only to check it (issue 48)."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "thorlabs"))
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE.parents[1] / "standards"))
import _shcs  # noqa: E402
import libcad as L  # noqa: E402
import threads as TH  # noqa: E402

D, LEN, HEAD_D, HEAD_H, KEY = 3.0, 10.0, 5.5, 3.0, 2.5
# McMaster's STEP (issue 48): 0.5 mm x 45 degree point chamfer; socket 1.5 deep with a flat floor and flats facing
# +-x, a 120 degree countersink 3.272 across at the top face, and 0.15 mm rounds on the head's top and bearing edges
HEAD = dict(socket_depth=1.5, top_edge=("round", 0.15), bearing_edge=("round", 0.15), csk_d=3.272, key_turn=30.0,
            tip_chamfer=0.5)
# The thread (threads=True; cad/library/standards/THREADS.md): M3 x 0.5 right hand in McMaster's form (crest and root
# flats P/8, depth 3H/4, 60 degrees), its phase and the 45 degree run-out cone under the head fitted to McMaster's STEP
THREAD = TH.mcmaster_external(D, 0.5)
PHASE = 0.34375                       # mm along +Z: the middle of the crest flat where the thread crosses +X
RUNOUT = (D / 2 + 0.0508, 45.0, -1)   # the groove's floor under the head: r = 1.5508 - z
DATUMS = _shcs.datums(LEN)


def drawing(threads: bool = False):
    s = _shcs.shcs(D, LEN, HEAD_D, HEAD_H, KEY, **HEAD)
    if threads:
        s = TH.cut(s, TH.external_cutter(THREAD, 0.0, LEN, PHASE, "right", runout=RUNOUT, limit=False))
    return s


def build(source: str = "auto", threads: bool = False):
    """threads=False (default): the shank at the major diameter, light enough for assemblies; True: the helical
    thread."""
    return L.choose(HERE, lambda: drawing(threads), source)
