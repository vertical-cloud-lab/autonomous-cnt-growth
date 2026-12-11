"""McMaster-Carr 91292A128: 18-8 stainless steel socket head screw, M5 x 0.8 mm thread, 20 mm long. Drawn from the standard (ISO 4762 M5: head 8.5 x 5, 4 mm hex); socket depth, countersink and edge breaks measured from McMaster's STEP (cached privately), which is otherwise used only to check it (issue 48)."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "thorlabs"))
sys.path.insert(0, str(HERE.parents[1]))
import _shcs  # noqa: E402
import libcad as L  # noqa: E402

D, LEN, HEAD_D, HEAD_H, KEY = 5.0, 20.0, 8.5, 5.0, 4.0
# McMaster's STEP (issue 48): 0.8 mm x 45 degree point chamfer; socket 2.5 deep with a flat floor and flats facing
# +-x, a 120 degree countersink 5.182 across at the top face, and 0.25 mm rounds on the head's top and bearing edges
HEAD = dict(socket_depth=2.5, top_edge=("round", 0.25), bearing_edge=("round", 0.25), csk_d=5.182, key_turn=30.0,
            tip_chamfer=0.8)
DATUMS = _shcs.datums(LEN)


def drawing():
    return _shcs.shcs(D, LEN, HEAD_D, HEAD_H, KEY, **HEAD)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
