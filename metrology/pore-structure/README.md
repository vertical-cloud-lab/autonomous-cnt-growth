# Pore structure on every run: a droplet test, SEM on a few samples, and run-to-run repeatability

**Status (2026-12-31, issue 122): in progress.** Agent-proposed throughout; nothing here is accepted, bought or sent.
This branch starts from PR 121's head (the sputtering switch, issue 119, still open at `afd31cd`), so it includes
PR 121 and PR 114.

**The request** ([issue 122](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/122)). Rob's main
interest is patterned, partly infiltrated forests for optics and chromatography, which need "reproducible geometry
and pore structure" (PR 114; REQ-206 only limits how much the iron varies). Sterling (2026-12-31): "We'd use
cross-sectional SEM to verify pore sizes on a few samples but use a droplet measurement device." Rob mentioned "a
rotating angle goniometer or something like that" (Sterling's paraphrase), taken here to mean a contact-angle
goniometer. PR 114 also names an "oil test of pore size" on the plain twin, with no method.

**Interpretation, not Rob's words:** reading that "oil test" as an oil droplet placed on the plain twin and filmed
while it soaks in is Claude's interpretation. It is listed for Rob to confirm.

## Plan (time-boxed, 22:39 to about 04:35 UTC)

| Block | Until (UTC) | Work |
|---|---|---|
| 0 | 23:10 | Context, Edison queries, literature and station surveys started, first push, PR |
| 1 | 23:50 | What to measure and what "reproducible" could mean, with published spreads |
| 2 | 00:55 | The droplet test: physics, liquid and volume, densification, simulated error per forest type |
| 3 | 01:45 | The station: commercial goniometer against a built one, BOM lines, concept CAD layout |
| 4 | 02:20 | SEM on a few samples; the repeatability requirement and how many runs show it |
| 5 | 03:20 | Optimizer option (off by default) and a small simulated comparison with random search and one factor at a time |
| 6 | 03:50 | Cheap first test; budget roll-up and request range; overview and science questions |
| 7 | 04:35 | Merge PR 121's later commits, checks, worklog, cringe-filter, report |
