# DRAFT, NOT SENT: request for a budgetary quote and lead time, diaphragm valves, fittings, tube bender and gap gauge for a gas panel

| | |
|---|---|
| Status | Draft for Sterling to review and send. The agent has not contacted anyone. |
| To | The Swagelok authorized sales and service center serving Utah (sales). Personal names and addresses go in `private/`, not here. |
| BOM lines | G32, G34, G52, G53, G54, G55, G56, G86, G87, G88, G89, C29, G74, G75, SF25 |
| Drafted | 2026-12-11, issue 51 (BOM audit) |
| Reply needed by | January 6, 2027 (the NSF MRI window is January 4 to 29, 2027) |

---

**Subject:** Budgetary quote and lead time: diaphragm valves, fittings, tube bender and gap gauge for a gas panel (BYU, NSF instrumentation proposal)

Hello,

We are preparing a National Science Foundation Major Research Instrumentation proposal at Brigham
Young University for an automated instrument that grows carbon nanotube forests and characterizes
them while they grow. A small gas panel (hydrogen, ethylene, argon, helium and 1 % O2 in Ar, 1/4 in. 316 tube) feeds the growth cell.

Could you send an itemized budgetary quote for the items below, valid through at least March 31,
2027? NSF asks for representative itemized quotes with the proposal. This is not a purchase order
and makes no commitment to buy.

| Line | Item | Part number | Qty | What it must meet |
|---|---|---|---|---|
| G32 | Gas shutoff valves, NC, pneumatic (V3, V6, V8) | 6LVV-DPS4-C | 3 EA | Swagelok DP series diaphragm valve, 316L, 1/4 in. Swagelok tube fittings, normally closed air actuator (1/8 NPT air inlet), packless; V3 O2 mix, V6 purge stop (held open by SF1), V8 run |
| G34 | Normally open valves: purge V7 and vent V9 | 6LVV-DPS4-O | 2 EA | Swagelok DP series diaphragm valve, 316L, 1/4 in. Swagelok tube fittings, normally open air actuator (green ring); V8 (G32) and V9 share one pilot so loss of air sends the mix to vent, V7 opens the purge |
| G52 | Union tees, 1/4 in. tube | SS-400-3 | 5 EA | Swagelok union tee, 316, 1/4 in. Swagelok tube fitting all ends: header (2), Ar purge tap, run/vent split, purge join |
| G53 | MFC connectors, 1/4 in. tube x 1/8 NPT male | SS-400-1-2 | 10 EA | Swagelok male connector, 316, 1/4 in. Swagelok tube fitting x 1/8 in. male NPT, two per MFC; PTFE tape with the first two threads bare (Alicat manual) |
| G54 | Bulkhead union, vent outlet | SS-400-61 | 1 EA | Swagelok bulkhead union, 316, 1/4 in. Swagelok tube fitting both ends, panel hole 29/64 in., max panel 0.40 in.; vent line exit on the deck bracket |
| G55 | Check valves, 1/3 psig (CV1 to CV6) | SS-4C-1/3 | 6 EA | Swagelok C series poppet check valve, 316, fixed 1/3 psig cracking pressure, 1/4 in. Swagelok tube fittings; one per gas before the header and one on the purge |
| G56 | Inline filters, 7 um (F1 to F5) | SS-4FW-7 | 5 EA | Swagelok FW series all-welded inline filter, 316L, 7 um sintered element, 1/4 in. Swagelok tube fittings, ahead of each MFC |
| G86 | Gas shutoff valves, NC, with position switch (V1 H2, V2 C2H4) | 6LVV-DPS4-CM-2 | 2 EA | Swagelok DP series, as G32 with factory-assembled indicator switch, normally closed contact (suffix M-2), SPST 1/4 A 115 V ac, 61 cm leads |
| G87 | Manual shutoff valves, lockable (HV1 to HV5) | 6LVV-DPLS4 | 5 EA | Swagelok DP series diaphragm valve, 316L, 1/4 in. Swagelok tube fittings, integral lockable handle (padlock hole 8.4 mm), one per gas at the panel inlet |
| G88 | Union cross, 1/4 in. tube | SS-400-4 | 1 EA | Swagelok union cross, 316, 1/4 in. Swagelok tube fitting all ends: He column in, header both sides, mixed gas out to the deck |
| G89 | Purge metering valve (REQ-921 restriction) | SS-SS4 | 1 EA | Swagelok S series metering valve, straight pattern, 316, 1/4 in. Swagelok tube fittings, Cv 0.004 to 0.04, panel mounted on G94's bracket |
| C29 | Union, 1/4 in. tube, Swagelok, 316 | SS-400-6 | 2 EA | Connects the purge line to each purge spacer's tube stub |
| G74 | Hand tube bender, 1/4 in. (tool) | MS-HTB-4 | 1 EA | Swagelok hand tube bender for 1/4 in. tube, 3/4 in. bend radius (the cut list's radius) |
| G75 | Gap inspection gauge (tool) | MS-IG-468 | 1 EA | Swagelok gap inspection gauge for 1/4, 3/8 and 1/2 in. tube fittings: confirms 1-1/4 turn make-up on every nut |
| SF25 | Process exhaust check valve | SS-CHS8-1/3 | option (1) EA | Stainless poppet check valve, about 1/3 psi cracking, on the reactor exhaust before the lab exhaust; or an oil bubbler |

For each item, please tell us:

1. The unit price at this quantity, and any price breaks or academic discount.
2. The lead time after order (stock, built to order, or factory lead time), and which items are long-lead.
3. Whether you can supply STEP models and dimensioned drawings.
4. Where the item is manufactured.
5. Swagelok's online catalog shows prices only to signed-in accounts, so please quote each part number at the quantity shown.
6. Which items are stocked locally and which ship from the factory, with the lead time of each.

Thank you,

<Sterling fills in the signature>

---

## Notes for Sterling (delete before sending)

- Why this vendor: these lines have no public price or lead time (Swagelok's catalog shows prices only after sign-in).
- The BOM lines carry `quote-placeholder` or `estimate` prices until a reply comes back; then the reply's
  summary goes in `bom/quotes/` and `quote_ref` points to it (bom-and-sourcing skill).
- Lines that are not Swagelok's are skipped automatically.
