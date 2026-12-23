"""Close the provenance records of transc1's coupled runs that Slurm ended at their time limit (state TIMEOUT), so
run 11's pack.py archives them as failed runs (exit 124) with their partial outputs.

Issue 84, ORC session 51214969545 (2026-12-23), following orc-session-2026-12-18.md ("What a later fetch session
needs", item 1). Each open segment gets the Slurm task's own end time (sacct), not the time of closing, plus how far
the coupled run got: coupling windows finished (the solid's preCICE iteration log, or for the explicit run the gas's
last written time) against those planned (orc_spec.json), and the newest file time in the case folder.

    python close_timeouts.py TOOLS_DIR CAMPAIGN_DIR [--apply] NAME...
Without --apply it only prints what it would write.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

args = [a for a in sys.argv[1:] if a != "--apply"]
apply = "--apply" in sys.argv
tools, camp, names = Path(args[0]), Path(args[1]), args[2:]
sys.path.insert(0, str(tools))
import provenance as P  # noqa: E402


def newest(d: Path) -> float:
    return max((p.stat().st_mtime for p in d.rglob("*") if p.is_file() and not p.is_symlink()), default=0.0)


def last_gas_time(case: Path) -> float | None:
    ts = []
    for p in (case / "fluid").glob("processor0/*"):
        try:
            ts.append(float(p.name))
        except ValueError:
            pass
    return max(ts) if ts else None


for name in names:
    meta, case = camp / f"{name}.meta", camp / name
    segs = sorted((meta / ".prov").glob("segment-*.json"))
    open_ = [s for s in segs if "end_utc" not in json.loads(s.read_text())]
    if len(open_) != 1:
        print(f"{name}: {len(open_)} open segments; skipped")
        continue
    f = open_[0]
    seg = json.loads(f.read_text())
    raw = seg["slurm"]["job_id"]
    r = subprocess.run(["sacct", "-j", raw, "-n", "-P", "-X", "-o", "State,End,Elapsed,Timelimit"],
                       capture_output=True, text=True, env={**os.environ, "SLURM_TIME_FORMAT": "%s"})
    state, end, elapsed, limit = r.stdout.strip().split("\n")[0].split("|")
    if not state.startswith("TIMEOUT"):
        print(f"{name}: Slurm state {state}, not TIMEOUT; skipped")
        continue
    end = int(end)
    spec = json.loads((meta / "orc_spec.json").read_text())
    s = spec.get("spec", spec)
    if isinstance(s, str):
        try:
            s = json.loads(s)
        except json.JSONDecodeError:
            s = {}
    window = float(s.get("window") or spec.get("window") or 0)
    t_end = float(s.get("t_end") or spec.get("t_end") or 0)
    planned = round(t_end / window) if window else None
    it_log = case / "solid" / "precice-Solid-iterations.log"
    if it_log.exists():
        rows = [ln.split() for ln in it_log.read_text().splitlines()[1:] if ln.strip()]
        done = len(rows)
        unconv = sum(1 for x in rows if len(x) >= 4 and x[3] == "0")
        how = f"{done} of {planned} coupling windows finished (solid's preCICE iteration log), {unconv} of them not converged"
    else:
        t = last_gas_time(case)
        done, unconv = None, None
        how = f"explicit coupling, no iteration log; the gas's last written time {t} s of {t_end} s"
    last = newest(case)
    note = (f"Closed by issue 84's ORC session 51214969545 on 2026-12-23: Slurm ended the task at its time limit "
            f"({limit}, state {state}, end {P.utc(end)}) before the job script's post step and `prov end`. "
            f"{how}; the newest file in the case folder is from {P.utc(last)}"
            + (f", so the run stalled {(end - last) / 3600:.1f} h before the limit" if end - last > 1800
               else ", so it was still running when the limit came") +
            ". Outputs are partial: no post.json, and the fluid's "
            f"processor* folders were not removed. Inputs were hashed when the record was closed.")
    seg.update(end_utc=P.utc(end), elapsed_s=round(end - seg.get("start_epoch", end), 1), exit_code=124,
               state="failed", note=note,
               timeout={"slurm_state": state, "time_limit": limit, "windows_done": done, "windows_planned": planned,
                        "windows_not_converged": unconv, "last_file_utc": P.utc(last)})
    print(f"{name}: {how}; stalled from {P.utc(last)}, ended {P.utc(end)}")
    if apply:
        f.write_text(json.dumps(seg, indent=1))
        rec = P.write_record(meta)
        print(f"  closed: state {rec.get('state')}, {len(rec.get('outputs', []))} outputs, "
              f"{len(rec.get('inputs', []))} inputs")
