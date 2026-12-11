"""Shared helpers for the load cases: calibrated class parameters and density profiles."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from forestfe import explicit as X

ROOT = Path(__file__).resolve().parents[1]
CAL = ROOT / "out" / "calibration"


def class_params(cls: str) -> tuple[X.ForestParams, float]:
    """Calibrated ForestParams of a class and its top-to-base density ratio."""
    d = json.loads((CAL / f"{cls}.json").read_text())
    p = dict(d["params"])
    p["g_e"], p["g_s"] = tuple(p["g_e"]), tuple(p["g_s"])
    return X.ForestParams(**p), float(d["density_ratio_top_to_base"])


def rel_density_fn(H: float, ratio: float):
    """Linear density profile, top-to-base ratio `ratio`, equal to 1 at mid-height (as in chain1d)."""
    def f(z):
        z = np.asarray(z, float)
        return (1 + (ratio - 1) * z / H) / (1 + (ratio - 1) * 0.5)
    return f
