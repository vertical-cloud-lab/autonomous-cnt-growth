# Coupled model outputs

## Uniform zone against coupon size (for the substrate run, ping I)

> [!NOTE]
> **Final for this run (2026-12-13, 17 cases).** Steady 3D conjugate heat transfer results: gas flow and heat, all
> the solids and radiation solved together in OpenFOAM `chtMultiRegionSimpleFoam`. The cases are the five earlier
> ones, the 15 mm coupon, the preheater on (750 °C gas at the inlet), the eight-case sweep of gas mixture, flow and
> set points (`doe01` to `doe08`), and the same case on three meshes. The 2 in. heater with a matching heated field
> moved to ORC (`orc/BRIEF.md`).

**For sizing coupons:** on the current 1 in. heater, each coupon's coldest-to-hottest spread is:

- **10 mm coupon:** 7.5 K, so nearly all of its top is within ±5 K.
- **15 mm coupon:** 12.1 K; its middle 10 mm square is within ±5 K.
- **20 mm coupon:** 59.7 K; only its middle 8 mm square is within ±5 K.

Across the eight sweep cases the 20 mm coupon's ±5 K square runs from 7 to 13 mm. Two settings move it most. On
average over the sweep, replacing half the hydrogen with argon widens it by 3.5 mm, and raising the set point from 850
to 950 °C narrows it by 1.5 mm ([`doe/effects.json`](doe/effects.json)). In this eight-run design each main effect is
mixed with two-factor interactions, so read these as leads, not laws.

| Case (heater at 950 °C, coupon centered; BYU recipe A unless noted) | Coupon center | Range | ±5 K square | ±5 K circle | ±10 K square | ±20 K square |
|---|---|---|---|---|---|---|
| 20 mm coupon, quartz carrier, 1 in. button (as drawn) | 778.6 °C | 59.7 K | 8 mm | 12 mm | 12 mm | 15 mm |
| 20 mm coupon, SiC carrier | 729.4 °C | 41.0 K | 10 mm | 12 mm | 13 mm | 16 mm |
| 20 mm coupon, SiC carrier, 2 in. button with the 1 in. heated field | 729.9 °C | 32.0 K | 11 mm | 15 mm | 14 mm | 17 mm |
| 10 mm coupon, quartz carrier | 778.1 °C | 7.5 K | 9 mm | 9 mm | 9 mm | 9 mm |
| 20 mm coupon with a 1 mm forest, run 1's H₂/Ar 60/40 recipe | 773.0 °C | 55.3 K | 11 mm | 14 mm | 14 mm | 15 mm |
| 15 mm coupon, quartz carrier | 780.5 °C | 12.1 K | 10 mm | 14 mm | 14 mm | 14 mm |
| 20 mm coupon, preheater on (gas enters the cell at 750 °C; 5,100 iterations) | 778.4 °C | 60.9 K | 8 mm | 12 mm | 12 mm | 15 mm |
| 20 mm coupon, medium mesh (731k cells; the rest use 313k) | 779.8 °C | 62.7 K | 10 mm | 15 mm | 13 mm | 15 mm |
| 20 mm coupon, eight sweep cases (850 or 950 °C, 600 or 1200 sccm, mixtures in `doe/cases.csv`; preheated cases at 3,000 iterations) | 703.2 to 783.9 °C | 39.9 to 67.8 K | 7 to 13 mm | 10 to 18 mm | 11 to 15 mm | 14 to 17 mm |

Sizes are tested in whole millimeters inside the coupon, so a 10 mm coupon can show at most 9 mm and a 15 mm coupon
at most 14 mm.

[`uniform_zone.csv`](uniform_zone.csv) has one row per case, surface, shape and size:

- `surface`:
  - `coupon` is the coupon's top face.
  - `carrier` is the carrier's top face. It stands in for coupons larger than the 20 mm modeled, but a larger coupon
    would change the field somewhat.
- `shape`: a centered square of side `size_mm`, or a centered circle of diameter `size_mm`.
- `dev_K`: the largest deviation from that area's own mean temperature. A coupon of that size is uniform to ±5 K when
  `dev_K` ≤ 5.
- `range_K`: the maximum minus the minimum over that area.

[`uniform_zone_summary.csv`](uniform_zone_summary.csv) gives the largest size that meets ±5, ±10 and ±20 K for each
case.

**The first case (first row):**
- Recipe: BYU recipe A (500 sccm H₂ + 700 sccm C₂H₄, 1200 sccm in total).
- Heater layer at 950 °C, on the HeatWave 102746 1 in. button.
- 44 × 32 × 1.6 mm quartz carrier with a bare 20 × 20 × 0.5 mm Si coupon, both centered on the button.
- 1 atm, gas entering at 315 K through the preheat tube with the preheater off.

| Coupon (centered) | ±5 K | ±10 K | ±20 K |
|---|---|---|---|
| square, side | 8 mm | 12 mm | 15 mm |
| circle, diameter | 12 mm | 18 mm | 19 mm |

- **Coupon:** the center sits at 778.6 °C, 171 K below the heater layer. Across the whole 20 mm coupon the range is
  59.7 K, from 779.5 °C down to 719.8 °C at the corners. The corners lie 14.1 mm from the axis, beyond the button's
  12.7 mm radius, so the carrier under them overhangs the heater.
- **Heater:** 130.2 W.

Run 1 (CalculiX, gas treated as still) gave 778.6 °C at the coupon center for its H₂/Ar case with a forest; this
model gives 773.0 °C for the same inputs (last row of the table above).

**Convergence:** 3,000 iterations.
- Over the last 200 iterations the coupon center moved 0.2 K and a corner probe 1.2 K.
- The heater's 130.2 W matches the 124.0 W leaving through the outside walls and water coil to within 4.8 %. The rest
  goes into the gas leaving the cell, or is not yet converged.

**Mesh study** (the first case on three meshes: 136k, 313k and 731k cells; `out/mesh_study.csv`, method of Celik et
al. 2008):

- The coupon center converges: 769.8, 778.6 and 779.8 °C, extrapolated to 780.0 °C (GCI 2.0 K on the medium mesh).
  The heater's power converges to 130.19 W.
- The spread and the zone sizes do not converge in a straight line. The medium mesh gives a 3.0 K larger spread
  (62.7 against 59.7 K) and a 2 mm larger ±5 K square (10 against 8 mm) than the 313k mesh the sweep uses.
- So treat the table's spreads as up to 3 K low, and its ±5 K sizes as up to 2 mm small, until ORC repeats the study
  on cleaner meshes.
- The medium mesh has 122 cells beside two of the stage's posts, 38 to 48 mm below the coupon, where the gas speed runs
  away (up to 1,360 m/s; 99.9 % of the gas stays below 0.81 m/s). They are far from the coupon but could still bias
  the medium mesh's numbers, so ORC's brief asks for the mesh to be fixed there before the study is repeated.

Rebuild: `python cht/case.py '<spec json>'`, then `python cht/post.py <case>` and `python cht/zone_table.py` (case
specs in `out/cht/<case>.json`).
