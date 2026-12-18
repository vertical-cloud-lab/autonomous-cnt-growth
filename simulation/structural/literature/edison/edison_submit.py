"""Submit Run 4's Edison literature queries (structural FEA and modal analysis) and wait for them.

    EDISON_PLATFORM_API_KEY=... python edison_submit.py submit   # writes task_ids.json
    EDISON_PLATFORM_API_KEY=... python edison_submit.py wait     # one blocking loop, get_task + sleep(240)

The key is read from the environment and never printed. Results (answers, references, trajectories) go to
results/<n>.json next to this file.
"""
import json, os, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUERIES = [
    "What are the published generic vibration criteria (VC-A to VC-G and ISO office/workshop curves) for vibration-sensitive "
    "laboratory equipment, as one-third-octave RMS velocity limits, and which classes do optical microscopy at a few "
    "micrometers per pixel, analytical microbalances and nanoindentation require? Give the original sources (Ungar, Gordon, Amick).",
    "What rotational stiffness and moment capacity have been measured or computed for bolted corner and gusset bracket "
    "joints in extruded aluminum T-slot profile frames (30 mm or 40 mm profiles), and what modal damping ratios do "
    "aluminum-profile machine frames show in modal tests?",
    "What contact forces occur when a collaborative robot such as a Universal Robots UR10e collides with a fixed object or "
    "places a payload on a fixture, and what transient and quasi-static force limits does ISO/TS 15066 set?",
    "What ambient and footfall-induced floor vibration levels (one-third-octave RMS velocity, 1 to 100 Hz) are typical "
    "in university laboratory buildings on slab-on-grade and on elevated concrete floors?",
]


def client():
    from edison_client import EdisonClient
    key = os.environ.get("EDISON_PLATFORM_API_KEY", "")
    if not key:
        sys.exit("EDISON_PLATFORM_API_KEY is not set")
    return EdisonClient(api_key=key)


def submit():
    from edison_client import JobNames
    c = client()
    ids = []
    for q in QUERIES:
        t = c.create_task({"name": JobNames.LITERATURE, "query": q})
        ids.append({"query": q, "task_id": str(t)})
    (HERE / "task_ids.json").write_text(json.dumps(ids, indent=2))
    print(f"submitted {len(ids)} tasks")


def wait(max_s=2700):
    c = client()
    ids = json.loads((HERE / "task_ids.json").read_text())
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    t0 = time.time()
    pending = {i for i in range(len(ids))}
    while pending and time.time() - t0 < max_s:
        for i in sorted(pending):
            r = c.get_task(ids[i]["task_id"])
            st = str(getattr(r, "status", "")).lower()
            if any(s in st for s in ("success", "fail", "cancel", "error")):
                d = r.model_dump(mode="json") if hasattr(r, "model_dump") else dict(r)
                (out / f"{i + 1}.json").write_text(json.dumps(d, indent=2, default=str))
                pending.discard(i)
                print(f"task {i + 1}: {st}")
        if pending:
            time.sleep(240)
    print("pending:", sorted(pending))


if __name__ == "__main__":
    {"submit": submit, "wait": wait}[sys.argv[1]]()
