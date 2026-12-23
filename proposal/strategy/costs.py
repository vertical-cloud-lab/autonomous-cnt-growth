"""The custom at-line indenter's cost from the mechanical BOM, beside published prices of commercial instruments.

Reads design/mechanical/bom.csv and the shop-hours line FB2 of fab/bom-fab.csv at run time (so a BOM change
shows up here; FB2 replaced the mechanical BOM's 40 h guess, XM1, on 2026-12-12), writes
data/commercial_prices.csv (every published price with its source) and out/indenter_costs.json (the
custom cost by group and the commercial ranges the figure and commercial-indenters.md quote).

    python proposal/strategy/costs.py

Prices are nominal, in the year paid. NSF MRI award amounts before the 2023 competition are NSF's share:
MRI then required 30 % cost sharing at Ph.D.-granting institutions, so the instrument could have cost up
to the award divided by 0.7. UK tender values are in pounds, excluding VAT, and are not converted.
"""
from __future__ import annotations

import csv
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BOM = ROOT / "design" / "mechanical" / "bom.csv"
FAB = ROOT / "fab" / "bom-fab.csv"
SHOP = "FB2"            # BYU machine shop hours for every machined mechanical piece (fab/out/hours.csv)

NSF = "https://www.nsf.gov/awardsearch/show-award/?AWD_ID={}"
USA = "https://www.usaspending.gov/award/CONT_AWD_{}"
CF = "https://www.contractsfinder.service.gov.uk/Notice/{}"
FT = "https://www.find-tender.service.gov.uk/Notice/{}"
SURVEY = "design/mechanical/commercial-survey.md"

# kind: what the instrument is; covers: which of the three tests it can run as sold
# (P flat punch, C cyclic loading, B bending on foil), from the capability table in SURVEY.
NANO, SEM, DMA, UTM, SOFT = ("nanoindenter", "in-SEM or in-situ indenter", "DMA",
                             "benchtop tester with a small load cell", "soft-matter nanoindenter")
RECORDS = [
    # US federal contracts (USAspending.gov): what an agency paid
    dict(instrument="iMicro nanoindenter (KLA)", maker="KLA", kind=NANO, covers="P C", price=114_800, cur="USD",
         year=2016, buyer="U.S. Navy", basis="US federal contract", ref="N0018916P1033",
         url=USA.format("N0018916P1033_9700_-NONE-_-NONE-"), note="sold by a distributor"),
    dict(instrument="Nanoindenter (Bruker)", maker="Bruker", kind=NANO, covers="P C", price=202_980, cur="USD",
         year=2018, buyer="U.S. Navy", basis="US federal contract", ref="N0017319P1362",
         url=USA.format("N0017319P1362_9700_-NONE-_-NONE-"), note="model not named"),
    dict(instrument="Nanoindenter, configured (Bruker)", maker="Bruker", kind=NANO, covers="P C", price=138_360,
         cur="USD", year=2021, buyer="U.S. Navy", basis="US federal contract", ref="N0042121P0228",
         url=USA.format("N0042121P0228_9700_-NONE-_-NONE-"), note="model not named"),
    dict(instrument="Hysitron TI Premier II dynamic nanoindenter (Bruker)", maker="Bruker", kind=NANO,
         covers="P C", price=418_935, cur="USD", year=2025, buyer="U.S. Army", basis="US federal contract",
         ref="W912HZ25PA022", url=USA.format("W912HZ25PA022_9700_-NONE-_-NONE-"), note=""),
    dict(instrument="Nanoindenter (FemtoTools)", maker="FemtoTools (Oxford Instruments)", kind=NANO,
         covers="P C", price=440_685, cur="USD", year=2025, buyer="NASA", basis="US federal contract",
         ref="80TECH25P0001", url=USA.format("80TECH25P0001_8000_-NONE-_-NONE-"),
         note="for near-surface properties at high lateral resolution"),
    dict(instrument="\"Oxford IX05 nanoindenter\" (Oxford Instruments)", maker="Oxford Instruments", kind=NANO,
         covers="P C", price=520_045, cur="USD", year=2026, buyer="NASA", basis="US federal contract",
         ref="80TECH26P0015", url=USA.format("80TECH26P0015_8000_-NONE-_-NONE-"),
         note="model name as written in the record"),
    dict(instrument="Nanomechanical tester (Bruker)", maker="Bruker", kind=NANO, covers="P C", price=169_950,
         cur="USD", year=2021, buyer="U.S. Army", basis="US federal contract", ref="W911QY21P0176",
         url=USA.format("W911QY21P0176_9700_-NONE-_-NONE-"), note="model not named"),
    dict(instrument="Nanomechanical tester (KLA)", maker="KLA", kind=NANO, covers="P C", price=320_271, cur="USD",
         year=2022, buyer="U.S. Air Force", basis="US federal contract", ref="FA239622P0128",
         url=USA.format("FA239622P0128_9700_-NONE-_-NONE-"), note="model not named"),
    dict(instrument="Hysitron TS 77 Select nanoindenter (Bruker)", maker="Bruker", kind=NANO, covers="P C",
         price=151_560, cur="USD", year=2024, buyer="U.S. Navy", basis="US federal contract", ref="N6893624P0408",
         url=USA.format("N6893624P0408_9700_-NONE-_-NONE-"), note=""),
    dict(instrument="IX05 operando indenter (FemtoTools)", maker="FemtoTools (Oxford Instruments)", kind=NANO,
         covers="P C", price=295_000, cur="USD", year=2024, buyer="U.S. Army", basis="US federal contract",
         ref="W911PT25P0030", url=USA.format("W911PT25P0030_9700_-NONE-_-NONE-"),
         note="the model NASA bought in 2026 (80TECH26P0015)"),
    dict(instrument="In-situ indenter (Alemnis)", maker="Alemnis", kind=SEM, covers="P C", price=412_051,
         cur="USD", year=2026, buyer="NIST", basis="US federal contract", ref="1333ND26PNB030244",
         url=USA.format("1333ND26PNB030244_1341_-NONE-_-NONE-"), note=""),
    dict(instrument="In-situ indenter (Hysitron, now Bruker)", maker="Bruker", kind=SEM, covers="P C",
         price=179_741, cur="USD", year=2015, buyer="NIST", basis="US federal contract", ref="DOCSB134115SU0949",
         url=USA.format("DOCSB134115SU0949_1341_-NONE-_-NONE-"),
         note="with installation, training, warranty and service options"),
    dict(instrument="Chiaro nanoindenter (Optics11)", maker="Optics11", kind=SOFT, covers="P C", price=132_651,
         cur="USD", year=2018, buyer="U.S. Dept. of Veterans Affairs", basis="US federal contract",
         ref="36C24418P5031", url=USA.format("36C24418P5031_3600_-NONE-_-NONE-"), note="sold by a distributor"),
    dict(instrument="Dynamic mechanical analyzer (TA Instruments)", maker="TA Instruments", kind=DMA,
         covers="P C B", price=120_720, cur="USD", year=2024, buyer="U.S. Air Force", basis="US federal contract",
         ref="FA857124P0056", url=USA.format("FA857124P0056_9700_-NONE-_-NONE-"), note="model not named"),
    dict(instrument="Dynamic mechanical analyzer (TA Instruments)", maker="TA Instruments", kind=DMA,
         covers="P C B", price=133_300, cur="USD", year=2025, buyer="U.S. FDA", basis="US federal contract",
         ref="75F40125P00069", url=USA.format("75F40125P00069_7524_-NONE-_-NONE-"), note="model not named"),
    dict(instrument="Model 34TM-50 table-mounted testing system (Instron)", maker="Instron", kind=UTM,
         covers="P B", price=77_435, cur="USD", year=2023, buyer="USDA Agricultural Research Service",
         basis="US federal contract", ref="12805B23P0438", url=USA.format("12805B23P0438_12H2_-NONE-_-NONE-"),
         note="50 kN frame; a 5 N load cell for forests is extra"),
    # NSF MRI awards (award amount; before 2023, NSF's share only)
    dict(instrument="G200 nanoindenter (Agilent, now KLA)", maker="KLA", kind=NANO, covers="P C", price=184_871,
         cur="USD", year=2009, buyer="NSF MRI award", basis="NSF award", ref="0922994", url=NSF.format("0922994"),
         note="NSF's share; cost sharing then required"),
    dict(instrument="Hysitron TI 950 (Bruker)", maker="Bruker", kind=NANO, covers="P C", price=248_725, cur="USD",
         year=2011, buyer="NSF MRI award", basis="NSF award", ref="1126582", url=NSF.format("1126582"),
         note="NSF's share; cost sharing then required"),
    dict(instrument="Hysitron TI 980 (Bruker)", maker="Bruker", kind=NANO, covers="P C", price=400_455, cur="USD",
         year=2017, buyer="NSF MRI award", basis="NSF award", ref="1725513", url=NSF.format("1725513"),
         note="NSF's share; cost sharing then required"),
    dict(instrument="Hysitron TI 980 (Bruker)", maker="Bruker", kind=NANO, covers="P C", price=454_179, cur="USD",
         year=2017, buyer="NSF MRI award", basis="NSF award", ref="1725771", url=NSF.format("1725771"),
         note="NSF's share; cost sharing then required"),
    dict(instrument="Nanoindenter (make not named)", maker="not named", kind=NANO, covers="P C", price=586_231,
         cur="USD", year=2022, buyer="NSF MRI award", basis="NSF award", ref="2214855", url=NSF.format("2214855"),
         note="NSF's share; cost sharing then required"),
    dict(instrument="Multimodal, MEMS-based nanoindenter (make not named)", maker="not named", kind=NANO,
         covers="P C", price=600_678, cur="USD", year=2026, buyer="NSF MRI award", basis="NSF award",
         ref="2509529", url=NSF.format("2509529"), note="award total; no cost sharing since 2023"),
    dict(instrument="Q800 DMA (TA Instruments)", maker="TA Instruments", kind=DMA, covers="P C B", price=149_940,
         cur="USD", year=2014, buyer="NSF MRI award", basis="NSF award", ref="1427778", url=NSF.format("1427778"),
         note="NSF's share; cost sharing then required"),
    # List prices and reviews
    dict(instrument="F105-IM test frame with FS05-012 0.5 N sensor (Mark-10)", maker="Mark-10", kind=UTM,
         covers="P B", price=12_040, cur="USD", year=2026, buyer="", basis="list price", ref="Price List 2026",
         url="https://mark-10.com/downloads/catalogs-brochures-pricelists/Price_List_2026.pdf",
         note="$9,645 frame plus $2,395 sensor; slow cycling only ($460 option)"),
    dict(instrument="Hit 300 (Anton Paar)", maker="Anton Paar", kind=NANO, covers="P C", price=60_000, cur="USD",
         year=2023, buyer="", basis="user review (unconfirmed)", ref="SelectScience",
         url="https://www.selectscience.net/product/hit-300-nanoindentation-tester",
         note="about $60k per one user review; 200 um stroke"),
    # UK public tenders (pounds, excluding VAT; not converted)
    dict(instrument="Nanoindenter for an SEM (supplier: a UK distributor)", maker="not named", kind=SEM,
         covers="P", price=105_000, cur="GBP", year=2018, buyer="University of Sheffield", basis="UK tender award",
         ref="a0fe6d47", url=CF.format("a0fe6d47-bd6e-45b7-bf05-dfadd6ba133b"), note=""),
    dict(instrument="Alemnis SEM Indenter", maker="Alemnis", kind=SEM, covers="P C", price=81_684, cur="GBP",
         year=2018, buyer="University of Nottingham", basis="UK tender award", ref="6220f6be",
         url=CF.format("6220f6be-ad26-44e3-b6e3-eb46dd4e6b58"),
         note="supply, installation, training and maintenance; via a distributor"),
    dict(instrument="Depth sensing nanoindentation instrument (Bruker)", maker="Bruker", kind=NANO, covers="P C",
         price=145_000, cur="GBP", year=2019, buyer="University of Portsmouth", basis="UK tender award",
         ref="84be311a", url=CF.format("84be311a-f85a-4fbc-aad6-99dafcac935b"), note=""),
    dict(instrument="In-situ high-temperature mechanical test stage (Alemnis)", maker="Alemnis", kind=SEM,
         covers="P C", price=395_000, cur="GBP", year=2022, buyer="UK Atomic Energy Authority",
         basis="UK tender award", ref="025876-2022", url=FT.format("025876-2022"),
         note="integrated into microscopes in a radiological area"),
    dict(instrument="iMicro nanomechanical test system (KLA)", maker="KLA", kind=NANO, covers="P C",
         price=122_700, cur="GBP", year=2024, buyer="UK Atomic Energy Authority", basis="UK tender award",
         ref="01764ded", url=CF.format("01764ded-f214-4368-aa4b-2208aab7cf27"), note="via a distributor"),
    dict(instrument="High speed nanoindenter (Bruker)", maker="Bruker", kind=NANO, covers="P C", price=115_000,
         cur="GBP", year=2025, buyer="University of Warwick", basis="UK tender award", ref="020292-2025",
         url=FT.format("020292-2025"), note=""),
    dict(instrument="SEM picomechanical indenter (Oxford Instruments)", maker="Oxford Instruments", kind=SEM,
         covers="P C", price=290_000, cur="GBP", year=2025, buyer="Northumbria University",
         basis="UK tender award", ref="009406-2025", url=FT.format("009406-2025"),
         note="with installation, training and two years of service"),
]


def bom_groups() -> dict:
    """Sum the mechanical BOM by group (qty x unit price, low and high), skipping dropped lines."""
    groups: dict[str, list[float]] = {}
    lines: dict[str, list[str]] = {}
    for r in csv.DictReader(BOM.open()):
        if r["status"].strip().lower() == "dropped":
            continue
        g = r["subsystem"].split("/", 1)[-1]
        q = float(r["qty"] or 0)
        lo, hi = float(r["unit_low_usd"] or 0) * q, float(r["unit_high_usd"] or 0) * q
        acc = groups.setdefault(g, [0.0, 0.0])
        acc[0] += lo
        acc[1] += hi
        if q:
            lines.setdefault(g, []).append(r["id"])
    return {g: dict(low=round(v[0]), high=round(v[1]), lines=lines.get(g, [])) for g, v in groups.items()}


def commercial_options() -> dict:
    """The BOM's priced commercial fallbacks (qty 0), at their unit prices."""
    return {r["id"]: dict(item=r["item"], vendor=r["vendor"], part=r["vendor_pn"],
                          low=float(r["unit_low_usd"] or 0), high=float(r["unit_high_usd"] or 0))
            for r in csv.DictReader(BOM.open()) if r["subsystem"].endswith("commercial-option")}


def shop_hours() -> dict:
    """The mechanical pieces' machine-shop line (FB2): all 20 machined pieces, the in-situ probe's included, as the
    40 h line XM1 it replaced covered them too."""
    r = next(r for r in csv.DictReader(FAB.open()) if r["id"] == SHOP)
    q = float(r["qty"] or 1)
    return dict(line=SHOP, low=round(float(r["unit_low_usd"]) * q), high=round(float(r["unit_high_usd"]) * q),
                what=r["item"], spec=r["spec"])


def main() -> None:
    g = bom_groups()
    shop = shop_hours()
    custom_low = g["at-line"]["low"] + g["shared"]["low"] + g["specimens"]["low"] + shop["low"]
    custom_high = g["at-line"]["high"] + g["shared"]["high"] + g["specimens"]["high"] + shop["high"]
    usd = [r for r in RECORDS if r["cur"] == "USD"]
    recent = [r for r in usd if r["year"] >= 2016]
    nano = sorted(r["price"] for r in recent if r["kind"] == NANO and "share" not in r["note"]
                  and "unconfirmed" not in r["basis"])
    dma = sorted(r["price"] for r in recent if r["kind"] == DMA)
    out = dict(
        bom=str(BOM.relative_to(ROOT)), bom_groups=g, shop=shop,
        custom_at_line=dict(low=custom_low, high=custom_high,
                            what="at-line station + shared parts + foil specimens + BYU shop hours for the "
                                 "machined mechanical pieces (fab/bom-fab.csv FB2)"),
        in_situ_probe=g.get("in-situ"),
        commercial_in_bom=commercial_options(),
        nanoindenter_paid_2016_on=dict(n=len(nano), low=nano[0], high=nano[-1], median=statistics.median(nano),
                                       basis="US federal contracts and NSF awards without cost sharing"),
        dma_paid_2016_on=dict(n=len(dma), low=dma[0], high=dma[-1]),
        pair_nanoindenter_plus_dma=dict(low=nano[0] + dma[0], high=nano[-1] + dma[-1]),
        ratio_nanoindenter_to_custom=dict(low=round(nano[0] / custom_high, 1), high=round(nano[-1] / custom_low, 1)),
        ratio_pair_to_custom=dict(low=round((nano[0] + dma[0]) / custom_high, 1),
                                  high=round((nano[-1] + dma[-1]) / custom_low, 1)),
        n_records=len(RECORDS),
    )
    (HERE / "data").mkdir(exist_ok=True)
    with (HERE / "data" / "commercial_prices.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(RECORDS[0]))
        w.writeheader()
        w.writerows(RECORDS)
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "indenter_costs.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "bom_groups"}, indent=1))
    print({k: (v["low"], v["high"]) for k, v in g.items()})


if __name__ == "__main__":
    main()
