# DRAFT, NOT SENT: budgetary quote request, Film Sense in situ ellipsometer

| | |
|---|---|
| Status | Draft for Rob to review, then Rob or Sterling to send. Nobody has been contacted. |
| To | Film Sense, through the contact form on film-sense.com. Personal names and addresses go in `private/`, not here. |
| BOM lines | MTR1 (FS-8, moved into the sputter chamber); SP12 to SP15 (ports, windows, shields) |
| Reply needed by | 2027-01-08 (the NSF window closes 2027-01-29, and BYU's routing comes earlier) |

---

**Subject:** Budgetary quote for an in situ FS-8 on a sputter chamber (BYU, NSF instrumentation proposal)

Hello,

We are preparing a National Science Foundation Major Research Instrumentation proposal at Brigham Young University for an
automated instrument that grows carbon nanotube forests. A small magnetron sputters iron, 0.5 to 10 nm, onto 15 mm silicon
coupons that already carry about 50 nm of alumina on native oxide. We want to measure the alumina, then the metallic
iron as it grows, before the iron sees air, at one fixed angle of incidence near 70 degrees.

Could you tell us:

1. Would you recommend the FS-8 or the FS-4? Our estimate favors the FS-8 because of its 370 nm wavelength.
2. An itemized budgetary quote for the FS-8 with in situ adapters for 2.75 in. CF ports, with these as separate lines:
   auto-align, the focused beam, suitable low-strain windows if you supply them, software, installation and training.
   Please add the FS-4 as an alternative. A quote valid through 2027-06-30 would help. This is not a purchase order
   and makes no commitment to buy.
3. Which angles of incidence do you support in situ? We have drawn 70 degrees, because 65 does not fit our 10 in. CF cross.
4. What is the beam size on the sample, and the longest distance from each head to the sample, with and without the
   focused beam? Our clear window is 13 mm across,
   and most coupons are patterned with 3 to 200 um features, so we would read a plain silicon witness coated just before
   them. Does the standard beam fit that window at 70 degrees, and does the 0.8 x 1.9 mm focused beam work in situ as an option?
5. How much sample height and tilt error is acceptable when a robot places each coupon, and can auto-align correct it
   for every coupon?
6. Does light from the sputtering plasma affect the reading? What do you suggest to keep metal off the windows?
7. What precision and accuracy do you expect for 0.5 to 10 nm of metallic iron on alumina? How do you suggest finding the
   optical constants of such thin films? Could you run a demonstration on sample coupons?
8. Can our software start readings, get raw Psi and Delta and the fitted thickness live, and stop the deposition at a
   target, through FS-API? Is there a license cost?
9. Can the same unit also be used on your ex situ base, and what does the base cost?
10. Lead time, warranty, 3D models of the heads and adapters, and where the items are made.

Thank you,

<Rob or Sterling fills in the signature>

---

## Notes (delete before sending)

- Wavelengths, adapters and options are from film-sense.com, read 2026-12-30. No public price was found; the $25,000 to
  $60,000 in the budget is an agent estimate.
- The estimate behind question 1: [`design/substrate/sputter-module/out/insitu_se.md`](../../design/substrate/sputter-module/out/insitu_se.md).
- It replaces [`film-sense-2026-12-12.md`](film-sense-2026-12-12.md) if the ellipsometer goes in the chamber. Send only one.
