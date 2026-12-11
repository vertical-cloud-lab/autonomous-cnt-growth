"""Thorlabs SH25S075: 1/4-20 x 3/4 in. stainless socket-head cap screw (pack of 25). Drawn from ASME B18.3: head 0.375 x 0.250 in., 3/16 in. hex (agent-applied; the text said 5/32, the No. 10 size, while the model drew 3/16)."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1]))
import _shcs  # noqa: E402
import libcad as L  # noqa: E402

D, LEN, HEAD_D, HEAD_H, KEY = 6.35, 19.05, 9.525, 6.35, 4.76  # head: 0.375 in., B18.3's maximum (was 9.53)
DATUMS = _shcs.datums(LEN)


def drawing():
    return _shcs.shcs(D, LEN, HEAD_D, HEAD_H, KEY)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
