"""The recipe space of the CNT twin (INTERFACES.md section 1): re-exported from the campaign run's
virtual lab (simulation/campaign/virtual_lab.py on claude/video-v3) so the two stay one space."""
from __future__ import annotations

import sys
from pathlib import Path

_CAMPAIGN = Path(__file__).resolve().parents[1] / "simulation" / "campaign"
if str(_CAMPAIGN) not in sys.path:
    sys.path.insert(0, str(_CAMPAIGN))

import numpy as np  # noqa: E402
import virtual_lab as V  # noqa: E402

DIMS = V.DIMS
NAMES = V.NAMES
D = V.D
I_TG = V.I_TG
I_FE = V.I_FE
to_unit = V.to_unit
from_unit = V.from_unit
gas = V.gas
lows_highs = V.lows_highs
stripes = V.stripes
byu_baseline = V.byu_baseline
standard_recipe_oliver2013 = V.standard_recipe_oliver2013


def as_array(recipe) -> np.ndarray:
    """A recipe as a dict keyed by NAMES or a sequence in NAMES order -> a float array of 10."""
    if isinstance(recipe, dict):
        return np.array([float(recipe[k]) for k in NAMES])
    a = np.asarray(recipe, float).reshape(-1)
    if a.size != D:
        raise ValueError(f"a recipe has {D} values, got {a.size}")
    return a


def as_dict(recipe) -> dict:
    a = as_array(recipe)
    return {k: float(v) for k, v in zip(NAMES, a)}
