# Hand-offs from run 6 (forest mechanics)

Run 6 edits only `simulation/forest-mechanics/`. These are the changes it proposes elsewhere, for
the integration pass. Each gives the target file, the exact change, and the reason with the number
behind it. All numbers are simulation, not yet validated against this instrument's own measurements
(POC-501, POC-503).

## Requirements (`requirements/requirements.yaml`)

1. **REQ-505, `result_note`** (now `null`). Set to: "Simulation (run 6,
   simulation/forest-mechanics/out/sizing/tables.md): the 1 N and 10 N ranges cover buckling onset for
   flat punches up to 1 mm on soft and LPCVD forests and up to 0.5 mm on floating-catalyst forests (20x
   noise or more). Compressing a dense floating-catalyst forest (Raney 0 % H2 class) to 80 % strain
   takes 37 to 70 N on a 1.5 mm pillar, and a 2 mm punch on it takes 5 to 23 N. The elastic loading of a
   0.05 mm forest spans only 1 to 5 um, so the 0.2 um displacement resolution must be measured at the
   punch, not at the stage." **Reason:** the 10 N range does not reach 80 % strain on dense forests
   wider than about 0.6 mm. **Decision for Rob and Sterling** (also a candidate for `docs/overview.md`
   section 7a): limit dense specimens to about 0.6 mm or 50 % strain, or add a 100 N cell (the M01
   stage is specified for 25 N or more).
1b. **REQ-501, `result_note`** (in situ, at temperature). Set to: "Simulation (run 6): with the forest's
   modulus and buckling stress at 0.23 to 0.30 of room temperature at 750 C (Bhowmick 2018, dense
   interconnected pillars in vacuum, via Run 10; a trend only), buckling onset under a 0.25 mm punch is
   1.6 to 13 mN on soft and LPCVD forests, 20x the 1 N cell's noise or more; a 0.1 mm punch is not
   (0.25 to 0.8 mN on the softest class)." **Reason:** REQ-504 lists 0.1 mm punches; in situ they
   resolve only denser forests.
2. **REQ-506, `result_note`.** Set to: "Simulation (run 6): 0.1 um amplitude gives 0.7 to 6.5 mN on a
   1 mm punch or 1.5 mm pillar of a 1 mm forest (14 to 130x the 1 N cell noise); 15 um gives 0.1 to 1 N.
   With the 1 N cell's stiffness assumed from a 50 to 150 um full-scale deflection and a 20 to 100 g
   moving mass, the load train resonates at about 40 to 160 Hz, inside the 0.1 to 100 Hz band.
   Confirm the cell's stiffness; above about a third of the resonance, read force through a dynamic
   model or use the stiffer 10 N cell." **Reason:** a resonance inside the band distorts amplitude
   and phase, which is what the oscillation test measures.
3. **REQ-507, `result_note`.** Set to: "Simulation (run 6, CalculiX, simulation/forest-mechanics/out/bending/):
   on 25 um foil an as-grown forest adds 0 to 68 % to the four-point stiffness (0.1 to 1 mm tall,
   in-plane modulus 0.01 to 10 MPa); the bonded-composite formula overestimates this 1.1 to 3.2x because
   the forest shears. Resolvable (3x noise at 100 um deflection) needs about +6 % on 25 um foil and
   +0.8 % on 50 um foil. An infiltrated patch saturates the load-point stiffness (4 and 16 GPa differ by
   under 2 %), so read the curvature inside the inner span (deflection between the inner rollers)."

## Risks (`requirements/risks.csv`, mechanical block)

Three new rows (next free ids after RISK-524; wording for the integration pass to fit the register's
columns and BYU risk matrix):

- **RISK-525, project/test:** displacement burst after the stress peak. Cause: on soft forests a large
  punch on a thin forest unloads faster (2 mm punch, 0.2 mm class S forest: 280 kN/m) than the load
  cell is stiff (assumed 7 to 200 kN/m). Effect: the post-peak branch is lost and the punch overshoots
  into the forest. Controls: punches of 0.5 mm or less on soft forests under 0.5 mm, displacement read
  at the punch, a stiff cell for onset studies. Verified by POC-501.
- **RISK-526, project/test:** load-train resonance inside the REQ-506 band (40 to 160 Hz estimated).
  Controls: confirm the cell stiffness (vendor question below), limit the frequency, or model the
  train. Verified by POC-501.
- **RISK-527, project/test:** an infiltrated forest patch curls the foil on cool-down: 1.4 % mismatch
  strain (carbon 2e-6/K against 304 at about 18e-6/K, 900 to 20 C) gives a curvature radius of 4 to
  34 mm (elastic; the foil yields first), a 0.8 to 7 mm rise over a 15 mm strip. Effect: strips do not
  sit flat in the bend fixture; the layer may delaminate. Controls: measure each strip's shape before
  bending, use 50 um foil, coat both faces or a centered patch only. Verified by POC-503.

## Mechanical module (`design/mechanical/`)

4. **`README.md`, item 6 ("Rob's foil bending")**: replace "It can be resolved only if the forest's
   in-plane modulus is above about 0.05 MPa (0.5 mm forest)." with "In CalculiX, which includes the
   forest's shear compliance, a 0.5 mm forest is resolvable on 25 um foil at 100 um deflection only if
   its in-plane modulus is about 1 MPa or more (about 0.3 MPa at 0.4 mm deflection, where the forest's
   top stays below 1 % strain); the bonded-composite estimate is 1.6 to 3.2x too optimistic for forests
   0.5 mm and taller (simulation/forest-mechanics/out/bending/)." **Reason:** the hand calculation
   assumes perfect bonding through a layer whose shear modulus is 0.01 to 1 MPa.
5. **`README.md`, item 7**: after "needs 0.04 mN to 16 N", add "(calibrated classes, simulation: 1.1 mN
   to 12 N at onset, up to 23 N at 30 % depth; 37 to 70 N to compress a 1.5 mm dense pillar to 80 %)".
   Add after the stiffness sentence: "The cells' own stiffness (not on the maker's page; assumed 7 to
   200 kN/m) is below the stiffest contacts, so displacement must be read at the punch."
6. **`vendor-questions.md`, Transducer Techniques**: add "What are the full-scale deflection (or
   stiffness) and the unloaded natural frequency of the GSO-100 and GSO-1K?" **Reason:** sets RISK-525,
   RISK-526 and the REQ-506 frequency range. Draft only; Sterling sends.
7. **`calc/sizing.py`, bending section**: note that `composite_EI` assumes perfect bonding and
   overestimates as-grown forests by 1.1 to 3.2x; or read the factor from
   `simulation/forest-mechanics/out/bending/bending.csv`.

## Simulation wave

8. **`simulation/worklog.md`**: append "Run 6 (forest mechanics), 2026-12-11, 05:21 to about 10:00
   UTC: four forest classes calibrated (Hutchens, Lu, Raney 50 % and 0 % H2), blind check against Lu
   2012 flat-punch indentation (0.50 to 0.62 MPa against 0.50 to 0.60 MPa), sizing of the cells, stage
   and frame, CalculiX foil bending and cool-down curl, animation LBn3Eg3URN0 (unlisted). Details in
   simulation/forest-mechanics/WORKLOG.md."
9. **Run 9 (mesoscale)**: class S's calibrated front (collapsed folds spreading up from a base 3.6x less
   dense than the top) and the Poelma 2014 area scaling (force proportional to area^1.02) are checks for
   the mesoscale compression runs.
10. **Run 10 (validation data)**: the Pathak 2013 cycles were used (out/cyclic/): they show the punch
    adhering to the forest (unloading reaches -0.07 MPa), worth a note in that dataset's README.
    `forest_mechanics_temperature.csv` (25 to 750 C) was used only for the 750 C knock-down (0.23 to
    0.30 of room temperature) in the in-situ sizing; a hot-indentation model of these forests is the
    next step.

## Outside the repo (Sterling)

11. **YouTube**: add video LBn3Eg3URN0 (unlisted) to the playlist "Autonomous CNT growth instrument:
    design progression". The repo's upload token cannot edit playlists.
12. **Edison**: the key was refused at login (403) at 05:36 and again at 09:10 UTC; rerun `literature/edison/edison_tasks.py` in a
    later run and commit the trajectories.
