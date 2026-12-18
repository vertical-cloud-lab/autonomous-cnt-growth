# Work log: machine-learned interatomic potentials (run 11)

Newest at the top. Kept in this folder while the simulation wave's runs work in parallel; merge into
[`../../worklog.md`](../../worklog.md) at integration (see [`HANDOFF.md`](HANDOFF.md), item 10).

## 2026-12-11: production round prepared, with provenance ([Actions run 48858337441](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48858337441))

- **Asked for:** Sterling's comment on [PR 42](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/42)
  (all six ORC jobs approved, about 210 GPU-hours), plus his later note on the Box upload path:
  - provenance per job, data kept by default, per-job scrubbed bundles with a campaign manifest;
  - fetch to the runner within its disk; small files in the repo; the rest as encrypted artifacts;
    optional Box and OneDrive copies, with a Pi fallback;
  - the big jobs gated automatically on a J1 check of j1a; j1c in two segments through restart files;
  - tests on the runner; a new brief. Rules: CLAUDE.md "ORC provenance and data retention" (PR 55 and
    PR 56, both merged during the run).
- **Done (19:28 to about 21:00 UTC, on the runner; nothing ran on ORC):**
  - `orc/provenance.py` and `orc/lib.sh`: `PROVENANCE.json` per run directory (Slurm ids, partition, node,
    UTC times, commit, command lines, settings, environment-lock hash, inputs and outputs with sha256).
  - The job scripts keep restarts every 0.4 ns, a 1 ps J1 trajectory, 0.1 ps J2 and J3 frames, all logs.
    J1 stops on a LAMMPS timer before the Slurm limit and resumes from its newest restart.
  - `orc_mlip.sh submit production`: j1a, j3, j1x; the check (`afterany` on j1a); j1b, j1c and j2
    (`afterok` on the check, `--kill-on-invalid-dep`); j1c's second segment (`aftercorr`).
  - `orc/pack.py`: per-job `tar.zst` bundles (scrubbed, scanned, at most 4.5 GB), `MANIFEST.csv`,
    `bundles.csv`; fetch with sha256 checks, a second scan on the runner, the repo budget, age-encrypted
    artifact slots, Box and OneDrive copies (`orc/request_upload.py`), `DATA.md`.
  - Tests: `orc/tests/run_fake_campaign.sh` (fake Slurm, tiny CPU jobs, four scenarios) and
    `orc/tests/test_request_upload.py`; the report is `orc/tests/REPORT.md`.
- **Found by the tests and fixed:** the LAMMPS timer floor could exceed a short allocation; `__pycache__`
  files hold absolute paths (jobs no longer write them, and pack skips them); a left-out file aborted the
  fetch; fetch couldn't write results outside the repo. Later, fetch gained a check that `age` is on PATH
  before it copies anything an encrypted copy needs (section 4 re-run: 20 of 20), and the brief now asks
  for nine job ids (j1x is one job per potential), not eight.
- **Deviation, flagged:** the check starts `afterany` on j1a, not `afterok`, so a crashed j1a task still
  gets a written reason; the gate on the big jobs is unchanged (`CHECK_DEP=afterok` restores it).
- **Needs Sterling (workflow changes the app can't make):** the artifact upload steps, the two link
  variables and the Tailscale step for the `claude-orc` job (`orc/workflow-artifacts.yml`).
- **Next:** the ORC session in [`orc/BRIEF.md`](orc/BRIEF.md).

## 2026-12-11: first ORC session ([Actions run 48798272924](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48798272924))

- **Asked for:** Sterling's ORC comment on [PR 42](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/42)
  (text from [`orc/BRIEF.md`](orc/BRIEF.md)):
  - setup on a login node, then J0 on an L40S;
  - check J0 and size J1 to J3 from it;
  - start the first slices (J1a, J3, J1x for two potentials) if J0 passed;
  - stop at the first failed check.
- **Done (15:01 to 18:00 UTC, at commit `3359f2a`):**
  - Setup: five environments and all 15 models, on the second pass. The login node's own GPU is in
    Prohibited compute mode, so the CPU check needs it hidden.
  - J0, job 16288276: L40S, 34 min 38 s. **DeepCNT-22 failed the energy check**: 6.0 meV/atom and 0.42
    eV/Å against the runner on Fe55 + 20 C. The other eight potentials passed within 0.0011 meV/atom.
  - The cause, found on the login node and confirmed by a second J0 with TF32 off (job 16289912, 22 min
    41 s): DeepCNT-22 is float32, and TensorFlow's default TF32 matrix products on the GPU produce the
    difference. With TF32 off it matches within 0.0005 meV/atom and 0.0001 eV/Å, at the same speed.
  - One DeepCNT-22 run per card is fastest (1,113 steps/s, against 323 to 348 steps/s in total for 2 to
    8 runs per card).
  - Sizing: 210 GPU-hours in all; first slices 12 + 6 + 1 + 1.
  - **No slices submitted** (J0 as briefed did not pass).
  - Setup re-run at the fixed `dc70f5e` with no manual GPU hiding: 15 of 15 models loaded, "setup done".
- **Changed:**
  - `orc/results/`: both J0 runs, `sizing.json` and the results README.
  - The scripts: no TF32 in every sbatch; the prefetch hides the GPU; J0 fails on an energy FAIL; jobs
    bring back only their own `md_src/out`.
  - The TensorFlow version in `orc/README.md` and `setup_env.sh`.
- **Next:** the ORC steps are in [`orc/results/README.md`](orc/results/README.md): setup at the new `REF`,
  then the first slices.

## 2026-12-11: resume run ([Actions run 48764322022](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48764322022))

- **Asked for:** Sterling's "Run 11 resume: MLIPs" comment on [PR 42](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/42):
  pick up where the first run died (07:20 UTC, partway through the benchmarks) without redoing what it
  pushed. In order: finish the benchmarks (static suite for the remaining potentials, the C2H2
  decomposition barrier on Fe(100) with the subsurface-geometry fix, DeepCNT-22's DFT test set for all
  models), the error table with uncertainty, and the pick or a fine-tuning plan; the runner MD of carbon
  supply on Fe55; complete ORC job scripts sized in L40S GPU-hours, and `orc/BRIEF.md` for the gated ORC
  session. Try Edison once more; otherwise manual searches and full text through the lab Pi.
- **Changed:** `simulation/mlip/` only. Commits 96f33df, 49280bf, f81e87f, 1f01e36, d0f6f46, 4a83dd0,
  dff2440, 1f16541, f4d79e7, 198f90a, ed702f1, 6069f33, 3a7ce87, 4bdc86e, 3359f2a and the final commits
  after them (manifests, final tables, this log).
- **Found:**
  <!-- found:start -->
  <!-- found:end -->
- **Working decisions (proposals, nothing approved):**
  - The plain NEB for C2H2 → 2 CH did not converge (the CH fragment drifted 5.5 Å), so the barrier
    comes from a constrained C-C drag (Lee et al. 2002's method): one CH pulled toward the next hollow,
    0.1 Å steps, then 0.02 Å steps from the highest point to the snap. A climbing-image NEB started from
    the drag frames collapsed onto the end states and is not used.
  - The potential choice per job (README section 2): J1 DeepCNT-22; J1x ORB-v3-c-inf-MPA and
    GRACE-2L-OMAT; J2 GRACE-2L-OMAT; J3 DeepCNT-22 and GRACE-2L-OMAT. GRACE models are under the
    non-commercial Academic Software License.
  - J1x was switched from ORB-v3-c-inf-OMAT (lowest force error on the test set) to ORB-v3-c-inf-MPA
    (better carbon-on-iron values), plus GRACE-2L-OMAT to link J2 to J1.
- **Blocked or not done:**
  - Edison refused the key again (HTTP 403 at login, 10:41 UTC).
  - The DeePMD-kit v3 SI (GPU timings for small systems) stopped at PMC's bot check from the runner and at a
    reCAPTCHA through the lab Pi (12:13 UTC); not retried. J0 measures the speeds instead.
  - UMA and eSEN are gated on Hugging Face (sign-in), so not benchmarked.
  <!-- notdone:start -->
  <!-- notdone:end -->
- **Videos (unlisted):** [FOtW2JpmjLY](https://www.youtube.com/watch?v=FOtW2JpmjLY) and
  [IDQ7El2zPKY](https://www.youtube.com/watch?v=IDQ7El2zPKY), for the playlist "Autonomous CNT growth
  instrument: design progression" ([`results/videos.md`](results/videos.md)).

## 2026-12-11: first run ([Actions run 48716237764](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48716237764))

- **Asked for:** run 11 of the simulation wave: which machine-learned potentials can simulate CNT
  nucleation, growth and catalyst deactivation on Fe with Fe-C-H chemistry at 700 to 900 °C, benchmarked
  against DFT and experiment, then runner MD and GPU production on ORC.
- **Changed:** `simulation/mlip/` only, commits e55567d, a081251, afb64aa and 67327e3 (fb5c7dc is an empty
  commit from a faulty push helper).
- **Done before it died at 07:20 UTC:** 19 candidate potentials set up (18 load; UMA gated), 146 reference
  values (105 checked in the full text), an MLIP survey with 99 references, the static suite for 12
  potentials, the Fe(100) subsurface-geometry fix, the first ORC drafts, and the README draft.
