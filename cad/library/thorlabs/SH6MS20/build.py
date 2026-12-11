"""Thorlabs SH6MS20: M6 x 1.0 stainless steel cap screw, 20 mm long, 25 pack. Drawn from the standard (ISO 4762 M6: head 10 x 6, 5 mm hex); no vendor CAD used."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "thorlabs"))
sys.path.insert(0, str(HERE.parents[1]))
import _shcs  # noqa: E402
import libcad as L  # noqa: E402

D, LEN, HEAD_D, HEAD_H, KEY = 6.0, 20.0, 10.0, 6.0, 5.08  # socket: middle of ISO 4762:2004 Table 1 s 5.02 to 5.14 (5 mm key)
DATUMS = _shcs.datums(LEN)


def drawing():
    return _shcs.shcs(D, LEN, HEAD_D, HEAD_H, KEY)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
