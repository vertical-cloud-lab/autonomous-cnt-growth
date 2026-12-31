"""Finding B: with ``run_fix.py --declog -`` (the ORC plan) a fix runs from day 0.  ``run_fix.py`` says the rows are
the same as the branched ones.  They are only if the fix does nothing before its branch point.  This runs the
unchanged arm and three fixes from day 0 exactly as ``run_fix.one`` does and compares, decision by decision, the
recipes picked BEFORE each fix's branch point (operating day 129, or 30 for the fixes with the earlier switch) and the
recommendation recorded there.  In a branched row those decisions are replayed from the log, so they equal the
unchanged arm's.

    python day0_vs_branch.py <variant> <seed> [years]      -> $AUDIT_SCRATCH/day0_vs_branch/<variant>_s<seed>.npz
    python day0_vs_branch.py compare <seed>
"""
import json, os, sys
from pathlib import Path
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("MKL_NUM_THREADS", "1")
import numpy as np
REPO = Path(os.environ.get("AUDIT_REPO") or Path(__file__).resolve().parents[4])
sys.path[:0] = [str(REPO / "twin" / "report"), str(REPO / "twin" / "report" / "stall"), str(REPO / "simulation" / "campaign"), str(REPO / "twin")]
OUT = Path(os.environ.get("AUDIT_SCRATCH", "/tmp/audit-code-2026-12-31")) / "day0_vs_branch"

if sys.argv[1] != "compare":
    variant, seed = sys.argv[1], int(sys.argv[2])
    years = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
    import standin as S, run_fix as RF, engine as E
    picks = []
    orig = E.pick_batch
    def rec(gp, Ucand, B, kind, *a, **k):
        U, r = orig(gp, Ucand, B, kind, *a, **k)
        picks.append((k["meta"]["day"], kind, np.array(U, float), np.array(gp.Z.numpy()), np.array(gp.ls.numpy())))
        return U, r
    E.pick_batch = rec
    stall = {} if variant == "base" else RF.VARIANTS[variant]
    row = S.run_arm("auto", seed, years, OUT / "rows", anim_seeds=set(), stall=stall, tag=variant)   # run_fix.one, declog "-"
    np.savez_compressed(OUT / f"{variant}_s{seed}.npz", days=np.array([p[0] for p in picks]), kinds=np.array([p[1] for p in picks]),
                        U=np.array([p[2] for p in picks], dtype=object), Z0=np.array([p[3][:4] for p in picks]),
                        ls=np.array([p[4] for p in picks]), best_curve=np.array(row["best_curve"]), allow_pickle=True)
    print("done", variant, seed, len(picks), "BO decisions", row["n_runs"], "runs", flush=True)
else:
    seed = int(sys.argv[2])
    import run_fix as RF
    b = np.load(OUT / f"base_s{seed}.npz", allow_pickle=True)
    for f in sorted(OUT.glob(f"*_s{seed}.npz")):
        v = f.name[: -len(f"_s{seed}.npz")]
        if v == "base":
            continue
        z = np.load(f, allow_pickle=True)
        sw = RF.VARIANTS[v].get("switch_days", 129.0)
        n = min(len(z["days"]), len(b["days"]))
        pre = [k for k in range(n) if b["days"][k] < sw and z["days"][k] < sw]
        same = [k for k in pre if z["U"][k].shape == b["U"][k].shape and np.array_equal(z["U"][k], b["U"][k])]
        first = next((k for k in pre if k not in set(same)), None)
        kinds = sorted(set(z["kinds"][pre].tolist()))
        nb = min(len(z["best_curve"]), len(b["best_curve"]))
        bc = [k for k in range(nb) if z["best_curve"][k, 0] == b["best_curve"][k, 0]]
        dif_rec = sum(abs(z["best_curve"][k, 1] - b["best_curve"][k, 1]) > 1e-9 for k in bc)
        print(f"{v:16s} branch at operating day {sw:g}: {len(pre)} decisions before it ({'/'.join(kinds)}), "
              f"{len(same)} pick the unchanged arm's recipes"
              + (f"; first difference at decision {first} (operating day {b['days'][first]:.1f})" if first is not None else "")
              + f"; recommendation differs at {dif_rec} of {len(bc)} decisions on the same clock")
