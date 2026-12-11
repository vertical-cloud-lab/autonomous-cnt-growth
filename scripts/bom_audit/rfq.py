#!/usr/bin/env python3
"""Write the RFQ drafts of issue 51 from the BOM: one per vendor or service, for every line that has no public
price or lead time (quote only). Drafts only: nothing is sent, and nobody is contacted.

    python scripts/bom_audit/rfq.py          # writes outreach/rfq/2026-12-11-<slug>.md and outreach/rfq/README.md
    python scripts/bom_audit/rfq.py --mark-review   # also points each line at its draft in review-2026-12-11.csv
                                                    # (then: build_audit.py --write-boms and bom/rollup.py)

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
         ids=["R1", "R11", "XR1", "R1a", "R1b", "R2", "R1d", "R13", "R14"],
         use="A mobile arm carries small sample carriers (about 12 g) between the growth, weighing and testing stations in one room, docking to VL-markers.",
         extra=["Please confirm the MC250 top module carries a UR12e-1300 (the MC250 sheet names the UR10e/UR12e family) and list anything else the package needs to run (pendant, CB7 controller, cabling, safety configuration).",
                "Lines R1a, R1b, R1d, R13 and R14 are options: a price for each as a separate line is enough.",
                "R2, the Robotiq Hand-E kit, is listed in stock by a distributor; quote it only if you supply it with the arm, with the GRP-ES-CPL-077 coupling the UR12e's female tool connector needs."],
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
         ids=["G32", "G32a", "G32b", "G32c", "G34", "G52", "G53", "G54", "G55", "G56", "G57", "G57a", "G57b", "G86", "G87", "G88", "G89", "C29", "G74", "G75", "SF25", "G112a"],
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
    dict(slug="airgas", to="Airgas, the BYU account's branch or the Airgas specialty gases desk (sales)",
         subject="Budgetary quote and lead time: a certified 1 % O2 in Ar standard, RFO cylinder valves, H2 detectors and signs",
         ids=["G62", "SF23", "SF13", "SF36"],
         use="Hydrogen, ethylene, argon and helium cylinders feed a small growth cell; the certified mixture calibrates the exhaust oxygen sensor.",
         extra=["G62: please confirm the valve outlet you fill 1 % O2 in Ar with (we read CGA 580 on your page) and the certification grade.",
                "SF23: which cylinder valves with a restrictive flow orifice you fit on hydrogen and ethylene cylinders, the orifice sizes you offer, and any rental or fitting charge.",
                "SF13 and SF36: your price at this quantity (the web pages hide prices and stock until sign-in)."],
         note="The older survey draft `outreach/vendors/53-airgas.txt` asks about the gas cabinet and supply; send them together or merge."),
    dict(slug="agilent-vacuum", to="Agilent Vacuum Products sales or an authorized Agilent vacuum distributor (sales)",
         subject="Budgetary quote and lead time: IDP-3 dry scroll pump (IDP3B01) and a KF25 to 1/4 in. Swagelok adapter",
         ids=["G40", "G90"],
         use="The pump evacuates the small growth cell before each run and backs its leak check.",
         extra=["Agilent's online store refuses our network, so the BOM's prices come from resellers' listings: please quote list and academic prices.",
                "The price and part number of the spare tip seal kit for the IDP-3."],
         note=""),
    dict(slug="ci-precision", to="CI Precision sales (website contact form, ciprecision.com) (option C20)",
         subject="Budgetary quote and lead time: a hang-down recording microbalance head for a tube furnace (option)",
         ids=["C20"],
         use="An optional recording microbalance would weigh a substrate in the furnace while the forest grows.",
         extra=["Which head and controller fit a 25 mm quartz tube at 750 to 950 C in hydrogen and ethylene, with its hang-down wire and baffle.",
                "Whether its readings can be logged from our own software (USB or serial protocol)."],
         note="Option only (qty 0): it is left out of the total."),
    dict(slug="wasatch-photonics", to="Wasatch Photonics sales (option C22, C22a)",
         subject="Budgetary quote and lead time: a 532 nm Raman spectrometer and fiber-coupled laser (option)",
         ids=["C22", "C22a"],
         use="An optional in-situ Raman channel would read the forest's G and D bands through the furnace's view port.",
         extra=["Whether the spectrometer's SDK runs on Linux, and the data format it writes."],
         note="Option only (qty 0). Technical questions are in `outreach/vendors/34-wasatch-photonics.txt`."),
    dict(slug="ocean-optics", to="Ocean Optics sales (option C22b)",
         subject="Budgetary quote and lead time: a 532 nm Raman probe with a long-working-distance lens (option)",
         ids=["C22b"],
         use="An optional Raman probe would look through the furnace's view port at the growing forest.",
         extra=["The full part numbers of the probe and lens (ORP-532-B and ORP-LWD-47 appear only on a family page)."],
         note="Option only (qty 0). Technical questions are in `outreach/vendors/37-ocean-optics.txt`."),
    dict(slug="kla-nanoindenter", to="KLA Instruments nanoindentation sales (option M90)",
         subject="Budgetary quote and lead time: a G200X nanoindenter for at-line testing (option)",
         ids=["M90"],
         use="An optional commercial nanoindenter would test grown forests next to the growth station.",
         extra=["The configuration and price with the dynamic (CSM) option, and whether a robot can load samples through a documented interface."],
         note="Option only (qty 0). Technical questions are in `outreach/vendors/13-kla-nano-indenter.txt`."),
    dict(slug="ta-instruments", to="TA Instruments sales (option M91)",
         subject="Budgetary quote and lead time: a DMA 850 with 3-point bending and film tension clamps (option)",
         ids=["M91"],
         use="An optional DMA would run foil bending and cyclic tests on forests grown on foil.",
         extra=[],
         note="Option only (qty 0). Technical questions are in `outreach/mechanical/ta-dma850-automation.txt`."),
    dict(slug="netzsch", to="NETZSCH Instruments sales (option M92)",
         subject="Budgetary quote and lead time: a hydrogen-rated TMA (option)",
         ids=["M92"],
         use="An optional thermomechanical analyzer would grow a forest under load in hydrogen and ethylene.",
         extra=[],
         note="Option only (qty 0). Technical questions are in `outreach/mechanical/netzsch-tma-growth-gas.txt` and `netzsch-tma-integration-questions.txt`."),
    dict(slug="southland-sensing", to="Southland Sensing sales (option E816)",
         subject="Budgetary quote and lead time: an exhaust oxygen analyzer, ppm and 0 to 25 % ranges (option)",
         ids=["E816"],
         use="An optional analyzer would read the oxygen in the growth cell's exhaust during purge.",
         extra=["Its output (4-20 mA or Modbus) and the sample flow it needs."],
         note="Option only (qty 0)."),
    dict(slug="accu-glass", to="Accu-Glass Products sales (G12)",
         subject="Budgetary quote and lead time: the 15D-4TC2P-450 stage flange with three blind 4-40 holes added",
         ids=["G12"],
         use="The flange carries the heated stage's thermocouple and power feedthroughs into the growth cell.",
         extra=["The stock flange is listed at $514 with stock shown; please quote it with the three blind 4-40 holes on our drawing added, or say if we should add them here."],
         note="Technical questions are in `outreach/growth/accu-glass-stage-feedthrough.txt`."),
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


def mark_review(rows, drafts):
    """Point every line of a draft at it in the hand review: its lead-time basis names the draft, and a line with
    no public price (estimate, search snippet or placeholder) that is still a candidate becomes a quote-draft."""
    path = ROOT / "bom/audit/review-2026-12-11.csv"
    fh = open(path, newline="")
    rd = csv.DictReader(fh)
    cols, review = rd.fieldnames, list(rd)
    fh.close()
    by_id = {rv["id"]: rv for rv in review}
    changed = 0
    for i, draft in drafts.items():
        r = rows[i]
        rv = by_id.get(i)
        if rv is None:
            rv = {c: "" for c in cols}
            rv["id"] = i
            review.append(rv)
            by_id[i] = rv
        basis = rv["lead_time_basis"] or r["lead_time_basis"]
        if "outreach/rfq/" not in basis:
            rv["lead_time_basis"] = f"{basis.rstrip('; ')}; RFQ draft {draft} (unsent)".lstrip("; ")
            changed += 1
        status = rv["status"] or r["status"]
        link = rv.get("link") or r["link"]
        if status == "candidate" and link and r["price_basis"] in ("estimate", "search-snippet", "quote-placeholder"):
            rv["status"] = "quote-draft"     # a quote-draft names an exact part (bom_check); services stay candidates
            changed += 1
        elif status == "quote-draft" and not link:
            rv["status"] = "candidate"
            changed += 1
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(review)
    print(f"{path.relative_to(ROOT)}: {changed} fields set")


def main():
    import sys
    rows = {r["id"]: r for r in csv.DictReader(open(ROOT / "bom/bom.csv", newline=""))}
    drafts = {}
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
        for i in ids:
            drafts.setdefault(i, str(path.relative_to(ROOT)))
        value = f"${val:,.0f}" if any(rows[i]["qty"] not in ("0", "") for i in ids) else "option, not in the total"
        index.append(f"| [`{path.name}`]({path.name}) | {g['to'].split(' (')[0]} | {', '.join(ids)} | {value} |")
        print(path.relative_to(ROOT), len(ids))
    (OUT / "README.md").write_text("\n".join(index) + "\n")
    if "--mark-review" in sys.argv:
        mark_review(rows, drafts)


if __name__ == "__main__":
    main()
