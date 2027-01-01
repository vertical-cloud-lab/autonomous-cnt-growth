# SUPERSEDED, NOT SENT: request for information and budgetary quote, Film Sense

| | |
|---|---|
| Status | **Superseded (2026-12-31):** the FS-8 head now goes into the sputter chamber (DEC-211), and the at-line station's parts are an option. [`film-sense-insitu-2026-12-30.md`](film-sense-insitu-2026-12-30.md) asks the questions that matter now; this one is kept as a record. The agent has not contacted anyone. |
| To | Film Sense sales or applications, through the contact form on film-sense.com. Personal names and addresses go in `private/`, not here. |
| BOM lines | MTR1 (FS-8 with the focused beam), MTR18 (FS-RT300 option); answers also settle MTR3, MTR7 and MTR9 |
| Drafted | 2026-12-12, PR 70 (ping F-metrology) |
| Send only one | If the ellipsometer moves into the sputter chamber (DEC-206), send [`film-sense-insitu-2026-12-30.md`](film-sense-insitu-2026-12-30.md) in place of this one |
| Reply needed by | 2027-01-08 (the NSF MRI window is January 4 to 29, 2027, and BYU's internal routing comes earlier) |

---

**Subject:** Budgetary quote and lead time for an FS-8 with focused beam on a robot-loaded station (BYU, NSF instrumentation proposal)

Hello,

We are preparing a National Science Foundation Major Research Instrumentation proposal at Brigham
Young University for an automated instrument that grows carbon nanotube forests and characterizes
them while they grow. Each 15 mm silicon coupon carries an Fe catalyst film (0.5 to 3 nm, as a
thickness gradient) on about 10 nm of Al2O3. A robot would place it under an ellipsometer that maps both
thicknesses at about 15 points before growth.

Could you tell us:

1. Which of your products fits these requirements, with the full part number or configuration of each:
   multi-wavelength ellipsometry (the FS-8, 370 to 950 nm, or what you would recommend) with the
   0.25 x 0.55 mm focused beam; the sample moved under a fixed measurement head by our own linear stage,
   with the plane of incidence across the stage's travel.
2. Can the FS-8 heads (source and detector, with the focusing optics) be bought without the ex-situ
   base, to mount on our own 65 degree frame? If so, please send the head dimensions, the working
   distance from each head to the measurement point, and how far the sample surface may sit from the
   nominal measurement plane (height and tilt tolerance) before the reading degrades.
3. An itemized budgetary quote for one system as above, and separately for the FS-RT300 mapping stage,
   valid through at least 2027-06-30. NSF asks for representative itemized quotes with the proposal.
   This is not a purchase order and makes no commitment to buy.
4. The current lead time after order, and whether any part of it is long-lead.
5. Whether the station needs a light-tight cover in a normally lit room, or whether the LED modulation
   rejects room light.
6. Your experience with ultrathin, partly absorbing films: nanometer Fe that oxidizes in air on Al2O3 on
   Si. Do you have application notes or recommended optical models (Fe2O3, Fe3O4 or effective-medium)
   for 0.5 to 3 nm Fe, and accuracy data against an independent method (RBS, XRR or XRF)?
7. Whether our own software can command the instrument and read its data through FS-API over TCP/IP:
   the protocol documentation, any license cost, and whether raw Psi and Delta data and fitted results
   can be exported in an open file format.
8. Reference samples for checking the thickness scale and angle of incidence, and their price.
9. Whether you can supply 3D models (STEP) and dimensioned drawings for the quoted items.
10. Installation, training, warranty, shipping terms, export-control classification, and where the
    quoted items are manufactured.

Thank you,

<Sterling fills in the signature>

---

## Notes for Sterling (delete before sending)

- Why this vendor: the only multi-wavelength ellipsometer found with a published socket API (FS-API over
  TCP/IP), a 0.25 x 0.55 mm focused option and stated stock; the same heads mount in situ on 2.75 in. CF
  ports if the evaporator later needs one. Comparison and reasoning: `metrology/README.md`.
- Alternatives already looked at: Woollam alpha 2.0 and M-2000 (API protocol not public), HORIBA Auto SE,
  Semilab SE-2000, Gaertner LSE laser ellipsometers (one wavelength; BYU's cleanroom has a 1169-AK).
  No public price for any of them.
- What the answer changes: MTR1's price range ($25,000 to $60,000 is an agent estimate), whether MTR7 is a
  riser or a head frame, whether MTR3 (height stage) and MTR9 (cover) are needed, and DEC-252.
- Questions 7 and 10 serve REQ-101, REQ-103 and REQ-106 (`proposal/national-priorities.md`).
