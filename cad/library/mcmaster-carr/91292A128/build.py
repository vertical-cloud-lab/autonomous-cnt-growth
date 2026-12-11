"""McMaster-Carr 91292A128: 18-8 stainless steel socket head screw, M5 x 0.8 mm thread, 20 mm long. Drawn from the standard (ISO 4762 M5: head 8.5 x 5, 4 mm hex); McMaster's STEP (cached privately) is used only to check it."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "thorlabs"))
sys.path.insert(0, str(HERE.parents[1]))
import _shcs  # noqa: E402
import libcad as L  # noqa: E402

D, LEN, HEAD_D, HEAD_H, KEY = 5.0, 20.0, 8.5, 5.0, 4.0
DATUMS = _shcs.datums(LEN)


def drawing():
    return _shcs.shcs(D, LEN, HEAD_D, HEAD_H, KEY)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
