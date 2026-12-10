# DRAFT, NOT SENT: questions to add to the KLA draft (Nano Indenter G200X site data and robot loading)

| | |
|---|---|
| Status | **Merged** into [`outreach/vendors/13-kla-nano-indenter.txt`](../../../../outreach/vendors/13-kla-nano-indenter.txt) as its questions 6 to 8 (integration pass, 2026-12-10): send that draft, not this list. Original note: draft for Sterling. The agent has not contacted anyone. Add these questions to the existing KLA draft, [`outreach/vendors/13-kla-nano-indenter.txt`](../../../../outreach/vendors/13-kla-nano-indenter.txt), instead of sending a second message. That draft already asks for the system choice, a budgetary quote, the external software interface, where it is made, and STEP files. Kept here because fidelity task 10 may only write to `cad/library/kla/G200X/`. |
| To | KLA Instruments nanomechanical testing sales (the same channel as the existing draft) |
| BOM line | M90 (commercial at-line nanoindenter, the fallback for the custom tester) |
| Drafted | 2026-12-10, PR 38, fidelity task 10 |
| What the answers settle | The room layout, the lid clearance, and whether a robot can load the G200X. These are the numbers the reconstruction had to take from renders or assume. |

---

**Questions to add (for a G200X with the XP head, High Load and CSM):**

1. The G200X site preparation guide: the cabinet's width, depth and height, the mass of each module
   (cabinet, isolation table, frame and head), crate sizes, power (the G200 needed 110/220 V and
   2000 VA), and the floor vibration, acoustic and temperature limits.
2. The lid: its full opening angle, the ceiling height it needs (the G200 guide gave 102 in), and
   whether it has a gas strut, a stay or a position sensor.
3. The window in the front of the lid: is it a small hinged hatch? (The renders show two fittings at
   its lower corners and a knob.) If so, what is its clear opening?
4. Has a G200X been loaded by a robot arm or an automatic sample changer? Is there a lid actuator, a
   lid-closed signal or a remote start input, and can the stage be sent to its loading position from
   software?
5. A drawing of the standard sample tray and pucks: pocket size and positions, clamping, and how the
   tray locks to the stage. Can we fit a custom tray with a tab a robot gripper can hold?
6. An envelope STEP model or a dimensioned drawing of the cabinet for site planning.

---

## Notes for Sterling (delete before sending)

- What each answer changes in the model (`part.yaml`):
  - Question 1 replaces the fitted 813 x 871 mm footprint (depth ± 22 mm: KLA's two renders disagree,
    and the real instrument's rear edge in KLA's video favors 885 to 896 mm) and the 1611 ± 16 mm
    closed height. Only the width comes from a document. The G200 guide's 70 in height conflicts with
    KLA's G200X renders. The depth is the one envelope number the images can't settle to 1 %.
  - Question 2 replaces the assumed 110° swing envelope. KLA's render shows the lid at 80.4 ± 0.3°. At
    110° the model's lid peaks 66 mm above the G200 guide's 102 in, so the real stop matters.
  - Not asked yet (worth adding to the KLA draft at the integration pass): the isolator's model and size.
    It measures 456.5 x 105.4 mm against the Minus K BM-8 catalog's 457 x 117, so the OEM unit is lower,
    and the frame's 600 mm base overhangs it.
  - Questions 3 to 5 settle robot loading. The model finds 22 mm of headroom between the tray and the
    head, so a robot can't place samples top-down at the test position. It would have to slide the
    tray in and out horizontally at the stage's front limit (datum `loading_path`).
- KLA's public G200X brochure (kla.com/wp-content/uploads/G200X.pdf) carries a "KLA Confidential |
  Need-to-Know Only" footer on every page. It is a public download, but don't quote it beyond
  specifications without asking KLA.
