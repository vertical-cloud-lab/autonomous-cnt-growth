# POC-204: how much grows off the alumina pattern, across the iron range?

| | |
|---|---|
| Subsystem | substrate |
| Status | planned; needs no new equipment |
| Owner | to be named; plan drafted by Claude (agent), 2026-12-30 |
| Traces to | REQ-201, REQ-202, DEC-205 |

## Decision this supports

DEC-205 proposes patterned alumina under blanket iron. Growth without alumina is minimal in Rob's experience and in
Turner 2008 (2 nm Fe). This test puts a number on it across the iron range the loop would use, and gives the proposal a
first image. It is not a gate for the concept as a whole, but the 7 nm film decides whether it also covers thick iron:
the group's patterned growth works best at 7 to 8 nm (Allen et al. 2026, doi:10.1116/6.0005371, p. 1), and the published
contrast found so far stops at about 3 nm (Noda et al. 2007, arXiv:0704.0915). If 7 nm fails the limit below, thick films
need patterned iron (a shadow mask, or lift-off outside the module).

## Question and limits (agent-proposed, Rob to set)

| Criterion | Limit |
|---|---|
| Mat height off the pattern, against forest height on it | at most 5 % |
| Height of a 1 mm pillar against the blanket coupon in the same run | reported, no limit |
| Edge of a 0.1 mm pillar straight over its height | no visible lean in SEM |

## Method

1. Pattern 50 nm Al2O3 on silicon with only its native oxide (pillars of 1, 0.5, 0.25 and 0.1 mm); keep one blanket wafer.
2. Put 1, 2, 4 and 7 nm of iron over the whole surface, in one run each, with a witness for thickness.
3. Grow one patterned and one blanket piece side by side with BYU's 750 C ethylene recipe; 3 runs each, random order.
4. Measure height on and off the pattern by SEM.

If the iron comes from BYU's thermal evaporator, the test says nothing about sputtered iron. Repeat one thickness with
sputtered iron if a tool is available.

## Safety

As POC-303: existing furnace procedure for H2 and C2H4, nanotube handling in a hood, cleanroom rules for resist.

## Results

Not run yet.
