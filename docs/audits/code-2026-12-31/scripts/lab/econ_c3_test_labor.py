#!/usr/bin/env python3
"""Suspected item in twin/report/compare.py `_econ_c3` (c0fa957, lines 380-401): the conventional lab's by-hand
mechanical tests are scaled with runs, not with tested forests.

`_econ_c3` scales child 3's default conventional activity by f = runs / default runs (`twin/econ.py` `scale`, where
every conventional labor line outside decisions, maintenance, stocking and training follows runs). It then sets the
shared indenter's hours from the tested count (line 390), but the line "mechanical test by hand" (GRA, tested x
indent_min) stays scaled by runs. This prints how far that is from tested x indent_min at the published conventional
rows (twin/report/out/headline.md: year 2, 499 forests grown, 254 tested; runs from the default forests-per-run).

    python econ_c3_test_labor.py      # a second
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from twin import econ as E  # noqa: E402

b = E.conventional_activity()
hand = {item: h for item, role, task, h in b.labor if item == "mechanical test by hand"}["mechanical test by hand"]
per_test = hand / b.tested
print(f"default conventional activity: runs {b.runs:.1f}, forests {b.forests:.1f}, tested {b.tested:.1f} "
      f"(tested/runs {b.tested / b.runs:.3f}); by-hand test hours {hand:.1f} ({per_test:.2f} h a test)")
lab_y2 = {"Furnace, water not set": (499, 254, 41.2e3), "Furnace, water set (bubbler)": (498, 250, 41.1e3)}
for arm, (forests, tested, labor_usd) in lab_y2.items():
    runs = forests * b.runs / b.forests
    as_run = hand * runs / b.runs
    right = per_test * tested
    print(f"{arm}: runs {runs:.0f}, tested {tested}: by-hand test hours as computed {as_run:.1f}, from tested "
          f"{right:.1f}, difference {as_run - right:+.1f} h a year; the published year-2 labor is ${labor_usd:,.0f}, "
          f"so even at $60 an hour the change is {100 * abs(as_run - right) * 60 / labor_usd:.2f} %")
