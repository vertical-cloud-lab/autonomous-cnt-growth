# Hand-offs from run 11 (MLIPs): changes outside `simulation/mlip/`

Run 11 edited only `simulation/mlip/`. These are the changes it would make elsewhere, for the integration
pass and for Rob and Sterling to accept or reject. Nothing here is decided.

1. **`simulation/plan.md`, section 3, row K (machine-learned potentials).**
   - Verdict: from "later, if Rob wants a mechanism aim" to "year 1 for carbon-only questions". DeepCNT-22
     (Hedman et al. 2024) runs today and has the lowest energy error on DFT data from CNT growth (three
     ORB v3 models have lower force errors).
     H-containing chemistry stays later and needs fine-tuning.
   - Scale and cost: "GPU-days per trajectory" becomes about 220 L40S GPU-hours for the first round
     (`orc/README.md`, sized before the smoke test), after a 1.5 GPU-hour smoke test (J0) that measures
     the real speeds and rescales the table.
   - Validation column: point to `results/benchmark_table.md`.
2. **`simulation/plan.md`, section 1, short answer 4** ("ML-potential MD at microseconds would use ORC's
   L40S GPUs (not sized here)"): sized now. About 220 GPU-hours for J0 to J3 and the J1x cross-check;
   the k = 0.5 per ns runs (Hedman's rate) are 106 of them. The gated ORC session's brief is
   `simulation/mlip/orc/BRIEF.md`: J0, then J1a, J3 and J1x (about 26 GPU-hours) without asking.
3. **`simulation/plan.md`, section 1, short answer 6, and section 5 ("The force-field risk").** Add the MLIP
   version of the warning: no tested potential handles Fe-C-H at DFT accuracy.
   - Every foundation potential underestimates the C migration barrier in bcc Fe. The best are 0.67 to
     0.73 eV against 0.86 eV in DFT, which makes C diffusion 4 to 8 times too fast at 800 C.
   - DeepCNT-22 has no hydrogen at all.
   - Results from either need the caveats in `science_case.md`.
4. **`simulation/orc/HANDOFF-orc.md`**: add a row for the MLIP GPU jobs: `simulation/mlip/orc/`, J0 smoke
   first, about 220 GPU-hours, with the brief in `simulation/mlip/orc/BRIEF.md`. The MLIP jobs share the
   repo's clone on ORC (`~/autonomous-cnt-growth`) and work in `~/cnt_hpc/mlip`.
5. **`requirements/questions.yaml`, SQ-01**: under `measurements`, the supply sweep and timed C2H4 cut in
   `science_case.md` ("The discriminating experiment") are what separate encapsulation (M1) from
   catalyst loss (M2). They need:
   - the preheat or C2H4 partial pressure set independently of substrate temperature at six or more
     levels (SQ-31 already asks for the preheat);
   - in-situ mass with height, to convert growth rate to carbon atoms per particle per second.

   No new requirement is proposed. The existing height and mass requirements (SQ-01's measurement list)
   cover it.
6. **`requirements/risks.csv`**: a project risk for the integration pass to number. "The mechanism
   simulations (MD with machine-learned potentials) rest on potentials that are either carbon-only
   (DeepCNT-22) or 15 to 20 % soft on the barriers that set carbon diffusion (foundation potentials)."
   - Mitigation: the fine-tuning plan in `README.md` (about 2,000 to 7,000 new DFT structures,
     stage-gated).
   - Fallback: report trends only, as the plan already says for ReaxFF.
7. **`decisions/decisions.csv`**: record the potential choice proposed in `README.md`, section 2, as
   "proposed" (Sterling or Rob to accept): J1 DeepCNT-22; J1x ORB-v3-c-inf-MPA and GRACE-2L-OMAT; J2
   GRACE-2L-OMAT (the only one with the C2H2 scission barrier within tolerance; Academic Software
   License, non-commercial); J3 DeepCNT-22 and GRACE-2L-OMAT.
8. **`docs/overview.md`, open questions**: one new question for Rob. "Is a mechanism aim (why one catalyst
   particle stops, with MD) wanted in the proposal? If so, budget the DFT labeling for fine-tuning:
   about 20,000 core-hours for a 200-structure pilot, up to about 0.5 M core-hours for the full set, on
   ORC CPU nodes, plus about 220 GPU-hours." If not, J1 and J3 alone (DeepCNT-22, about 180 GPU-hours)
   still give the encapsulation threshold.
9. **Run 8 (ReaxFF)**: `bench/bench_static.py` computes the same quantities as run 8's force-field
   screen (C in bcc Fe, C migration, Fe3C, surfaces). Run 8 chose Islam et al. 2016 (C/H/Fe;
   `simulation/md/README.md`, section 1), whose C migration barrier (0.39 eV) is as low as DeepCNT-22's.
   - Running run 8's chosen `ffield` through `bench/calculators.py` (an ASE `LAMMPSlib` entry; the
     `lammps` env exists) would put ReaxFF in the same error table.
   - Run 11 did not do it, to stay out of run 8's choice.

10. **`worklog.md` (root)**: an entry for run 11's two sessions, from
    [`worklog.md`](worklog.md) in this folder (kept here while the wave's runs work in parallel).
