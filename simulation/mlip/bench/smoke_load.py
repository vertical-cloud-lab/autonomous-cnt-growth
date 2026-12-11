"""Load each named potential, evaluate bcc Fe and a small Fe-C-H cluster, and time it.
    python -I smoke_load.py MODEL [MODEL ...]   (with that model's environment)"""
import json, sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from ase.build import bulk, molecule
from ase import Atoms
from calculators import get_calc, MODELS

out = Path(__file__).resolve().parent / "out" / "smoke"
out.mkdir(parents=True, exist_ok=True)
for name in sys.argv[1:]:
    rec = {"model": name, "desc": MODELS[name][2]}
    try:
        t0 = time.time(); calc = get_calc(name); rec["load_s"] = round(time.time() - t0, 1)
        fe = bulk("Fe", "bcc", a=2.83, cubic=True) * (3, 3, 3)
        fe.calc = calc
        t0 = time.time(); e = fe.get_potential_energy(); f = fe.get_forces(); rec["fe54_s"] = round(time.time() - t0, 3)
        t0 = time.time()
        for _ in range(3):
            fe.positions += 0.001; fe.get_forces()
        rec["fe54_step_s"] = round((time.time() - t0) / 3, 3)
        rec["e_fe_bcc_per_atom"] = float(e) / len(fe)
        rec["fmax_fe_bcc"] = float(np.abs(f).max())
        if name != "deepcnt-22":
            m = molecule("C2H4"); m.center(vacuum=6.0); m.pbc = True; m.calc = calc
            rec["e_c2h4"] = float(m.get_potential_energy())
        rec["ok"] = True
    except Exception as ex:
        rec["ok"] = False; rec["error"] = f"{type(ex).__name__}: {str(ex)[:300]}"
        traceback.print_exc()
    (out / f"{name}.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec))
