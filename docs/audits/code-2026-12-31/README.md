# Code-level audit of the optimizer, the digital twin and the control software (issue 116, 2026-12-31)

Pinned to `main` at `c0fa957`. In progress: this file is filled in as each part finishes. Simulated and preliminary
throughout; nothing here was run on hardware or on ORC.

## Status

| Scope | State |
|---|---|
| 1. The optimizer (`engine.py`, `acqopt.py`, `policies.py`, `policy_loop.py`, `surrogates.py`, `seeding.py`) | in progress |
| 2. The comparison (`standin.py`, `search_fix*.py`, `stall/`, `bench.py`) | in progress |
| 3. The twin's truth and lab model | reader running |
| 4. Reruns and records | reader running |
| 5. The control software | reader running |
| 6. Physics numbers that reach the videos or the proposal | reader running |

## Checked so far and found correct

Scripts are in [`scripts/`](scripts/); each prints the numbers quoted here.

- **The sparse GP's scores equal BoTorch's on a problem where the answer is known** (`scripts/acq_check.py`). With every
  point used placed in the inducing set, the inducing-point model is the exact GP, so BoTorch 0.18.1 on a `SingleTaskGP`
  with the same hyperparameters gives the reference:
  - posterior mean and variance at nine stripes: largest difference 1e-11 and 8e-13;
  - qNIPV of a run's three stripes against `qNegIntegratedPosteriorVariance`: relative difference 1e-12;
  - greedy conditioning: the score of a second run given the first, plus the first's score, equals BoTorch's joint value
    of both runs (0.03344220 both ways);
  - log EI against `LogExpectedImprovement` and UCB against `UpperConfidenceBound` (beta 4), best stripe: equal to the
    8 digits printed;
  - noisy log EI (128 fixed draws) against a brute-force estimate from a million draws and against `qLogNoisyExpectedImprovement`
    (4,096 draws): within 0.004 ln units of the brute force, as close as BoTorch's;
  - autograd gradients of all five scores against central differences: 1e-9 or better;
  - the torch stripe maps (`engine.stripes_t`, `acqopt.stripes_t`) against `to_unit(stripes(from_unit(U)))`, including
    at the clip: 3e-16.
- **A failed hyperparameter fit is swallowed in `engine.fit_hypers`** (`except Exception: pass`), but on 30 fits of
  Sobol data (7 to 130 runs, 6 seeds) none failed (`scripts/fit_fail.py`). Counts from full one-year campaigns follow.

## Findings

To come.
