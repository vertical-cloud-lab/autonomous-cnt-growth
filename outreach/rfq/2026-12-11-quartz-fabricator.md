# DRAFT, NOT SENT: request for a budgetary quote and lead time, cut fused-quartz plates, notched carriers, a cup-ended sheath, two long rods and two cut tubes

| | |
|---|---|
| Status | Draft for Sterling to review and send. The agent has not contacted anyone. |
| To | A fused-quartz fabricator (sales; e.g. a U.S. scientific glass shop that cuts plate and fuses tube). Personal names and addresses go in `private/`, not here. |
| BOM lines | G30, R8, M30, M24, X1 |
| Drafted | 2026-12-11, issue 51 (BOM audit) |
| Reply needed by | January 6, 2027 (the NSF MRI window is January 4 to 29, 2027) |

---

**Subject:** Budgetary quote and lead time: cut fused-quartz plates, notched carriers, a cup-ended sheath, two long rods and two cut tubes (BYU, NSF instrumentation proposal)

Hello,

We are preparing a National Science Foundation Major Research Instrumentation proposal at Brigham
Young University for an automated instrument that grows carbon nanotube forests and characterizes
them while they grow. Fused-quartz carriers hold 20 x 20 mm silicon substrates through growth at up to 950 C in hydrogen and ethylene; a quartz sheath carries a pushrod into the furnace.

Could you send an itemized budgetary quote for the items below, valid through at least March 31,
2027? NSF asks for representative itemized quotes with the proposal. This is not a purchase order
and makes no commitment to buy.

| Line | Item | Part number | Qty | What it must meet |
|---|---|---|---|---|
| G30 | Sample carrier, fused quartz | drawing: carrier | 10 EA | 44 x 32 x 1.6 mm fused quartz plate, edges ground |
| R8 | Sample carriers: fused quartz plate with gripper notches and etched 2D code | drawing: carrier | 24 EA | fused quartz, 30 x 60 x 3 mm, two 90 deg notches for the fingers, 25 x 25 mm substrate pocket; survives the growth recipe (material to be agreed with the growth task) |
| M30 | Fused quartz reference sheath with sample cup (custom glasswork) | drawing: probe_sheath | 2 EA | fused quartz tube 14 x 10 mm, about 420 mm long, fused to a 24 x 20 mm cup with a closed bottom and two 20 x 10 mm gas windows (cad/model.py probe_sheath); straightness 0.2 mm over the length |
| M24 | Fused quartz pushrod | 1357T137 | 2 EA | fused quartz rod 6 mm diameter, 579 mm long (cut to length), plus one spare |
| X1 | Glass shop: cut and fire-polish quartz tubes | service: cut and fire-polish two tubes to 750 mm | 1 lot | two tubes cut to 750 mm |

For each item, please tell us:

1. The unit price at this quantity, and any price breaks or academic discount.
2. The lead time after order (stock, built to order, or factory lead time), and which items are long-lead.
3. Whether you can supply STEP models and dimensioned drawings.
4. Where the item is manufactured.
5. Drawings (STEP and PDF) for G30, R8 and M30 can be sent on request; the dimensions are in the spec column.
6. Which grade of fused quartz you would use, and the tolerance you hold on cut plate and on the notches.

Thank you,

<Sterling fills in the signature>

---

## Notes for Sterling (delete before sending)

- Why this vendor: these lines have no public price or lead time.
- The BOM lines carry `quote-placeholder` or `estimate` prices until a reply comes back; then the reply's
  summary goes in `bom/quotes/` and `quote_ref` points to it (bom-and-sourcing skill).
- BYU's glass shop may do X1 in house; ask it first if so.
