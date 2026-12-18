# The twin on the merged children (issue 72, child 5 resumed, 2026-12-13)

Does the twin run end to end once children 1 to 4 (PRs 75, 76, 78 and 74) are merged with child 5's stack, and what
does each PR need before it merges into `claude/video-v3`? Everything here is simulated, on the runner (Intel Xeon
6975P-C) under the portable pin.

## The merged trees

Each was made in a scratch worktree by merging the PRs' heads in the order below. The only conflicts were in
append-only files, resolved by keeping both sides (`git merge-file --union`).

| Tree | Contents | Used for |
|---|---|---|
| A | `claude/video-v3` at 751a1c7; then PR 75 (`claude/twin-facility` 08cf708), PR 76 (`claude/twin-truth` 787867a), PR 78 (`claude/twin-policies` d42b1c6), PR 74 (`claude/twin-econ` bb1cd83), and this stack at cd99929 | the twin's test suite |
| B | `claude/video-v3` at b31c665 (751a1c7 plus narrated-video files only); the same four PRs; this stack at 67c99fa; then PR 73 (`claude/twin-compare` 364e669) | end to end, the row reruns, `check_all` |

## Results

- **Tests (tree A):** `python -m pytest twin/tests`: 134 passed, 1 failed, none skipped
  ([`pytest_merged_tree.txt`](pytest_merged_tree.txt)). Child 2's two tests that skip without children 1 and 4
  now run and pass.
  - The failure is child 4's wall-clock limit:
    `test_every_arm_runs_20_decisions_under_a_minute[qnipv_botorch]` took 62.2 s against 60 s.
  - The test ran with three other jobs on the runner's two physical cores. The same test took 60.9 s on this
    branch earlier in the run. It is a timing limit on a busy machine, not a wrong result.
- **End to end (tree B)** ([`e2e.py`](e2e.py), [`e2e_merged_tree.json`](e2e_merged_tree.json)):
  - **Autonomous cell, Sobol policy:** one simulated year of child 1's facility on child 2's truth, with child 4's
    policy. 4,332 results and 4,179 forests tested, priced by child 3's econ in its four categories (consumables,
    running, labor, capital).
  - **Conventional lab:** one year, 554 results and 193 forests tested, priced the same way.
  - **Sparse GP with child 4's daily plan:** one year, 4,255 results, 151 CPU-s, priced.
  - **The bench:** an exact-GP qNIPV row with the daily plan (110 days, 30 fits), made and scored in 189 CPU-s.
- **Bit for bit (tree B):** three rows this branch committed (`twin/out/bench/runs/tiny_twin.jsonl`) rerun
  identically on the merged tree: the Sobol, the conventional, and the sparse GP with the daily plan (60 fits)
  ([`reruns_on_merged_tree.jsonl`](reruns_on_merged_tree.jsonl)). Merging the siblings changes no result of the
  engine.
- **`check_all` (tree B)** ([`check_all_merged_tree.txt`](check_all_merged_tree.txt)): every twin manifest passes,
  including child 3's `twin/econ_out` and child 6's `twin/report/out`. The run fails three manifests outside the twin
  (`design/integrated/out`, `operations/out`, `proposal/strategy/out`). `claude/video-v3` fails the same three on its
  own. CAD checks skip without the CadQuery environment.

## What each PR needs before it merges into `claude/video-v3`

Merge in this order: **75, 76, 78, 74, 77 (with its stacked PR), then 73.** PR 77 already contains 75's and 76's
heads, and 73 reads every sibling's output.

| Order | PR | Merges onto the one before | Needs |
|---|---|---|---|
| 1 | 75, facility (child 1) | clean | out of draft |
| 2 | 76, truth (child 2) | conflicts in `decisions/decisions.csv`, `worklog.md`, `twin/PORTING.md` | keep both sides of each; in `PORTING.md`, one H1 with each child's H2 section once (child 5's branch already has that shape for children 1, 2, 4 and 5) |
| 3 | 78, policies (child 4) | conflict in `twin/PORTING.md` | its section under the one H1; `test_every_arm_runs_20_decisions_under_a_minute` should time CPU seconds rather than wall time, or allow more than 60 s (`qnipv_botorch` took 60.9 and 62.2 s on a busy runner) |
| 4 | 74, econ (child 3) | conflicts in `decisions/decisions.csv`, `worklog.md`, `twin/PORTING.md` | keep both sides; its section under the one H1 |
| 5 | 77, reproducibility (child 5), after its stacked PR merges into it | conflicts in the same three files | keep both sides |
| 6 | 73, comparison (child 6) | conflicts in the same three files | keep both sides; a union merge writes `DEC-997` twice (the same row), so drop the repeat |

- **Decision ids:** 198 distinct ids across the seven branches, and no id has two different rows. The siblings
  kept to their blocks: child 3 from DEC-631, child 2 from DEC-651, child 5 from DEC-671, child 6 from DEC-681.
- **Stale manifests:** the three that `check_all` fails are `claude/video-v3`'s own, and no twin PR touches them.
