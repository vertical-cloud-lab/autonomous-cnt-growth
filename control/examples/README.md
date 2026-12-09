# Examples: simulated records (2026-12-09)

Made by `cntctl` at the commit that added this folder, on the **simulated** instrument
(seed 0). They are not data from any real forest.

| Path | What |
|---|---|
| `runs/cnt01-20261209t080000z-001/` | The baseline recipe end to end: completed, exit code 0 |
| `runs/cnt01-20261209t080000z-002/` | The same recipe with a gas alarm injected 120 s into growth: safe stop, exit code 1. A negative result is a record too |
| `campaign-cmp01-decisions.jsonl` | A 10-iteration closed-loop campaign: each line holds the proposal, its hypothesis, the expected interval, the run, the measurement and the verdict |

To keep the repository small, `documents.jsonl` is gzipped. To read a run:

```bash
gunzip -k runs/<run_id>/documents.jsonl.gz
python -m cntctl validate runs/<run_id>     # event-model schemas plus the rules in data-format.md
python -m cntctl export runs/<run_id>       # streams/*.csv and datapackage.json
```

Regenerate them with:

```bash
python -m cntctl run recipes/baseline-grow-and-indent.yaml --sim --attended-by person:sim-operator --runs examples/runs
python -m cntctl run recipes/baseline-grow-and-indent.yaml --sim --attended-by person:sim-operator --runs examples/runs --fault gas_alarm@GROW+120
python -m cntctl campaign --sim --iterations 10 --attended-by person:sim-operator --runs /tmp/cmp
```

Reruns are byte-identical: the document UIDs derive from the run ID, and the simulation is seeded.
The exception is the `software.git_commit` and `git_dirty` fields, which record the code that ran.
