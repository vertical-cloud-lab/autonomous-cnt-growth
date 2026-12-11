# Brief for the approval-gated ORC session (ready to post)

Sterling: to start it, post the text below on PR 42 (or the thread you choose) as a comment that begins
with the ORC handle, which is the usual Claude handle with `-orc` added (named in words here on purpose).
Approve the run in the `byu-rc` environment, then give it the verification code when it asks.

---

**ORC session: run 11 (MLIPs), GPU smoke test and the first production slice.** Work from
`simulation/mlip/orc/` at the commit named in this thread. The README there has the plan, sizing and
checks. Keep ORC work in `~/cnt_hpc/mlip`, with the repo's partial clone in `~/autonomous-cnt-growth`.

1. Set up on the login node: `bash simulation/mlip/orc/setup_env.sh`, then `bash simulation/mlip/orc/fetch_models.sh`.
   Report each env's torch and CUDA line, and the sha256 check.
2. Submit J0 (`smoke_gpu.sbatch`, one L40S, about 1.5 h), wait for it, and bring back `gpu.txt`,
   `throughput.txt` and `log.deepcnt`.
   - Post the measured throughput per potential.
   - Post the J1/J2/J3 GPU-hour table rescaled from it (README, "Sizing").
   - Stop if any potential fails on the GPU or disagrees with the runner energy check.
3. If J0 passes and the rescaled J1 slice at k = 10 per ns is under 40 GPU-hours, submit it:
   `sbatch --array=0-15:2 csupply.sbatch` (8 tasks, one seed per temperature and rate).
   - Post the job ids.
   - Don't submit the k = 2 and 0.5 per ns tasks, J2 or J3. They wait for Sterling's go-ahead on the
     rescaled budget.
4. Bring results back to `simulation/mlip/orc/results/<date>/` on a new `claude/` branch, with a README:
   commit, environment, job ids, wall time per task, failures. Report counts, job ids and tables only:
   never the ORC username, home paths or numeric user id.

Ask before deleting anything on ORC or cancelling a job this session did not submit. Re-mint the GitHub
token before minute 55, as `CLAUDE.md` says.
