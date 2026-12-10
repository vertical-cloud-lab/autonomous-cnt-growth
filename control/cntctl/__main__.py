"""Command line: what a person or an agent runs over SSH on the instrument computer.

    python -m cntctl check RECIPE [--attended-by NAME]
    python -m cntctl run RECIPE --sim [--attended-by NAME] [--fault NAME@STATE+SECONDS] [--mfc-maker B]
    python -m cntctl campaign --sim --iterations 10 [--attended-by NAME]
    python -m cntctl validate RUN_DIR      python -m cntctl export RUN_DIR
    python -m cntctl faults [--csv]        python -m cntctl interlocks       python -m cntctl tools

Exit codes (byu-vcl's convention): 0 completed or valid, 1 ran and failed (or invalid record),
2 refused before anything moved, 3 runner error. Output is one screen of text, or JSON with --json.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import interlocks
from .dataio import export_csv, validate_run
from .envelope import Envelope
from .faults import table_csv
from .recipe import load_recipe

HERE = Path(__file__).resolve().parents[1]


def _parse_fault(spec: str) -> tuple[str, str, float]:
    name, _, where = spec.partition("@")
    state, _, sec = where.partition("+")
    return name, state or "GROW", float(sec or 0)


def _sim_supervisor(a, steering=None):
    from .devices.sim import make_sim_instrument
    from .supervisor import Supervisor
    inst = make_sim_instrument(seed=a.seed, mfc_maker=a.mfc_maker)
    if not a.no_reset:
        inst.world.person_presses_reset()      # the start-of-day reset by a person at the instrument
    env = Envelope(a.envelope)
    return Supervisor(inst, env, Path(a.runs), steering=steering, fault_plan=[_parse_fault(f) for f in a.fault])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="cntctl", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--envelope", default=str(HERE / "envelope.yaml"))
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("recipe")
    c.add_argument("--attended-by")
    for name in ("run", "campaign"):
        r = sub.add_parser(name)
        if name == "run":
            r.add_argument("recipe")
        else:
            r.add_argument("--iterations", type=int, default=10)
            r.add_argument("--base", default=str(HERE / "recipes" / "baseline-grow-and-indent.yaml"))
            r.add_argument("--campaign-id", default="cmp01")
        r.add_argument("--sim", action="store_true", help="run on the simulated instrument (the only mode so far)")
        r.add_argument("--attended-by")
        r.add_argument("--fault", action="append", default=[], help="NAME@STATE+SECONDS, e.g. gas_alarm@GROW+30")
        r.add_argument("--runs", default="runs")
        r.add_argument("--seed", type=int, default=0)
        r.add_argument("--mfc-maker", default="A", choices=["A", "B"])
        r.add_argument("--no-reset", action="store_true", help="do not simulate the person's start-of-day reset")
        r.add_argument("--no-steering", action="store_true")
    v = sub.add_parser("validate")
    v.add_argument("run_dir")
    e = sub.add_parser("export")
    e.add_argument("run_dir")
    f = sub.add_parser("faults")
    f.add_argument("--csv", action="store_true")
    sub.add_parser("interlocks")
    sub.add_parser("tools")
    a = ap.parse_args(argv)
    out = lambda obj, text: print(json.dumps(obj, indent=1, default=str) if a.json else text)

    if a.cmd == "check":
        viol = Envelope(a.envelope).check_recipe(load_recipe(a.recipe), attended_by=a.attended_by)
        out({"ok": not viol, "violations": [str(x) for x in viol]},
            "OK: inside the envelope" if not viol else "REFUSED:\n" + "\n".join(f"  {x}" for x in viol))
        return 0 if not viol else 2
    if a.cmd in ("run", "campaign"):
        if not a.sim:
            print("no hardware drivers yet: use --sim (control/README.md, status)", file=sys.stderr)
            return 3
        from .steering import NoSteering, TerminationWatcher
        sup = _sim_supervisor(a, steering=NoSteering() if a.no_steering else TerminationWatcher())
        if a.cmd == "run":
            res = sup.submit(load_recipe(a.recipe), attended_by=a.attended_by)
            out({"run_id": res.run_id, "exit_code": res.exit_code, "status": res.status, "final_state": res.final_state,
                 "fault": res.fault, "violations": [str(x) for x in res.violations], "results": res.results},
                f"{res.run_id}: {res.status} (exit {res.exit_code}), final state {res.final_state}\n"
                + (f"  fault: {res.fault}\n" if res.fault else "")
                + "".join(f"  {x}\n" for x in res.violations)
                + "".join(f"  {k} = {v}\n" for k, v in res.results.items())
                + f"  record: {res.run_dir}/documents.jsonl")
            return res.exit_code
        from .campaign import GPProposer, run_campaign
        space = {"furnace_C": (690.0, 820.0), "c2h4_sccm": (40.0, 280.0)}
        hist = run_campaign(sup, GPProposer(), a.base, a.iterations, a.campaign_id, space, attended_by=a.attended_by)
        lines = [f"{h['iteration']:>2} {h['params']} -> {h['measured']} : {h['verdict']}" for h in hist]
        out(hist, "\n".join(lines))
        return 0 if all(h["exit_code"] == 0 for h in hist) else 1
    if a.cmd == "validate":
        probs = validate_run(Path(a.run_dir))
        out({"ok": not probs, "problems": probs}, "valid" if not probs else "\n".join(probs))
        return 0 if not probs else 1
    if a.cmd == "export":
        p = export_csv(Path(a.run_dir))
        out({"datapackage": str(p)}, f"wrote {p}")
        return 0
    if a.cmd == "faults":
        print(table_csv(), end="")
        return 0
    if a.cmd == "interlocks":
        r = interlocks.check_exhaustive()
        sf = interlocks.check_single_faults()
        text = [f"{r.cases} input combinations"] + [f"  {v:>4} violations  {k}" for k, v in r.violations.items()]
        text += [f"  output {k}: can be on {on}, can be off {off}" for k, (on, off) in r.switches.items()]
        text += [f"  single fault {k}: {v}" for k, v in sf.items()]
        ok = r.ok and all(v == "safe-detected" for v in sf.values())
        out({"ok": ok, "violations": r.violations, "single_faults": sf}, "\n".join(text + ["OK" if ok else "FAIL"]))
        return 0 if ok else 1
    if a.cmd == "tools":
        from .tools import TOOLS
        print(json.dumps(TOOLS, indent=1))
        return 0
    return 3


if __name__ == "__main__":
    sys.exit(main())
