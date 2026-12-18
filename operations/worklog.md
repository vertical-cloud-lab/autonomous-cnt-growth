# Work log: operations

Newest at the top. One entry per working session or agent run. A work log entry records work and
working decisions; it is not an approval (approvals are quoted in `decisions/decisions.csv`).

## 2026-12-12: agent run, ping H, operations, throughput and cost ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49024074220))

- **Asked for:** ping H, handed off by the super-Claude workflow with Sterling's approval: answer his comments
  on narrated video v3 (9ttOTTqbNMw) at 8:31 (manual steps, who stocks the hotel, bought vs. made consumables,
  person-hours on an 8 am to 5 pm weekday calendar minus holidays, reliability, maintenance and uptime), 8:55
  (the hotel probably needs to be bigger) and 10:26 (the limit is the stock we can keep, not what the science
  needs). Replace v3's 4,000 to 5,600 forests a year with a simulated distribution, size the hotel, cost a year
  by category, read ping E's maintenance schedule when it lands, and leave v4 visuals and a hand-off.
- **Changed:** the new folder `operations/` (SimPy model, data with sources, outputs, figures, two clips,
  README, V4-HANDOFF, sources). Commits ca29f34, a07669e, 6da39f9, d8cff0c and the ones after it on
  `claude/video-v3`. Appended DEC-960 to DEC-965 to `decisions/decisions.csv`, RISK-960 to RISK-965 to
  `requirements/risks.csv`, and a section to `docs/overview.md`. Clips (unlisted): `_SAhEuwI-eI` (the
  forests-a-year card) and `nDWV_ahPB1Q` (a typical week). They replace `nnsSZ40sJKI` and `wFqTvyv85RM`, which
  carry the numbers from before ping E's schedule.
- **Found:** with a 72-pocket hotel and unattended nights and weekends, 5,661 tested forests a year (4,989 to
  6,110 in 9 years of 10; `out/summary.json`); 4,576 with today's 24 pockets; 3,685 weeknights only; 1,434
  attended only. The limit is a fault that waits for the next staffed hour (1,150 h a year, about 1,000 runs).
  People: 1,280 h a year (24.5 h a week), all between 8 am and 5 pm on weekdays; making coupons is the largest
  job (303 h). Cost: $73,559 to $139,277 a year, $13.00 to $24.60 a tested forest, in five categories. Reading
  ping E's schedule (`tools/maintenance.csv`, 58 tasks) in place of this folder's 20-task list cost about 190
  forests a year: the quartz tube swap every 50 runs (90 a year, 136 h of cell time) and the viewport swap every
  250 runs (49 h) are the largest items. Ping E's schedule at this cell's 5,750 runs takes 361 person-hours,
  inside ping E's own 268 to 371 h. The plate's 334 mm side points toward the robot and its 430 mm side runs
  along the bench (`design/robotics/cad/model.py`), so the 72-pocket hotel is 1,330 x 334 mm (DEC-964), not
  1,042 x 430 mm as DEC-960 first said.
- **Decided (working):** a maintenance task that stops the cell waits for staffed hours (soft due point), so
  the tube's 50 runs stretch over a weekend. A task that opens the cell adds 45 to 60 min of pump-down and leak
  test to ping E's person-hours (assumption, `data/maintenance_ops.csv`). One thermocouple replacement per
  2,500 runs (ping E's yearly figure scaled by runs). MT-32's 3 minutes are inside the morning check (H01).
  This folder's bump-gas line (K07) was dropped, since ping E's MC24 and MC25 carry it. Ping E's thermocouple
  spares, viewport and aluminum wire are one time; the per-task parts (rings, filters, wheels, gaskets, tip
  seals) are priced per simulated task; the rest of ping E's supplies are one yearly line. The card lists the
  losses from largest to smallest. The week figure labels dark stops of an hour or more.
- **Unsure / blocked:** most fault rates are assumptions; BYU's cleanroom rate is not published; whether Alicat
  lends MFCs during recalibration (RISK-965); how fast carbon builds on the preheat tube. DEC-960 to DEC-963 and
  RISK-960 and RISK-961 quote numbers from before DEC-965 and stay as written (append-only); DEC-965 says so. The
  lab layout run's plan (`design/lab-layout/`, commit 1770b23) still has a 24-pocket hotel at bench S1. The robot
  time of the substrate run's in-cell evaporator is not checked against the cell's transfers. The integrated CAD
  manifest check fails on files other runs changed; it needs a CAD environment (no CadQuery here).
- **Next:** Sterling: leave the first two clips out of the playlist, add the new two; BYU EHS on unattended
  runs; the hotel size. Layout run: place the 1,330 x 334 mm hotel. Growth POC: measure carbon build-up on the
  preheat tube to set MT-13's interval. First months of operation: log every fault so the model can be refit.
- **Time:** agent about 1.6 h of wall clock (20:45 to about 22:20 UTC, with parallel research agents) on research, the model, figures, clips and the reconciliation
  with ping E's schedule; person hands-on none.
