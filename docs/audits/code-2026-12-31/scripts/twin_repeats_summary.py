"""Summarize twin_repeats.py outputs: per seed, how many EI picks were within 0.01 (unit cube, largest coordinate) of a
request still open, how far consecutive EI picks are apart, and how many initial-design requests went out.

    python twin_repeats_summary.py <out_s0.json> [<out_s1.json> ...]
"""
import json, sys
import numpy as np
for f in sys.argv[1:]:
    d = json.load(open(f)); L = d["log"]; s = d["summary"]
    ei = [e for e in L if e["why"].startswith("campaign engine ei")]
    q = [e for e in L if e["why"].startswith("campaign engine qnipv")]
    sw = [e for e in L if e["why"].startswith("one factor")]
    ini = [e for e in L if e["why"].startswith("common initial")]
    def near(es):
        v = [e["d_open"] for e in es if e["d_open"] is not None]
        return f"{sum(x < 0.01 for x in v)} of {len(v)} (median {np.median(v):.3f})" if v else "none"
    U = np.array([e["u"] for e in ei]) if ei else np.empty((0, 10))
    dc = np.linalg.norm(np.diff(U, axis=0), axis=1) if len(U) > 1 else np.array([np.nan])
    t_ini = [e["t"] / 24 for e in ini]
    print(f"seed {s['seed']}: {s['n_requests']} requests over {s['years']} years ({s['policy']})")
    print(f"  EI picks within 0.01 of an open request: {near(ei)}; consecutive EI picks apart (Euclidean) median {np.nanmedian(dc):.3f}")
    print(f"  qNIPV picks within 0.01: {near(q)}; sweep rows within 0.01: {near(sw)}")
    print(f"  initial-design requests: {len(ini)}" + (f" over days {min(t_ini):.1f} to {max(t_ini):.1f}, {len(set(tuple(np.round(e['u'], 6)) for e in ini))} distinct recipes" if ini else ""))
