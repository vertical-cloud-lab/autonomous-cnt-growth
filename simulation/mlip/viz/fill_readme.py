#!/usr/bin/env python3
"""Put the generated tables into ../README.md between their markers, so the README always shows what
results/ holds:  <!-- table:start --> ... <!-- table:end -->        results/benchmark_table_short.md
                 <!-- md-table:start --> ... <!-- md-table:end -->  results/csupply_grid.md

    python3 fill_readme.py      (after ../bench/compare.py and figures.py)
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
README = HERE.parent / "README.md"
RES = HERE.parent / "results"
PARTS = {"table": RES / "benchmark_table_short.md", "md-table": RES / "csupply_grid.md"}

s = README.read_text()
for tag, path in PARTS.items():
    if not path.exists():
        continue
    pat = re.compile(rf"(<!-- {tag}:start -->\n).*?(<!-- {tag}:end -->)", re.S)
    if not pat.search(s):
        print(f"no {tag} markers in README.md")
        continue
    s = pat.sub(lambda m: m.group(1) + path.read_text().rstrip() + "\n" + m.group(2), s)
    print(f"filled {tag} from {path.name}")
README.write_text(s)
