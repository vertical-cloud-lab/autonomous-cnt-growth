# Sources of the twin facility's figures

Written by `python twin/figures/make_figures.py`; do not edit by hand. Every figure is **Simulation**: the twin's discrete-event engine with the stub truth and the random policy, not a measurement.

| File | Tag | What it shows | Made at | Data |
|---|---|---|---|---|
| `cell_hours.png` | Simulation | Faults left until someone arrives cost the cell 1,100 h a year, against 6,200 h growing | `480168c`, `twin/figures/make_figures.py` | `twin/out/throughput/summary.json`; `twin/facility.py` |
| `cumulative.png` | Simulation | In ten years the cell tests about 53,000 forests, the conventional lab about 3,600 | `480168c`, `twin/figures/make_figures.py` | `twin/out/throughput/rows_decade.jsonl` |
| `throughput_cases.png` | Simulation | One unattended cell tests about 5,400 forests a year, 15 times the conventional lab | `480168c`, `twin/figures/make_figures.py` | `twin/out/throughput/summary.json`; `twin/facility.py` |
| `utilization.png` | Simulation | The growth cell is the bottleneck: busy 74 % of the year, against 16 % for the indenter | `480168c`, `twin/figures/make_figures.py` | `twin/out/throughput/summary.json`; `twin/facility.py` |
