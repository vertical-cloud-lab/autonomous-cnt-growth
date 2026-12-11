#!/usr/bin/env python3
"""The J1 checks (README.md, "Checks on what comes back") on one J1 set's runs; the gate before j1b, j1c and j2.

    python3 check_j1.py --campaign-dir ~/cnt_hpc/mlip/campaigns/prod1 --set j1a --out-dir .../check/j1a

j1check.sbatch runs it after j1a. It exits 0 only if the set passes, and orc_mlip.sh submits j1b, j1c and j2 with
afterok on that job, so a failed check means they never start. It writes check_<set>.json (every number) and
check_<set>.md (the table for the report). Standard library only.

Per run (a row of j1_runs.csv for the set):
  finished     PROVENANCE.json says finished; final.data and summary.json exist; no ERROR line in lmp.out or the logs
  atoms        final.data holds 55 + NADD atoms and the last thermo line has NADD carbon atoms (none lost)
  temperature  the mean thermo temperature after the first TSKIP ps is within TTOL (2 %) of the set point
  tf32         every segment ran with NVIDIA_TF32_OVERRIDE=0, as J0 was checked
  partition    (1100 and 1300 K, where the runner has DeepCNT-22 runs) at the first analysis frame with NC (20) or
               more carbon atoms: no carbon network of 5 or more, and at least the runner's fewest dissolved minus
               DISS_SPREAD (2). The runner's values come from ../md/out (Nose-Hoover runs at 1 to 4 C per ps); a
               slower feed gives carbon more time to dissolve, so only a lower bound is checked
  drift        the Fe center stays within DRIFT (2 A) of the deposition shell's center in every analysis frame; a
               run that leaves it is discarded (README), and the set fails if more than MAX_DISCARD (2) are
The set passes when every run passes finished, atoms, temperature, tf32 and partition, and no more than MAX_DISCARD
runs are discarded. --soft NAME[,NAME] reports a check without failing the set (for Sterling's override).
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CENTER = (20.0, 20.0, 20.0)
THERMO = re.compile(r"^\s*(\d+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)\s+"
                    r"([-+0-9.eE]+)\s*$")


def runner_reference(md_out: Path, nc: int) -> dict:
    """The runner's DeepCNT-22 partition at NC carbon atoms, Nose-Hoover runs at 1100 and 1300 K."""
    ref = {}
    for f in sorted(md_out.glob("csupply_deepcnt-22_T*_k*_s1[12]*.json")):
        r = json.loads(f.read_text())
        if r.get("thermostat") != "nhc":
            continue
        st = next((s for s in r["state"] if s.get("nC", 0) >= nc), None)
        if st:
            ref[f.stem] = {"T_K": r["T_K"], "k_per_ps": r["k_per_ps"], "dissolved": st["dissolved"],
                           "networked_ge5": st["networked_ge5"], "nC": st["nC"]}
    return ref


def thermo_rows(run: Path) -> dict[int, list[float]]:
    rows = {}
    for f in sorted(run.glob("log.lammps.*")):
        for line in open(f, errors="replace"):
            m = THERMO.match(line)
            if m:
                rows[int(m.group(1))] = [float(x) for x in m.groups()[1:]]
    return rows


def dump_frames(path: Path):
    """(step, Fe center) for each frame of a LAMMPS text dump (id type x y z)."""
    with open(path) as fh:
        while True:
            line = fh.readline()
            if not line:
                return
            if not line.startswith("ITEM: TIMESTEP"):
                continue
            step = int(fh.readline())
            fh.readline()
            n = int(fh.readline())
            for _ in range(4):
                fh.readline()
            sx = sy = sz = 0.0
            nfe = 0
            for _ in range(n):
                p = fh.readline().split()
                if p[1] == "1":
                    sx += float(p[2]); sy += float(p[3]); sz += float(p[4]); nfe += 1
            yield step, (sx / nfe, sy / nfe, sz / nfe)


def errors_in(run: Path) -> list[str]:
    out = []
    for f in [run / "lmp.out", *sorted(run.glob("log.lammps.*"))]:
        if f.exists():
            out += [f"{f.name}: {line.strip()[:160]}" for line in open(f, errors="replace")
                    if line.startswith("ERROR") or " ERROR:" in line]
    return out


def check_run(run: Path, row: dict, a, ref: dict) -> dict:
    T, k, nadd = float(row["T_K"]), float(row["k_per_ns"]), int(row["nadd"])
    res = {"run": run.name, "T_K": T, "k_per_ns": k, "seed": row["seed"], "checks": {}, "notes": []}
    c = res["checks"]
    prov = {}
    if (run / "PROVENANCE.json").exists():
        prov = json.loads((run / "PROVENANCE.json").read_text())
    errs = errors_in(run) if run.exists() else ["run directory missing"]
    done = (prov.get("state") == "finished" and (run / "final.data").exists() and (run / "summary.json").exists()
            and not errs)
    c["finished"] = {"pass": done, "state": prov.get("state"), "errors": errs[:5]}
    # atoms
    natoms = None
    if (run / "final.data").exists():
        for line in open(run / "final.data"):
            if line.strip().endswith("atoms"):
                natoms = int(line.split()[0])
                break
    rows = thermo_rows(run) if run.exists() else {}
    last_nc = int(rows[max(rows)][4]) if rows else None
    c["atoms"] = {"pass": natoms == 55 + nadd and last_nc == nadd, "final_data_atoms": natoms,
                  "expected": 55 + nadd, "last_thermo_nC": last_nc}
    # temperature after the first TSKIP ps (2 fs steps)
    skip = int(a.tskip_ps * 500)
    temps = [v[1] for s, v in sorted(rows.items()) if s >= skip]
    tmean = sum(temps) / len(temps) if temps else float("nan")
    c["temperature"] = {"pass": bool(temps) and abs(tmean / T - 1) <= a.ttol, "mean_K": round(tmean, 1),
                        "set_K": T, "samples": len(temps), "tolerance": a.ttol}
    # TF32 off in every segment
    segs = prov.get("segments", [])
    tf32 = [s.get("settings", {}).get("NVIDIA_TF32_OVERRIDE") for s in segs]
    c["tf32"] = {"pass": bool(segs) and all(v == "0" for v in tf32), "NVIDIA_TF32_OVERRIDE": tf32}
    # partition at NC carbon atoms
    part = {"pass": True, "applies": False}
    refs = [v for v in ref.values() if abs(v["T_K"] - T) < 1]
    if refs and (run / "summary.json").exists():
        frames = json.loads((run / "summary.json").read_text())["frames"]
        st = next((f for f in frames if f.get("nC", 0) >= a.nc), None)
        net_max = max(v["networked_ge5"] for v in refs)
        diss_min = min(v["dissolved"] for v in refs) - a.diss_spread
        part = {"applies": True, "at_nC": st.get("nC") if st else None,
                "dissolved": st.get("dissolved") if st else None,
                "networked_ge5": st.get("networked_ge5") if st else None,
                "runner_dissolved": sorted(v["dissolved"] for v in refs),
                "runner_networked_ge5": sorted(v["networked_ge5"] for v in refs),
                "need": f"networked <= {net_max}, dissolved >= {diss_min}"}
        part["pass"] = bool(st) and st["networked_ge5"] <= net_max and st["dissolved"] >= diss_min
    elif refs:
        part = {"pass": False, "applies": True, "note": "no summary.json"}
    c["partition"] = part
    # drift of the Fe center from the deposition shell's center
    dmax = None
    if (run / "traj.lammpstrj").exists():
        dmax = 0.0
        for _, com in dump_frames(run / "traj.lammpstrj"):
            dmax = max(dmax, math.dist(com, CENTER))
    res["drift_A"] = round(dmax, 3) if dmax is not None else None
    res["discarded"] = dmax is None or dmax > a.drift
    hard = [n for n in ("finished", "atoms", "temperature", "tf32", "partition") if n not in a.soft]
    res["pass"] = all(c[n]["pass"] for n in hard)
    res["failed"] = [n for n in ("finished", "atoms", "temperature", "tf32", "partition") if not c[n]["pass"]]
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--campaign-dir", required=True)
    ap.add_argument("--set", default="j1a")
    ap.add_argument("--runs", default=str(HERE / "j1_runs.csv"))
    ap.add_argument("--runner-md-out", default=str(HERE.parent / "md" / "out"))
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--nc", type=int, default=20)
    ap.add_argument("--ttol", type=float, default=0.02)
    ap.add_argument("--tskip-ps", type=float, default=10.0)
    ap.add_argument("--drift", type=float, default=2.0)
    ap.add_argument("--max-discard", type=int, default=2)
    ap.add_argument("--diss-spread", type=int, default=2)
    ap.add_argument("--soft", default="", help="checks reported but not failing the set, comma-separated")
    a = ap.parse_args()
    a.soft = {s for s in a.soft.split(",") if s}
    with open(a.runs) as f:
        rows = [r for r in csv.DictReader(f) if r["set"] == a.set]
    ref = runner_reference(Path(a.runner_md_out), a.nc)
    cdir = Path(a.campaign_dir).expanduser()
    runs = [check_run(cdir / "j1" / f"T{r['T_K']}_k{r['k_per_ns']}_s{r['seed']}", r, a, ref) for r in rows]
    discarded = [r["run"] for r in runs if r["discarded"]]
    ok = bool(runs) and all(r["pass"] for r in runs) and len(discarded) <= a.max_discard
    why = [f"{r['run']}: {', '.join(r['failed'])}" for r in runs if not r["pass"]]
    if len(discarded) > a.max_discard:
        why.append(f"{len(discarded)} runs discarded for drift above {a.drift} A: {', '.join(discarded)}")
    if not runs:
        why.append(f"no rows for {a.set} in {Path(a.runs).name}")
    out = {"set": a.set, "pass": ok, "why": why, "settings": {k: (sorted(v) if isinstance(v, set) else v)
                                                               for k, v in vars(a).items()},
           "runner_reference": ref, "discarded": discarded, "runs": runs}
    out["settings"].pop("campaign_dir", None)
    out["settings"].pop("out_dir", None)
    out["settings"]["runs"] = Path(a.runs).name
    out["settings"]["runner_md_out"] = "simulation/mlip/md/out"
    od = Path(a.out_dir).expanduser()
    od.mkdir(parents=True, exist_ok=True)
    (od / f"check_{a.set}.json").write_text(json.dumps(out, indent=1))
    lines = [f"# J1 check of {a.set}: {'PASS' if ok else 'FAIL'}", ""]
    if why:
        lines += ["Why it failed:", ""] + [f"- {w}" for w in why] + [""]
    lines += ["| run | finished | atoms | mean T (K) | TF32 off | dissolved / networks at %d C (runner) | Fe center drift (A) |"
              % a.nc, "|---|---|---|---|---|---|---|"]
    for r in runs:
        c = r["checks"]
        p = c["partition"]
        ptxt = (f"{p.get('dissolved')} / {p.get('networked_ge5')} ({min(p['runner_dissolved'])} to "
                f"{max(p['runner_dissolved'])} / {max(p['runner_networked_ge5'])})" if p.get("runner_dissolved")
                else "not compared")
        mark = lambda n: "yes" if c[n]["pass"] else "**no**"  # noqa: E731
        lines.append(f"| {r['run']} | {mark('finished')} | {mark('atoms')} ({c['atoms']['final_data_atoms']}) | "
                     f"{c['temperature']['mean_K']} | {mark('tf32')} | {ptxt}{'' if p['pass'] else ' **fail**'} | "
                     f"{r['drift_A']}{' (discarded)' if r['discarded'] else ''} |")
    (od / f"check_{a.set}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
