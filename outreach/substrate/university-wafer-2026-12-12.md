# DRAFT, NOT SENT: request for information and budgetary quote, University Wafer

| | |
|---|---|
| Status | Draft for Sterling to review and send. The agent has not contacted anyone. |
| To | University Wafer sales, through the quote form on their website. Personal names and addresses go in `private/`, not here. |
| BOM lines | none yet: the bought route in `design/substrate/README.md` section 2, and growth's G31 (wafers coated in BYU's cleanroom) |
| Drafted | 2026-12-12, ping I on PR 70 |
| Reply needed by | 2026-12-28 (the NSF MRI window is January 4 to 29, 2027) |

---

**Subject:** Budgetary quote: Fe/Al2O3 catalyst films on 100 mm Si for carbon nanotube growth (BYU, NSF proposal)

Hello,

We are preparing a National Science Foundation Major Research Instrumentation proposal at Brigham
Young University for an automated instrument that grows carbon nanotube forests and characterizes
them while they grow. Each growth run uses one 15 x 15 mm silicon coupon coated with a thin iron
catalyst on an aluminum oxide barrier, and we are comparing buying coated wafers with making them.
Your website mentions a past quote for Fe/Al2O3/SiO2/Si wafers for CNT growth (reference 215005).

Could you tell us:

1. Whether you can supply this stack, and the part number or quote reference for each variant:
   - 100 mm prime Si, (100), 500 um, single side polished, with or without 100 nm thermal oxide;
   - Al2O3 barrier, 10 nm and 30 nm (e-beam or sputtered; please say which, with the deposition
     conditions you would use);
   - Fe catalyst at 0.5, 1.0 and 2.0 nm nominal, deposited after the Al2O3 without breaking vacuum
     if possible;
   - two witness pieces per run, so we can check the Fe thickness ourselves.
2. The smallest Fe thickness you will commit to, and how you would measure it (crystal monitor
   calibration, XRR, or another method), with the uncertainty.
3. Whether you can dice the coated wafers into 15.0 x 15.0 mm squares (plus or minus 0.1 mm), with a
   protective coat that comes off without touching the Fe (or uncoated, cleaved by us instead).
4. Whether you could make a wafer whose Fe thickness varies along one direction (0.5 to 2 nm across
   about 13 mm, repeated across the wafer), for example with a moving shutter.
5. An itemized budgetary quote for 25 wafers of each Fe thickness (75 wafers), valid through at
   least March 31, 2027. NSF asks for representative itemized quotes with the proposal. This is not
   a purchase order and makes no commitment to buy.
6. The current lead time after order, and the minimum order.
7. Where the wafers are coated and diced.

Thank you,

<Sterling fills in the signature>

---

## Notes for Sterling (delete before sending)

- Why this vendor: of the 17 vendors in `design/substrate/research/vendor_survey_raw.md`, University
  Wafer is the only one with a published prior quote for this exact stack; SVM (Fe and Al2O3 on its
  line card) is the second choice, Rogue Valley Microdevices the third (Al2O3 only).
- Alternatives already looked at: self-run e-beam and dicing at the University of Utah Nanofab
  (estimated $2.80 to $4.00 a 15 mm coupon, `vendor_survey_raw.md` section (c)); BYU's cleanroom
  (rates not public; ask Rob).
- What the answer changes: the bought route's cost per coupon and lead time in
  `design/substrate/out/throughput.md`, and so whether the catalyst evaporator (DEC-202) is worth its
  cost on economics as well as on the science.
- Questions about software (REQ-101) do not apply; question 7 serves REQ-106.
