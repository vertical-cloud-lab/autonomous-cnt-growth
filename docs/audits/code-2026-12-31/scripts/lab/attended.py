"""'attended' (runs only while people are there): allowed() checks a fixed 65.3 x 1.095 min (facility.py:742) rather than
the run's own cycle, so long recipes can run past 5 pm."""
import sys
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[5])   # the repo root
sys.path.insert(0, ROOT)
from twin.campaign import run_one
s, f = run_one("attended", "random", seed=0, years=1, record_events=True)
runs = [e for e in f.events if e["what"] == "run"]
late = []
for e in runs:
    d = int(e["t0_h"] // 24)
    end_staffed = d * 24 + f.cal.end_h
    if e["t1_h"] > end_staffed + 1e-6:
        late.append(e["t1_h"] - end_staffed)
print(f"attended, seed 0, 1 y: {len(runs)} runs; {len(late)} ({100 * len(late) / len(runs):.0f} %) end after 5 pm, "
      f"by {sum(late) / max(len(late), 1) * 60:.0f} min on average (max {max(late) * 60 if late else 0:.0f} min)")
