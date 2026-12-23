"""A fit frees the model it replaces (issue 72, after PR 102).

    python -m pytest twin/tests/test_memory.py -q          # about 10 seconds

Every GPyTorch module registers one of its own bound methods as a ``load_state_dict`` hook, so each fitted model is
a reference cycle that only Python's cyclic collector frees. Under Python 3.14 the collector never reached them
during a daily-plan row, which kept every model it had fitted with its prediction caches (6.3 GB at day 120, 74 GB
at day 200). ExactGP.fit and TwoOutput.fit now release the model they replace and collect what the fit left.

What they check, with automatic collection switched off so only the fits can free anything:
  - after a second ExactGP fit (refit or not, with a hyperparameter subset or without), the first model is gone;
  - the same for TwoOutput (the multi-fidelity arm's two-output GP);
  - releasing a model's prediction caches changes no prediction: the rebuilt caches give the same numbers, bit for
    bit;
  - a GPyTorch model is still a reference cycle (if a GPyTorch release drops the hook, the collection in the fits
    is no longer needed, and this test says so).
"""
from __future__ import annotations

import gc
import sys
import warnings
import weakref
from pathlib import Path

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
warnings.filterwarnings("ignore")

from twin import surrogates as S  # noqa: E402

torch.set_num_threads(1)


def _data(n, d=10, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.random((n, d))
    y = np.sin(3 * X[:, :3].sum(1)) + 0.05 * rng.standard_normal(n)
    return X, y


@pytest.fixture
def no_auto_gc():
    """Only explicit collections run (the fits' own); restored afterward."""
    was = gc.isenabled()
    gc.collect()
    gc.disable()
    try:
        yield
    finally:
        if was:
            gc.enable()


def test_gpytorch_model_is_a_reference_cycle(no_auto_gc):
    X, y = _data(40)
    gp = S.ExactGP().fit(X, y, seed=1)
    ref = weakref.ref(gp.model)
    gp.model = None                 # drop the only outside reference: a cycle survives until a collection
    assert ref() is not None, "GPyTorch models are no longer reference cycles; the fits' gc.collect() may be dropped"
    gc.collect()
    assert ref() is None


@pytest.mark.parametrize("refit, n_fit_max", [(True, 600), (True, 30), (False, 600)])
def test_exact_gp_fit_frees_the_model_it_replaces(no_auto_gc, refit, n_fit_max):
    X, y = _data(60)
    gp = S.ExactGP(n_fit_max=n_fit_max).fit(X[:50], y[:50], seed=1)
    gp.predict(X[:5])               # builds the prediction caches the leak kept
    old = weakref.ref(gp.model)
    gp.fit(X, y, seed=2, refit=refit)
    assert old() is None, "the replaced model is still alive after the next fit"
    from botorch.models import SingleTaskGP
    alive = [o for o in gc.get_objects() if isinstance(o, SingleTaskGP)]
    assert alive == [gp.model], f"{len(alive)} SingleTaskGP models alive after two fits, expected only the current"


def test_two_output_fit_frees_the_model_it_replaces(no_auto_gc):
    UH, yH = _data(40, seed=3)
    UE, yE = UH[:15], 0.5 * yH[:15] + 1.0
    two = S.TwoOutput(n_fit_max=100).fit(UH[:30], yH[:30], UE[:10], yE[:10], seed=1)
    two.predict(UH[:4], task=0)
    old = weakref.ref(two.model)
    two.fit(UH, yH, UE, yE, seed=2)
    assert old() is None, "the replaced two-output model is still alive after the next fit"


def test_release_changes_no_prediction():
    X, y = _data(80)
    gp = S.ExactGP().fit(X, y, seed=4)
    U = _data(25, seed=9)[0]
    mu1, sd1 = gp.predict(U)
    with torch.no_grad():
        post1 = gp.model.posterior(torch.as_tensor(U))
        m1, v1 = post1.mean.clone(), post1.variance.clone()
    S.release(gp.model)
    assert gp.model.prediction_strategy is None
    mu2, sd2 = gp.predict(U)
    with torch.no_grad():
        post2 = gp.model.posterior(torch.as_tensor(U))
        m2, v2 = post2.mean.clone(), post2.variance.clone()
    assert np.array_equal(mu1, mu2) and np.array_equal(sd1, sd2)
    assert torch.equal(m1, m2) and torch.equal(v1, v2)
