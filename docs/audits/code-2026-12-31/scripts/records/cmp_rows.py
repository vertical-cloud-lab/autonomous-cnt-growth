"""Compare two stand-in rows field by field (the decision-dependent fields)."""
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3])
for k in ("ready_day", "n_runs", "n_decisions", "hits", "by_year", "search_picks"):
    print(f"{k:14s}", a.get(k), "|", b.get(k), "SAME" if a.get(k) == b.get(k) else "DIFF")
ca, cb = a["best_curve"], b["best_curve"]
same = sum(x == y for x, y in zip(ca, cb))
print(f"best_curve: {len(ca)} vs {len(cb)} points, {same} identical; first diff:",
      next(((i, x, y) for i, (x, y) in enumerate(zip(ca, cb)) if x != y), None))
qa, qb = a.get("quality") or [], b.get("quality") or []
print("quality identical:", qa == qb, [(q.get("day"), q.get("rel_err_pct")) for q in qa][:3], "|",
      [(q.get("day"), q.get("rel_err_pct")) for q in qb][:3])
print("op days at horizon:", round(a["horizon_days"] - a["ready_day"], 1))
