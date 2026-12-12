# Twin report: plan (child 6 of 6, issue 72)

Status: started 2026-12-12 22:38 UTC. This file is the working plan for the comparison and
presentation part of the CNT digital twin; it is replaced by `README.md` once results exist.

## What this folder will hold

- `compare.py`: runs (or reads) the autonomous and conventional campaigns from the siblings'
  modules (`twin/facility.py`, `twin/campaign.py`, `twin/truth_*.py`, `twin/oracle.py`,
  `twin/policies.py`, `twin/econ.py`) and writes one tidy results table per seed and arm.
- `figures.py`: the comparison figures (Doumont style, one message per figure, the message as the
  title).
- `animate.py`: the side-by-side campaign animation (response surface filling in).
- `README.md`: the comparison table and the figures inline, every number labeled preliminary until
  the ORC grid has run.

## Comparisons (from the issue 72 brief)

1. Forests grown and tested forests per year, autonomous against conventional.
2. Dataset quality over time: model RMSE and predictive-interval coverage against the hidden truth.
3. Time to within 1, 2 and 5 % of the true maximum (decade run when it exists).
4. Cost by category (consumables, running, labor as GRA FTEs and undergraduate hours, capital
   amortized separately), per year and per tested forest.

Standards: at least 12 seeds per arm (ideally 16), 5-year horizon reported at 1, 2 and 5 years, no
stopping rule, heteroscedastic noise, seeds recorded.
