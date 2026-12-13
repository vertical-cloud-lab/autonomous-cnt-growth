# Porting byu-vcl's twin to CNT growth

What came from byu-vcl's `vertical-lab/twin/` (branch `claude/twin-round6`) and what was left out, one section per
twin child. Each child writes its own section; keep all of them when branches merge.

## Comparison and presentation (child 6: `twin/report/`)

**Ported, with the rules kept:**

| byu-vcl | Here | What changed |
|---|---|---|
| `like6.py`: days to each target as Kaplan-Meier medians, right-censored at the horizon | `report/stats.py` `km_median`, `km_curve` | Nothing. Targets are heights instead of alloy properties. |
| `like6.py` and `accel.py` (the acceleration factor of self-driving-lab benchmarking): the conventional-over-automated factor, a 95 % paired bootstrap, nearest-rank quantiles, a bound when fewer than half the seeds got there, "who got there first" | `report/stats.py` `factor`, `fmt_factor` | Refuses fewer than 12 seeds per arm (the twin standard). |
| `like3b.py`, `like6.py`: like with like, the same policy in both labs | `report/compare.py` `LIKE`, `POLICY` | Two labs, each with an optimizer and with one-factor-at-a-time sweeps (four arms), and a fifth: the furnace with water set by a bubbler. On the twin, the hand-run lab run by the cell's sparse-GP policy (DEC-688); the cell with child 4's sweeps waits on a fix. |
| `tables6.py` | `compare.tables_md`, written to `report/out/tables.md` | Four sections: throughput, dataset quality, time to the optimum, cost. |
| `figures5.py`: `twin5_four_ways`, `twin5_money` | `report/figures.py`: `time_to_optimum`, `like_with_like`, `cost_by_category`, `labor` | Doumont rules: the title is the message, computed from the numbers; direct labels; one emphasis color; a SIMULATED tag. Each figure is checked for overlapping or clipped text before it is saved. |
| Round 5 notes, "where the automated lab doesn't win" | `report/README.md`, same heading | Same rule: say it plainly. |
| Round 6 notes: money by category, never mixed; per-unit cost with and without capital | `compare.costs`, `figures.fig_costs` | Priced by child 3's `econ.annual`. Labor is reported as GRA-equivalents and undergraduate hours. |
| `video/`: the campaign replay (`figs_anim.py`'s live plot panel, `compose.py`'s encode) | `report/animate.py` | One slice of the response surface fills in, autonomous and conventional side by side, with two still renders from the CAD. |

**Left out, and why:**

- *The alloy targets* (`T1`, `T2` in `bench6.py`). The CNT targets are within 5, 2 and 1 % of the
  true maximum height. The second set is the same percentages of the tallest forest a hot-wall furnace can grow,
  because the conventional lab cannot reach the first set at all.
- *`twin5_decisions.png`* (when people decided). The stand-in campaigns have decision windows but no model of
  people's time. Child 1's facility engine has one, and the twin's rows carry people's hours by task, but they reach
  the report through child 3's labor cost (`labor.png`); a timeline of decisions needs the event log, which the rows
  leave out (`record_events` off). `twin5_idle.png` (idle instrument hours) is ported as `report/figures.py`
  `fig_hours` (`hours.png`): the hours by child 1's facility states, grouped in `compare.STATE_GROUP`.
- *`cloud.py`* (selling the automated lab's idle hours to outside users). Not part of this comparison. It could
  become a broader-impacts number once the facility engine reports idle hours.
- *`trace.py`* (a per-run event trace). Child 1's event records and child 5's rows already hold the events; the
  report reads rows only.
- *The rest of `video/`: the bird's-eye render (`birdseye.py`), the function-network animation (`dag_anim.py`) and the
  chaptered composite.* One session has time for one animation. The
  side-by-side slice carries the message, and the CAD renders stand in for the bird's-eye view.
- *`market6.py`, the used-equipment table by station.* Child 3 applies the used-equipment rule
  (`twin/econ_out/used_trade.csv`); the report doesn't repeat it.
- *Round 6's crucibles, the HPC at scale and outside partners* (printing, HIP and testing houses). CNT growth has no
  scale-up step, no paid simulator and no mail-in steps. The one outside service, the conventional lab's shared
  nanoindenter, is priced by child 3.
