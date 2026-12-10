# Proof-of-concept tests: mechanical testing module

Plans written 2026-12-09 by Claude (issue 21), before any data, from the proof-of-concept-tests skill.
They sit under `design/mechanical/poc/` because this task's paths are `design/mechanical/`; the
integration pass may move them to the repo's top-level `poc/`. Ids POC-501 to POC-599 are this
module's. Every pass criterion is **agent-proposed** until Rob or Sterling accepts it.

## Which decisions need a test (ranked)

| Open decision | Cost to reverse | Uncertainty | Test |
|---|---|---|---|
| A probe inside the growth zone (bellows, cold-end load cell, quartz pushrod) vs testing only at-line after transfer | high: reactor end cap, flanges, procedures and the EHS review all change | high: no drift, temperature or force-noise data for a pushrod in a CVD furnace; precedent unclear (literature review) | [POC-502](POC-502-hot-pushrod-existing-furnace/plan.md) |
| Custom microforce frame vs a commercial nanoindenter for at-line tests; whether un-infiltrated forests can be tested at all (debrief, 03:45) | high: a commercial indenter is 150 to 400 thousand dollars (commercial-survey.md) | medium: forest compression is well published, but not on Rob's forests or with his infiltration | [POC-501](POC-501-indent-existing-forests/plan.md) |
| Bending forests on thin foil and the in-situ reed (Rob's foil idea); growth on stainless foil | medium: specimen format, catalyst process, a view port | high: the forest's in-plane stiffness is unknown (calc/out/foil_bending_share.png spans 0.01 to 10 MPa); growth on foil may differ from growth on silicon | [POC-503](POC-503-foil-bend-and-reed/plan.md) |
| Tip shapes (flat, square, sphere, wedge or needle) | low: tips are cheap and swappable | medium | inside POC-501; no separate test |
| Load cell model and DAQ | low | low: datasheets settle it | none: decide from datasheets (bom.csv) |

Order: POC-501 first (forests Rob's group already has, no gas, no heat), then POC-503 (a) and (b)
on the same bench rig, then POC-502 (heat, argon only, then growth gas only under an approved SOP).
All three fit before the January 2027 proposal if instrument time is found in December
(RISK-517; draft request in `outreach/mechanical/`).

## The bench rig the tests share

One bench rig, assembled from the at-line station's own parts so nothing is bought twice: the Z
stage (bom.csv M01), the 1 N and 10 N load cells (M02, M03), the bridge DAQ (M04), one laser
displacement sensor (M05), flat-punch blanks (M13), foil (M40, M41), the bend rollers (M15), on a
breadboard (M11). If BYU already has a suitable nanoindenter or a microforce tester
(commercial-survey.md, "BYU"), POC-501 uses it first and the rig is bought only if POC-501 passes.
