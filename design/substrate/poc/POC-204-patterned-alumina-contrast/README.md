# POC-204: do the openings stay clear, and does sputtered iron grow like evaporated iron?

| | |
|---|---|
| Subsystem | substrate |
| Status | optional before the January 29, 2027 deadline ([list](../../../../proposal/optional-experiments.md)); needs no new equipment if a sputter tool with an iron target is available at BYU |
| Owner | to be named; plan drafted by Claude (agent), 2026-12-30 |
| Traces to | REQ-201, REQ-202, REQ-206, DEC-205 |

## Decision this supports

**A gate for DEC-205, after the proposal.** It has to be answered before the module's design is fixed, not before the proposal goes in.
The proposal must not assume a result. The module puts blanket iron over patterned alumina, while the group's collimators and chromatography
plates use patterned iron. Patterned, infiltrated forests are the main use, so the openings must stay clear at the iron
thicknesses and feature sizes those devices use. Turner 2008 saw a sparse mat on oxide with 2 nm of iron, and the published contrast
for sputtered iron stops at 3 nm (Noda et al. 2007, arXiv:0704.0915), below the 4 to 8 nm the devices use. The same samples also
give the numbers missing from Pei et al. 2011 (doi:10.1166/nnl.2011.1195), which reported slower growth on sputtered iron.

## Question and limits (agent-proposed, Rob to set)

| Criterion | Limit |
|---|---|
| Nanotubes in the openings, seen in SEM from above | none crossing an opening; area covered at most 1 % |
| Wall width at the top and base, against the same mask with patterned iron | within 10 % |
| Height on sputtered iron, against evaporated iron in the same run | reported, no limit |
| Openings after 10 min of carbon infiltration | as clear as with patterned iron |

## Method

1. One simple pattern: a grid with 25 um openings and 4 um walls over the whole coupon, and nothing else on it.
2. Make four kinds of coupon on silicon with native oxide and 50 nm of Al2O3: patterned alumina under blanket iron, and blanket alumina
   under patterned iron (the group's lift-off), each with sputtered and with evaporated iron.
3. Use 4 nm of iron, then 7 nm. Check every thickness on a plain witness coated at the same time.
4. Grow the four kinds side by side with BYU's 750 C ethylene recipe, 3 runs at each thickness, random order. Stop some at about 50 um
   and some at about 500 um.
5. Infiltrate one set at 900 C for 10 min. Measure height, wall width and openings by SEM.
6. If the grid passes, repeat with one more pattern: 4 um walls with 5 um channels.

That is 24 coupons for the first pattern (4 kinds, 2 thicknesses, 3 runs), plus 4 to infiltrate.

If patterned alumina fails and patterned iron passes, use the fallback in the module's README (resist on the coupon, lift-off after the iron
has been measured).

## Safety

As POC-303: existing furnace procedure for H2 and C2H4, nanotube handling in a hood, cleanroom rules for resist and solvents.

## Results

Not run yet.
