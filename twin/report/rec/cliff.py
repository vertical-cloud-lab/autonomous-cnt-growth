#!/usr/bin/env python3
"""Where each row's ceiling recipe sits (issue 72, the recommendation study): along each input, from the ceiling
recipe of ``diagnose.py`` (the tested recipe with the highest expected reading), how far in the unit cube until the
true height halves (a drop of 0.69 in ln), and which input reaches that first. Truth evaluations only; the rows'
full data logs (``STANDIN_FULL_LOG``) give the recipe.

    python twin/report/rec/cliff.py --diagnosis twin/report/out_rec/diagnosis.json \
        --logs "/tmp/rec/rebuilt_full/s30_sweep_rp_rebuilt_y1_s{s}.npz" --out twin/report/out_rec/cliff.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(ROOT / "simulation" / "campaign"))
import virtual_lab as V  # noqa: E402
from replay import load  # noqa: E402

T_LO, T_HI = 25.0, 1000.0      # preheat range of the unit cube (virtual_lab), for the degrees in the summary


def half_height(truth, u0, step=0.005, reach=0.3):
    """(distance, input name, direction) to the nearest point along one input where the height halves."""
    h0 = np.log(truth.targets(V.from_unit(u0[None]))["H"][0] + 1.0)
    best = (None, None, None)
    t = np.arange(0.0, reach + 1e-9, step)
    for i in range(len(u0)):
        for sgn in (-1, 1):
            U = np.repeat(u0[None], len(t), 0)
            U[:, i] = np.clip(u0[i] + sgn * t, 0.0, 1.0)
            h = np.log(truth.targets(V.from_unit(U))["H"] + 1.0)
            k = np.flatnonzero(h < h0 - 0.69)
            if len(k) and (best[0] is None or t[k[0]] < best[0]):
                best = (float(t[k[0]]), V.NAMES[i], sgn)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--diagnosis", required=True, help="diagnose.py's diagnosis.json")
    ap.add_argument("--logs", required=True, help="full-log path with {s} for the seed")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    truth = V.Truth()
    i_tp = V.NAMES.index("T_p")
    res = []
    for d in sorted(json.loads(Path(a.diagnosis).read_text()), key=lambda e: e["seed"]):
        s = d["seed"]
        lg = load(a.logs.format(s=s))
        hmax = float(lg["meta"]["Hmax"])
        g = d["ceiling"]
        j = int(np.flatnonzero(np.isclose(lg["htrue"] / hmax, g["frac"], atol=5e-6))[0])
        u0 = np.array(lg["Uend"][j], float)
        dist, name, sgn = half_height(truth, u0)
        r = dict(seed=s, ceiling_frac=round(g["frac"], 5), model_minus_expected=round(g["mu"] - g["Ey"], 3),
                 nearest_cliff_input=name, direction=sgn, half_height_within_unit=dist,
                 u=[round(float(v), 4) for v in u0], T_p_C=round(T_LO + (T_HI - T_LO) * float(u0[i_tp]), 1))
        if name == "T_p":
            r["half_height_within_C"] = round((T_HI - T_LO) * dist, 1)
        res.append(r)
        print(s, r["ceiling_frac"], name, sgn, dist, r["T_p_C"])
    tp = [r for r in res if r["nearest_cliff_input"] == "T_p" and r["direction"] == 1]
    summ = dict(n=len(res), n_preheat_cliff_above=len(tp),
                T_p_C=[min(r["T_p_C"] for r in tp), max(r["T_p_C"] for r in tp)] if tp else None,
                half_height_within_C=[min(r["half_height_within_C"] for r in tp),
                                      max(r["half_height_within_C"] for r in tp)] if tp else None)
    Path(a.out).write_text(json.dumps(dict(summary=summ, seeds=res), indent=1) + "\n")
    print(summ)


if __name__ == "__main__":
    main()
