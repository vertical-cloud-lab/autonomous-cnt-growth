# Option C's growth section: round, rectangular or rounded-rectangle quartz?

Issue 84 (Sterling's question of 2026-12-16): for in-situ imaging in option C's hot-wall tube
([`../README.md`](../README.md), PR 87), should the growth section be a rectangular or rounded-rectangle quartz
tube instead of a round one? Work in progress on branch `claude/option-c-tube-section`; everything here is
agent-proposed and simulated unless a source says otherwise.

## The six sections compared

| | Section | What it is |
|---|---|---|
| 1 | Round, external imaging | the 50 x 44 mm round tube, imaged through its curved wall at the furnace slots |
| 2 | Round with inset flat windows | flat polished plates fused into the round wall at the two slots only |
| 3 | Fully rectangular | rectangular fused-quartz tubing (sharp corners) through the growth furnace, round ends fused on |
| 4 | Rounded rectangle | rounded-rectangle tubing or a section with large corner radii, round ends fused on |
| 5 | Square section fused in (PR 87 as drawn) | 50 x 50 mm, 3 mm wall, 70 mm long, closed at each end by a wall with the round bore through it |
| 6 | End-on | camera along the tube's axis through an end window (Robofurnace's way) |

The camera looks along y and measures height along z. A round tube's wall curves in exactly that plane, so it
acts as a lens on the height axis, while a flat wall does not.

## Plan

Imaging (ray trace), heat flow (the coupled model at PR 89's operating window), stress (CalculiX), sealing,
the load lock and robot, fouling, sourcing, then a recommendation with CAD, BOM delta, risks, requirements and a
proposed decision. Results follow as they land.
