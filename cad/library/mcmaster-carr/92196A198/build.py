"""McMaster-Carr 92196A198: 18-8 stainless steel socket head screw, 8-32 thread, 7/8 in. long. Drawn from the standard (ASME B18.3 No. 8: head 0.270 x 0.164 in., 9/64 in. hex); McMaster's STEP (cached privately) is used only to check it."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "thorlabs"))
sys.path.insert(0, str(HERE.parents[1]))
import _shcs  # noqa: E402
import libcad as L  # noqa: E402

D, LEN, HEAD_D, HEAD_H, KEY = 4.166, 22.225, 6.858, 4.166, 3.572
DATUMS = _shcs.datums(LEN)


def drawing():
    return _shcs.shcs(D, LEN, HEAD_D, HEAD_H, KEY)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
