"""Shared helpers for the control audit demos (code audit of 2026-12-31, issue 116; see ../../README.md). Imports cntctl
from a copy of the repo's control/ made in a temporary folder (so nothing is written inside the repo), and writes run
records under $AUDIT_SCRATCH/control/runs (default /tmp/audit-control)."""
import sys, os, copy, shutil, math
sys.dont_write_bytecode = True
from pathlib import Path as _P
_SCR = _P(os.environ.get("AUDIT_SCRATCH", "/tmp/audit-control"))
_SRC = _P(__file__).resolve().parents[5] / "control"
CONTROL = str(_SCR / "copy" / "control")
if not _P(CONTROL).exists():
    shutil.copytree(_SRC, CONTROL, ignore=shutil.ignore_patterns("__pycache__"))
sys.path.insert(0, CONTROL)
from pathlib import Path
from cntctl.devices.sim import make_sim_instrument
from cntctl.envelope import Envelope
from cntctl.recipe import load_recipe
from cntctl.steering import TerminationWatcher, NoSteering
from cntctl.supervisor import Supervisor
from cntctl.dataio import read_documents, streams

PERSON = "person:sim-operator"
ENV = Envelope(Path(CONTROL) / "envelope.yaml")
BASELINE = load_recipe(Path(CONTROL) / "recipes" / "baseline-grow-and-indent.yaml")

def runs_dir(name):
    p = _SCR / "runs" / name
    if p.exists():
        shutil.rmtree(p)
    p.mkdir(parents=True)
    return p

def make_sup(name, fault_plan=None, seed=0, steering=None, tube_volume_L=1.66, env=None, reset=True):
    inst = make_sim_instrument(seed=seed, tube_volume_L=tube_volume_L)
    if reset:
        inst.world.person_presses_reset()
    return Supervisor(inst, env or ENV, runs_dir(name), steering=steering or TerminationWatcher(), fault_plan=fault_plan)

def step(recipe, kind):
    return next(s for s in recipe["steps"] if s["kind"] == kind)

def edited(fn, recipe=None):
    r = copy.deepcopy(recipe or BASELINE)
    fn(r)
    return r

def process(res):
    return [e["data"] for e in streams(read_documents(res.run_dir))["process"][1]]

def stream(res, name):
    st = streams(read_documents(res.run_dir))
    return [e["data"] for e in st[name][1]] if name in st else []
