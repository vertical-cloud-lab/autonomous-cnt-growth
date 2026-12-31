#!/usr/bin/env python3
"""Does the code audit's Q patch change stand-in rows? (issue 72 follow-up, 2026-12-31)

The audit's ``engine-cold-refit-after-collapse.patch`` refits cold when the last sparse-GP fit holds under 1 % of the
prior variance, and logs ("cold", n, smallest lengthscale) in ``engine.FIX_LOG``, which every stand-in row copies into
``cholesky_fix_log``. A row with no "cold" entry is unchanged by the patch, since the check draws no random numbers.
The audit checked only the stand-in's first fits; this runs whole rows with the patch applied in a scratch worktree:

    git worktree add --detach /tmp/wt_q <commit>
    git -C /tmp/wt_q apply docs/audits/code-2026-12-31/patches/engine-cold-refit-after-collapse.patch
    python3 -P twin/report/rec/q_standin_check.py run /tmp/wt_q s30_sweep_rp 0 1.0 /tmp/qcheck
    python3 -P twin/report/rec/q_standin_check.py summarize /tmp/qcheck twin/report/out_rec/q_standin_check.json

``run`` takes a stand-in arm (``auto``, ``auto_random``, ``auto_ofat``) or a ``run_fix.py`` variant (``s30_sweep_rp``,
``rp_c8_top2``, run from day 0), a seed and years; with ``Q_SHARES=1`` it also prints the smallest and median share
the patch's check saw (it acts under 0.01). Rows from an unpatched worktree of the same commit (named by the
worktree's folder) give the field-by-field comparison.
"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path


def run(wt, arm, seed, years, out):
    wt, out = Path(wt), Path(out)
    for p in (wt, wt / "twin" / "report", wt / "twin" / "report" / "stall"):
        sys.path.insert(0, str(p))
    os.chdir(wt)
    import standin as S
    stall, tag, a = None, None, arm
    if arm in ("s30_sweep_rp", "rp_c8_top2"):
        import run_fix as RF
        stall, tag, a = RF.VARIANTS[arm], arm, "auto"
    out.mkdir(parents=True, exist_ok=True)
    shares = []
    if os.environ.get("Q_SHARES") and hasattr(S.E, "prior_share"):     # record every share the patch's check sees
        ps = S.E.prior_share
        S.E.prior_share = lambda gp: shares.append(ps(gp)) or shares[-1]
    t0 = time.time()
    row = S.run_arm(a, int(seed), float(years), out, anim_seeds=set(), stall=stall, tag=tag)
    fl = row.get("cholesky_fix_log") or []
    print(json.dumps(dict(wt=wt.name, arm=arm, seed=int(seed), years=float(years),
                          cold=[x for x in fl if x and x[0] == "cold"], fix_log=fl, wall_s=round(time.time() - t0, 1),
                          n_runs=row.get("n_runs"), n_decisions=row.get("n_decisions"),
                          **(dict(shares_n=len(shares), share_min=round(min(shares), 4),
                                  share_median=round(sorted(shares)[len(shares) // 2], 4)) if shares else {}))),
          flush=True)
    json.dump(row, open(out / f"{wt.name}_{arm}_y{float(years)}_s{int(seed)}.json", "w"))


def summarize(out, dest):
    out = Path(out)
    rows, pairs = [], []
    for f in sorted(out.glob("wt_*_y*_s*.json")):
        wt, rest = f.stem.split("_", 2)[1], f.stem.split("_", 2)[2]
        r = json.load(open(f))
        fl = r.get("cholesky_fix_log") or []
        rows.append(dict(worktree=wt, row=rest, n_runs=r.get("n_runs"), n_decisions=r.get("n_decisions"),
                         cold=[x for x in fl if x and x[0] == "cold"], fix_log=fl,
                         sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
    by = {(x["worktree"], x["row"]): f for f in sorted(out.glob("wt_*_y*_s*.json"))
          for x in [dict(worktree=f.stem.split("_", 2)[1], row=f.stem.split("_", 2)[2])]}
    for (wt, rest), f in by.items():
        if wt == "base" and ("q", rest) in by:
            a, b = json.load(open(by[("q", rest)])), json.load(open(f))
            keys = sorted(set(a) | set(b))
            pairs.append(dict(row=rest, keys=len(keys), differ=[k for k in keys if a.get(k) != b.get(k)]))
    res = dict(what="Stand-in rows run with the code audit's engine-cold-refit-after-collapse.patch (worktree q) and "
                    "without it (worktree base), same commit; a 'cold' entry would mean the patch changed the row",
               rows=rows, pairs=pairs,
               patched_rows=sum(x["worktree"] == "q" for x in rows),
               patched_rows_with_cold=sum(x["worktree"] == "q" and bool(x["cold"]) for x in rows))
    Path(dest).write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: res[k] for k in ("patched_rows", "patched_rows_with_cold", "pairs")}))


if __name__ == "__main__":
    {"run": lambda a: run(*a), "summarize": lambda a: summarize(*a)}[sys.argv[1]](sys.argv[2:])
