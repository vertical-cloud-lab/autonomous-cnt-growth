from pathlib import Path as _P
_REPO = str(_P(__file__).resolve().parents[5])   # the repo root
import sys, os
ROOT = _REPO
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import numpy as np
from twin import truth as T
from twin import truth_growth as G
from twin import physics as ph

def H_fast(tr, X):
    """Height as Truth.expected_batch computes it (middle stripe, seasoned), without the property layer."""
    gt = tr._Truth__growth
    X = np.atleast_2d(X)
    st = gt.state(X, stripe=np.ones(len(X), int), season_runs=None)
    return G.height(st, X[:, G.I_TG])
