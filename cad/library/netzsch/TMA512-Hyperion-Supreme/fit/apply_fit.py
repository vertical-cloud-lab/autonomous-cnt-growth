"""Write fit/fit_result.json's fitted values into geom.P's defaults (rounded to 0.1 mm or 0.1 deg).

    python fit/apply_fit.py            # rewrites geom.py in place; build.py then draws the fitted model
Only dimensions the views constrain (sd below half the prior sd) are written; prior-dominated ones keep
their hand-set defaults, which part.yaml marks as estimates."""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
res = json.loads((HERE / "fit_result.json").read_text())
src = (HERE.parent / "geom.py").read_text()
changed = []
for name, t in res["params"].items():
    if not t["constrained"] or name in ("W", "D"):
        continue
    v = round(t["value"], 1)
    if name in ("seam_z0", "seam_z1"):
        continue
    pat = re.compile(rf"^(    {name}: float = )([-0-9.]+)", re.M)
    if pat.search(src):
        src = pat.sub(lambda m: f"{m.group(1)}{v}", src, count=1)
        changed.append((name, v))
s0, s1 = res["params"].get("seam_z0"), res["params"].get("seam_z1")
if s0 and s1:
    src = re.sub(r"seam_z: tuple = \([^)]*\)", f"seam_z: tuple = ({round(s0['value'],1)}, {round(s1['value'],1)})", src)
(HERE.parent / "geom.py").write_text(src)
print("updated", len(changed), "defaults:", ", ".join(f"{n}={v}" for n, v in changed))
