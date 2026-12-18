# Growth outreach drafts (integration pass, 2026-12-10)

Drafts only. Nothing here has been sent; Sterling reviews and sends.

| File | To (role) | BOM lines | What the answer settles |
|---|---|---|---|
| [`heatwave-102746-stage-heater.txt`](heatwave-102746-stage-heater.txt) | HeatWave Labs sales and applications | G11 (102746-01, 101689-01, 2 x 101470-03, 101471-01) | The dash number and clip groove for the stem clamp, the recess and bore depths, use and life in 1 atm H2 with C2H4 (POC-302), the lead and stem temperature at the clamp (RISK-309), price and lead time |
| [`accu-glass-stage-feedthrough.txt`](accu-glass-stage-feedthrough.txt) | Accu-Glass Products sales | G12 and its split lines (custom 100800, 100970, contacts, crimp tools, 100840, vented hardware and stock) | The three blind holes in the 100800, whether the 100970 ships with contacts, the 16 AWG crimp and its pull force (POC-302), the contact seats, the 100970's outline against its STEP, the 250 °C ratings in hydrogen, price and lead time |
| [`kurt-j-lesker-vacucad-questions.txt`](kurt-j-lesker-vacucad-questions.txt) | Kurt J. Lesker technical support (issue 45, 2026-12-11) | growth G23, G39, G42, G43, G110, G116; in-situ C13, C31; the mechanical in-situ probe (QF50XQF40, QF40-150-C) | Which of Lesker's VacuCAD files or drawings matches what ships: QF50XQF40's length, QF40-150-C's groove, VZCUA38's ID, C41411000's heights, a detailed QF25-100-C, and STEP files for the five parts that offer none. CAD questions only: no quote and no order |
| [`mks-248d-cad-questions.txt`](mks-248d-cad-questions.txt) | MKS Instruments applications support (issue 59, 2026-12-11) | growth G46 (0248D-10000SV) | Whether the 248D page's 248A file shows the 248D (coil, coil nut), which 1/4 in. fitting ships (hex size, nuts and ferrules), a STEP for the exact part, and whether the 248D works as a downstream valve. CAD and application questions only: no quote and no order |
| [`quartz-window-tube-rfq.txt`](quartz-window-tube-rfq.txt) | A quartz glassblowing shop's sales or engineering desk (issue 84, 2026-12-16; candidates in `design/growth/options/tube-section/sourcing/`) | growth GC03, GC03W | Whether a shop can fuse two polished 3 mm flat windows into the 50/44 mm tube with 2 um or less thickness variation over the camera field, the vacuum and bake rating of the joints, price for 1 and 2 pieces, lead time, and the alternatives they would make instead. Budgetary quote, not a purchase order |

## Notes for Sterling (not part of the messages)

- **Source of the questions:** `open_questions` and `accu_glass_questions` in
  [`cad/library/heatwave-labs/102746/part.yaml`](../../cad/library/heatwave-labs/102746/part.yaml)
  (fidelity task 9), plus the in-gas rating of the 250 °C parts (RISK-309).
- **Not in `outreach/vendors/`:** these are part quotes for one subsystem, like
  `outreach/robotics/` and `outreach/mechanical/`, so `vendors/check_vendors.py` and
  `vendors/vendors.csv` do not cover them. They still carry its asks: product, custom work, price,
  capabilities, precedent (HeatWave), lead time, where made, and "not a purchase order".
- **HeatWave has no per-part page:** the 102746 is listed on its substrate-heater page
  (`https://www.cathode.com/h_uhv.htm`), so the draft names the website only.
- **Accu-Glass's files:** its outline drawings are marked proprietary, so nothing of theirs is
  committed; the questions cite only part numbers and dimensions.
- **Dates:** the reply dates match the other drafts (December 22, January 8). Change them if BYU's
  internal routing deadline needs the answers sooner.
