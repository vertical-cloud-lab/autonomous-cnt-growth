#!/usr/bin/env python3
"""Swagelok 6LVV-DPS4-CM-2: DP series diaphragm valve, 1/4 in. Swagelok tube fittings. Geometry and sources: ../_dp.py."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import _dp  # noqa: E402
import _swagelok as S  # noqa: E402

VARIANT = "CM-2"


def drawing(advance: float = 0.0, locked: bool = False):
    return _dp.build(VARIANT, advance, locked)


def datums():
    return _dp.datums(VARIANT)


def build(source: str = "auto"):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py."""
    return S.lib_build(HERE, drawing, source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok 6LVV-DPS4-CM-2 diaphragm valve (reconstruction from MS-01-165)", datums)
