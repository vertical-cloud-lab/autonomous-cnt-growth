#!/usr/bin/env python3
"""Write the RFQ drafts of issue 51 from the BOM: one per vendor or service, for every line that has no public
price or lead time (quote only). Drafts only: nothing is sent, and nobody is contacted.

    python scripts/bom_audit/rfq.py          # writes outreach/rfq/2026-12-11-<slug>.md and outreach/rfq/README.md

Each draft follows the bom-and-sourcing template: the lines (id, part, quantity, spec) come from bom/bom.csv,
so a draft never disagrees with the BOM; the questions ask for an itemized budgetary price at that quantity,
the lead time after order, and what the BOM line needs (configuration, STEP, interface, origin).
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATE = "2026-12-11"
OUT = ROOT / "outreach/rfq"
REPLY_BY = "January 6, 2027"

GROUPS = [
    dict(slug="mobile-cobot-distributor", to="A MiR / Universal Robots authorized distributor or integrator serving Utah (sales; from the MiR and UR distributor finders)",
         subject="Budgetary quote and lead time: MiR MC250 mobile cobot with a UR12e-1300, charger and commissioning",
         ids=["R1", "R11", "XR1", "R1a", "R1b", "R1d", "R13", "R14"],
         use="A mobile arm carries small sample carriers (about 12 g) between the growth, weighing and testing stations in one room, docking to VL-markers.",
         extra=["Please confirm the MC250 top module carries a UR12e-1300 (the MC250 sheet names the UR10e/UR12e family) and list anything else the package needs to run (pendant, CB7 controller, cabling, safety configuration).",
                "Lines R1a, R1b, R1d, R13 and R14 are options: a price for each as a separate line is enough."],
         note="Supersedes the price and lead-time part of `outreach/robotics/mir-ur-mobile-cobot-quote-request.txt` (keep that draft's technical questions)."),
    dict(slug="heatwave-labs", to="HeatWave Labs sales (website contact form, https://www.cathode.com/)",
         subject="Budgetary quote and lead time: 102746-01 button heater with 101689-01, 101470-03 and 101471-01",
         ids=["G11", "G11a", "G11b", "G11c"],
         use="Each substrate sits on the 1 in. button heater in a small stainless cell, in about 1 atm of hydrogen and argon with ethylene, at 750 to 950 C.",
         extra=["The catalog pages show no prices: please quote each part number at the quantity shown, with any academic discount.",
                "Are any of these built to order, and if so what is the lead time after order?"],
         note="The technical questions (gas, temperature, groove position) are in `outreach/growth/heatwave-102746-stage-heater.txt`; send them together or merge."),
    dict(slug="labconco-enclosure", to="Labconco customer service or an authorized Labconco reseller (sales)",
         subject="Budgetary quote and lead time: XPert Nano 3 ft enclosure (3887320), canopy connection (3924401) and base stand",
         ids=["SF28", "SF34", "SF35"],
         use="A ventilated HEPA enclosure holds the at-line mechanical test station and the robot's hand-off of grown samples.",
         extra=["Which base stand catalog number fits the 3 ft XPert Nano (3887320), at what height?",
                "Freight to Provo, UT, and whether the enclosure ships assembled."],
         note=""),
    dict(slug="swagelok-sales-service-center", to="The Swagelok authorized sales and service center serving Utah (sales)",
         subject="Budgetary quote and lead time: diaphragm valves, fittings, tube bender and gap gauge for a gas panel",
         ids=["G32", "G32a", "G32b", "G32c", "G52", "G53", "G54", "G55", "G56", "G57", "G57a", "G57b", "C29", "G74", "G75", "SF25", "G112a"],
         use="A small gas panel (hydrogen, ethylene, argon, helium and 1 % O2 in Ar, 1/4 in. 316 tube) feeds the growth cell.",
         extra=["Swagelok's online catalog shows prices only to signed-in accounts, so please quote each part number at the quantity shown.",
                "Which items are stocked locally and which ship from the factory, with the lead time of each."],
         note="Lines that are not Swagelok's are skipped automatically."),
    dict(slug="quartz-fabricator", to="A fused-quartz fabricator (sales; e.g. a U.S. scientific glass shop that cuts plate and fuses tube)",
         subject="Budgetary quote and lead time: cut fused-quartz plates, notched carriers, a cup-ended sheath, two long rods and two cut tubes",
         ids=["G30", "R8", "M30", "M24", "X1"],
         use="Fused-quartz carriers hold 20 x 20 mm silicon substrates through growth at up to 950 C in hydrogen and ethylene; a quartz sheath carries a pushrod into the furnace.",
         extra=["Drawings (STEP and PDF) for G30, R8 and M30 can be sent on request; the dimensions are in the spec column.",
                "Which grade of fused quartz you would use, and the tolerance you hold on cut plate and on the notches."],
         note="BYU's glass shop may do X1 in house; ask it first if so."),
    dict(slug="machine-shop", to="An outside CNC machine shop near Provo, UT (quoting), as a check on the BYU shop estimate",
         subject="Budgetary quote and lead time: small 6061 and 304 machined parts, two bent sheet parts and shop hours",
         ids=["G93", "G93b", "G77", "G94", "C7", "C11", "C24", "R3", "R5", "R6", "R7", "R9", "R10", "E828", "G61", "G61a", "X2", "XM1"],
         use="Brackets, spacers, plates and fixtures for the instrument's frame, gas panel, camera and robot stations, drawn by us.",
         extra=["STEP files and PDF drawings for every part can be sent on request; quantities are per instrument.",
                "C11 needs an orbital-welded 1/4 in. 316L tube stub: say if you weld or subcontract it.",
                "Your price with our stock supplied (the BOM's McMaster lines) and with your own stock."],
         note="The BYU shop lines X2 and XM1 are priced as hours; this RFQ is the outside alternative."),
    dict(slug="nrtl-field-evaluation", to="A nationally recognized testing laboratory that does field evaluations in Utah (field evaluation services)",
         subject="Budgetary quote and lead time: field evaluation of a one-off laboratory instrument (NFPA 79 / UL 508A panel)",
         ids=["XS1"],
         use="A one-off research instrument with a 120/240 V control panel, a 1.2 kW tube furnace, a small heater, mass flow controllers and a mobile robot, built at BYU.",
         extra=["What you need from us before the visit (drawings, schematics, BOM), how many visits, and the cost of each.",
                "Your current scheduling lead time for a field evaluation in Provo, UT."],
         note=""),
    dict(slug="nfpa86-qualified-review", to="A fire-protection or combustion-safety engineering firm that reviews furnaces against NFPA 86 (consulting)",
         subject="Budgetary quote and lead time: NFPA 86 review of a laboratory furnace and flammable gas train",
         ids=["XS2"],
         use="A small atmosphere furnace (tube furnace plus a heated stage) uses hydrogen and ethylene at about 1 atm, with a purge and interlock design we would like reviewed.",
         extra=["The deliverable we need is a written report by a qualified person (NFPA 45 11.3.3.8).",
                "Your lead time to start, and the turnaround of the report."],
         note=""),
    dict(slug="vaisala", to="Vaisala sales (website contact form) or a Vaisala distributor",
         subject="Budgetary quote and lead time: DMT153 dew point transmitter with a KF40 mounting flange and copper rings",
         ids=["G44", "G119", "G120"],
         use="The transmitter reads the dew point of the growth cell's exhaust at about 1 bar.",
         extra=["Please confirm the order code DMT153A2AA1A1A0A0N gives ISO G1/2, 4-20 mA and the -80 to +20 C Td range with calibration to -80 C."],
         note=""),
]

HEAD = """# DRAFT, NOT SENT: request for a budgetary quote and lead time, {title}

| | |
|---|---|
| Status | Draft for Sterling to review and send. The agent has not contacted anyone. |
| To | {to}. Personal names and addresses go in `private/`, not here. |
| BOM lines | {ids} |
| Drafted | {date}, issue 51 (BOM audit) |
| Reply needed by | {reply} (the NSF MRI window is January 4 to 29, 2027) |

---

**Subject:** {subject} (BYU, NSF instrumentation proposal)

Hello,

We are preparing a National Science Foundation Major Research Instrumentation proposal at Brigham
Young University for an automated instrument that grows carbon nanotube forests and characterizes
them while they grow. {use}

Could you send an itemized budgetary quote for the items below, valid through at least March 31,
2027? NSF asks for representative itemized quotes with the proposal. This is not a purchase order
and makes no commitment to buy.

| Line | Item | Part number | Qty | What it must meet |
|---|---|---|---|---|
{table}

For each item, please tell us:

1. The unit price at this quantity, and any price breaks or academic discount.
2. The lead time after order (stock, built to order, or factory lead time), and which items are long-lead.
3. Whether you can supply STEP models and dimensioned drawings.
4. Where the item is manufactured.
{extra}
Thank you,

<Sterling fills in the signature>

---

## Notes for Sterling (delete before sending)

- Why this vendor: these lines have no public price or lead time{why}.
- The BOM lines carry `quote-placeholder` or `estimate` prices until a reply comes back; then the reply's
  summary goes in `bom/quotes/` and `quote_ref` points to it (bom-and-sourcing skill).
{note}"""


def main():
    rows = {r["id"]: r for r in csv.DictReader(open(ROOT / "bom/bom.csv", newline=""))}
    OUT.mkdir(parents=True, exist_ok=True)
    index = ["# RFQ drafts from the BOM audit (issue 51, 2026-12-11)", "",
             "Drafts only: none has been sent. Sterling reviews and sends them. Each is generated by",
             "[`scripts/bom_audit/rfq.py`](../../scripts/bom_audit/rfq.py) from `bom/bom.csv`, so the lines, part numbers and",
             "quantities match the BOM.", "",
             "| Draft | To | BOM lines | Baseline value (BOM high) |", "|---|---|---|---|"]
    for g in GROUPS:
        ids = [i for i in g["ids"] if i in rows]
        if g["slug"] == "swagelok-sales-service-center":
            ids = [i for i in ids if "swagelok" in (rows[i]["vendor"] + rows[i]["manufacturer"]).lower()]
        table = []
        val = 0.0
        for i in ids:
            r = rows[i]
            pn = r["vendor_pn"] or r["manufacturer_pn"] or "(to our drawing)"
            spec = " ".join(r["spec"].split())
            spec = spec if len(spec) < 260 else spec[:257] + "..."
            q = r["qty"] if r["qty"] not in ("0", "") else "option (1)"
            table.append(f"| {i} | {r['item']} | {pn} | {q} {r['unit']} | {spec} |")
            try:
                val += float(r["qty"] or 0) * float(r["unit_high_usd"] or 0)
            except ValueError:
                pass
        extra = "".join(f"{n}. {e}\n" for n, e in enumerate(g["extra"], start=5))
        if any(rows[i]["module"] in ("control", "robotics", "growth") and rows[i]["vendor"] for i in ids) and g["slug"] in ("mobile-cobot-distributor", "vaisala"):
            extra += f"{5 + len(g['extra'])}. Whether our own software can command the device and read its data through a documented interface (API, SDK or published protocol), and whether raw data export in an open format.\n"
        why = "" if g["slug"] != "swagelok-sales-service-center" else " (Swagelok's catalog shows prices only after sign-in)"
        text = HEAD.format(title=g["subject"].split(": ", 1)[-1], to=g["to"], ids=", ".join(ids), date=DATE, reply=REPLY_BY,
                           subject=g["subject"], use=g["use"], table="\n".join(table), extra=extra, why=why,
                           note=f"- {g['note']}" if g["note"] else "")
        path = OUT / f"{DATE}-{g['slug']}.md"
        path.write_text(text.rstrip() + "\n")
        index.append(f"| [`{path.name}`]({path.name}) | {g['to'].split(' (')[0]} | {', '.join(ids)} | ${val:,.0f} |")
        print(path.relative_to(ROOT), len(ids))
    (OUT / "README.md").write_text("\n".join(index) + "\n")


if __name__ == "__main__":
    main()
