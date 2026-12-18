# Reruns of rows made on ORC (2026-12-14, issue 72's ORC session, run 49308360949)

The ORC smoke plan (`orc-smoke`, job 16377300, partition m12, AMD EPYC 7763, glibc 2.34) made 7 of its 8 rows
under `TWIN_CROSS_CPU=1`. The eighth, exact-GP qNIPV with the daily plan at seed 1, was killed for memory: the job
asked for the 16 GB default, and its four worker processes together went past it. Three of the rows, one of each
kind, were rerun on a GitHub runner with the same CPU model (AMD EPYC 7763) but another glibc (2.43) with
`python -m twin.repro row <run id> <rows file>`:

| Row | Kind | Identical |
|---|---|---|
| `c70_sobol_s0_60r` | campaign engine | yes |
| `twin_proposed+sobol_s1_120d` | twin, cheap arm | yes |
| `twin_proposed+sparse_qnipv-w24_s1_120d` | twin, sparse GP with the daily plan (210 fits) | yes |

So rows made on ORC's m12 nodes replay bit for bit on another machine with the same CPU model, whatever its glibc.
Rows made on the Intel runner don't replay on ORC (the GP check's torch groups differ: the cross-CPU rule, DEC-676).
Each line of `reruns_on_runner_2026-12-14.jsonl` is `twin.repro row`'s verdict, with the rerun's CPU and glibc.
