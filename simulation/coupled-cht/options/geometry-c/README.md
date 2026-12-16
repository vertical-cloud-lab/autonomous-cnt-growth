# Option C's tube geometry as design variables, and condensation downstream of the growth zone (issue 84)

**Status (2026-12-16): in progress** (agent run started 08:03 UTC on branch `claude/option-c-geometry`, stacked on
PR 89's `claude/option-c-sweep`). Every result here will be simulated, agent-run and unmeasured.

PR 89's steady sweep ([`../sweep-c/`](../sweep-c/README.md)) found that ethylene breakdown, not heat transfer, sets
option C's operating window. Its 2 in. preheat tube holds the gas 3.5 to 4.2 s, which over-cracks the ethylene above
650 to 750 °C, and the 280 mm gap between the two furnaces lets the gas cool before the growth zone (agent-proposed
furnace wall profile). This folder treats the tube's geometry as design variables:

1. **Preheat geometry:** the preheat tube's bore and heated length, to separate "how hot" from "how long" at the
   1,000 to 1,700 sccm the growth side needs, with the pressure drop and flow regime of each.
2. **The gap:** today's 280 mm gap against a shorter gap, one multi-zone furnace on one tube, and an insulated or
   heat-traced gap at set temperatures, each bounded over the wall-profile uncertainty.
3. **Downstream of the growth zone:** where tars, PAHs, water and soot condense or deposit as the exhaust cools, how
   much per run, and where a hot outlet, a cold trap or a set cooling rate would put it. The gas-ends run on this
   issue owns the bubbler and exhaust hardware; this folder gives it the condensation numbers.
4. **Recommendation:** the best preheat geometry and gap arrangement, the CAD changes proposed and the BOM delta.

The transient run on this issue owns [`../transient-c/`](../transient-c/); this folder does not edit it.
