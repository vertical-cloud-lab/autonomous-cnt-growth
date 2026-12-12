# Coupled model outputs

## Uniform zone against coupon size (for the substrate run, ping I)

> [!NOTE]
> **First converged case; this table will be updated.** These are steady 3D conjugate heat transfer results: gas flow
> and heat, all the solids and radiation solved together in OpenFOAM `chtMultiRegionSimpleFoam`. Validation, the
> mesh study and the stage variants (SiC carrier, 2 in. button, other coupon sizes) are still to come.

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

**First case:**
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

Run 1 (CalculiX, gas treated as still) gave the same 778.6 °C at the coupon center for its H₂/Ar case with a forest.
The validation case that matches run 1's inputs is running now.

**Convergence:** 3,000 iterations.
- Over the last 200 iterations the coupon center moved 0.2 K and a corner probe 1.2 K.
- The heater's 130.2 W matches the 124.0 W leaving through the outside walls and water coil to within 4.8 %. The rest
  goes into the gas leaving the cell, or is not yet converged.

Treat sizes as ±1 mm until the mesh study is in.

Rebuild: `python cht/case.py '<spec json>'`, then `python cht/post.py <case>` and `python cht/zone_table.py` (case
specs in `out/cht/<case>.json`).
