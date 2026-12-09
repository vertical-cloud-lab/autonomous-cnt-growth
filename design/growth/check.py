#!/usr/bin/env python3
"""Run every check on design/growth/ (the repo-wide check_all.py looks for bom/bom.csv and
build/*/steps.json, so it misses this folder's paths until the integration step merges them).

    python design/growth/check.py            # needs CadQuery (Python 3.12) for the model and the replay
    python design/growth/check.py --quick    # BOM and trace only, standard library

Exits 1 if any check fails.
"""
import subprocess, sys
from pathlib import Path

G = Path(__file__).resolve().parent
ROOT = G.parents[1]
SK = ROOT / ".claude" / "skills"
PY = sys.executable
CHECKS = [
    ("BOM", [PY, SK / "bom-and-sourcing/scripts/bom_check.py", G / "bom.csv", "--md", G / "bom-summary.md",
             "--model-parts", G / "cad/out/parts.txt"], False),
    ("trace", [PY, SK / "requirements-and-risks/scripts/trace_check.py", "--dir", G / "requirements",
               "--bom", G / "bom.csv", "--md", G / "requirements/trace.md"], False),
    ("CAD model checks", [PY, G / "cad/model.py", "--out", G / "cad/out"], True),
    ("assembly replay", [PY, SK / "assembly-instructions/scripts/check_assembly.py", G / "build/steps.json",
                         "--bom", G / "bom.csv", "--model", G / "cad/model.py"], True),
]


def main() -> int:
    quick = "--quick" in sys.argv
    failed = []
    for name, cmd, heavy in CHECKS:
        if heavy and quick:
            print(f"skip  {name} (--quick)")
            continue
        r = subprocess.run([str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True)
        last = (r.stdout.strip().splitlines() or [""])[-1]
        print(f"{'pass' if r.returncode == 0 else 'FAIL'}  {name}: {last}")
        if r.returncode:
            failed.append(name)
            print(r.stdout[-2000:], r.stderr[-2000:], sep="\n")
    print("all checks pass" if not failed else f"failed: {', '.join(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
