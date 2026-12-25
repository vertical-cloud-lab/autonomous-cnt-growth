# DRAFT, NOT SENT: request for ORC's `long` QOS (the twin's one-year UCB rows)

> **Provisional (issue 72, 2026-12-25).** The Bayesian-optimization arms behind this draft's premise (UCB rows of 167 to 834 h) had two faults: runs that had landed stayed pending in the twin's facility (`Policy.inflight()` matched by recipe, not by request), and the acquisition function was scored on a fixed candidate list instead of being optimized. Both are fixed; until it is redone, treat it; hold the draft as provisional. Status and the full list: [`twin/PROVISIONAL.md`](../../twin/PROVISIONAL.md). With both fixes a UCB year is about 279 m12 hours in four chained 72 h jobs ([`twin/orc/FIX_PLAN.md`](../../twin/orc/FIX_PLAN.md)), so this request is likely not needed.

| | |
|---|---|
| Status | Draft for Sterling to review and send. The agent has not contacted anyone. |
| Why | The digital twin's exact-GP UCB rows need at least 167 h each to reach one simulated year, and likely 224 to 834 h. The rows can't checkpoint yet. m12 allows 3 days and the normal QOS 7, and standby would restart a preempted row from zero. The 21-day `long` QOS exists on ORC but is not open to this account. Details: [`twin/orc/session-2026-12-23.md`](../../twin/orc/session-2026-12-23.md). |
| To | BYU Office of Research Computing support (their help address or ticket form). The account name goes in when sending; it is not written here. |
| Drafted | 2026-12-23, issue 84's ORC session |
| After a reply | If granted: submit the 12 rows of `twin/out/bench/plans/twin-window-1y-ucb.json` with the QOS set, one row per job, 1 CPU, `CONSTRAINT=zen3`, `TIME` from the measured pace, `MEM` 64 to 128 GB. If not: checkpoints in the twin (after issue 72), or a shorter horizon. |

Even 21 days covers the rows only if the cost per simulated day grows no faster than about n^0.7. The request is
worth sending only together with one of the other changes, or for the cheaper end of the estimate.

---

**Subject:** Access to the `long` QOS for 12 single-core jobs of 10 to 21 days

Hello,

We run a simulation campaign on ORC for an NSF Major Research Instrumentation proposal (a digital twin of an
autonomous carbon nanotube growth instrument). Twelve of its jobs are single-core runs that cannot checkpoint yet,
and each needs about 7 to 21 days of wall time. That is past m12's 3 days and the 7-day limit of our normal QOS.
We would rather not use standby, because a preempted run would start over.

Could the `long` QOS be enabled for our account, or is there another route you would suggest for runs of this
length? The jobs would be:

- 12 jobs, 1 CPU each, 64 to 128 GB of memory each, on m12 (AMD EPYC 7763; we pin the CPU model so results are
  comparable);
- about 2,700 to 4,300 core-hours in all at our current estimate;
- submitted as one array, with no other jobs from this campaign running alongside.

We are also working on checkpoints, so that later campaigns fit the standard limits.

Thank you,

Sterling Baird
