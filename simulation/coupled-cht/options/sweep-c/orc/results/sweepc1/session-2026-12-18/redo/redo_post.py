"""Session 84-49981721876: redo run3d.py's post step (c_post's summary and the CalculiX window stress) for one case
whose window stress failed while the group scratch was at its file limit (04:18-04:25 UTC). The case's solve record
(timing, sweep_case) is kept; the new summary says it was redone and what the first error was.
    SW=<.../options/sweep-c> CHT_RUNS=<campaign> python redo_post.py NAME"""
import json
import os
import sys
import time

sys.path.insert(0, os.environ["SW"])
import run3d as R  # noqa: E402

name = sys.argv[1]
f = R.OUT3 / f"{name}.json"
old = json.loads(f.read_text())
s = R.post(name)
for k in ("timing", "sweep_case"):
    if k in old:
        s[k] = old[k]
prev = old.get("post_redone") or {}   # an earlier redo attempt (job 16505460 ran without the ccx wrapper)
s["post_redone"] = dict(utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                        why="the window-stress step failed while the group scratch was at its file limit (04:18-04:25 UTC)",
                        first_error=prev.get("first_error") if prev else (old.get("window_stress") or {}).get("error"),
                        coupon_center_C_before=prev.get("coupon_center_C_before", old["coupon_top"]["center_C"]),
                        coupon_range_K_before=prev.get("coupon_range_K_before", old["coupon_top"]["range_K"]),
                        attempt=prev.get("attempt", 1) + 1 if prev else 1,
                        earlier_attempts=prev.get("earlier_attempts", []) + ([dict(utc=prev.get("utc"), error=(old.get("window_stress") or {}).get("error"))] if prev else []))
f.write_text(json.dumps(s, indent=1) + "\n")
ws = s.get("window_stress") or {}
print(json.dumps(dict(name=name, center_before=old["coupon_top"]["center_C"], center_after=s["coupon_top"]["center_C"],
                      range_before=old["coupon_top"]["range_K"], range_after=s["coupon_top"]["range_K"],
                      window_flat_MPa=(ws.get("window_flat") or {}).get("max_principal_MPa"), error=ws.get("error"))))
sys.exit(0 if "error" not in ws else 3)
