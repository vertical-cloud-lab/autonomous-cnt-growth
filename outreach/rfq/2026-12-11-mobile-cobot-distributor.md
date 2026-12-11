# DRAFT, NOT SENT: request for a budgetary quote and lead time, MiR MC250 mobile cobot with a UR12e-1300, charger and commissioning

| | |
|---|---|
| Status | Draft for Sterling to review and send. The agent has not contacted anyone. |
| To | A MiR / Universal Robots authorized distributor or integrator serving Utah (sales; from the MiR and UR distributor finders). Personal names and addresses go in `private/`, not here. |
| BOM lines | R1, R11, XR1, R1a, R1b, R2, R1d, R13, R14 |
| Drafted | 2026-12-11, issue 51 (BOM audit) |
| Reply needed by | January 6, 2027 (the NSF MRI window is January 4 to 29, 2027) |

---

**Subject:** Budgetary quote and lead time: MiR MC250 mobile cobot with a UR12e-1300, charger and commissioning (BYU, NSF instrumentation proposal)

Hello,

We are preparing a National Science Foundation Major Research Instrumentation proposal at Brigham
Young University for an automated instrument that grows carbon nanotube forests and characterizes
them while they grow. A mobile arm carries small sample carriers (about 12 g) between the growth, weighing and testing stations in one room, docking to VL-markers.

Could you send an itemized budgetary quote for the items below, valid through at least March 31,
2027? NSF asks for representative itemized quotes with the proposal. This is not a purchase order
and makes no commitment to buy.

| Line | Item | Part number | Qty | What it must meet |
|---|---|---|---|---|
| R1 | Mobile cobot: UR12e-1300 arm on a MiR250 base (MiR MC250 package) | MC250 with UR12e-1300 (named UR10e on MiR's sheets), MiR250 (non-ESD) | 1 EA | MiR250 AMR (250 kg payload, 800 x 580 x 300 mm, docking to VL-marker +/-3 mm and +/-0.5 deg) with a UR12e-1300 arm (12.5 kg, 1300 mm reach, +/-0.05 mm repeatability, EN ISO 10218-1), top module with arm power and controller, integrated e-stop and status lig... |
| R11 | MiR Charge 48V automatic charging station | MiR Charge 48V | 1 EA | 100-240 VAC in, 48 V out (up to 35-40 A), about 1 h full charge for MiR250; 21 kg |
| XR1 | Integration, commissioning and training by the distributor or integrator | service: site survey, mapping, docking, safety check, 2 days of training | 1 lot | site survey, map, dock and marker setup, safety configuration check, 2 days of training |
| R1a | OPTION (build-up or fixed arm): UR12e-1300 arm with CB7 controller and TP7 pendant | UR12e-1300 | option (1) EA | 12.5 kg payload, 1300 mm reach, 33.5 kg with cable, IP54, 0-50 C ambient (reduced performance above 35 C), PolyScope X |
| R1b | OPTION (build-up): MiR250 autonomous mobile robot | MiR250 | option (1) EA | 250 kg payload; 800 x 580 x 300 mm; 94 kg; 2.0 m/s; up to 13 h runtime at max payload; docking to VL-marker +/-3 mm, +/-0.5 deg; ISO 3691-4 (with listed exclusions), RIA R15.08-1; IP21; 5-40 C |
| R2 | Parallel gripper: Robotiq Hand-E kit for UR e-Series (HND-ES-UR-KIT with the GRP-ES-CPL-077 coupling) | HND-ES-UR-KIT | 1 EA | HND-GRP gripper; GRP-ES-CPL-077 coupling for the UR12e's female tool connector (ISO 9409-1-50-4-M6; 4 x M6 low-head screws and the Ø6 dowel supplied); HND-TIP-START-KIT (8 x M3 x 8 screws, 6 x M2 x 6 dowel pins); HND-SCREW-KIT (4 x M5 x 25 and lock washers)... |
| R1d | OPTION: FANUC IMR250 mobile manipulator (MiR250 base + CRX-10iA) | IMR250 | option (1) EA | MiR250 base, CRX-10iA arm (10 kg, 1249 mm reach), R-30iB Mini Plus controller |
| R13 | OPTION (assembly tier 1): automatic tool changer, gripper <-> screwdriver (TripleA Wingman) | WM1-P-01-01-UR2 | option (1) EA | Robot side WM1-P-01-01-UR2, one tool side WM1-P-02-01-01 per tool; Hand-E female-connector set WM1-A-01-01-01, WM1-A-01-02-02A, WM1-A-02-01-10; 280 g, 30 mm installed height, 33 kg payload, M8 8-pin tool I/O pass-through; bolts to the flange with ISO 10642 ... |
| R14 | OPTION (assembly tier 1): screwdriver end effector (Robotiq Screwdriving Solution, UR e-Series) | SOL-SDS-ES-D1F3-P | option (1) EA | SOL-SDS-ES-D1F3-P kit: SD-100 screwdriver 0.5-4.0 Nm +/-10 % (to 0.25 Nm at lower accuracy), 1.5 kg, 272 x 143.5 x 75 mm, needs 6.2-7 bar air, 10 m cable to the controller (not tool I/O); mounts on a Robotiq coupling |

For each item, please tell us:

1. The unit price at this quantity, and any price breaks or academic discount.
2. The lead time after order (stock, built to order, or factory lead time), and which items are long-lead.
3. Whether you can supply STEP models and dimensioned drawings.
4. Where the item is manufactured.
5. Please confirm the MC250 top module carries a UR12e-1300 (the MC250 sheet names the UR10e/UR12e family) and list anything else the package needs to run (pendant, CB7 controller, cabling, safety configuration).
6. Lines R1a, R1b, R1d, R13 and R14 are options: a price for each as a separate line is enough.
7. R2, the Robotiq Hand-E kit, is listed in stock by a distributor; quote it only if you supply it with the arm, with the GRP-ES-CPL-077 coupling the UR12e's female tool connector needs.
8. Whether our own software can command the device and read its data through a documented interface (API, SDK or published protocol), and whether raw data export in an open format.

Thank you,

<Sterling fills in the signature>

---

## Notes for Sterling (delete before sending)

- Why this vendor: these lines have no public price or lead time.
- The BOM lines carry `quote-placeholder` or `estimate` prices until a reply comes back; then the reply's
  summary goes in `bom/quotes/` and `quote_ref` points to it (bom-and-sourcing skill).
- Supersedes the price and lead-time part of `outreach/robotics/mir-ur-mobile-cobot-quote-request.txt` (keep that draft's technical questions).
