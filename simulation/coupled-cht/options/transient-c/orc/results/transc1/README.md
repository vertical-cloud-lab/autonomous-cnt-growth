# `transc1` on ORC: records so far

Option C's transients (this folder's brief), submitted by issue 84's ORC session (run 49981721876) on 2026-12-18 in
`~/cnt_hpc/runs/84-49981721876/D-transient`. The campaign was still running when the session ended, so no bundle
has been fetched. The case folders sit beside their `.meta` provenance folders, and `pack.py` counts only folders
with a `PROVENANCE.json` as runs, so a pack before the last list ends would snapshot running cases. A later fetch
session packs and fetches it whole. [`../../../orc-session-2026-12-18.md`](../../../orc-session-2026-12-18.md) has the
job table, the expected end times and the steps.

`session-2026-12-18/` holds what the session made:

- `jobs.csv`: every list submitted, including the reruns after the file-limit failure at 04:18 to 04:25 UTC.
- `smoke/`: the smoke tests' inputs and job records, and their results. These are the prep case
  (`smoke2_tc_center_ss`), the 3-window coupled steady case and the 3-window coupled load case
  (`<name>.meta/`: `post.json`, the per-window CSV, the gas heat flows, preCICE's iteration log and
  `PROVENANCE.json`). They are copies scrubbed of home paths with `provenance.py scrub`.

The steady smoke's `post.json` and CSV come from `357af4a`'s `post_c.py`. They show the problem that `e5b5680` fixes:
10 rows, one per implicit iteration. Rerun with `e5b5680`, the same case gives 3 windows, with the final coupon center
unchanged at 728.9 °C. The load smoke's `PROVENANCE.json` records commit `357af4a`, the commit when the job started. Its `post.json` came
from `e5b5680`'s `post_c.py`, because the worktree moved to that commit while the job ran (only `post_c.py` and
`stress_c.py` changed).
