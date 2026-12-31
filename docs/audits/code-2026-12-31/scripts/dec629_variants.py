#!/usr/bin/env python3
"""DEC-629's twin check under each patch: the recommended recipe of both arms and the fix's lead, side by side.

DEC-629 compares `proposed+sparse_hybrid~s30sweeprp` (the stall fix) with `proposed+sparse_hybrid` (unchanged) on child
2's truth, seeds 0 and 2, one year, under the portable pin (`twin/report/out_stall/child2.json`: +8.4 and +7.2 points).
Each variant below is both arms rerun at c0fa957 with `twin/report/stall/rerun_twin.py`, with patches applied:

    O2 only      patches/policies-sparse-pending.patch                      out/o2_rows/{fix,base}_s{0,2}.json
    Q only       patches/engine-cold-refit-after-collapse.patch (seed 2)    out/q_rows/dec629_{fix,base}_s2.json
    Q and O2     both patches                                               out/qo2_rows/{fix,base}_s{0,2}.json

Q alone doesn't act at seed 0 in the first 450 runs (`out/twin_first_fit_patched_pin.txt`), so seed 0 wasn't rerun
with Q alone. The control (the fix arm at seed 0 without any patch) equals the published row field by field
(`out/o2_dec629.txt`).

    python dec629_variants.py > ../out/dec629_variants.txt
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE.parent / "out"
PUB = {e["seed"]: e for e in json.loads((ROOT / "twin/report/out_stall/child2.json").read_text())}
VARIANTS = (("O2 only", lambda arm, s: OUT / "o2_rows" / f"{arm}_s{s}.json", ["twin/policies.py"]),
            ("Q only", lambda arm, s: OUT / "q_rows" / f"dec629_{arm}_s{s}.json", ["simulation/campaign/engine.py"]),
            ("Q and O2", lambda arm, s: OUT / "qo2_rows" / f"{arm}_s{s}.json",
             ["simulation/campaign/engine.py", "twin/policies.py"]))


def row(path, dirty, tag, s):
    if not path.exists():
        return None
    d = json.loads(path.read_text())
    assert d["run_id"] == f"twin_proposed+sparse_hybrid{tag}_s{s}_1y", d["run_id"]
    assert d["env"]["pin"] == "portable" and d["code"]["commit"].startswith("c0fa957")
    assert sorted(d["code"]["dirty_files"]) == dirty, d["code"]
    r = d["reports"]["1y"]
    return dict(rec=r["model_rec_frac"], tested=d["best_curve"][-1][1], fix_log=[k[0] for k in d["rerun"]["fix_log"]])


print("Recommended recipe at day 365, share of the tallest (best recipe tested in brackets); lead = fix minus unchanged")
print(f"{'variant':<10} {'seed':>4}   {'fix arm':>16}   {'unchanged arm':>16}   {'lead, points':>12}   engine fixes (fix / unchanged)")
for s in (0, 2):
    e = PUB[s]
    print(f"{'published':<10} {s:>4}   {e['rec'][0]:.3f} ({e['tested'][0]:.3f})   {e['rec'][1]:.3f} ({e['tested'][1]:.3f})"
          f"   {100 * (e['rec'][0] - e['rec'][1]):+12.1f}")
    for name, path, dirty in VARIANTS:
        f = row(path("fix", s), dirty, "~s30sweeprp", s)
        b = row(path("base", s), dirty, "", s)
        if f is None or b is None:
            continue
        print(f"{name:<10} {s:>4}   {f['rec']:.3f} ({f['tested']:.3f})   {b['rec']:.3f} ({b['tested']:.3f})"
              f"   {100 * (f['rec'] - b['rec']):+12.1f}   {f['fix_log'] or '-'} / {b['fix_log'] or '-'}")
