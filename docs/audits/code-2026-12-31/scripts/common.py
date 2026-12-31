"""Shared set-up for the optimizer audit scripts: imports the campaign engine from the repo (read-only)."""
import os, sys, warnings
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("MKL_NUM_THREADS", "1")
REPO = os.environ.get("AUDIT_REPO") or str(__import__("pathlib").Path(__file__).resolve().parents[4])
sys.path.insert(0, os.path.join(REPO, "simulation", "campaign")); sys.path.insert(0, REPO)
warnings.filterwarnings("ignore", category=FutureWarning)
import numpy as np, torch
torch.set_num_threads(1)
import engine as E, virtual_lab as V
from scipy.stats import qmc

def make_dataset(n_runs, seed=0, U=None):
    """A Dataset of n_runs Sobol runs on the virtual lab (lab seed 10000 + seed, as campaign.py)."""
    lab = V.Lab(seed=10_000 + seed)
    if U is None:
        U = qmc.Sobol(V.D, scramble=True, seed=seed).random(n_runs)
    ds = E.Dataset()
    ds.add(U, lab.run(V.from_unit(U)))
    return ds, U
