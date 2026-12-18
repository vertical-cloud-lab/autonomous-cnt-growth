#!/usr/bin/env python3
"""Case lists for option C's transients on ORC (options/transient-c/orc/), one JSON case per line, read by tc.sbatch
(line SLURM_ARRAY_TASK_ID + 1). Every case is coupled.py's spec plus a name; the lists run in order, each waiting on
the one before (submit.sh):

- prep: the OpenFOAM steady growth-zone cases whose gas meshes the coupled runs use (doe/steady3d_orc.csv through
  steady3d.py: tc_center_ss on the coarse mesh, as on the runner, and orc_med_tc_center_ss on the medium mesh).
- steady.jsonl (6): the two-way steady state in the pre-growth gas at each point (center, low, high725, high775):
  the start of every transient at that point, and the comparison with the OpenFOAM steady model (PR 89); plus the
  medium-mesh start and the BYU-style (hydrogen only) start the checks need.
- transient.jsonl (20): at each point, two-way with serial-implicit coupling (IQN-ILS):
    heatup   furnaces from room at 20 C/min to the set point, then held, pre-growth gas on (3,300 s, 10 s windows);
    load     a cold sled, carrier and coupon (22 C) into the hot zone (600 s, 2 s windows), then the one-way
             comparisons (radiation only, frozen gas), the unload in the load lock (argon and helium, from the end
             of the stroke) and the thermal stress at chosen times (tc.sbatch's post-steps);
    loadwarm the same with the parts at the stroke's end temperature (transfer.py, 10 mm/s);
    switch   pre-growth to growth gas at constant total flow (300 s, 2 s windows);
    cool     furnaces off (channels fall with a 45 min time constant), argon purge 1,000 sccm (5,400 s, 20 s
             windows).
- checks.jsonl (6), at the center: the load with 1 s and 4 s windows (window size), the load with explicit
  coupling at 4 s (the runner's scheme), the load on the medium meshes (solid 'medium', gas from a medium steady
  case, TC_GAS_SRC), the switch BYU-style (hydrogen alone before the ethylene), and the heat-up at 10 C/min.

    python options/transient-c/orc/specs.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TC = HERE.parent
sys.path.insert(0, str(TC))
import cases as K  # noqa: E402

IMPLICIT = dict(explicit=False, max_it=8, tol_T=1e-3, tol_q=2e-2, nproc=6, ccx_threads=2, rays=4000)
PARTS_COLD = {"SLED": 295.15, "CARRIER": 295.15, "COUPON": 295.15}
STROKE_END_C = {"center": 310.4, "low": 307.3, "high725": 289.7, "high775": 334.7}   # out/transfer.json, 10 mm/s in


def main():
    out = HERE / "specs"
    out.mkdir(exist_ok=True)
    steady, trans, checks = [], [], []
    for p in K.POINTS:
        s = f"orc_tc_s_pre_{p}"
        steady.append(dict(name=s, spec=dict(IMPLICIT, point=p, mode="steady", gas="pregrowth", window=1.0,
                                             t_end=40.0, n_sub=40)))
        trans += [
            dict(name=f"orc_tc_heatup_{p}", post=["stress"], spec=dict(IMPLICIT, point=p, mode="heatup", gas="pregrowth", window=10.0,
                                                      t_end=3300.0, n_sub=12, T_init=K.T_ROOM_K)),
            dict(name=f"orc_tc_load_{p}", post=["oneway", "unload", "stress"],
                 spec=dict(IMPLICIT, point=p, mode="load", gas="pregrowth", window=2.0, t_end=600.0, n_sub=12,
                           init_from=s, reset_parts=PARTS_COLD)),
            dict(name=f"orc_tc_loadwarm_{p}", post=["stress"],
                 spec=dict(IMPLICIT, point=p, mode="load", gas="pregrowth", window=2.0, t_end=600.0, n_sub=12,
                           init_from=s, reset_parts={k: STROKE_END_C[p] + 273.15 for k in PARTS_COLD})),
            dict(name=f"orc_tc_switch_{p}", spec=dict(IMPLICIT, point=p, mode="switch", gas="growth", window=2.0,
                                                      t_end=300.0, n_sub=12, init_from=s)),
            dict(name=f"orc_tc_cool_{p}", post=["stress"],
                 spec=dict(IMPLICIT, point=p, mode="cool", gas="purge", window=20.0, t_end=5400.0, n_sub=12,
                           init_from=s, tau_cool_s=2700.0)),
        ]
    c = "orc_tc_s_pre_center"
    checks += [
        dict(name="orc_tc_load_center_w1", spec=dict(IMPLICIT, point="center", mode="load", gas="pregrowth",
                                                    window=1.0, t_end=600.0, n_sub=8, init_from=c,
                                                    reset_parts=PARTS_COLD)),
        dict(name="orc_tc_load_center_w4", spec=dict(IMPLICIT, point="center", mode="load", gas="pregrowth",
                                                    window=4.0, t_end=600.0, n_sub=16, init_from=c,
                                                    reset_parts=PARTS_COLD)),
        dict(name="orc_tc_load_center_explicit", spec=dict(IMPLICIT, point="center", mode="load", gas="pregrowth",
                                                          window=4.0, t_end=600.0, n_sub=12, init_from=c,
                                                          reset_parts=PARTS_COLD, explicit=True)),
        dict(name="orc_tc_load_center_medium", gas_src="orc_med_tc_center_ss",
             spec=dict(IMPLICIT, point="center", mode="load", gas="pregrowth", window=2.0, t_end=600.0, n_sub=12,
                       level="medium", reset_parts=PARTS_COLD, init_from="orc_tc_s_pre_center_medium")),
        dict(name="orc_tc_switch_center_byu", spec=dict(IMPLICIT, point="center", mode="switch", gas="growth",
                                                       window=2.0, t_end=300.0, n_sub=12,
                                                       init_from="orc_tc_s_byu_center")),
        dict(name="orc_tc_heatup_center_r10", spec=dict(IMPLICIT, point="center", mode="heatup", gas="pregrowth",
                                                       window=10.0, t_end=5600.0, n_sub=12, T_init=K.T_ROOM_K,
                                                       ramp_C_per_min=10.0)),
    ]
    # the two start states the checks need, run with the steady list
    steady += [dict(name="orc_tc_s_pre_center_medium", gas_src="orc_med_tc_center_ss",
                    spec=dict(IMPLICIT, point="center", mode="steady", gas="pregrowth", window=1.0, t_end=40.0,
                              n_sub=40, level="medium")),
               dict(name="orc_tc_s_byu_center", spec=dict(IMPLICIT, point="center", mode="steady",
                                                          gas="byu_pregrowth", window=1.0, t_end=40.0, n_sub=40))]
    for fn, rows in (("steady.jsonl", steady), ("transient.jsonl", trans), ("checks.jsonl", checks)):
        (out / fn).write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(f"steady {len(steady)}, transient {len(trans)}, checks {len(checks)}")


if __name__ == "__main__":
    main()
