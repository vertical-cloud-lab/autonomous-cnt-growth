"""McMaster-Carr 92196A198: 18-8 stainless steel socket head screw, 8-32 thread, 7/8 in. long. Drawn from the standard (ASME B18.3 No. 8: head 0.270 x 0.164 in., 9/64 in. hex); socket depth, countersink and edge breaks measured from McMaster's STEP (cached privately), which is otherwise used only to check it (issue 48)."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "thorlabs"))
sys.path.insert(0, str(HERE.parents[1]))
import _shcs  # noqa: E402
import libcad as L  # noqa: E402

D, LEN, HEAD_D, HEAD_H, KEY = 4.166, 22.225, 6.858, 4.165, 3.572
# McMaster's STEP (issue 48): 0.556 mm x 45 degree point chamfer; head 0.270 x 0.164 in., 9/64 in. socket 2.679 deep
# with a flat floor and flats facing +-x, a 120 degree countersink 4.124 across at the top face, 45 degree chamfers
# 0.343 (top) and 0.171 (bearing edge); the knurl on the head's side is left off (cosmetic)
HEAD = dict(socket_depth=2.679, top_edge=("chamfer", 0.343), bearing_edge=("chamfer", 0.171),
            csk_d=4.124, key_turn=30.0, tip_chamfer=0.556)
DATUMS = _shcs.datums(LEN)


def drawing():
    return _shcs.shcs(D, LEN, HEAD_D, HEAD_H, KEY, **HEAD)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
