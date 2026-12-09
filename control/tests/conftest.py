import copy
from pathlib import Path

import pytest

from cntctl.devices.sim import make_sim_instrument
from cntctl.envelope import Envelope
from cntctl.recipe import load_recipe
from cntctl.steering import TerminationWatcher
from cntctl.supervisor import Supervisor

CONTROL = Path(__file__).resolve().parents[1]
BASELINE = CONTROL / "recipes" / "baseline-grow-and-indent.yaml"
PERSON = "person:sim-operator"


@pytest.fixture(scope="session")
def env():
    return Envelope(CONTROL / "envelope.yaml")


@pytest.fixture
def recipe():
    return load_recipe(BASELINE)


@pytest.fixture
def make_sup(tmp_path, env):
    def _make(fault_plan=None, seed=0, mfc_maker="A", reset=True, steering=None, runs=None):
        inst = make_sim_instrument(seed=seed, mfc_maker=mfc_maker)
        if reset:
            inst.world.person_presses_reset()
        return Supervisor(inst, env, runs or tmp_path / "runs", steering=steering or TerminationWatcher(),
                          fault_plan=fault_plan)
    return _make


def step(recipe, kind):
    return next(s for s in recipe["steps"] if s["kind"] == kind)


def edited(recipe, fn):
    r = copy.deepcopy(recipe)
    fn(r)
    return r
