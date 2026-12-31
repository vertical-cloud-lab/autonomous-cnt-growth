#!/usr/bin/env python3
"""Run the stall fixes on the stand-in cell (issue 72, 2026-12-31).

    python twin/report/stall/run_fix.py --variants base,sweep --seeds 0-3 --years 1.5 \
        --declog <folder with standin_auto_y1_s<seed>/> --out twin/report/out_stall/rows --workers 4

Each fix branches from the logged campaign (``auto``, each pick optimized; the year-one decision logs of the
pre-release ``engine-search-decision-logs-2026-12-25``): the first BO decisions are replayed from the log up to the
fix's branch point (the switch to log EI, or the earlier switch the fix asks for), so every fix and the unchanged
baseline (``base``) start the log-EI phase from the same state, and only that phase is simulated again. Arms that
don't branch (``--scratch``: the old list, one factor at a time, random search) run from day 0 with
``standin.run_arm``. With ``--declog -`` every fix runs from day 0 instead (the ORC plan, twin/orc/STALL_PLAN.md). On
the logged campaign's CPU the replayed decisions are the logged ones, so both ways give the same rows there only for
fixes without model options (``inducing``, ``refit_obs``, ``fit_subset``) or a local recommendation (``rec_local``).
Run from day 0, those options act from the first BO decision instead of from the fix's branch point, so ``ind_top``,
``s30_sweep_m_fit``, ``s30_sweep_rl`` and ``s30_sweep_rp_rlk`` are different treatments that way (code audit
2026-12-31, finding B, docs/audits/code-2026-12-31/README.md; its ``standin-branch-by-day.patch`` predates this
branch's standin.py and must be redone by hand). Every row is
written as ``<variant>_y<years>_s<seed>.json``, and with ``CAMPAIGN_DECISION_LOG`` set its decisions go to
``standin_<variant>_y<years>_s<seed>/``.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

# the fixes; every key is a ``standin.run_arm(stall=...)`` option. "base" is the unchanged arm, branched the same way.
VARIANTS = {
    "base": {},
    "switch30": {"switch_days": 30.0},
    "switch0": {"switch_days": 0.0},
    "nei": {"acq": "nei", "n_inc": 32},
    "noleft": {"leftover": False},
    "ind_top": {"inducing": "top", "refit_obs": 12000, "refit_at_branch": True},
    "tr": {"tr": {}},
    "sweep": {"sweep": dict(share=0.25, levels=11, span=0.25, shrink=0.6, center="leader", first="full")},
    "sweep_m": {"sweep": dict(share=0.25, levels=11, span=0.25, shrink=0.6, center="measured", first="full")},
}
# combinations: the earlier switch with the leader sweep, and with the top-weighted inducing points as well
VARIANTS["s30_sweep"] = {**VARIANTS["switch30"], **VARIANTS["sweep"]}
VARIANTS["s30_sweep_top"] = {**VARIANTS["switch30"], **VARIANTS["sweep"], **VARIANTS["ind_top"]}
VARIANTS["s30_sweep_m"] = {**VARIANTS["switch30"], **VARIANTS["sweep_m"]}
# the hyperparameters fitted on a subset weighted to the tallest readings (half of the 400 from the top 10 %), with
# the top-weighted inducing points, refitted at the branch and every 3,000 readings after it
VARIANTS["fit_top"] = {"inducing": "top", "fit_subset": "top", "refit_obs": 3000, "refit_at_branch": True}
# the earlier switch, the sweep with the measured center, and the model refitted around the tallest readings
VARIANTS["s30_sweep_m_fit"] = {**VARIANTS["switch30"], **VARIANTS["sweep_m"], **VARIANTS["fit_top"]}
# the recommendation re-read by an exact GP on the 300 readings nearest the leaders, every fourth decision
# (standin.LocalRecommend)
VARIANTS["rec_local"] = {"rec_local": dict(k=32, n=300, every=4)}
VARIANTS["s30_sweep_rl"] = {**VARIANTS["s30_sweep"], **VARIANTS["rec_local"]}
VARIANTS["s30_sweep_m_rl"] = {**VARIANTS["s30_sweep_m"], **VARIANTS["rec_local"]}
# local penalization of each EI pick by the batch's earlier picks (radius 0.1 of the unit cube): the greedy batch
# otherwise picks the same recipe over and over (acqopt.SparseRun ``repel``)
VARIANTS["repel"] = {"repel": 0.1}
VARIANTS["s30_repel"] = {**VARIANTS["switch30"], **VARIANTS["repel"]}
# the combination taken to the confirmation seeds (chosen at 01:55 UTC from the tuning seeds: the earlier switch, the
# sweep beside EI and the penalized batch; the local recommendation left out, as it found and then lost the peak)
VARIANTS["s30_sweep_rp"] = {**VARIANTS["s30_sweep"], **VARIANTS["repel"]}
# with the combination the search tests recipes within 5 % but the sparse GP's recommendation stays on the plateau
# (02:45 UTC, the first confirmation seeds): the combination with the local recommendation, two tuning seeds
VARIANTS["s30_sweep_rp_rl"] = {**VARIANTS["s30_sweep_rp"], **VARIANTS["rec_local"]}
# ... with the last local recommendation kept among the candidates (s30_sweep_rl seed 0 found the peak, recommended
# it from day 150 to 270, then lost it when it fell out of the 32 tallest readings); tuning seeds 0 and 2
VARIANTS["s30_sweep_rp_rlk"] = {**VARIANTS["s30_sweep_rp"], "rec_local": dict(k=32, n=300, every=4, keep_last=True)}
# issue 72, 2026-12-31 (second request): how the cell chooses its final recipe (twin/report/recrules.py,
# twin/report/out_rec/). A share of each log-EI decision's runs repeats the leading recipes (``confirm``), and the
# recommendation reads each recipe's own repeats (``rec``: the corrected posterior's mean minus 1 sd, noise variance
# pooled from the repeats); the leader sweep follows that recommendation.
REC = {"rec": "corr_lcb", "rec_opts": dict(kappa=1.0, sig2="pool")}
CONF = dict(share=0.125, k=6, alloc="top2", sig2="pool", pool_by="ucb", kappa=1.0)
VARIANTS["rp_c8_top2"] = {**VARIANTS["s30_sweep_rp"], **REC, "confirm": dict(CONF)}
VARIANTS["rp_c8_kg"] = {**VARIANTS["s30_sweep_rp"], **REC, "confirm": dict(CONF, alloc="kg")}
VARIANTS["rp_c16_top2"] = {**VARIANTS["s30_sweep_rp"], **REC, "confirm": dict(CONF, share=0.0625)}
VARIANTS["rp_c25_top2"] = {**VARIANTS["s30_sweep_rp"], **REC, "confirm": dict(CONF, share=0.25)}
VARIANTS["rp_rec"] = {**VARIANTS["s30_sweep_rp"], **REC}          # the rule alone (no runs spent), sweep following it
# the same rule and confirmation runs for one factor at a time and random search, from day 30 of operation as the
# cell's log-EI phase (``switch_days`` only gates the confirmation runs in those arms)
VARIANTS["c8_top2_only"] = {"switch_days": 30.0, **REC, "confirm": dict(CONF)}
VARIANTS["c8_kg_only"] = {"switch_days": 30.0, **REC, "confirm": dict(CONF, alloc="kg")}
VARIANTS["c16_top2_only"] = {"switch_days": 30.0, **REC, "confirm": dict(CONF, share=0.0625)}
VARIANTS["c25_top2_only"] = {"switch_days": 30.0, **REC, "confirm": dict(CONF, share=0.25)}
# ... with the noise variance the sparse GP fitted (sig2="model") in place of the pooled within-recipe variance:
# near the peak a reading's sd is 0.12 in ln(H + 1) (Monte Carlo through the lab, twin/report/rec/diagnose.py), the
# model's noise matches it, and the pooled value (sd 0.22) is inflated by the noisier recipes far from the peak
RECM = {"rec": "corr_lcb", "rec_opts": dict(kappa=1.0, sig2="model")}
CONFM = dict(CONF, sig2="model")
VARIANTS["rp_c8m_top2"] = {**VARIANTS["s30_sweep_rp"], **RECM, "confirm": dict(CONFM)}
VARIANTS["rp_c8m16_top2"] = {**VARIANTS["s30_sweep_rp"], **RECM, "confirm": dict(CONFM, k=16)}
# ... with the two tallest stripes of the last 22 sweep runs among the leaders (``watch``): the diagnosis
# (twin/report/out_rec) found each seed's best recipe tested was a sweep level read once, ranked low by the model
VARIANTS["rp_c8mw_top2"] = {**VARIANTS["s30_sweep_rp"], **RECM, "confirm": dict(CONFM, watch=2, watch_last=22)}
VARIANTS["c8m_top2_only"] = {"switch_days": 30.0, **RECM, "confirm": dict(CONFM)}
VARIANTS["c8m16_top2_only"] = {"switch_days": 30.0, **RECM, "confirm": dict(CONFM, k=16)}
SCRATCH = {"list": "auto~list", "ofat": "auto_ofat", "random": "auto_random", "default": "auto"}
# arms run from day 0 with a fix that is not about the search: one factor at a time with the local recommendation
SCRATCH_FIX = {"ofat_rl": ("auto_ofat", "rec_local"), "random_rl": ("auto_random", "rec_local")}
for _c in ("c8_top2", "c8_kg", "c16_top2", "c25_top2", "c8m_top2", "c8m16_top2"):
    SCRATCH_FIX[f"ofat_{_c}"] = ("auto_ofat", f"{_c}_only")
    SCRATCH_FIX[f"random_{_c}"] = ("auto_random", f"{_c}_only")


def branch_k(declog: Path, seed: int, switch_days: float | None) -> int:
    """The first logged BO decision at or after the fix's switch (operating days), from the arm's decision log."""
    from standin import SWITCH_DAYS
    sw = SWITCH_DAYS if switch_days is None else switch_days
    for line in (declog / f"standin_auto_y1_s{seed}" / "decisions.jsonl").read_text().splitlines():
        L = json.loads(line)
        if L["day"] >= sw:
            return int(L["k"])
    raise ValueError("the log ends before the switch")


def one(task):
    name, seed, years, out, declog = task
    import standin as S
    p = Path(out) / f"{name}_y{years:g}_s{seed}.json"
    if p.exists():
        return str(p), "skip"
    t, c = time.time(), time.process_time()
    if name in SCRATCH:
        S.run_arm(SCRATCH[name], seed, years, Path(out), anim_seeds=set(), stall={}, tag=name)
    elif name in SCRATCH_FIX:
        arm, fix = SCRATCH_FIX[name]
        S.run_arm(arm, seed, years, Path(out), anim_seeds=set(), stall=VARIANTS[fix], tag=name)
    elif declog in (None, "-"):           # the fix on from day 0 (ORC: same CPU as the logged campaign, same rows)
        S.run_arm("auto", seed, years, Path(out), anim_seeds=set(), stall=VARIANTS[name], tag=name)
    else:
        fix = VARIANTS[name]
        k = branch_k(Path(declog), seed, fix.get("switch_days"))
        S.run_arm("auto", seed, years, Path(out), anim_seeds=set(), stall=fix,
                  replay=dict(dir=str(Path(declog) / f"standin_auto_y1_s{seed}"), until_k=k), tag=name)
    return str(p), round(time.time() - t, 1), round(time.process_time() - c, 1)


def parse_seeds(s):
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", default="base")
    ap.add_argument("--seeds", default="0-3")
    ap.add_argument("--years", type=float, default=1.5)
    ap.add_argument("--declog", required=True, help="folder of the logged campaigns to branch from, or - to run "
                                                     "each fix from day 0")
    ap.add_argument("--out", default=str(HERE.parent / "out_stall" / "rows"))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True)
    tasks = [(v, s, a.years, a.out, a.declog) for v in a.variants.split(",") for s in parse_seeds(a.seeds)]
    if a.workers <= 1:
        for t in tasks:
            print(one(t), flush=True)
    else:
        from multiprocessing import get_context
        with get_context("spawn").Pool(a.workers) as pool:
            for r in pool.imap_unordered(one, tasks):
                print(r, flush=True)
