"""ASE calculators for every candidate potential in run 11, by short name.

Each family lives in its own virtual environment (their torch, e3nn and numpy pins conflict;
see ../env/install_envs.sh), so imports happen inside the loader and a script is run with that
family's interpreter, for example

    ~/mlenv/mace/bin/python -I bench_static.py --model mace-mpa-0-m

MODELS maps a short name to (environment, loader, description). Everything runs on the CPU here;
the same names work on a GPU node with DEVICE=cuda.
"""
from __future__ import annotations

import os

DEVICE = os.environ.get("DEVICE", "cpu")
DEEPCNT_PB = os.environ.get("DEEPCNT_PB", os.path.expanduser("~/data/deepcnt22/deepcnt-22.pb"))


def _mace(model):
    def load():
        from mace.calculators import mace_mp
        return mace_mp(model=model, device=DEVICE, default_dtype=os.environ.get("MACE_DTYPE", "float32"))
    return load


def _orb(name):
    def load():
        from orb_models.forcefield import pretrained
        from orb_models.forcefield.inference.calculator import ORBCalculator
        model, adapter = getattr(pretrained, name)(device=DEVICE, precision="float32-highest")
        return ORBCalculator(model, adapter, device=DEVICE)
    return load


def _sevenn(name, modal=None):
    def load():
        from sevenn.calculator import SevenNetCalculator
        kw = {"modal": modal} if modal else {}
        return SevenNetCalculator(name, device=DEVICE, **kw)
    return load


def _mattersim(path):
    def load():
        from mattersim.forcefield import MatterSimCalculator
        return MatterSimCalculator(load_path=path, device=DEVICE)
    return load


def _chgnet():
    from chgnet.model.dynamics import CHGNetCalculator
    return CHGNetCalculator(use_device=DEVICE)


def _uma(name, task):
    def load():
        from fairchem.core import FAIRChemCalculator, pretrained_mlip
        pu = pretrained_mlip.get_predict_unit(name, device=DEVICE)
        return FAIRChemCalculator(pu, task_name=task)
    return load


def _grace(name):
    def load():
        from tensorpotential.calculator import grace_fm
        return grace_fm(name)
    return load


def _deepcnt():
    from deepmd.calculator import DP
    # DeepCNT-22 knows only Fe and C (type_map in the model); no hydrogen.
    return DP(model=DEEPCNT_PB)


MODELS = {
    # name: (env, loader, description)
    "mace-mp-0a-m": ("mace", _mace("medium"), "MACE-MP-0a medium (MPtrj, PBE/PBE+U), MIT"),
    "mace-mp-0b3-m": ("mace", _mace("medium-0b3"), "MACE-MP-0b3 medium (MPtrj), MIT"),
    "mace-mpa-0-m": ("mace", _mace("medium-mpa-0"), "MACE-MPA-0 medium (MPtrj + sAlex), MIT"),
    "mace-omat-0-m": ("mace", _mace("medium-omat-0"), "MACE-OMAT-0 medium (OMat24), ASL (academic)"),
    "mace-matpes-pbe-0": ("mace", _mace("mace-matpes-pbe-0"), "MACE-MATPES-PBE-0 (MatPES PBE)"),
    "orb-v3-c-inf-omat": ("orb", _orb("orb_v3_conservative_inf_omat"), "ORB v3 conservative, inf neighbors, OMat24"),
    "orb-v3-c-inf-mpa": ("orb", _orb("orb_v3_conservative_inf_mpa"), "ORB v3 conservative, inf neighbors, MPtrj + Alex"),
    "orb-v3-d-20-omat": ("orb", _orb("orb_v3_direct_20_omat"), "ORB v3 direct forces, 20 neighbors, OMat24"),
    "7net-0": ("sevenn", _sevenn("7net-0"), "SevenNet-0 (11Jul2024, MPtrj)"),
    "7net-mf-ompa-mpa": ("sevenn", _sevenn("7net-mf-ompa", "mpa"), "SevenNet-MF-ompa, mpa head"),
    "7net-mf-ompa-omat": ("sevenn", _sevenn("7net-mf-ompa", "omat24"), "SevenNet-MF-ompa, omat24 head"),
    "7net-omni-mpa": ("sevenn", _sevenn("7net-omni", "mpa"), "SevenNet-omni, mpa head"),
    "mattersim-1m": ("mattersim", _mattersim("MatterSim-v1.0.0-1M.pth"), "MatterSim v1 1M"),
    "mattersim-5m": ("mattersim", _mattersim("MatterSim-v1.0.0-5M.pth"), "MatterSim v1 5M"),
    "chgnet-0.3": ("chgnet", _chgnet, "CHGNet 0.3.0 (MPtrj)"),
    "uma-s-1p1-omat": ("fairchem", _uma("uma-s-1p1", "omat"), "fairchem UMA-S 1.1, omat task (PBE/PBE+U)"),
    "uma-s-1p1-oc20": ("fairchem", _uma("uma-s-1p1", "oc20"), "fairchem UMA-S 1.1, oc20 task (RPBE)"),
    "grace-2l-omat": ("grace", _grace("GRACE-2L-OMAT"), "GRACE-2L-OMAT"),
    "grace-2l-oam": ("grace", _grace("GRACE-2L-OAM"), "GRACE-2L-OAM (OMat24 then sAlex + MPtrj)"),
    "deepcnt-22": ("deepmd", _deepcnt, "DeepCNT-22 (Hedman et al. 2024), DeePMD, Fe-C only"),
}


def get_calc(name):
    if name not in MODELS:
        raise KeyError(f"unknown model {name}; known: {', '.join(MODELS)}")
    return MODELS[name][1]()


def env_of(name):
    return MODELS[name][0]
