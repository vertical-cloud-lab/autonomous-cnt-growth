"""A twin row stopped and resumed vs the same row uninterrupted, on an arm test_checkpoint.py does not cover:
proposed+ucb-w24 (tier 1 of the chained twin-fix-chain plan on ORC), seed 0, to day DAYS. Each run is a fresh
interpreter under the portable pin, as test_checkpoint.py runs them; checkpoints go to /tmp.
usage: python resume_ucb.py ARM SEED DAYS STOP1,STOP2,...   (stops are call counts)"""
import json, os, subprocess, sys, time, shutil
from pathlib import Path
REPO = str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir()))
sys.path.insert(0, REPO)
from twin import repro as R
CODE = """
import json, sys
from twin import bench as B, checkpoint as CK, repro as R
c = B.cfg("twin", sys.argv[1], int(sys.argv[2]), float(sys.argv[3]) / 365.25)
try:
    r = json.loads(json.dumps(B.simulate(c)))
except CK.Stop as e:
    print(json.dumps(dict(suspended=e.info))); sys.exit(3)
t = r["timing"]
print(json.dumps(dict(row_sha256=R.row_hash(r), n_fits=t["n_fits"], cpu_s=t["cpu_s"], checkpoints=t.get("checkpoints"),
                      reports=r.get("reports"), seeds_sha=__import__("hashlib").sha256(json.dumps(r["seeds"], sort_keys=True).encode()).hexdigest()[:16],
                      result_sha=__import__("hashlib").sha256(json.dumps(r["result"], sort_keys=True).encode()).hexdigest()[:16])))
"""
arm, seed, days = sys.argv[1], sys.argv[2], sys.argv[3]
stops = [int(x) for x in sys.argv[4].split(",") if x]
here = Path(__file__).resolve().parent
ck = here / f"ckpt_{arm.replace('+', '_')}_{seed}_{days}"
shutil.rmtree(ck, ignore_errors=True)

def run(**extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MKL_", "OPENBLAS_", "NPY_", "OMP_", "TWIN_"))}
    env.update(R.pin_env("portable"), PYTHONPATH=REPO, GIT_OPTIONAL_LOCKS="0", PYTHONWARNINGS="ignore")
    env.update({k: str(v) for k, v in extra.items()})
    t = time.time()
    p = subprocess.run([sys.executable, "-c", CODE, arm, seed, days], capture_output=True, text=True, env=env, cwd=REPO, timeout=290)
    lines = [l for l in p.stdout.splitlines() if l.startswith("{")]
    out = json.loads(lines[-1]) if lines else dict(stderr=p.stderr[-1500:])
    return p.returncode, out, round(time.time() - t, 1)

mode = os.environ.get("MODE", "chain")
if mode == "plain":
    rc, out, s = run()
    print("plain", rc, s, "s", json.dumps({k: out.get(k) for k in ("row_sha256", "n_fits", "seeds_sha", "result_sha")}))
    sys.exit(0)
for n in stops:
    rc, out, s = run(TWIN_CKPT_DIR=ck, TWIN_CKPT_STOP_AFTER_CALLS=n)
    print("stop", n, rc, s, "s", json.dumps(out.get("suspended", out))[:300], flush=True)
rc, out, s = run(TWIN_CKPT_DIR=ck)
ch = out.get("checkpoints") or {}
print("resumed", rc, s, "s", json.dumps({k: out.get(k) for k in ("row_sha256", "n_fits", "seeds_sha", "result_sha")}),
      "segments", ch.get("n_segments"), "calls", ch.get("n_calls"), flush=True)
if "stderr" in out: print(out["stderr"])
