"""Each published stall row's recorded `stall` options and `tag` against run_fix.VARIANTS at c0fa957, and what each
row records about the code, CPU and replay that made it."""
import json, re, sys, collections
from pathlib import Path
REPO = next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir())
sys.path.insert(0, str(REPO / "twin/report/stall")); sys.path.insert(0, str(REPO / "twin/report"))
import importlib.util
spec = importlib.util.spec_from_file_location("run_fix", REPO / "twin/report/stall/run_fix.py")
RF = importlib.util.module_from_spec(spec); spec.loader.exec_module(RF)
keys = collections.Counter()
for d in ("screen", "confirm", "basecheck", "screen_tr_off"):
    for p in sorted((REPO / "twin/report/out_stall/rows" / d).glob("*_y*_s*.json")):
        m = re.match(r"(.+)_y([0-9.]+)_s(\d+)\.json$", p.name)
        r = json.loads(p.read_text())
        name = m.group(1)
        want = RF.VARIANTS.get(name, {} if name in RF.SCRATCH else None)
        if name in RF.SCRATCH_FIX:
            want = RF.VARIANTS[RF.SCRATCH_FIX[name][1]]
        rep = r.get("replay")
        flag = "" if r.get("stall") == want else f"  STALL DIFFERS: row {r.get('stall')} vs VARIANTS {want}"
        print(f"{d}/{p.name}: tag={r.get('tag')} replay={None if rep is None else (rep['dir'], rep['until_k'])}"
              f" fixlog={'cholesky_fix_log' in r}{flag}")
        keys.update(k for k in ("code", "commit", "code_tree", "env", "cpu", "made_utc", "versions") if k in r)
print("provenance keys present (count of rows):", dict(keys))
