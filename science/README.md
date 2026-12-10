# Science case

Task 1 of the kickoff (issue 9), worked in issue 17: which scientific questions this instrument can
answer that a commercial CVD system cannot (Rob Davis's test), what has been built before, and the
literature behind both.

Status (2026-12-09): eight candidate questions, SQ-01 to SQ-08, all `proposed`. None is accepted until
Rob says so in his own words (requirements-and-risks skill); his questions to answer are in
[`questions.md`](questions.md), section 7.

| File | What it is |
|---|---|
| [`questions.md`](questions.md) | The science case: short answers, the five capabilities, the eight questions, precedent, the commercial check, where the national priorities memo fits, questions for Rob, and how this was made |
| [`../requirements/questions.yaml`](../requirements/questions.yaml) | The same eight questions as records in the requirements-and-risks format, with commercial checks, measurements and DOIs |
| [`bibliography.md`](bibliography.md) | Every cited paper with its DOI, how it was read (full text or abstract) and what it supports; generated |
| [`literature/bib.csv`](literature/bib.csv) | The source of the bibliography: one row per paper |
| [`literature/build_bib.py`](literature/build_bib.py) | Checks every DOI at Crossref and writes `bibliography.md` and `literature/references.bib` |
| [`literature/sources.md`](literature/sources.md) | Search log: engines, queries, dates, counts |
| [`literature/edison/`](literature/edison/README.md) | Edison queries and runner, not yet run (login returned 403 Forbidden) |
| [`insilico/`](insilico/README.md) | Simulation: what the in-situ height and mass sensors need to tell termination mechanisms apart |
| [`worklog.md`](worklog.md) | This task's session log |
| [`decisions.csv`](../decisions/decisions.csv) | This task's decisions, DEC-171 onward, in the provenance skill's columns, to merge into `decisions/decisions.csv` when the parallel branches are integrated |

## How to regenerate

```bash
python science/insilico/measurement_needs.py      # exits 1 if its checks fail
python science/literature/build_bib.py            # exits 1 on a bad DOI or a cited DOI missing from bib.csv
python science/literature/build_bib.py --offline  # the same from the committed Crossref cache
python .claude/skills/requirements-and-risks/scripts/trace_check.py --dir requirements
```

The trace check reports agent-proposed numbers as warnings until a person sets them.
