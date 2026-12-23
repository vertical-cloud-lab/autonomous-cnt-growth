"""Report each transc1 run's provenance state, open segments, post.json convergence; no paths printed."""
import json, sys
from pathlib import Path
c = Path(sys.argv[1])
rows = []
for meta in sorted(c.glob("*.meta")):
    prov = meta / "PROVENANCE.json"
    st = "no PROVENANCE.json"
    if prov.exists():
        try:
            st = json.loads(prov.read_text()).get("state", "?")
        except Exception as e:
            st = f"bad json {e}"
    segs = sorted((meta / ".prov").glob("segment-*.json")) if (meta / ".prov").exists() else []
    open_ = sum(1 for s in segs if "end_utc" not in json.loads(s.read_text()))
    post = meta / "post.json"
    conv = ""
    if post.exists():
        try:
            pj = json.loads(post.read_text())
            cp = pj.get("coupling", {})
            nc = cp.get("not_converged")
            conv = f"windows={cp.get('windows')} iters={cp.get('iterations')} max_it={cp.get('max_iterations')} not_conv={nc if not isinstance(nc, list) else len(nc)}"
            if isinstance(nc, list) and nc:
                conv += f" first={nc[:5]}"
        except Exception as e:
            conv = f"post bad {e}"
    else:
        conv = "no post.json"
    rows.append(f"{meta.name[:-5]:36s} state={st:10s} segs={len(segs)} open={open_} {conv}")
print("\n".join(rows))
other = [p.name for p in sorted(c.iterdir()) if p.is_dir() and not p.name.endswith(".meta") and not (c / (p.name + ".meta")).exists()]
print("dirs without .meta:", other)
for d in other:
    pj = c / d / "PROVENANCE.json"
    if pj.exists():
        print(" ", d, json.loads(pj.read_text()).get("state"))
