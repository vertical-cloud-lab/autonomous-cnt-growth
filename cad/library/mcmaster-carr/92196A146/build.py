"""McMaster-Carr 92196A146: 18-8 stainless steel socket head screw, 6-32 thread, 3/8 in. long, fully threaded. Drawn from the standard (ASME B18.3 No. 6: head 0.226 x 0.138 in., 7/64 in. hex); socket depth, countersink and edge breaks measured from McMaster's STEP (cached privately), which is otherwise used only to check it (issue 48)."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "thorlabs"))
sys.path.insert(0, str(HERE.parents[1]))
import _shcs  # noqa: E402
import libcad as L  # noqa: E402

D, LEN, HEAD_D, HEAD_H, KEY = 3.505, 9.525, 5.740, 3.507, 2.778
# McMaster's STEP (issue 48): 0.556 mm x 45 degree point chamfer; head 0.226 x 0.138 in., 7/64 in. socket 2.084 deep
# with a flat floor and flats facing +-x, a 120 degree countersink 3.208 across at the top face, 45 degree chamfers
# 0.287 (top) and 0.144 (bearing edge); the knurl on the head's side is left off (cosmetic)
HEAD = dict(socket_depth=2.084, top_edge=("chamfer", 0.287), bearing_edge=("chamfer", 0.144),
            csk_d=3.208, key_turn=30.0, tip_chamfer=0.556)
DATUMS = _shcs.datums(LEN)


def drawing():
    return _shcs.shcs(D, LEN, HEAD_D, HEAD_H, KEY, **HEAD)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
