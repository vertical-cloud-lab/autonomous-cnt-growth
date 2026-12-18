# Cross-CPU reruns under the portable pin: what replays bit for bit, and where

Measured on 2026-12-13 by issue 72's resumed child 5. Everything here is simulated.

**In short.** Under byu-vcl's portable pin (`twin/repro.py`), a twin row replays bit for bit on a machine with the
same CPU model as the one that made it. Rows that fit Gaussian processes did not replay between AMD EPYC runners and
this Intel Xeon: torch's CPU kernels (its matrix products and elementwise math) give different last bits on the two,
even under the pin, while numpy, scipy and OpenBLAS agree. Every row records its CPU
(`env.cpu`), and rows from different CPUs are still valid replicates of their seeds. The GP check
(`twin/gpcheck.py`) and the ORC brief (`twin/orc/BRIEF.md`, steps 2 and 6) now handle this.

## What was seen

1. **The campaign engine's GP rows don't rerun on the other CPU.** The `gpcheck` experiment's three rows
   (`c70_{qnipv,ucb,ei}_s0_400r`: 400-run campaigns with 11 BoTorch fits each) were made at `901fc19` on the previous
   runner, an AMD EPYC 9V45, under the portable pin. They are kept here as
   [`gpcheck_rows_amd_epyc_9v45.jsonl`](gpcheck_rows_amd_epyc_9v45.jsonl). On this runner, an Intel Xeon 6975P-C
   with the same pin, versions and campaign code (only a failure-only jitter retry and provenance helpers changed
   since), none of the three reran identically (`python -m twin.gpcheck write`: "the committed gpcheck rows do not
   rerun identically here").
2. **The drift starts in the fits and reaches the decisions.** [`rowdiff.py`](rowdiff.py) reran `c70_ei_s0_400r` here
   and listed every leaf that differs
   ([`rerun_c70_ei_s0_400r_on_intel_6975p.json`](rerun_c70_ei_s0_400r_on_intel_6975p.json)). 222 leaves differ: the
   GP state (every fit's hyperparameters; by the last fit, lengthscales differ by up to a factor of 6), 204 leaves of
   the result (the recipes chosen and what they gave), and 4 in the seed record (the fits' seeds follow the run
   count). Two reruns here agree with each other exactly.
3. **byu-vcl's own probe points at torch.** byu-vcl's round-6 kernel probe (`vertical-lab/twin/gpcheck6.py`
   `probe()`, branch `claude/twin-round6`) ran unchanged here under the same pin. Against its committed reference (an
   AMD EPYC 7763), and against its run under Intel's emulator presenting a Granite Rapids CPU, it matches in numpy's
   math, reductions and BLAS, in scipy, and in whole BoTorch fits at its probe's sizes. It differs in torch's BLAS and
   torch's math ([`byuvcl_probe_on_intel_6975p.json`](byuvcl_probe_on_intel_6975p.json)). The emulated Intel CPU
   (Intel's SDE on an AMD EPYC 9V74) matched the AMD reference in every group, torch's included, so the vendor's
   identity alone doesn't explain it; whether it is the cache sizes, the microarchitecture or a dispatch on either
   wasn't isolated. byu-vcl's notes
   (`vertical-lab/out/twin6/checks/pin_search/README.md`) say the emulator "presents another CPU's identity and
   instruction set ..., not another CPU's cache timings or microarchitecture. A real Intel runner ... [is] the test
   that counts." This is that test, on the same CPU model (Xeon 6975P-C) as byu-vcl's round-5 note.
4. **No MKL or ATen setting tried here closes it.** On top of the pin, each of these was tried and still left torch's BLAS
   and math off the AMD reference:
   - `MKL_ENABLE_INSTRUCTIONS` unset;
   - `MKL_CBWR=COMPATIBLE,STRICT`;
   - `MKL_CBWR=AVX2`;
   - `MKL_CBWR=AVX2,STRICT`;
   - `MKL_CBWR=SSE4_2`;
   - `ATEN_CPU_CAPABILITY=default`.

   torch's CPU wheels carry their own BLAS (MKL), so there is no runtime switch to OpenBLAS. Closing it would take
   a torch built against OpenBLAS, or the float64 GP algebra moved to numpy and scipy, which agree on both CPUs here.
   Both are bigger changes than this check.

## What replays

- **On the same CPU model, every row checked replays bit for bit** (this runner, Intel Xeon 6975P-C, fresh
  interpreters, [`../reruns_on_runner.jsonl`](../reruns_on_runner.jsonl)):
  - the GP check's three campaign rows (400 runs and 11 BoTorch fits each), remade here and rerun by
    `python -m twin.gpcheck write` and then by the check itself (`../gpcheck_runner.json`);
  - four twin rows of 120 days, rerun with `python -m twin.repro row`:
    - exact-GP qNIPV with child 4's daily plan (50 fits);
    - sparse-GP qNIPV with the daily plan (60 fits);
    - Sobol;
    - the conventional lab;
  - three of those rows again on the merged children's tree
    ([`../integration/README.md`](../integration/README.md)).
- **On the other CPU, no row with a GP fit replays, and that includes rows whose policy uses no GP.** The campaign
  engine's ten-year Sobol row made on the AMD EPYC 9V45 (`c70_sobol_s0_10y`) differs here first in the state of its
  scoring fits ([`rerun_c70_sobol_s0_10y_on_intel_6975p.json`](rerun_c70_sobol_s0_10y_on_intel_6975p.json)). Every
  campaign row fits a GP to score itself, and so does every twin row with a report (one exact GP a report year). So
  across these CPUs only short, unscored rows can be expected to match.

## What changed because of it

- **The reference is this runner's.** `twin/out/checks/gpcheck.json` and the `gpcheck` rows
  (`twin/out/bench/runs/gpcheck.jsonl`) were remade on the Intel Xeon 6975P-C. GitHub's hosted runners are a mix
  of AMD EPYC and Intel Xeon, so "the runner's CPU" itself changes between runs. A row's `env.cpu` says where it
  replays.
- **`python -m twin.gpcheck accept FILE --cross-cpu`** (`TWIN_CROSS_CPU=1` in `twin/orc/twin_slices.sbatch`)
  accepts a node of another CPU model where only torch's arithmetic differs (`torch_blas`, `torch_math`,
  `gp_fit`): numpy, scipy, OpenBLAS and the virtual lab must match, the pin must have no problems, and the versions
  must be the same. Without the flag, byu-vcl's stricter rule holds (runs identical). The ORC brief turns the flag
  on only after the smoke job shows this case.
- **`orc.sh rerun PLAN RUN_ID ...`** reruns rows on ORC, on the CPU model that made them (`twin_rerun.sbatch`).
  Rows made there can't be expected to replay on the runner.
