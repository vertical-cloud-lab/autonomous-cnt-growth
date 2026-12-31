#!/usr/bin/env python3
"""Recompute the twin-year table of twin/report/README.md ("The integrated twin's first year") from the committed
rows in twin/report/out/twin/rows/*.jsonl, without the repo's summary code. Also: the scorer's conditioning cap
(n_stripes against 3,000), the best recipe as "tested" (oracle-picked) against "recommended" (the scorer's pick),
percent of the median maximum against the median of each seed's own percent, and which seeds each arm holds."""
import json
from pathlib import Path

import numpy as np

REPO = __import__("pathlib").Path(str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir())))
D = REPO / "twin/report/out/twin/rows"
rows = {}
for p in sorted(D.glob("*.jsonl")):
    if p.name.endswith(".errors.jsonl"):
        continue
    for line in p.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            rows.setdefault(r["cfg"]["arm"], {})[r["cfg"]["seed"]] = r

print("arms and seeds:")
for a, S in rows.items():
    print(f"  {a:32s} n={len(S):2d} seeds {sorted(S)}")
    print("     commits", sorted({r['code']['commit'][:7] for r in S.values()}), "python",
          sorted({r['env']['python'] for r in S.values()}), "cpu", sorted({r['env']['cpu'] for r in S.values()}))


def at_year(r, yr=1.0):
    """Best tested (truth-judged) fraction by `yr`, from the row's own best_curve (days, fraction)."""
    v = None
    for d, f in r["best_curve"]:
        if d <= yr * 365.25 + 1e-9:
            v = f
    return v


print("\nper arm at year 1 (median over the arm's seeds):")
hdr = ("arm", "n", "tested", "stripes", "cap?", "err % all (q25-q75)", "cover", "best tested um", "% of med Hmax",
       "med of own %", "recommended % (scorer)", "rec q25-q75")
print(" | ".join(hdr))
allH = [r["H_max_um"] for S in rows.values() for r in S.values()]
for a, S in rows.items():
    if len(S) < 12:
        print(f"  {a}: only {len(S)} seeds (below the floor of 12)")
    rep = [r["reports"]["1y"] for _, r in sorted(S.items())]
    tested = np.array([x["forests_tested"] for x in rep])
    nstr = np.array([x.get("model_n_stripes", np.nan) for x in rep], float)
    rm = np.array([x.get("model_rmse_logH", np.nan) for x in rep], float)
    cov = np.array([x.get("model_cover90", np.nan) for x in rep], float)
    bt = np.array([at_year(r) for _, r in sorted(S.items())], float)
    btf = np.array([x.get("best_tested_frac", np.nan) for x in rep], float)
    assert np.allclose(bt, btf, atol=1e-6), (a, bt, btf)
    H = np.array([r["H_max_um"] for _, r in sorted(S.items())])
    rec = np.array([x.get("model_rec_frac", np.nan) for x in rep], float)
    e = 100 * (np.exp(rm) - 1)
    print(f"{a:30s} | {len(S)} | {np.median(tested):.0f} | {np.nanmedian(nstr):.0f} | "
          f"{int(np.sum(nstr > 3000))} of {len(S)} rows over 3,000 | "
          f"{100 * (np.exp(np.nanmedian(rm)) - 1):.0f} ({100 * (np.exp(np.nanquantile(rm, .25)) - 1):.0f}-"
          f"{100 * (np.exp(np.nanquantile(rm, .75)) - 1):.0f}) | {100 * np.nanmedian(cov):.0f} | "
          f"{np.median(bt * H):,.0f} | {100 * np.median(bt * H) / np.median(allH):.1f} | {100 * np.median(bt):.1f} | "
          f"{100 * np.nanmedian(rec):.1f} | {100 * np.nanquantile(rec, .25):.1f}-{100 * np.nanquantile(rec, .75):.1f}")

print("\nmedian of every row's own true maximum (the table's 10,784 um):", round(float(np.median(allH)), 1),
      "over", len(allH), "rows of", len(rows), "arms")

print("\nthe two headline arms seed by seed (seed, true max um, cell best tested %, cell recommended %, "
      "furnace best tested %, furnace recommended %):")
cell, furn = rows["proposed+sparse_hybrid"], rows["conventional+conventional"]
both = sorted(set(cell) & set(furn))
print("  seeds in the cell arm only:", sorted(set(cell) - set(furn)), "; in the furnace arm only:",
      sorted(set(furn) - set(cell)))
for s in sorted(set(cell) | set(furn)):
    c, f = cell.get(s), furn.get(s)
    g = lambda r, k: "   -  " if r is None else f"{100 * (r['reports']['1y'].get(k) or float('nan')):6.1f}"
    print(f"  s{s:2d} Hmax {((c or f)['H_max_um']):8.0f}  cell {g(c, 'best_tested_frac')} {g(c, 'model_rec_frac')}"
          f"   furnace {g(f, 'best_tested_frac')} {g(f, 'model_rec_frac')}")
d_bt = [100 * (cell[s]["reports"]["1y"]["best_tested_frac"] - furn[s]["reports"]["1y"]["best_tested_frac"]) for s in both]
d_rec = [100 * (cell[s]["reports"]["1y"]["model_rec_frac"] - furn[s]["reports"]["1y"]["model_rec_frac"]) for s in both]
print(f"  paired over the {len(both)} seeds both arms have: best tested, cell minus furnace: mean {np.mean(d_bt):+.1f}, "
      f"median {np.median(d_bt):+.1f}; recommended: mean {np.mean(d_rec):+.1f}, median {np.median(d_rec):+.1f}")
print("  medians on the common seeds only: cell best tested", round(100 * np.median(
    [cell[s]['reports']['1y']['best_tested_frac'] for s in both]), 1), "furnace", round(100 * np.median(
        [furn[s]['reports']['1y']['best_tested_frac'] for s in both]), 1))
