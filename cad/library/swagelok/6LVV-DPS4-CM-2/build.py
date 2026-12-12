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


def drawing(advance: float = 0.0, locked: bool = False, threads: bool = False):
    """threads=True: both tube ends' 7/16-20 threads and the four M5 mounting holes as right-hand helices (_dp.build);
    for close-ups and fit checks."""
    return _dp.build(VARIANT, advance, locked, threads)


def datums():
    return _dp.datums(VARIANT)


def build(source: str = "auto", threads: bool = False):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py. threads=True: helical threads
    (see drawing); the default keeps the rings."""
    return S.lib_build(HERE, lambda: drawing(threads=threads), source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok 6LVV-DPS4-CM-2 diaphragm valve (reconstruction from MS-01-165)", datums)
