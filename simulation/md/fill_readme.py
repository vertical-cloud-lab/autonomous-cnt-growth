#!/usr/bin/env python3
"""Copy the generated tables into README.md between their markers (run 8): the force-field screen,
the Zou 2012 test cases and H sites, and the reproduction check from bench/out/validation_table.md,
and the runner MD tables from runner/out/report_tables.md. Rerun after validation_table.py or
report_tables.py.

    python fill_readme.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def put(s, name, body):
    pat = re.compile(rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)", re.S)
    assert pat.search(s), name
    return pat.sub(lambda m: m[1] + body.strip() + "\n" + m[2], s)


def main():
    v = (HERE / "bench" / "out" / "validation_table.md").read_text()
    blocks = v.split("\n\n")
    screen = blocks[0]
    i_repro = next(i for i, b in enumerate(blocks) if b.startswith("Reproduction check"))
    i_zou = next(i for i, b in enumerate(blocks) if b.startswith("Zou et al. 2012 test cases"))
    repro = "\n\n".join(blocks[i_repro:i_zou])
    zou = "\n\n".join(blocks[i_zou + 1:])  # the intro sentence is already in the README
    s = (HERE / "README.md").read_text()
    s = put(s, "screen", screen)
    s = put(s, "zou", zou)
    s = put(s, "repro", repro)
    rt = HERE / "runner" / "out" / "report_tables.md"
    if rt.exists():
        s = put(s, "tables", rt.read_text())
    (HERE / "README.md").write_text(s)
    print("README.md tables updated")


if __name__ == "__main__":
    main()
