# Patch to LAMMPS `angle_style mesocnt` (stable 30 Sep 2026, update 1)

Found while validating `mesocnt` against beam theory (run 9, [`../mesocnt/validate_mesocnt.py`](../mesocnt/validate_mesocnt.py)).
Apply with `patch -p1 < angle_mesocnt_run9.patch` in the LAMMPS source tree;
[`../../orc/mesocnt-forest/build_lammps.sh`](../../orc/mesocnt-forest/build_lammps.sh) does it.

| Hunk | Stock behavior | Effect | Patched |
|---|---|---|---|
| `compute()`, harmonic branch | the force prefactor uses 1/sin θ clamped at 1/SMALL (SMALL = 0.001), so for bending below 1 mrad per node the force is dθ × 1000 instead of dθ / sin θ ≈ −1 | forces on nearly straight tubes are not the gradient of the energy: a 200 nm cantilever came out 43 times too stiff and CG minimization stopped with "linesearch alpha is zero"; Euler columns 5 to 7 times too stiff | exact dθ / sin θ with a series limit at θ → 180° |
| `read_restart()` | `theta0[i] = 180.0` (radians, while `coeff()` stores radians from degrees) | any run continued from a restart file bends every tube toward 180 rad | `DEG2RAD * 180.0` |
| `single()` | `dtheta < thetab` without `fabs`, and the buckled branch without `fabs` | `compute bond/local`-style per-angle energies wrong for negative dθ | `fabs`, as in `compute()` |

With the patch: cantilever within 0.02 % of 3EIδ/L³ (clamp half a segment low), post-buckling column
within 0.2 % of the elastica, axial stiffness exact (validation.json). Stock LAMMPS is used nowhere else
in run 9.

## Draft upstream issue (for Sterling; not sent)

Never posted from this repo. If Sterling wants to report it, this is a draft for the LAMMPS GitHub
issue tracker (or a pull request with the patch):

> **angle_style mesocnt: force prefactor clamped near 180 degrees; theta0 in radians lost on read_restart**
>
> In `src/MESONT/angle_mesocnt.cpp` (stable 30 Sep 2026, update 1), the harmonic branch of `compute()`
> computes the force prefactor with `s = 1/sin(theta)` clamped at `1/SMALL` (SMALL = 0.001). For nearly
> straight tubes (bending below 1 mrad per node, the common case for long CNTs) the prefactor becomes
> `-2 K dtheta / SMALL` instead of `-2 K dtheta / sin(theta)`, which tends to `+2 K` as dtheta → 0.
> The forces are then not the gradient of the energy. A clamped (10,10) tube, 200 nm long with 20 Å
> segments, displaced 15 Å at the tip comes out 43 times stiffer than 3EIδ/L³ with EI from the same
> preset, and CG stops with "linesearch alpha is zero". Using dtheta/sin(theta) with its limit at
> theta → 180° gives 0.01 % agreement. Separately, `read_restart()` sets `theta0[i] = 180.0` where
> `coeff()` stores radians, and `single()` lacks the `fabs()` used in `compute()`. A three-hunk patch
> and the test cases are attached (beam-theory checks for a cantilever, an Euler column and axial
> stiffness).
