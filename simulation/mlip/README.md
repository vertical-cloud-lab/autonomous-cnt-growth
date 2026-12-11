# Run 11: machine-learned interatomic potentials (MLIPs) for CNT nucleation, growth and catalyst deactivation

**Status (2026-12-11):** run 11's results for Rob and Sterling. The potential choice and the fine-tuning plan
below are proposals: nothing here is decided. Everything ran on the GitHub runner's 4 CPU cores. The GPU
production runs on BYU's ORC are prepared, not run ([`orc/`](orc/)).

The question run 11 serves is Q-S1 in [`../plan.md`](../plan.md): how a forest stops growing. Molecular
dynamics (MD) can say why *one* catalyst particle stops, which the instrument's in-situ height, mass and
Raman signals can then test ([`science_case.md`](science_case.md)). MD is only as good as its potential.
So the first job was to find out which potential, if any, gets Fe-C-H chemistry right at 700 to 900 °C.

## 1. Error table

Each potential was run through the same tests against DFT (PBE unless noted) and experiment. The table
below shows the best of each family plus DeepCNT-22. All 13 potentials are in
[`results/benchmark_table.md`](results/benchmark_table.md) (CSV: [`results/benchmark_table.csv`](results/benchmark_table.csv)),
and the heatmap is [`results/benchmark_heatmap.png`](results/benchmark_heatmap.png).
✗ marks a value outside max(tolerance, reference uncertainty).

<!-- table:start -->
<!-- table:end -->

How to read it:

- **Reference (unc.)** is the recommended DFT or experimental value and the spread between studies, from
  [`literature/reference_values.md`](literature/reference_values.md). It has 146 values, 105 of them checked
  in the full text. The ids are in the CSV.
- **Tol.** is how close a potential must be for growth questions. For example, 0.1 eV on a barrier is a
  factor of 3 in rate at 800 °C.
- **Num. unc.** is the numerical uncertainty of the tests themselves (section 3).
- **Score** is the RMS of (error / max(tol., unc.)) over the scored quantities a potential has, so 1 means
  "on average at the edge of tolerance". The ± is a bootstrap over quantities. The group scores show
  which jobs a potential is fit for, and the number of quantities is in parentheses. A potential missing
  a group (DeepCNT-22 has no hydrogen) is scored on the rest only.
- **ReaxFF (Zou 2012, published)** gives the published Fe/C/H ReaxFF numbers that map onto these
  quantities (run 10's transcription in `../validation-data/md-mesoscale/`). It is not computed here:
  run 8 owns the ReaxFF choice and had not committed a force-field result when this run ended.

## 2. The pick, per job

<!-- pick:start -->
<!-- pick:end -->

## 3. Uncertainty

<!-- unc:start -->
<!-- unc:end -->

## 4. Runner MD: what bears on termination

<!-- md:start -->
<!-- md:end -->

## 5. GPU production on ORC (prepared, not run)

[`orc/README.md`](orc/README.md) has the job scripts, inputs, checks and sizing; [`orc/BRIEF.md`](orc/BRIEF.md)
is the ready-to-post brief for the approval-gated ORC session (named in words on purpose). In short:

| Job | What it answers | Potential | L40S GPU-hours |
|---|---|---|---|
| J0 smoke | measured speed of every candidate on the production systems (rescales the rest) | all | 1.5 |
| J1 carbon supply (LAMMPS, 18 tasks) | the feed rate per particle above which carbon covers the particle instead of dissolving, k*(T), at 1000 to 1300 K and down to Hedman's 0.5 C per ns | DeepCNT-22 | 244 |
| J2 C2H4/H2 (6 tasks, 0.5 ns) | decomposition, carbon delivered per ns, whether H removes surface carbon | GRACE-2L-OAM (section 2) | 44 |
| J3 melting (6 tasks) | solid, surface-melted or liquid at growth temperatures, with 0, 10 and 17 at% C | DeepCNT-22 and GRACE-2L-OAM | 11 |
| **Total** | | | **about 300** |

The LAMMPS input for J1 ran on the runner's CPU with the DeePMD plugin (10 carbon atoms deposited,
9.4 steps/s). J0 should run first; it costs 1.5 GPU-hours.

## 6. Science case (Q-S1)

[`science_case.md`](science_case.md) lists four ways a particle can stop (encapsulation, catalyst loss,
phase change, collective stop). It gives the mark each leaves on the height curve, mass gain and Raman
D/G, and says which ones these potentials can simulate.

<!-- sci:start -->
<!-- sci:end -->

## 7. Visuals

<!-- viz:start -->
<!-- viz:end -->

## 8. Literature, and what was blocked

- [`literature/survey.md`](literature/survey.md): MLIPs for CNT growth on Fe, Co and Ni (DeepCNT-22 and
  others), Fe-C and Fe-C-H potentials and DFT data sets, the foundation potentials (licenses, training
  data, published benchmarks, fine-tuning results), and GPU throughput. It has 99 references
  ([`literature/references-survey.bib`](literature/references-survey.bib)), each tagged
  `verified-full-text`, `abstract-only` or `model-card`. Queries are logged in
  [`literature/sources-survey.md`](literature/sources-survey.md).
- [`literature/reference_values.md`](literature/reference_values.md) and `.csv`: the 146 reference values
  behind the error table ([`literature/sources-reference-values.md`](literature/sources-reference-values.md)).
- **Edison:** the platform refused the API key (HTTP 403 at login). The four queries are ready to rerun
  ([`literature/edison/`](literature/edison/)).
- **Google Scholar** showed a reCAPTCHA through the lab Pi at 04:56 UTC, so this run stopped using it.
  ACS, ScienceDirect, AIP and RSC pages showed bot checks through the Pi, and the runs stopped at each.
  Those papers are `abstract-only` unless an open copy was found.
- **UMA** (Meta's fairchem models) is gated on Hugging Face (manual approval, sign-in). This run does not
  sign in, so UMA and eSEN are not benchmarked. Sterling could request access and stage the weights.

## 9. Reproduce

```bash
bash env/install_envs.sh                       # one uv venv per family in ~/mlenv/<name>, Python 3.12
cd bench
bash run_static_queue.sh all <model> ...       # static tests  -> out/static/<model>.json
bash run_queue.sh "bench_neb.py --reactions c2h2_cc,c2h2_ch --nimg 3 --steps 200" <model> ...
bash run_queue.sh "bench_dataset.py" <model> ...   # DeepCNT-22 test subset -> out/dataset/<model>.json
bash run_queue.sh "convergence.py" <model>     # cell size, slab, fmax
python3 compare.py                             # -> ../results/benchmark_table.{md,csv}, heatmap
cd ../md
python csupply.py --model deepcnt-22 --T 1100 --interval-ps 1 --total-ps 60
python gas.py --model grace-2l-oam --T 1173 --nfe 38 --n-c2h4 8 --n-h2 6 --box 16 --ps 3
python melt.py --model deepcnt-22 --nc 11 --tmin 700 --tmax 1700 --dT 100 --ps 4
cd ../viz && python figures.py && python animate.py <trajectory.extxyz> <out.mp4>
```

The model names and loaders are in [`bench/calculators.py`](bench/calculators.py). Package versions are
frozen in [`env/`](env/). DeepCNT-22 comes from Zenodo (doi:10.5281/zenodo.10215578, CC BY-SA 4.0) and is
not committed. The `.extxyz` trajectories in `md/out/` are the runner's frames.

## 10. Hand-offs

Run 11 edited only `simulation/mlip/`. [`HANDOFF.md`](HANDOFF.md) lists the changes it proposes elsewhere
(`plan.md` row K, the ORC hand-off table, SQ-01's measurements, a project risk, a decision, a question for
Rob, and run 8's ReaxFF in the same table).
