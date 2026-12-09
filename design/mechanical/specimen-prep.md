# Specimen preparation: what the mechanical tests ask of the growth side

Written 2026-12-09 (issue 21). These are requests to the growth child (`design/growth/`) and to Rob's
group's catalyst process, not decisions; each needs Rob's or the growth child's answer.

## 1. Grow every specimen to its final shape

Cutting a forest after growth damages it and releases nanotubes (RISK-505). So the catalyst is
patterned (shadow mask or BYU's photolithography for carbon-nanotube-templated microfabrication)
and every specimen comes out of the reactor ready to test:

| Test | Specimen | Why this shape |
|---|---|---|
| Flat-punch compression (SQ-53) | forest pillars 1.5 mm square on a silicon chip, tested with a 2 mm punch | a punch wider than the pillar compresses it uniformly (as in micropillar compression) |
| Indentation and penetration profile (SQ-52, SQ-53) | a full 8 mm chip, or squares of 4 mm and more | spots spaced at least 3 punch diameters apart and from the edge (RISK-512) |
| Four-point bending (SQ-55, SQ-54) | 304 foil strip 5 mm by 25 mm, forest only on the middle 5 mm | the loading and support rollers touch bare foil only (REQ-507); Rob's three-point version would put the loading nose on the forest |
| Reed resonance (SQ-54, SQ-55) | 304 foil reed 4 mm by 20 mm (15 mm free), forest patch 5 mm long | the patch near the root makes the reed sensitive to the forest's **stiffness**, near the tip to its **mass**; one of each, plus a bare reference reed, separates the two (calc/out/reed_resonance.png shows a single reed mixes them) |
| In-situ probe (SQ-51, SQ-52) | 8 mm chip with a 4 mm catalyst square facing the punch | fits the quartz cup (cad/model.py) |

## 2. Measure every foil specimen bare first (paired measurements)

Shim stock's thickness tolerance is a sizable fraction of 25 um, and bending stiffness goes as the
cube of thickness, so strip-to-strip scatter in a bare foil's stiffness is tens of percent: far more
than a soft forest adds (calc/out/foil_bending_share.png). Each strip and reed is therefore measured
before catalyst deposition (thickness at 5 points, mass, four-point stiffness, resonance and damping)
and again after growth and after infiltration; only the change is used. The reed's bare resonance
can be read in the reactor at temperature before the growth gas flows, so its baseline includes the
temperature and gas damping.

## 3. Growth on stainless foil is its own process

- A barrier (alumina, as on silicon) under the iron catalyst keeps iron, chromium and nickel from the
  steel from mixing with the catalyst; uncoated stainless can seed growth itself, which is a
  different process. POC-503 grows foil and silicon side by side and compares height, density and
  structure (RISK-514).
- 304 expands more than six times as much as silicon (about 17 vs 2.6 ppm/K), so a foil with a
  coating on one side curls on cooling. Coat both sides with the barrier (catalyst on one), clamp the
  foil flat in a quartz frame during growth, and record the curl (POC-503 limit: under 1 mm over 20 mm).
- Rob's foil-bending idea assumes the forest is the only thing that changes; the barrier and catalyst
  layers stiffen the strip too. Measure a strip with barrier and catalyst but no growth (a run with no
  carbon gas) as the control.

## 4. Infiltrated and un-infiltrated from the same run

The debrief expects testing to be easier on infiltrated forests (03:45). To compare them fairly, half
of a run's specimens should leave before infiltration and half after, from the same growth: either the
robot pulls carriers between the two steps (if the reactor allows it) or the specimens are grown in
two identical runs, one infiltrated. Mass before and after infiltration gives the deposited mass,
which ties into the porosity question (debrief, 03:33).

## 5. Handling and environment

- Nothing touches the forest: carriers hold the chip or foil by its edges (pocket and spring clip);
  the robot handles carriers only (REQ-510).
- From the end of growth to the test, specimens stay in dry inert gas, and the time and humidity are
  logged (REQ-512): water and solvents densify forests, and air exposure may change the contacts
  between tubes (literature review, question 6).
- Each carrier has an id; the specimen's record links the growth recipe, the in-situ data, every test
  and later SEM images (REQ-102 on PR 15's branch: one open record per run).
- After testing, the chip goes to an SEM stub by hand for imaging the tested spots; the carrier's pocket
  must let a person lift the chip without touching the tested area.

## 6. Throughput

One growth run can carry several pillars, strips and reeds. The at-line station tests a pillar in a few
minutes; a run's worth of specimens in under an hour leaves room for one growth run per few hours,
which is the pace the closed loop (SQ-53) needs. The in-situ probe sees one spot per run unless the
reactor gives the sample carrier a rotation or the probe an offset (open question for the growth child).

## Questions for the growth child and Rob

1. Can catalyst be patterned on 25 and 50 um 304 foil with the same tools as on silicon (shadow mask)?
2. Can the reactor hold a chip with its face toward the downstream end cap (the probe's axis), and a
   reed clamp beside it?
3. Can the robot pull carriers between growth and infiltration, or are they two runs?
4. Is a view port over the reeds possible in the furnace (the in-situ child may need one too)?
