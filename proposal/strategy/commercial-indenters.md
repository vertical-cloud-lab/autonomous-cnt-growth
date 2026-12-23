# What a commercial instrument for the three tests would cost, beside the custom indenter

Sterling's comment on the narrated video v3 at 9:52: "assume we'll build our own indenter, but it's good
to know what the equivalent commercial price is."

**We build our own (DEC-524).** This page puts a price on the commercial route for comparison only. It
draws on the mechanical design's survey ([`design/mechanical/commercial-survey.md`](../../design/mechanical/commercial-survey.md),
2026-12-09) and adds purchase records: what US agencies paid (USAspending.gov) and UK universities'
tender awards. [`costs.py`](costs.py) reads the mechanical BOM at run time and writes
[`data/commercial_prices.csv`](data/commercial_prices.csv) (32 price records, each with its source) and
[`out/indenter_costs.json`](out/indenter_costs.json). No vendor was asked for a quote. Earlier draft
requests are in [`outreach/vendors/`](../../outreach/vendors/) (12 to 23), for Sterling to send or not.

## The answer

| Route | What it costs | Basis |
|---|---|---|
| **Custom at-line indenter (DEC-524)** | **$17,056 to $26,192** | `design/mechanical/bom.csv`: the at-line station ($14,399 to $14,726), shared parts ($381 to $962) and foil specimens ($30 to $120); `fab/bom-fab.csv` FB2: BYU shop hours for the 20 machined mechanical pieces, 118.6 h expected (44.9 to 207.7 h) at $50/h ($2,246 to $10,384; it replaced the BOM's 40 h guess on 2026-12-12 and, like it, includes the in-situ probe's pieces). The in-situ probe in the reactor is another $5,780 to $11,685 and has no commercial equivalent. |
| A commercial nanoindenter (flat punch and cyclic loading) | **$114,800 to $600,678**, median $295,000 (11 purchases, 2016 to 2026) | US federal contracts and one NSF award from 2026, the full price |
| Add a DMA for bending on foil | $120,720 to $133,300 (2 purchases, 2024 and 2025) | US federal contracts (TA Instruments) |
| A nanoindenter plus a DMA, for all three tests | **$235,520 to $733,978** | the two rows above |
| In the BOM as priced fallbacks (qty 0) | G200X $185,000 to $455,000 (M90); DMA 850 $100,000 to $160,000 (M91) | `design/mechanical/bom.csv` |

So one commercial nanoindenter costs 4.4 to 35.2 times the custom station's parts and shop time, and the
commercial route for all three tests costs 9 to 43 times as much. The custom number leaves out the
people who design, build and calibrate it; [`setup-plan.md`](setup-plan.md) gives that in person-weeks.

What the commercial route would do to the request: the overview's question 33 gives $935,097 to
$1,564,612 with a commercial indenter, against $735,097 to $1,074,612 with the custom one.

## Published prices

All prices are nominal, in the year paid. NSF MRI award amounts before 2023 are NSF's share only (MRI then
required 30 % cost sharing at Ph.D.-granting institutions), so those instruments may have cost up to the <!-- overreach: ok -->
award divided by 0.7. US federal contract amounts can include accessories, installation or service. UK
amounts are in pounds, excluding VAT, and are not converted.

| Instrument | Kind | Tests as sold | Price | Year | Buyer | Source |
|---|---|---|---|---|---|---|
| iMicro (KLA) | nanoindenter | P, C | $114,800 | 2016 | U.S. Navy | [N0018916P1033](https://www.usaspending.gov/award/CONT_AWD_N0018916P1033_9700_-NONE-_-NONE-) |
| Nanoindenter, model not named (Bruker) | nanoindenter | P, C | $202,980 | 2018 | U.S. Navy | [N0017319P1362](https://www.usaspending.gov/award/CONT_AWD_N0017319P1362_9700_-NONE-_-NONE-) |
| Nanoindenter, configured (Bruker) | nanoindenter | P, C | $138,360 | 2021 | U.S. Navy | [N0042121P0228](https://www.usaspending.gov/award/CONT_AWD_N0042121P0228_9700_-NONE-_-NONE-) |
| Nanomechanical tester, model not named (Bruker) | nanoindenter | P, C | $169,950 | 2021 | U.S. Army | [W911QY21P0176](https://www.usaspending.gov/award/CONT_AWD_W911QY21P0176_9700_-NONE-_-NONE-) |
| Nanomechanical tester, model not named (KLA) | nanoindenter | P, C | $320,271 | 2022 | U.S. Air Force | [FA239622P0128](https://www.usaspending.gov/award/CONT_AWD_FA239622P0128_9700_-NONE-_-NONE-) |
| Hysitron TS 77 Select (Bruker) | nanoindenter | P, C | $151,560 | 2024 | U.S. Navy | [N6893624P0408](https://www.usaspending.gov/award/CONT_AWD_N6893624P0408_9700_-NONE-_-NONE-) |
| IX05 operando indenter (FemtoTools) | nanoindenter | P, C | $295,000 | 2024 | U.S. Army | [W911PT25P0030](https://www.usaspending.gov/award/CONT_AWD_W911PT25P0030_9700_-NONE-_-NONE-) |
| Hysitron TI Premier II (Bruker) | nanoindenter | P, C | $418,935 | 2025 | U.S. Army | [W912HZ25PA022](https://www.usaspending.gov/award/CONT_AWD_W912HZ25PA022_9700_-NONE-_-NONE-) |
| Nanoindenter (FemtoTools) | nanoindenter | P, C | $440,685 | 2025 | NASA | [80TECH25P0001](https://www.usaspending.gov/award/CONT_AWD_80TECH25P0001_8000_-NONE-_-NONE-) |
| "Oxford IX05 nanoindenter" (Oxford Instruments, FemtoTools' parent; the IX05 above) | nanoindenter | P, C | $520,045 | 2026 | NASA | [80TECH26P0015](https://www.usaspending.gov/award/CONT_AWD_80TECH26P0015_8000_-NONE-_-NONE-) |
| Multimodal, MEMS-based nanoindenter (make not named) | nanoindenter | P, C | $600,678 | 2026 | NSF MRI, award total | [2509529](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2509529) |
| Nanoindenter (make not named) | nanoindenter | P, C | $586,231 (NSF's share) | 2022 | NSF MRI | [2214855](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2214855) |
| Hysitron TI 980 (Bruker) | nanoindenter | P, C | $400,455 and $454,179 (NSF's share) | 2017 | NSF MRI | [1725513](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=1725513), [1725771](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=1725771) |
| Hysitron TI 950 (Bruker) | nanoindenter | P, C | $248,725 (NSF's share) | 2011 | NSF MRI | [1126582](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=1126582) |
| G200 (Agilent, now KLA) | nanoindenter | P, C | $184,871 (NSF's share) | 2009 | NSF MRI | [0922994](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=0922994) |
| Hit 300 (Anton Paar) | nanoindenter | P, C | about $60,000 (one user review, unconfirmed) | 2023 | | [SelectScience](https://www.selectscience.net/product/hit-300-nanoindentation-tester) |
| Chiaro (Optics11) | soft-matter nanoindenter | P, C | $132,651 | 2018 | U.S. Dept. of Veterans Affairs | [36C24418P5031](https://www.usaspending.gov/award/CONT_AWD_36C24418P5031_3600_-NONE-_-NONE-) |
| In-situ indenter (Alemnis) | in-SEM or in-situ indenter | P, C | $412,051 | 2026 | NIST | [1333ND26PNB030244](https://www.usaspending.gov/award/CONT_AWD_1333ND26PNB030244_1341_-NONE-_-NONE-) |
| In-situ indenter with installation, training, warranty and service options (Hysitron, now Bruker) | in-SEM or in-situ indenter | P, C | $179,741 | 2015 | NIST | [DOCSB134115SU0949](https://www.usaspending.gov/award/CONT_AWD_DOCSB134115SU0949_1341_-NONE-_-NONE-) |
| DMA, model not named (TA Instruments) | DMA | P, C, B | $120,720 | 2024 | U.S. Air Force | [FA857124P0056](https://www.usaspending.gov/award/CONT_AWD_FA857124P0056_9700_-NONE-_-NONE-) |
| DMA, model not named (TA Instruments) | DMA | P, C, B | $133,300 | 2025 | U.S. FDA | [75F40125P00069](https://www.usaspending.gov/award/CONT_AWD_75F40125P00069_7524_-NONE-_-NONE-) |
| Q800 DMA (TA Instruments) | DMA | P, C, B | $149,940 (NSF's share) | 2014 | NSF MRI | [1427778](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=1427778) |
| 34TM-50 table-mounted testing system (Instron) | benchtop tester | P, B | $77,435 (50 kN frame; a 5 N load cell is extra) | 2023 | USDA ARS | [12805B23P0438](https://www.usaspending.gov/award/CONT_AWD_12805B23P0438_12H2_-NONE-_-NONE-) |
| F105-IM frame with FS05-012 0.5 N sensor (Mark-10) | benchtop tester | P, B | $12,040 list ($9,645 + $2,395) | 2026 | | [Mark-10 price list 2026](https://mark-10.com/downloads/catalogs-brochures-pricelists/Price_List_2026.pdf) |
| Depth-sensing nanoindentation instrument (Bruker) | nanoindenter | P, C | £145,000 | 2019 | University of Portsmouth | [Contracts Finder](https://www.contractsfinder.service.gov.uk/Notice/84be311a-f85a-4fbc-aad6-99dafcac935b) |
| iMicro nanomechanical test system (KLA) | nanoindenter | P, C | £122,700 | 2024 | UK Atomic Energy Authority | [Contracts Finder](https://www.contractsfinder.service.gov.uk/Notice/01764ded-f214-4368-aa4b-2208aab7cf27) |
| High-speed nanoindenter (Bruker) | nanoindenter | P, C | £115,000 | 2025 | University of Warwick | [Find a Tender](https://www.find-tender.service.gov.uk/Notice/020292-2025) |
| Nanoindenter for an SEM (via a UK distributor) | in-SEM or in-situ indenter | P | £105,000 | 2018 | University of Sheffield | [Contracts Finder](https://www.contractsfinder.service.gov.uk/Notice/a0fe6d47-bd6e-45b7-bf05-dfadd6ba133b) |
| SEM indenter (Alemnis) | in-SEM or in-situ indenter | P, C | £81,684 | 2018 | University of Nottingham | [Contracts Finder](https://www.contractsfinder.service.gov.uk/Notice/6220f6be-ad26-44e3-b6e3-eb46dd4e6b58) |
| High-temperature in-situ test stage (Alemnis) | in-SEM or in-situ indenter | P, C | £395,000 | 2022 | UK Atomic Energy Authority | [Find a Tender](https://www.find-tender.service.gov.uk/Notice/025876-2022) |
| SEM picomechanical indenter (Oxford Instruments), with installation, training and 2 years of service | in-SEM or in-situ indenter | P, C | £290,000 | 2025 | Northumbria University | [Find a Tender](https://www.find-tender.service.gov.uk/Notice/009406-2025) |

P is flat punch, C cyclic loading, B bending on foil. "Tests as sold" comes from the capability table in
the mechanical survey. Nanoindenters run cyclic loading as CSM or nanoDMA at small amplitudes; none is
sold with a foil-bending fixture.

I found no public price for KLA's iNano or G200X, or for Bruker's PI 89 (keyword searches of
USAspending.gov and the UK tender sites). The BOM's M90 band, $185,000 to $455,000, stands for the
G200X.

## What each can and can't do that the custom one does

The custom at-line station's targets are REQ-504 to REQ-511 in [`requirements/requirements.yaml`](../../requirements/requirements.yaml).

| Need | Custom at-line station | Benchtop nanoindenter (G200X, TI Premier or TI 980, iMicro) | In-SEM indenter (Alemnis, FemtoTools, PI 89) | DMA (DMA 850) | Benchtop tester (Mark-10, Instron 5 N) |
|---|---|---|---|---|---|
| Compress forests 0.05 to 3 mm tall to 80 % strain: 5 mm stroke or more (REQ-505) | Yes: 25 mm stage (MTS25), 1 N and 10 N load cells | G200X XP head: 1.5 mm total travel, more than 500 µm depth. TI xZ 500 stage: 500 µm. iMicro: 80 µm. Short for 1 to 3 mm forests | Partly: 25 to 80 µm piezo strokes (FemtoTools adds 21 mm of coarse travel), in an SEM's vacuum | Yes: 25 mm travel, 18 N | Stroke yes; force resolution about 10 mN (Instron 5 N cell), short of the 0.05 mN target |
| Cyclic loading 0.1 to 15 µm at 0.1 to 100 Hz, 10⁴ cycles unattended (REQ-506) | Yes: piezo (PAS005) on the load train | Yes at small amplitude (CSM, nanoDMA) | Yes: fatigue to 500 Hz (FemtoTools) | Yes: 0.001 to 200 Hz | Slow cycling only |
| Four- and three-point bending of 25 and 50 µm foil, touching only bare foil (REQ-507) | Yes: custom rollers and fixture | No fixture sold | No | Three-point bending clamps; a foil fixture would be custom | Yes, with a custom fixture |
| Robot loads the specimen on a kinematic seat (REQ-510) | Yes: kinematic seat and load shuttle (DEC-714) | No robot port advertised; a robot would load through the door | No: SEM load lock | No | Possible, open frame |
| Every channel commanded and read by our own code (REQ-511) | Yes: Thorlabs and DAQ interfaces with documented protocols | No external API found | No API found | TA TRIOS has the most open data path (JSON export, command line) | Mark-10 PC-control option |
| Sidewall video synchronized with force, 30 frames/s (REQ-509) | Yes: telecentric camera | No | SEM imaging, in vacuum | No | No |
| Tested next to the reactor, minutes after growth (SQ-73) | Yes | Only if moved into the cell | No | Only if moved into the cell | Yes |
| Tested in the reactor while the forest grows | The in-situ probe, a separate custom part | No | No | No | No |

**What the commercial instruments do that the custom one can't:**

- They resolve nanometers and micronewtons: 0.01 nm and 50 nN (G200 XP head), against the custom
  station's 0.2 µm and 0.05 mN.
- They measure hardness and modulus of thin films to ISO 14577, with calibrated tip area functions.
- They come with heating stages (350 °C on the G200, 800 °C on Bruker's xSol and in-SEM stages), service
  contracts and a user base.

None of that is needed for millimeter-tall forests, whose responses are measured in millinewtons over
hundreds of micrometers.

**Using one we don't own.** The University of Utah Nanofab has a Hysitron TI Premier, at $42 an hour on
campus and $64.68 for off-campus academics. Its page lists a maximum load of about 100 µN, which looks
like a unit error, so check it before booking (survey sources S36 and S37). POC-501 can run there if BYU
has no instrument.
