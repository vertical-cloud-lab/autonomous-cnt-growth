# NO LONGER NEEDED, NOT SENT: request for information and budgetary quote, Kurt J. Lesker (evaporator chamber)

| | |
|---|---|
| Status | **No longer needed (2026-12-31): do not send.** The e-beam evaporator chamber was replaced by the sputter module (DEC-210, issue 119). Its questions about the 10 in. cross and the transfer arm are carried, for one carrier, by [`kurt-j-lesker-sputter-2026-12-31.md`](kurt-j-lesker-sputter-2026-12-31.md). Kept as a record. The agent has not contacted anyone. |
| To | Kurt J. Lesker sales, through the quote request on lesker.com. Personal names and addresses go in `private/`, not here. |
| BOM lines | SB01 (two 10 in. CF six-way crosses), SB07 (6 in. CF spool), SB32 (motorized transfer arm), in `design/substrate/bom.csv` |
| Drafted | 2026-12-12, ping I on PR 70 |
| Reply needed by | 2026-12-28 (the NSF MRI window is January 4 to 29, 2027) |

---

**Subject:** Budgetary quote for two 10 in. CF crosses and a motorized transfer arm (BYU, NSF instrumentation proposal)

Hello,

We are preparing a National Science Foundation Major Research Instrumentation proposal at Brigham
Young University for an automated instrument that grows carbon nanotube forests and characterizes
them while they grow. A small e-beam evaporator in it moves a tray of eight sample carriers from a
load lock through a 4 in. gate valve into a 10 in. CF chamber.

Could you tell us:

1. An itemized budgetary quote, valid through at least 2027-06-30, for:
   - two C6-1000 10 in. CF six-way crosses;
   - one short 6 in. CF spool, about 2 in. overall, with clearance-hole flanges on both ends, to join
     the tapped small side of an RF1000X600 reducer to an SG0400PVCF gate valve (or the part you
     would use instead);
   - one UHV Design LPP40 motorized linear probe with a 914 mm (36 in.) stroke on a 2.75 in. CF
     flange, stepper drive and controller, able to push about 1 kg along rails at 25 mm/s.
   NSF asks for representative itemized quotes with the proposal. This is not a purchase order and
   makes no commitment to buy.
2. The current lead time after order for each item.
3. STEP models and dimensioned drawings for the quoted items, including the C6-1000's tube wall.
4. Shipping terms and warranty.
5. For the LPP40: whether our own software can command it through a documented interface (the
   controller's serial protocol or step and direction inputs), and at what cost.
6. Where the quoted items are manufactured.

Thank you,

<Sterling fills in the signature>

---

## Notes for Sterling (delete before sending)

- Why this vendor: most of the evaporator's vacuum hardware (flanges, reducers, gaskets, bolts,
  viewports, liners, source materials, the QCM sensor and the gate valve) is from Lesker already;
  these three items are the ones without a public price.
- Alternatives already looked at: Ideal Vacuum P106499 10 in. CF cube ($6,412.21 each, fetched);
  Nor-Cal MLR-275-050-36 manual transfer arm ($5,270, fetched).
- What the answer changes: SB01, SB07 and SB32 are estimates today ($20,450 to $32,900 together).
- Question 5 serves REQ-101 and question 6 REQ-106 (`proposal/national-priorities.md`).
