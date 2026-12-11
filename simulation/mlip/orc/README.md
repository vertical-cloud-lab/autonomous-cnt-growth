# Run 11 on BYU's supercomputer (ORC): GPU production for the MLIP study

**Status (2026-12-11):** ready for Sterling to decide; nothing has run on ORC. This repo's workflow
reaches ORC only through the approval-gated ORC session that PR 43 adds (described here in words on
purpose). Every script here ran on the GitHub runner first, on the CPU and at small size; the runner
numbers are in [`../results/`](../results/). The ready-to-post brief for that session is
[`BRIEF.md`](BRIEF.md).

## Why GPUs, and what each job answers

The runner can follow a 55-atom Fe particle for about 100 ps (DeepCNT-22) or 10 ps (a foundation
potential with hydrogen). Catalyst deactivation needs carbon fed at rates within a factor of 10 to 100 of
Hedman et al.'s 0.5 per ns, which means tens to hundreds of nanoseconds per trajectory, and the gas
chemistry needs nanoseconds with hydrogen. One L40S does that in hours to days.

| Job | Script | Question (Q-S1 in `../../plan.md`) | Potential |
|---|---|---|---|
| J0 smoke | [`smoke_gpu.sbatch`](smoke_gpu.sbatch) | measured throughput of every candidate on the production systems; replaces the assumed speeds below | all |
| J1 carbon supply | [`csupply.sbatch`](csupply.sbatch), [`in.csupply.lmp`](in.csupply.lmp) | at what carbon feed rate per particle does carbon stop dissolving and start to cover the particle (encapsulation), and how does that threshold move with temperature? | DeepCNT-22 (Fe-C, no H) |
| J2 gas | [`fm_gas.sbatch`](fm_gas.sbatch) | what C2H4 and H2 do on Fe55 at 973 to 1173 K: decomposition, carbon delivered per ns, whether H removes surface carbon | the chosen foundation potential (H-capable) |
| J3 melting | [`melt.sbatch`](melt.sbatch) | is the particle solid, surface-melted or liquid at growth temperatures, with 0, 10 and 17 at% C? | DeepCNT-22 and the chosen foundation potential |
| J4 fine-tune (optional) | not written; see "Fine-tuning plan" in [`../README.md`](../README.md) | one potential with DeepCNT-22's carbon and the foundation model's hydrogen | MACE multihead fine-tuning |

## Sizing (GPU-hours on L40S)

Speeds are assumptions until J0 measures them; J0 costs 1.5 GPU-hours, so run it first and rescale.

| Job | Tasks | Steps per task | Assumed speed | Hours per task | GPU-hours |
|---|---|---|---|---|---|
| J0 smoke | 1 | about 30,000 in all | | 1.5 | 1.5 |
| J1, k = 10 per ns (T = 1000 to 1300 K, 2 seeds) | 8 | 4.0 x 10^6 | 2.5 ms/step (DeePMD se_e2_a, about 135 atoms; latency-bound) | 2.8 | 22 |
| J1, k = 2 per ns | 8 | 2.0 x 10^7 | same | 14 | 111 |
| J1, k = 0.5 per ns (1100, 1300 K) | 2 | 8.0 x 10^7 | same | 56 (two 48 h submissions with restart) | 111 |
| J2 (3 T x 2 seeds, 0.5 ns, 275 atoms) | 6 | 6.7 x 10^5 | 7 x 10^3 atom-steps/s (ORB v3, MatterSim, MACE-class) | 7.4 | 44 |
| J3 (2 potentials x 3 C contents) | 6 | 1.7 x 10^5 | 25 steps/s | 1.9 | 11 |
| **Total, J0 to J3** | 31 | | | | **about 300** |

- If the chosen foundation potential is SevenNet-MF-ompa or eSEN-class (below 10^3 atom-steps/s on an
  L40S), J2 grows about tenfold, to about 450 GPU-hours. Then cut J2 to 0.2 ns, or distill first (see the
  fine-tuning plan).
- The throughput assumptions come from the survey (`../literature/survey.md`, section 4):
  - GRACE-1L about 1.5 x 10^4 atom-steps/s on an L40S.
  - ORB v3 about 8 x 10^3.
  - MatterSim and MACE-OMAT 6 to 8 x 10^3.
  - SevenNet-MF-ompa below 10^3.
  - DeePMD has no L40S number; its H100 and A100 numbers, scaled down for a 135-atom system, give 1 to
    3 ms per step.
- On the runner CPU, DeepCNT-22 in LAMMPS ran 9.4 steps/s (65 atoms, one contended core). DeepCNT-22
  through ASE ran 0.05 to 0.1 s/step, and the foundation potentials 0.15 to 4 s per 54-atom force call.

## Order

1. Set up, on the login node: `bash setup_env.sh` (conda envs `mlip-deepmd`, `mlip-mace`, `mlip-orb`,
   `mlip-sevenn`, `mlip-mattersim`, `mlip-grace`; CUDA 12.6 wheels), then `bash fetch_models.sh`
   (DeepCNT-22 from Zenodo, checked against the sha256 the runner recorded).
2. J0: `cd ~/cnt_hpc/mlip && mkdir -p logs && sbatch --export=ALL,REPO=$HOME/autonomous-cnt-growth
   $HOME/autonomous-cnt-growth/simulation/mlip/orc/smoke_gpu.sbatch`. Bring back `gpu.txt`,
   `throughput.txt`, `log.deepcnt`. Rescale the table above before submitting anything long.
3. J1 at k = 10 per ns first (`--array=0-15:2` gives one seed per condition, 8 tasks, about 22 GPU-hours).
   Check the run against the runner trend (below), then the rest.
4. J3 (11 GPU-hours) and J2 (44 GPU-hours) with `PICK` and `ENV` set to the potential chosen in
   `../README.md`.
5. No QOS is given, so ORC chooses; byu-vcl found the L40S partition `m13l` admits `gpu`, `gstandby` and
   `standby`. Use `standby` only for tasks that checkpoint (J1 writes restart files every 10^6 steps).

## Checks on what comes back

- **J0:** every potential runs on the GPU and gives the same energy as on the runner for the same
  structure (within 10^-4 eV/atom in float64, or 10^-3 in float32). `log.deepcnt` shows 20 carbon atoms
  added and no lost atoms.
- **J1:** temperature holds the set point within 2 %. The atom count rises by exactly NADD. The early
  frames (the first 20 carbon atoms) at k = 10 per ns reproduce the runner's partition at k = 0.25 to 1
  per ps within the seed spread: on the runner at 1100 K, the first carbon atoms dissolved into the
  particle and none had formed networks of five or more by 12 to 20 ps. The final state is classified by
  `analyze_csupply.py`; a run whose particle leaves the deposition shell (center drift above 2 Å) is
  discarded.
- **J2:** C and H counts are conserved. The census at 1 ps matches the runner's 10 ps run at the same
  temperature within the seed spread.
- **J3:** the Lindemann index of the 0 % C particle crosses 0.1 within 100 K of the runner's estimate.
  Carbon lowers the melting point; if it raises it, report that as a failure of the potential.

## Bring back

To `simulation/mlip/orc/results/<date>/` on a new branch, with a README that gives the commit, the
`freeze-*.txt` environment files, job ids and wall time per task, and any failures:

- J0: everything.
- J1: `summary.json`, `log.lammps`, and `final.data` per task, plus one `traj.lammpstrj` per condition
  thinned to every 0.1 ns.
- J2: the JSON census and the last 50 frames.
- J3: the JSON results and the last frame per temperature.

Public log rules (from `../../orc/HANDOFF-orc.md`): counts, job ids and tables only. Never the ORC username,
home paths or the numeric user id. Ask before deleting files or cancelling jobs you did not submit.
