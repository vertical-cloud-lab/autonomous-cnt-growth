---
name: simulation
description: Plan, run and check simulations for the CNT growth instrument (growth-kinetics fits, gas-phase chemistry, furnace heat and flow, fixture heat and stress, forest mechanics, robot motion, recipe optimization), each answering a stated question, built on the shared CAD model, converged, validated and committed as text. Use when a design choice depends on a number nobody has measured, when sizing an in-situ sensor, when fitting growth data, before running anything heavy on the runner, and when handing a job to BYU's supercomputer.
---

# Simulation

Run a simulation when its answer can change a decision, and stop when the answer is good enough for
that decision. Most models below run headless on the runner. The risk is a confident number from a
model nobody checked: DAL's full re-runs found committed results that no longer matched the grown
geometry, and a boundary condition that hid a failure (DAL PR 312).

## 1. Rules for every simulation

1. **Question and decision first,** one line each, traced to a science question (SQ) or requirement
   (REQ) (requirements-and-risks skill). Example: "How uniform is the substrate temperature at 750 °C
   and 1 slm? Decides the hot-zone length and the largest substrate."
2. **Hand calculation first.** If it already decides, commit it and stop.
3. **One geometry:** import the subsystem's `build()` (cad-and-visualization skill). DAL's CFD drew a
   stale outlet because its plenums were typed in.
4. **Inputs with sources:** properties with source and temperature range, boundary conditions with
   their basis, guesses marked `agent-proposed`. Load parts the way the hardware does (a latch pushes
   with a force; bolted joints are springs).
5. **A known answer inside the script:** an analytic case (Roark, Timoshenko, 1-D conduction), an
   energy or mass balance, reactions against loads.
6. **Convergence:** refine mesh or step until the deciding output changes by less than a stated
   amount (2 % is common); commit the table. Change one thing at a time, on one case first.
7. **Uncertainty:** run uncertain inputs at low and high values. A margin smaller than that spread is
   a fail.
8. **Validation:** every result says "not validated" until a measurement agrees with it. Plan that
   measurement (proof-of-concept-tests skill).
9. **Commit the numbers as text:** `sim/<topic>/` holds the script, the exact command and
   `output.txt` or `output.json` (deciding numbers, input hash, versions, commit, run time). Large
   fields and videos go up as release assets (provenance skill). Label every figure "simulation".
10. **Re-run on change:** when geometry or an input changes, re-run what imports it, and say what you
    did not re-run.

## 2. On the runner

- This session's runner had 4 vCPUs and 15 GB (`nproc`, `free -g`, 2026-12-09). Run heavy jobs one
  at a time under a memory cap: `systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 <cmd>`.
  DAL's runner died 86 minutes in with OpenFOAM, a DEM, MuJoCo and CAD sweeps running at once, and
  processes in such a scope lost Xvfb after about 4.5 hours, so render outside the cap on long runs.
- Run in the foreground and commit each result as it finishes. DAL rebuilt lost CFD scripts from a
  dead session's transcript.
- Pin versions; use a venv per toolset if they conflict. Tested here 2026-12-09: Python 3.12, numpy
  2.5.5, scipy 1.18.1, Cantera 3.2.0 (pip), CalculiX 2.21 (apt).

## 3. The model ladder, cheapest first

### A. Growth kinetics

- **Answers:** initial growth rate and catalyst lifetime per recipe; whether growth decays or stops
  abruptly; the sampling rate, range and resolution the in-situ height sensor needs.
- **Model:** H(t) = β τ (1 − e^(−t/τ)) (Futaba et al. 2005; explicit form in Einarsson et al.).
  β τ is the height if growth never stopped. Growth can also stop abruptly, which this model misses
  (Meshot and Hart 2008).
- **Tool:** [`scripts/growth_kinetics_fit.py`](scripts/growth_kinetics_fit.py) (numpy, scipy). It
  refuses fits it cannot support (too few points; τ longer than the run or shorter than the sampling
  interval) and warns when residuals run in blocks or a decay with an abrupt stop fits much better
  (AICc). `--onset` fits an incubation time; `--json` writes the record.
  ```bash
  python .claude/skills/simulation/scripts/growth_kinetics_fit.py run.csv \
      --t-col time_min --h-col height_um --sigma-col sd_um --json fit.json --plot fit.png
  ```
- **Validate:** synthetic data (done for the script), then repeat runs of one recipe, whose spread is
  the real uncertainty.

### B. Furnace gas: residence time, flow, chemistry

- **Answers:** how long the gas is hot before the substrate; laminar or not; whether buoyancy stirs
  the tube; what the feed gas has become at the substrate. Meshot et al. (2009) heated the gas
  separately from the substrate and changed growth rate and height without changing diameter; a
  custom instrument with a gas preheater can vary that on purpose, and these models size it.
- **Hand calculations:** residence time = hot volume / actual flow (correct the controller's standard
  flow to hot temperature and pressure; check its reference temperature). Reynolds number (laminar
  well below 2000), laminar thermal entrance length (about 0.05 Re Pr D), and Gr/Re² for buoyancy
  (near 1 or above, it matters).
- **Chemistry:** Cantera, a constant-temperature reactor along the measured furnace profile (a 1 s
  case at 750 °C ran in 0.1 s). Its bundled GRI-Mech 3.0 (`gri30.yaml`) was built for natural-gas
  combustion; for ethylene pyrolysis at growth conditions, pick and cite a validated mechanism or call
  the result qualitative.
- **Flow and heat:** OpenFOAM (DAL ran the `opencfd/openfoam-run:2406` image with Docker's `--memory`
  and `--cpus`) or FEniCSx. Axisymmetric or coarse 3-D on the runner; fine 3-D or sweeps on ORC.
  Where a plume wanders, steady solvers may not converge: report ranges.
- **Validate:** a thermocouple traverse of the empty tube; exhaust composition if there is an
  analyzer.

### C. Fixtures, end caps, windows, heaters: heat and stress

- **Answers:** seals below their rating; windows safe from thermal gradients; thermal drift of the
  indenter or stage; fixture deflection.
- **Tools:** gmsh + CalculiX (`apt-get install calculix-ccx gmsh`), or scikit-fem or FEniCSx (quick to
  install, but you write the physics). Pitfalls from byu-vcl and DAL:
  - One thread (`OMP_NUM_THREADS=1`; the log then says "Using up to 1 cpu(s)"). byu-vcl's
    multithreaded run gave 99 MPa spikes where the true peak was 5 MPa while the reactions balanced,
    so check peak stresses as well as equilibrium.
  - Grep the output for `*ERROR`: `ccx` can exit 0 after one.
  - gmsh's 10-node tetrahedron orders its last two nodes the other way from C3D10: swap them. Tags
    change after booleans (find them by bounding box), and only serial meshing is repeatable.
  - The direct solver takes the memory: above about 60,000 nodes DAL used
    `SOLVER=ITERATIVE CHOLESKY`, one process per case.
  - Faceted bores can close a small thermal gap; use the design gap on coaxial faces.
- **Validate:** the analytic case in the script, then a thermocouple on the part during a run.

### D. Forest mechanics (in-situ indentation and compression)

- **Answers:** load range, displacement resolution and stiffness for the indenter and load cell; how
  height, density and alignment show up in the curve.
- **Tools, cheapest first:** the forest as a homogeneous, anisotropic, foam-like solid in FEM, with
  properties from published compression tests (sizes the load cell and stage); finite-element frame
  models of individual growing CNTs, as in Maschmann (2015); LAMMPS `pair_style mesocnt` for
  mesoscale bundles (MESONT package; the tabulated potential, such as `C_10_10.mesocnt`, is downloaded
  separately). Homogenized FEM on the runner; large mesoscale runs on ORC.
- **Validate:** published curves for comparable forests, then the instrument's own indentation with
  the load cell calibrated against reference masses.

### E. Robot and substrate handling

- **Answers:** reach, pick and place of the substrate carrier at the furnace without collision; cycle
  time; grip and joint loads.
- **Tools:** MuJoCo (pip) for dynamics and reach, on geometry from `build()`. It collides meshes as
  convex hulls, which fill bores and pockets (DAL saw 42 mm of false penetration), so decompose
  non-convex parts (CoACD; cache the pieces, a cold run took DAL about 45 minutes) and let exact
  geometry decide interference (cad-and-visualization skill, section 3). byu-vcl's stirrer check cut
  parts into convex prisms and calibrated on a known 0.05 mm press fit.
- **Validate:** a dry run on hardware at reduced speed with the furnace cold.

### F. Recipe optimization

- **Answers:** which recipe to run next; runs per campaign; whether throughput can answer the science
  question in the time the proposal promises.
- **Tools:** Bayesian optimization scripts from honegumi (Ax Service API), limited to the operating
  envelope (instrument-control skill). Test on a simulated objective first, such as model A with
  noise, against random search over several seeds.

## 4. BYU supercomputer (ORC)

This repo's workflow has no ORC access. byu-vcl has a gated ORC workflow that only Sterling starts and
approves; the session gets an open SSH connection, never the password. Write its handle in words
only. To use it:

1. Commit the inputs, a Slurm script, a small smoke case and expected outputs; note the 7-character
   commit.
2. Write `sim/<topic>/HANDOFF-orc.md`: commit, what to run, partition, CPUs, memory, time, the smoke
   case first, what to bring back and where to commit it, the checks.
3. Tell Sterling it is ready. He decides whether to post it on byu-vcl. Never post outside this repo.

Notes for whoever runs it (byu-vcl's `hpc/byu_rc/README.md`, `sinfo` of 2026-12-06):

- CPU partitions m8 (24-core Haswell), m9 (28-core Broadwell), m12 (128-core Zen 3,
  `--constraint zen3`), m14 (two AVX-512 nodes); L40S GPUs on m13l, which admits only the `gpu`,
  `gstandby` and `standby` QOS. With no QOS given, CPU jobs ran on `normal`, which is not preempted;
  `standby` is, so checkpoint and keep time limits short.
- `--mem` is required; `sbatch --test-only` checks a submission. No root: conda or venvs, and
  `module load` with a pinned version (an unversioned ffmpeg lacked libx264). Container support was
  not checked here.
- Nodes differ from runners (glibc, Python build): run the validation case there first.
- Public log: report counts, job ids and tables, never the ORC username or home paths. Ask before
  deleting files or cancelling jobs you did not submit.

## 5. Reporting

Give the question, the answer with its uncertainty, validation status, what was not modeled, where it
ran and how long it took, and link `output.txt` at a 7-character commit. Never present a simulated
number as measured.

## Sources

- D. N. Futaba et al., Phys. Rev. Lett. 95, 056104 (2005),
  [doi:10.1103/PhysRevLett.95.056104](https://doi.org/10.1103/PhysRevLett.95.056104): growth
  described by an initial rate and a catalyst lifetime.
- E. Einarsson, Y. Murakami, M. Kadowaki, S. Maruyama, [arXiv:0708.1682](https://arxiv.org/abs/0708.1682):
  L(t) = γ0 τ (1 − exp(−t/τ)) fit to in-situ optical absorbance.
- E. R. Meshot and A. J. Hart, Appl. Phys. Lett. 92, 113107 (2008): abrupt self-termination.
- E. R. Meshot et al., ACS Nano 3, 2477 (2009), [doi:10.1021/nn900446a](https://doi.org/10.1021/nn900446a):
  decoupled heating of gas and catalyst.
- M. R. Maschmann, Carbon 86, 26 (2015), [doi:10.1016/j.carbon.2015.01.013](https://doi.org/10.1016/j.carbon.2015.01.013).
- LAMMPS [`pair_style mesocnt`](https://docs.lammps.org/pair_mesocnt.html) (model of A. N. Volkov and
  L. V. Zhigilei, J. Phys. Chem. C 114, 5513 (2010)); [Cantera](https://cantera.org); honegumi,
  S. G. Baird, A. R. Falkowski, T. D. Sparks, [arXiv:2502.06815](https://arxiv.org/abs/2502.06815).
- DAL PR 312 (open), `machine-design-visuals` (`fea-calculix.md`, `cfd-openfoam.md`,
  `mujoco-module-swap.md`, `tools-and-versions.md`),
  [digital-alloy-lab@8c6f035](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/8c6f035/.claude/skills/machine-design-visuals).
- byu-vcl: CalculiX pitfalls in PR 234's `bambu/README.md` ([byu-vcl@f910ed5](https://github.com/vertical-cloud-lab/byu-vcl/tree/f910ed5));
  [`hardware/vial-stirrer-cubxl/analysis` at 4549479](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479/hardware/vial-stirrer-cubxl/analysis);
  [`hpc/byu_rc/README.md` at 4549479](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hpc/byu_rc/README.md)
  and CLAUDE.md, "BYU supercomputer (ORC)".
- DAL and byu-vcl are MIT licensed; see [`../NOTICE.md`](../NOTICE.md).
