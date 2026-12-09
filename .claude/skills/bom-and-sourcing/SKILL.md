---
name: bom-and-sourcing
description: Keep the CNT instrument's bill of materials in DAL's LPBF format (one CSV line per part with vendor, part number, fully specified link, price range with basis and date, and lead time), consolidate vendors on DigiKey and McMaster-Carr first, check it with bom_check.py, cost it, and draft quote requests for Sterling to send. Use when adding or changing a part, pricing a subsystem, looking up a vendor page, preparing quotes for the NSF MRI proposal, or making order lists. Never orders, never contacts a vendor, never commits money.
---

# BOM and sourcing

The build will be hundreds of lines, so the BOM is data (CSV), every line names one exact part, and
a script checks it. Follow the protocol Sterling used for the desktop LPBF system in
digital-alloy-lab (concrete parts, vendor, part number, link, price, lead time, costing), with the
fixes that project's own record asked for.

## Hard rules

1. **No orders and no commitments.** Never place, submit or approve an order, cart, requisition or
   quote request with commitment. Never create a vendor account, accept terms, or type a name,
   email or address into a vendor site. Draft it and stop.
2. **No vendor contact.** Requests go to `outreach/vendors/<vendor>-<YYYY-MM-DD>.md` as drafts
   (template: [`templates/vendor-request.md`](templates/vendor-request.md)); tell Sterling they
   are ready to send.
3. **Fully specified links only.** Link the page of the exact part, never a family, category,
   search or configurator page. A configured product (an MFC, a laser, a robot) keeps its complete
   configuration code in `vendor_pn`, links its product page, and gets a quote.
4. **Public repo.** A price from a quote marked confidential stays out: write `on request`, keep the
   PDF in `private/` (ignored by git) and point `quote_ref` at it. No vendor staff names, emails or
   phone numbers in the tree; use roles.

## The BOM: `bom/bom.csv`

One file for the whole instrument (DAL's side lists drifted from its master BOM; keep everything
on one line instead). Template: [`templates/bom.csv`](templates/bom.csv).

| Column | What goes in it |
|---|---|
| `id` | Subsystem letter and number: G growth, C in-situ characterization, M mechanical testing, S gas handling and safety, R robotics, E electrical and control, F frame and fasteners, X services and shop time. Never reuse an id. |
| `subsystem`, `item` | Subsystem name and a short item name |
| `spec` | What any substitute must meet, with numbers and units |
| `qty`, `unit` | Per instrument. `qty` 0 marks an option, left out of the total |
| `vendor`, `vendor_pn`, `link` | Who sells it, their part number, the exact product page |
| `manufacturer`, `manufacturer_pn` | When the vendor is a distributor |
| `origin` | Country of manufacture as the maker or vendor states it (`US`, `DE`, `JP` ...), or `unknown`. Optional for `bom_check.py`, which counts it in the summary; REQ-106 needs it for the devices and instruments the control code commands before their quotes (fasteners, stock and consumables are exempt) |
| `unit_low_usd`, `unit_high_usd` | Price range per unit (equal for a single fetched price) |
| `price_basis`, `price_date` | `fetched`, `quote`, `quote-placeholder`, `estimate`, `search-snippet` or `agent-sourced`, and the date read |
| `lead_time_days_low`, `lead_time_days_high`, `lead_time_basis` | Days after order, and where that came from (stated on page, quote, estimate) |
| `status` | `to-source`, `candidate`, `chosen`, `quote-draft`, `quote-requested`, `quote-received`, `ordered`, `received`, `dropped` |
| `quote_ref` | `bom/quotes/<file>.md` (public summary) or `private/<file>` |
| `alternative` | A second source: vendor and part number |
| `traces_to` | The requirement(s) the line serves, `REQ-nnn` (requirements-and-risks skill) |
| `cad_part` | The part name in the CAD model's `build()` (`;`-separated if several) |
| `notes` | Anything else: why this vendor, freight, warranty |

DAL's LPBF master BOM had `id, subsystem, item, spec, candidate, alternative, qty, unit_low_usd,
unit_high_usd, price_basis, source, notes`, with vendor, part number and URL in side lists and lead
times in a separate lookup file. The columns above are those, folded into one line.

## Sourcing a line

1. **DigiKey and McMaster-Carr first.** Look there before anywhere else, including for a close
   substitute that meets `spec`. Each additional vendor needs a reason in `notes`. The likely
   exceptions are items those two do not sell: the furnace or heater, quartzware, mass flow
   controllers, the gas cabinet and regulators, vacuum hardware, optics and lasers, load cells or an
   indentation head, and the robot arm and mobile base.
2. **Read the vendor page and record what it says,** with the date: price, pack size, stock, lead
   time. Runner addresses are often blocked (byu-vcl found DigiKey and Mouser blocked even from the
   lab Pi, and McMaster's CAD links return 403 to plain requests). If a page will not load, do not
   work around the block: record what a search snippet showed as `search-snippet`, and list the line
   for Sterling to confirm. Official APIs (DigiKey, Mouser) need keys this repo does not have.
3. **Fit-critical dimensions come from the maker's drawing or STEP,** not the listing (listings left
   out a washer thickness and a capacitor body size in byu-vcl's builds). Fetch vendor CAD for the
   model (cad-and-visualization skill).
4. **Lead time is part of the design.** A long-lead item (over 8 weeks) goes on the critical path in
   the plan. Add the university's purchasing time: DAL's record notes that BYU purchases above
   $3,500 needed a purchase order, which pushed a laser's 10 to 12 week lead time further out.
   Confirm the current threshold with BYU purchasing before relying on it.
5. **U.S.-made when otherwise equal (REQ-106).** For devices and instruments the control code
   commands, fill `origin` from the maker's page, datasheet or quote, never from a guess. When two
   of them meet `spec` and differ by less than the REQ-106
   thresholds in price and lead time (agent-proposed: 10 % and 4 weeks; Rob and Sterling set them),
   choose the U.S.-made one and say so in `notes`. This is a preference, not a rule: consolidation
   on DigiKey and McMaster-Carr, `spec`, price and lead time come first. It answers the FY 2028 R&D
   priorities memo, which asks agencies to "leverage their purchasing power to build domestic supply
   chains for AI-ready scientific instrumentation" (M-26-16, p. 6); one instrument builds no supply
   chain, so the proposal claims a sourcing preference at most (`proposal/national-priorities.md`,
   section 4).
6. **Ask about interfaces before buying instruments (REQ-101, REQ-103).** For anything with
   software (controllers, sensors, cameras, spectrometers, the indenter, the robot), record whether
   it has a documented interface the project's own code can call and whether its raw data export in
   an open format. A part that only runs from the maker's program fails REQ-101 unless Rob and
   Sterling accept the exception (RISK-103). Vendor drafts ask this question.

## Quotes for the proposal

NSF 27-500 requires representative, itemized vendor quotes as supplementary documents. For every
major item (roughly anything over $5,000, or anything quote-only):

1. Set `status` to `quote-draft` and draft the request from the template.
2. When a quote comes back (Sterling forwards it), write `bom/quotes/<vendor>-<date>.md` with the
   items, part numbers, validity date and lead time, and the price only if the quote is not marked
   confidential. Set `price_basis` to `quote` and `status` to `quote-received`.
3. A placeholder range for an item still waiting on a quote is `quote-placeholder`, and every
   summary says so.

## Check and cost

```bash
python .claude/skills/bom-and-sourcing/scripts/bom_check.py bom/bom.csv --md bom/summary.md
python .claude/skills/bom-and-sourcing/scripts/bom_check.py bom/bom.csv --model-parts /tmp/parts.txt
```

- Zero errors before any review or proposal number. The script rejects family, search, category
  and configurator links, McMaster links whose path is not the part number, DigiKey links that are
  not product-detail pages, low above high, quote lines without a reference, unknown status or basis.
  It warns on prices older than 90 days, missing lead times, missing traces and vendors with only one
  or two lines.
- `--model-parts` (one CAD part name per line, written by the model's `build()`) checks that every
  modeled part has a BOM line and every `cad_part` exists in the model. Parts that are not modeled
  (gases, cables, consumables) still get BOM lines.
- The summary gives the low and high total, per-subsystem totals, vendor counts, the long-lead list
  and the counts by price basis and status. Put it in `bom/summary.md` and quote its numbers, with
  the commit, wherever a cost is cited.
- Costs outside the parts list get their own `X` lines with a basis: shop hours (hours times a rate),
  freight and installation, calibration services.
- For the MRI budget: development proposals may fund parts and materials, commissioning, and the
  personnel doing the development; voluntary committed cost sharing is prohibited (NSF 27-500).
  Check the solicitation before mapping lines to budget categories.

## Order lists (drafts only)

`--vendor-csv <folder>` writes one `DRAFT-<vendor>-<date>.csv` per vendor from the `chosen` and
`quote-received` lines, for a person to load into BYU's purchasing system. The agent stops there.

## Sources

- DAL PR 266 (desktop LPBF, open), `desktop-lpbf/bom.csv`, `bom_table.py`, `analysis/audit/bom_reconcile.py`
  and the lead-time lookups,
  [digital-alloy-lab@811d3c6](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/811d3c6/desktop-lpbf):
  the columns, low and high totals, price-basis vocabulary, and the gaps its own audit found (side
  lists drifting, lead times kept apart, no link check, no consolidation).
- byu-vcl PR 269, PR 234 and PR 331's branch (vendor lookups through the lab Pi, blocked sites,
  quote-request drafts), and `docs/lab-supplies.md` (one purchase request per vendor),
  [byu-vcl@4549479](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479).
- Kelvin Chow's purchasing skill and BOM form,
  [minimal-qms-playbook@2a4288b](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/purchasing/SKILL.md)
  and [SOP-002-A02](https://github.com/kelvinchow23/minimal-qms-rulebook/blob/55d848d/sops/SOP-002-parts-revisions-classes/SOP-002-A02-bom.csv)
  (MIT, see [`../NOTICE.md`](../NOTICE.md)): an agent never places an order, one request per
  supplier, prices carry a date and are rechecked after 90 days, non-public prices stay private.
- NSF 27-500, the MRI solicitation:
  [nsf.gov](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf27-500/solicitation)
  (read 2026-12-09).
