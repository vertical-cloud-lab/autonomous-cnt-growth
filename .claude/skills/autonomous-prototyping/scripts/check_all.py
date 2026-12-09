#!/usr/bin/env python3
"""Run every self-check that applies to the repo's current state, and summarize.

Finds what exists and runs the matching check:

  requirements/requirements.yaml  -> requirements-and-risks  trace_check.py (with the BOM if present)
  bom/bom.csv                     -> bom-and-sourcing        bom_check.py
  design/<subsystem>/cad/model.py -> the model's own checks (interference, clearance, line of sight)
  build/<subsystem>/steps.json    -> assembly-instructions   check_assembly.py (replayed on the model)
  **/MANIFEST.json                -> provenance              manifest.py check
  proposal/, requirements/        -> proposal-consistency-check  check_memo_quotes.py (memo quotes, overreach)

CAD checks need the CadQuery environment (cad-and-visualization skill); without it they are
reported as skipped, never as passed. Outputs of the model checks go to a temporary folder, so
committed outputs and their manifests are not touched.

    python .claude/skills/autonomous-prototyping/scripts/check_all.py [--root .] [--cad-python PATH]

Exits 1 if any check fails.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]


def run(label: str, cmd: list[str], cwd: Path, results: list, tail: int) -> None:
    t0 = time.time()
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    status = "pass" if r.returncode == 0 else "FAIL"
    results.append((label, status, time.time() - t0))
    out = (r.stdout + r.stderr).strip().splitlines()
    shown = [ln for ln in out if ln.startswith(("FAIL", "ERROR"))] or out[-tail:]
    print(f"\n== {label}: {status} ({time.time() - t0:.1f} s)")
    for ln in shown[:40]:
        print(f"   {ln}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--cad-python", type=Path, default=Path("/tmp/cadvenv/bin/python"),
                    help="Python with CadQuery (Python 3.12 venv, cad-and-visualization skill)")
    ap.add_argument("--tail", type=int, default=6, help="lines of output shown for a passing check")
    a = ap.parse_args()
    root = a.root.resolve()
    py = sys.executable
    cad = str(a.cad_python) if a.cad_python.exists() else None
    results: list[tuple[str, str, float]] = []
    bom = root / "bom" / "bom.csv"

    if (root / "requirements" / "requirements.yaml").exists():
        cmd = [py, str(SKILLS / "requirements-and-risks/scripts/trace_check.py"), "--dir", "requirements",
               "--md", "requirements/trace.md"]
        run("trace: questions -> requirements -> risks -> BOM",
            cmd + (["--bom", "bom/bom.csv"] if bom.exists() else []), root, results, a.tail)
    if bom.exists():
        run("BOM", [py, str(SKILLS / "bom-and-sourcing/scripts/bom_check.py"), "bom/bom.csv",
                    "--md", "bom/summary.md"], root, results, a.tail)

    with tempfile.TemporaryDirectory() as tmp:
        for model in sorted(root.glob("design/*/cad/model.py")):
            sub = model.parents[1].name
            if cad:
                run(f"CAD checks: {sub}", [cad, str(model.relative_to(root)), "--out", f"{tmp}/{sub}"],
                    root, results, a.tail)
            else:
                results.append((f"CAD checks: {sub}", "skipped (no CadQuery environment)", 0.0))
    for steps in sorted(root.glob("build/*/steps.json")):
        sub = steps.parent.name
        model = root / "design" / sub / "cad" / "model.py"
        cmd = [cad or py, str(SKILLS / "assembly-instructions/scripts/check_assembly.py"),
               str(steps.relative_to(root))] + (["--bom", "bom/bom.csv"] if bom.exists() else [])
        if model.exists() and cad:
            cmd += ["--model", str(model.relative_to(root))]
        label = f"assembly: {sub}" + ("" if model.exists() and cad else " (structure and BOM only)")
        run(label, cmd, root, results, a.tail)
    for manifest in sorted(root.glob("**/MANIFEST.json")):
        if ".git" in manifest.parts:
            continue
        folder = manifest.parent.relative_to(root)
        run(f"manifest: {folder}", [py, str(SKILLS / "provenance/scripts/manifest.py"), "check", str(folder)],
            root, results, a.tail)

    memo = root / "reference/policy/2026-07-21-m-26-16-fy2028-rd-priorities.txt"
    if memo.exists() and any((root / d).is_dir() for d in ("proposal", "requirements")):
        run("memo quotes (M-26-16) and overreach",
            [py, str(SKILLS / "proposal-consistency-check/scripts/check_memo_quotes.py")], root, results, a.tail)

    print("\n| Check | Result | Seconds |\n|---|---|---|")
    for label, status, secs in results:
        print(f"| {label} | {status} | {secs:.1f} |")
    if not results:
        print("| (nothing to check yet: no requirements/, bom/, design/ or build/) | | |")
    return 1 if any(s == "FAIL" for _, s, _ in results) else 0


if __name__ == "__main__":
    sys.exit(main())
