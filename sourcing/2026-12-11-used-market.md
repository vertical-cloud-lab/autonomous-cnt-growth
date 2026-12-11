# Used-market sourcing, 2026-12-11 (issue 52)

A search of the used, surplus and refurbished market for the instrument's expensive and long-lead parts:
the mobile cobot, the furnace, pump and hygrometer, the mass flow controllers, the vacuum hardware and
gas valves, the enclosure and gas cabinet, and the characterization and test parts. The searching was done through the lab Pi
in one hour (15:44 to 16:37 UTC) plus a short university and government surplus round (17:07 to 17:13
UTC), and the review after it. Every price below is an asking price
read on 2026-12-11, and most listings will be gone in a few weeks. The tables are evidence of what used
units cost and how they differ from the BOM spec. Nothing here is a quote, an offer or an order.

Files:

- [`used-candidates.csv`](used-candidates.csv): one row per candidate, keyed by BOM id (columns below).
- [`used_savings.py`](used_savings.py): rebuilds the savings table and the per-item tables in this file
  from the CSV and `bom/bom.csv` (`python sourcing/used_savings.py`, `--tables --top 3`).
- [`img/2026-12-11/`](img/2026-12-11/): cropped screenshots of the top listings, with no contact details.

`bom/bom.csv` is untouched: the BOM audit in issue 51 is rewriting its prices and lead times. The used
options it should fold in are listed [below](#what-the-bom-audit-issue-51-should-fold-in).

## Summary

**Total possible saving** against the BOM's new prices, counting each BOM line's best (rank-1) candidate
once and leaving out options (qty 0):

- Rank-1 candidates marked `consider`: **$16,468 to $21,561** against the BOM's low and high new prices ($1,808 to $1,917 of it on prices read on the listing page).
- Rank-1 candidates marked `check-first` (an open question decides whether they fit): a further **$22,857 to $39,183** ($19,280 to $33,106 on listing-page prices).
- Both together: $39,325 to $60,743.

The BOM baseline is $246,472 to $367,625 ([`bom/cost.md`](../bom/cost.md) at 0dacee9), so used parts
could take about 16 to 17 % off it, or about 6 to 7 % on the `consider` lines alone; about 62 % of the total depends on an open question. Almost all of it is in a handful of lines:

- **The cobot arm (R1, `check-first`, $13,137 to $24,170).** No complete used MiR250 with UR arm was for
  sale, but U.S. resellers stock the UR10e (the UR12e-1300 before UR's 2025 rename) at $27,900 to $34,000
  against $44,636 to $55,669 new. A used arm on a new MiR250 and top module fits `design/robotics/`
  unchanged, provided the integrator will commission a customer's arm and the control box runs from the
  base ([details](#robotics-does-a-used-arm-or-another-base-fit-designrobotics)).
- **The ventilated enclosure (SF28, `check-first`, $6,143 to $8,936)**, only if Rob and BYU EHS accept a
  used HEPA balance enclosure without bag-in/bag-out instead of the XPert Nano.
- **The gripper and charger (R2 and R11, `consider`).** A used Hand-E with coupling is about $2,400 and a
  used MiR Charge 48V $3,000. The BOM's Hand-E price ($8,416.41) is well above other distributors'
  $4,725 to $4,830, so most of R2's saving is a BOM correction, not a used-market gain (about $2,300).
- **Small instruments with a deep used market (`consider`)**: the telecentric lens C1 ($445.50 against
  $1,915), the displacement sensor M05 ($115 against $1,314, checked on arrival), the heater supply G84
  ($690 against $1,688), a rebuilt scroll pump G40 with a one-year warranty ($2,365 against $3,609), four
  Alicat controllers recalibrated by Alicat (about $1,140 to $1,280 each against $1,841), the LabJack M04
  ($547 surplus), the Edwards isolation valve G39 and a lot of Swagelok G32 valves.

**What stays new:** the gas detector, oxygen monitor and safety controller (SF13, SF16, SF1), the
lockable and switch-indicating valves (G87, G86), the in-line filters (G56), the DMT153 hygrometer (G44,
launched in March 2026, so there is no used one), the 100 g load cells (M02, none listed) and the
lines where nothing was found (G42, M21, G11 and others; see each table).

**Caveats.** Every price is an asking price on 2026-12-11; eBay prices were read through search snippets
and PicClick because eBay blocked the browser; and nearly all of these listings will be gone by the
earliest start date (October 1, 2027). Use the numbers as evidence of what used units cost and as the
names of brokers to ask for a representative quote, not as budget lines.

### Savings per BOM line (rank-1 candidate)

`python sourcing/used_savings.py` rebuilds this table. Units are the BOM quantity, or fewer if the listing
offers fewer. Savings are per unit and per line, against the BOM's low and high new prices.

| BOM id | Item | Units | Rank-1 candidate | Rec. | Used total per unit ($) | Saving per unit vs new low / high ($) | Line saving vs new low / high ($) | Price basis |
|---|---|---|---|---|---|---|---|---|
| R1 | Mobile cobot: UR12e-1300 arm on a MiR250 base ... | 1 of 1 | Build-up with a used arm: the UR10e with OEM control box (R1a rank 1) ... | check-first | 31,499 | 13,137 / 24,170 | 13,137 / 24,170 | listing |
| R1a | UR12e-1300 arm with controller and pendant ... | 0 of 0 | Universal Robots UR10e with OEM control box and teach pendant ... | consider | 31,499 | 13,137 / 24,170 | option (qty 0) | listing |
| R1b | MiR250 autonomous mobile robot (base for the ... | 0 of 0 | Mobile Industrial Robots MiR250 AMR, unused, auction of 41 units in ... | check-first | n/a | n/a | n/a (price on request or unknown) | on-request |
| R1c | OPTION: FANUC CRX-10iA/L arm ... | 0 of 0 | FANUC CRX-10iA/L, new aged stock, under 1 operating hour, full FANUC ... | consider | 29,900 | 16,126 / 20,823 | option (qty 0) | listing |
| R11 | MiR Charge 48V automatic charging station | 1 of 1 | MiR Charge 48V (part MiRCharge48V; internal ZIVAN SG3 charger), used ... | consider | 3,308 | -308 / 2,692 | -308 / 2,692 | search-snippet |
| R2 | Robotiq Hand-E kit for UR e-Series ... | 1 of 1 | Robotiq Hand-E gripper (2023), used, 'fully tested', sold as shown | consider | 2,400 | 6,016 / 7,100 | 6,016 / 7,100 | search-snippet |
| G1 | Tube furnace, 1 in., 120 V (MTI OTF-1200X-S) | 1 of 1 | MTI OTF-1200X-S split tube furnace, 110 V (eBay item 940131138563) ... | consider | 2,717 | 679 / 679 | 679 / 679 | search-snippet |
| G40 | Dry scroll pump, Agilent IDP-3, 115 V (IDP3B01) | 1 of 1 | Agilent IDP-3 dry scroll pump, rebuilt by PTB Sales (new tip seals ... | consider | 2,365 | 1,244 / 1,353 | 1,244 / 1,353 | listing |
| G44 | Hygrometer, Vaisala DMT153 (-80 to +20 C Td ... | 1 of 1 | Vaisala DMT153, new, Scaled Instruments (US distributor) | no-saving | 3,182 | -415 / 318 | not counted (no-saving) | search-snippet |
| G24 | MFC, C2H4, 1 SLPM (Alicat MC-1SLPM-D-DB9M kit) | 1 of 1 | Alicat MC-1SLPM-D/5M, 1 SLPM, calibrated air, RIN 5IN (analog ... | consider | 1,187 | 654 / 654 | 654 / 654 | search-snippet |
| G26 | MFC, Ar, 2 SLPM (Alicat MC-2SLPM-D-DB9M kit) | 1 of 1 | Alicat MC-2SLPM-D-DB9M, calibrated N2, RIN 10IN (analog setpoint ... | consider | 1,185 | 656 / 656 | 656 / 656 | search-snippet |
| G28 | MFC, 1 % O2 in Ar, 100 SCCM (Alicat ... | 1 of 1 | Alicat MC-100SCCM-D-DB15-SV/5M, 100 SCCM, display, DB15 connector, SV ... | consider | 1,277 | 564 / 564 | 564 / 564 | listing |
| C12 | Purge MFC, Ar, 500 sccm (Alicat ... | 1 of 1 | Alicat MC-500SCCM-D/5M, 500 SCCM, display, 24 V (gas calibration not ... | consider | 1,136 | 705 / 705 | 705 / 705 | search-snippet |
| G10 | 6-way cross, 4.5 in. CF (Lesker C6-0450) | 1 of 1 | Conflat (CF) 6-way cross, 4.5 in. CF flanges, stainless, new in ... | check-first | 750 | 1,017 / 1,017 | 1,017 / 1,017 | search-snippet |
| G16 | Gate valve, 2.5 in., pneumatic (Lesker ... | 1 of 1 | VAT 12136-PA24-0001/0817 Series 12.1 gate valve, DN63 (2.5 in.) ... | check-first | 1,400 | 315 / 315 | 315 / 315 | search-snippet |
| G39 | Pump isolation valve, KF40 pneumatic NC ... | 1 of 1 | Edwards PV40PKA angle isolation valve, C41411000, used working ... | consider | 300 | 806 / 806 | 806 / 806 | search-snippet |
| G42 | Vent valve, KF25, 24 V DC (Lesker ASVQF25-24DC) | 1 of 1 | Ideal Vacuum Delta-P P1010137 KF25 (NW25) solenoid vent valve, 110 ... | reference | n/a | n/a | n/a (price on request or unknown) | search-snippet |
| G43 | Convection gauge, KF40 (Lesker KJL275808) | 1 of 1 | InstruTech CVM211GBL Stinger convection-enhanced Pirani gauge with ... | check-first | 390 | 183 / 183 | 183 / 183 | search-snippet |
| G45 | Capacitance manometer, 1000 Torr (MKS ... | 0 of 0 | MKS 626B13TBE Baratron, 1000 Torr, 0-10 V out, 8 VCR fitting, +/-15 V ... | no-saving | 1,490 | -85 / 16 | option (qty 0) | search-snippet |
| G87 | Lockable manual diaphragm valve, 1/4 in. tube ... | 5 of 5 | Swagelok 6LVV-DPS4, 316L VIM-VAR UHP diaphragm-sealed valve, 1/4 in. ... | stay-new | 210 | 90 / 340 | not counted (stay-new) | search-snippet |
| G32 | NC pneumatic diaphragm valve, 1/4 in. tube ... | 3 of 3 | Swagelok 6LVV-DPS4-C, 2-port diaphragm valve, NC pneumatic, SC-11 ... | consider | 75 | 325 / 625 | 975 / 1,875 | search-snippet |
| G34 | NO pneumatic diaphragm valve, 1/4 in. tube ... | 2 of 2 | Swagelok 6LVV-DPS4-O, 316L VIM-VAR UHP diaphragm-sealed valve ... | no-saving | 513 | -113 / 187 | not counted (no-saving) | search-snippet |
| G56 | Inline filter, 7 um, 1/4 in. tube (Swagelok ... | 1 of 5 | Swagelok SS-4FW-7, 1/4 in. tube OD, all-welded in-line filter, NOS ... | stay-new | 78 | 72 / 182 | not counted (stay-new) | search-snippet |
| SF28 | Ventilated nanomaterial enclosure, 3 ft ... | 1 of 1 | Labconco 3' XPert Filtered Balance System 3950301 with airflow ... | check-first | 2,085 | 6,143 / 8,936 | 6,143 / 8,936 | listing |
| SF35 | Base stand for SF28 | 1 of 1 | Labconco 3' telescoping stand with 3' work surface, bundled with the ... | check-first | n/a | n/a | n/a (price on request or unknown) | search-snippet |
| SF22 | Exhausted gas cabinet, 3 cylinders (Matheson ... | 1 of 1 | Matheson M1179F cylinder safety gas cabinet, double door with ... | check-first | 6,075 | 939 / 939 | 939 / 939 | search-snippet |
| G84 | Heater DC supply 20 V 10 A (TDK-Lambda Z20-10-U) | 1 of 1 | TDK-Lambda Z20-10-LAN-U (Z+ 200 W, 0-20 V 0-10 A, LAN option, US cord) | consider | 690 | 998 / 998 | 998 / 998 | search-snippet |
| C1 | Telecentric lens 0.5X 2/3 in. PlatinumTL, WD ... | 1 of 1 | Edmund Optics 0.5x 62932 C-Mount Telecentric Lens (eBay, Protech ... | consider | 446 | 1,470 / 1,470 | 1,470 / 1,470 | search-snippet |
| M09 | Telecentric lens, at-line camera (Edmund 63-729) | 1 of 1 | Edmund Optics 63741 (63-741) 0.5X compact telecentric lens assembly ... | check-first | 360 | 410 / 410 | 410 / 410 | search-snippet |
| M05 | Laser displacement sensor (Panasonic ... | 1 of 1 | Panasonic HL-G103-S-J laser sensor (eBay seller, UAE, 578 feedback ... | consider | 115 | 1,199 / 1,199 | 1,199 / 1,199 | search-snippet |
| M36 | Reed readout through the furnace port ... | 1 of 1 | Panasonic HL-G112-S-J laser displacement sensor, used, 'Working' ... | check-first | 265 | 235 / 2,735 | 235 / 2,735 | search-snippet |
| M02 | Load cell 0-1 N (100 g), qty 2 (Transducer ... | 1 of 2 | Transducer Techniques GSO-50-C / GSO-50 strain gauge load cell, 50 ... | no-saving | 765 | -20 / -20 | not counted (no-saving) | search-snippet |
| M03 | Load cell 0-10 N (1 kg) at-line swap-in ... | 1 of 1 | Transducer Techniques GSO series 1K gram (1000 g) universal load ... | check-first | 370 | 375 / 375 | 375 / 375 | search-snippet |
| M01 | Motorized compression stage 25 mm (Thorlabs ... | 1 of 1 | Thorlabs MTS25/M-Z8 25 mm motorized translation stage, M4 and M3 ... | consider | 875 | 302 / 302 | 302 / 302 | search-snippet |
| M01b | DC servo controller for M01 (Thorlabs KDC101) | 1 of 1 | Thorlabs KDC101 K-Cube brushed DC servo motor controller (eBay seller ... | no-saving | 710 | 117 / 117 | not counted (no-saving) | search-snippet |
| M01c | K-Cube power supplies, qty 3 (Thorlabs KPS201) | 3 of 3 | Thorlabs KCH601 K-Cube controller hub (6 bays, USB) with power ... | no-saving | 140 | -11 / -11 | not counted (no-saving) | search-snippet |
| M07 | Piezo driver, USB (Thorlabs KPC101) | 1 of 1 | Thorlabs KPZ101 K-Cube Piezo Controller, NEW, box never opened (eBay ... | check-first | 960 | 102 / 102 | 102 / 102 | search-snippet |
| M04 | Bridge DAQ (LabJack T7-PRO) | 1 of 1 | LabJack T7 Pro - Multifunctional DAQ - Brand New in Box (eBay surplus ... | consider | 547 | 507 / 507 | 507 / 507 | search-snippet |
| G11 | Substrate heater, 1 in. button, 1.00 in. stem ... | 1 of 1 | HeatWave Labs 101303-03B heater control center, 'powers on, no ... | reference | n/a | n/a | n/a (price on request or unknown) | search-snippet |
| M90 | Commercial nanoindenter option, qty 0 (KLA ... | 0 of 0 | Agilent / Hewlett-Packard / Keysight G200 / U9700A Nano Indenter / ... | check-first | n/a | n/a | n/a (price on request or unknown) | on-request |
| M91 | Commercial DMA option, qty 0 (TA Instruments ... | 0 of 0 | TA Instruments DMA Q800 (985001.901) with Gas Cooling Accessory GCA ... | check-first | n/a | n/a | n/a (price on request or unknown) | on-request |
| C22 | Raman spectrometer 532 nm option, qty 0 ... | 0 of 0 | InPhotonics RS2000-3b-532 echelle Raman spectrometer, 532 nm ... | check-first | 5,845 | 9,155 / 29,155 | option (qty 0) | search-snippet |
| C22a | Raman laser 532 nm 50 mW fiber-coupled option ... | 0 of 0 | Coherent Sapphire 532 OPSL laser head (FTP, fiber-coupled with a ... | check-first | 2,105 | 5,895 / 12,895 | option (qty 0) | search-snippet |
| C20 | Hang-down recording microbalance head (CI ... | 0 of 0 | Cahn D-200 Digital Recording Balance control unit (MPN 001-01320) ... | reference | 114 | n/a | n/a (price on request or unknown) | search-snippet |
| SF27 | Hydrogen generator (option C, qty 0) | 0 of 0 | VWR H2PEM-510-L1466 (97001-256) PEM hydrogen generator, 510 cc/min ... | check-first | 3,999 | 11,001 / 24,001 | option (qty 0) | listing |

## How the search was done

- **Browser:** the blocked-site-search rig (Xvfb, headed Chrome, an SSH SOCKS tunnel through the CubXL
  Pi), driven with Playwright over CDP: plain page loads, typing into search boxes and scrolling. The
  tunnel exits through **AS6510, Brigham Young University**. Nothing was installed or written on the Pi.
- **Pace:** one shared limit per site for every tab (Google one page per 20 s, Bing and DuckDuckGo 12 s,
  any other site 8 s). Three helper agents searched item groups in parallel through the same browser,
  within those limits, while the lead searched robotics.
- **Bot checks:** the first CAPTCHA, "confirm you are human" page, 403 or 429 on a site put it on a block
  list after one screenshot, and the tools refused that site from then on. No check was clicked or
  solved; there was no stealth, no human-like mouse movement and no retry.
- **eBay** returned a 403 error page to the browser, as it did in the heater reconstruction, so no eBay
  page was opened. eBay listings and prices come from search-engine snippets and from PicClick, an
  independent site that indexes eBay listings; they are marked `search-snippet`. Sterling should open
  any eBay listing by hand before relying on it.
- **No sign-ins, carts, bids, offers, quote forms or messages to sellers.** The questions for sellers are
  [listed](#questions-for-sellers) for Sterling.
- **Ranking:** spec match and evidence first (exact model and configuration, tested, return terms, photos
  of the unit), price second. The used total adds shipping and the cost of making the unit equal to the
  BOM line (recalibration, missing parts, filters, a new tip seal), each with its basis in the CSV.
- **Public repo:** no seller contact details, no usernames of individual sellers; brokers and dealers are
  named as businesses.

## When used makes sense here

- **Timing.** The earliest start for the January 2027 window is October 1, 2027 (NSF 27-500, III;
  `proposal/timeline.md`), and almost none of these listings will still be there. For the MRI budget the value of this search is evidence that a line could be lower,
  and the names of brokers that keep stock and give warranties (for example refurbished scroll pumps,
  UR10e arms, Z+ supplies). A used item in the budget needs a representative quote from such a broker at
  proposal time, like any other line.
- **Before the award.** Several items could be bought now with non-NSF funds for the proofs of concept,
  because their used prices are a fraction of new: a UR10e (or a rental) for POC-701 and POC-702, a
  Hand-E for POC-703, Alicat controllers, a scroll pump and the displacement sensor.
- **Purchasing.** eBay, auction and broker purchases go through BYU purchasing like any other (purchase
  order or card limits, sales tax, as-is terms, freight). Whether the MRI budget may carry refurbished or
  used items, and how, is a question for BYU's research office and the program officer; this report does
  not assume an answer.
- **What stays new.** Safety-critical sensing and safety-chain parts (SF13, SF16, SF1, the G86 valves
  with position switches) and in-line filters; see [Safety-critical parts stay new](#safety-critical-parts-stay-new).

## Ranked candidates per item

Top three per BOM id (all candidates are in the CSV). **Rec.**: `consider` (worth asking about), `check-first` (an open question decides whether it fits), `no-saving` (about the new price, or a saving too small for the risk), `avoid` (red flags: damage, seller record or random-stock wording), `stay-new` (not recommended used), `reference` (sold, gone, or a new-price reference). Prices in USD per unit; the used total adds shipping and the adders given in the CSV. eBay rows were read through search snippets or PicClick, not on eBay itself.

### Robotics

**R1, Mobile cobot: UR12e-1300 arm on a MiR250 base (MiR MC250 package)** (qty 1; new $110,000 to $170,000 per unit, lead time 60-120 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Build-up with a used arm: the UR10e with OEM control box (R1a rank 1) in place of the new UR12e-1300 inside ... | yes, if the integrator accepts a ... | check-first | arm: not stated, likely new or unused surplus (see R1a rank ... | 29,999 | 31,499 | 13,137 / 24,170 | listing, 16:11 | [surplusrecord.com](https://surplusrecord.com/listing/universal-robots-ur10e-cobot-robot-with-control-box-teach-pendant-1100521/) |

*Verdict:* No complete used MC250, and no other MiR-plus-UR mobile manipulator, was for sale. The used route is the build-up with a used UR10e (row 1): `check-first`, because MiR or Enabled Robotics must agree to integrate a customer's arm and the control-box power question must be answered. See [Robotics: does a used arm or another base fit](#robotics-does-a-used-arm-or-another-base-fit-designrobotics).

**R1a, OPTION (build-up or fixed arm): UR12e-1300 arm with CB7 controller and TP7 pendant** (qty 0; new $44,636 to $55,669 per unit, lead time 14-60 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Universal Robots UR10e with OEM control box and teach pendant; several available | yes | consider | not stated; 'purchased straight from manufacturer, receipts ... | 29,999 | 31,499 | 13,137 / 24,170 | listing, 16:11 | [surplusrecord.com](https://surplusrecord.com/listing/universal-robots-ur10e-cobot-robot-with-control-box-teach-pendant-1100521/) |
| 2 | Universal Robots UR10e (e-Series), certified pre-owned, arm only | yes | consider | Certified pre-owned: each unit has less than 1 year of ... | 34,000 + 0 | 35,500 | 9,136 / 20,169 | listing, 15:52 | [halfpricerobots.com](https://halfpricerobots.com/products/universal-robots-ur10e-collaborative-robot-copy) |
| 3 | Universal Robots UR10e, used and tested, 2022-2023 vintage, low hours, with control box and e-Series teach ... | yes | consider | Used, tested; the broker sources the unit from US dealer ... | 27,900 | 29,900 | 14,736 / 25,769 | listing, 15:53 | [zuronix.com](https://zuronix.com/equipment/universal-robots-ur10e) |

*Verdict:* The UR10e is the UR12e-1300 before UR's 2025 rename, and U.S. resellers stock them at $27,900 to $34,000 against $44,636 to $55,669 new. Rank 1 comes with an "OEM box": ask whether it is UR's AC or DC OEM control box. The same reseller rents UR10e arms from $1,300, which would suit POC-701 and POC-702 before the award. Option line (qty 0), so it is outside the total; its saving is counted under R1.

<img src="img/2026-12-11/R1a-1-surplusrecord.png" width="420" alt="R1a listing, rank 1"> <img src="img/2026-12-11/R1a-2-halfpricerobots.png" width="420" alt="R1a listing, rank 2">

**R1b, OPTION (build-up): MiR250 autonomous mobile robot** (qty 0; new $30,000 to $50,000 per unit, lead time 30-90 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Mobile Industrial Robots MiR250 AMR, unused, auction of 41 units in lots (12/23/26 sale) | yes (base only) | check-first | Unused (auction title) | n/a | n/a | n/a | on-request, 15:56 | [btmindustrial.com](https://btmindustrial.com/auctions) |
| 2 | MiR250 with ROEQ TML200 lifter, 2022, demonstration unit | yes (base); extra top module | check-first | Used, demonstration only, never used in production | n/a | n/a | n/a | on-request, 15:55 | [machinio.com](https://www.machinio.com/listings/119962884-2022-mir250-autonomous-mobile-robot-amr-with-roeq-tml200-lifter-in-birmingham-united-kingdom) |
| 3 | 'MIR 250 shelf Carrier Mobile Industrial Robot', brand new, $14,000 or best offer, freight (eBay, seen only ... | unknown | check-first | Brand new (snippet) | 14,000 | n/a | n/a | search-snippet, 15:57 | ebay.com (via google.com ... |

*Verdict:* Used MiR250s are scarce in the U.S. The December 23 auction of 41 unused units is the one large source; its catalog is on a site that showed a bot check, so the lot contents are unread. European units are price on request or sold. New list price: $51,832 at Allied Automation (snippet), above the BOM's $30,000 to $50,000.

<img src="img/2026-12-11/R1b-1-btmindustrial.png" width="420" alt="R1b listing, rank 1">

**R1c, OPTION (vendor consolidation): FANUC CRX-10iA/L arm with R-30iB Mini Plus controller** (qty 0; new $46,026 to $50,723 per unit, no lead time in the BOM)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | FANUC CRX-10iA/L, new aged stock, under 1 operating hour, full FANUC warranty | partial | consider | New aged stock, like new | 28,900 | 29,900 | 16,126 / 20,823 | listing, 16:03 | [cobotteam.com](https://www.cobotteam.com/product-page/unit-fanuc-crx-10ia-l) |

*Verdict:* Only relevant if the arm moves off UR; the model and top module are built on the UR12e.

**R11, MiR Charge 48V automatic charging station** (qty 1; new $3,000 to $6,000 per unit, lead time 30-90 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | MiR Charge 48V (part MiRCharge48V; internal ZIVAN SG3 charger), used, tested | yes | consider | Used, tested and in working order; external dents and wear ... | 3,000 + 8 | 3,308 | -308 / 2,692 | search-snippet, 15:58 | [eBay](https://www.ebay.com/itm/177793308980) |

*Verdict:* One used unit, tested, with dents, at $3,000 (snippet). New is $6,970 at FPE Automation (read on the page), so against the real new price it saves about $3,600; against the BOM's $3,000 low estimate it saves nothing. Ask about the contact plate behind the dents.

**R2, Parallel gripper: Robotiq Hand-E kit for UR e-Series (HND-ES-UR-KIT with the GRP-ES-CPL-077 coupling)** (qty 1; new $8,416 to $9,500 per unit, lead time 14-42 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Robotiq Hand-E gripper (2023), used, 'fully tested', sold as shown | partial (gripper only) | consider | Used (pre-owned), fully tested (snippet) | 1,800 + 0 | 2,400 | 6,016 / 7,100 | search-snippet, 15:59 | [eBay](https://www.ebay.com/itm/336567029941) |
| 2 | Robotiq Hand-E 'Adaptive Parallel Gripper for Harsh Environments' HND-ES-UR-KIT (for UR e-Series), pre-owned | yes (by title) | consider | Pre-owned (snippet) | n/a | n/a | n/a | search-snippet, 15:59 | [eBay](https://www.ebay.com/itm/840192105702) |

*Verdict:* Used Hand-E grippers sell for $1,300 to $1,800, usually without the e-Series coupling; with a coupling and fingertips, about $2,400. The BOM's $8,416.41 looks high: Motion lists the HND-ES-UR-KIT at $4,725 and Electromate the Hand-E at $4,830 (snippets), so the realistic saving is about $2,300.

### Growth: furnace, pump and hygrometer

**G1, Tube furnace, 1 in. tube, 120 V** (qty 1; new $3,396 per unit, lead time 14-42 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | MTI OTF-1200X-S split tube furnace, 110 V (eBay item 940131138563); photos show the furnace only (lid label ... | yes | consider | used; 'came from a working environment, a large research ... | 2,296 + 121 | 2,717 | 679 | search-snippet, 15:54 | [eBay](https://www.ebay.com/itm/940131138563) |
| 2 | Listed as MTI Corporation OTF-1200X-S 'dual heating zone' compact split tube furnace, 1.2 kW, 1200 C, 110 V ... | partial | check-first | used, not stated as tested | 2,000 | 2,300 | 1,096 | listing, 15:53 | [bid-on-equipment.com](https://www.bid-on-equipment.com/metal-shaping-and-finishing/metal-finishing-equipment/heat-treating-equipment/419462~mti-corporation-otf-1200x-s-tube-furnace.htm) |
| 3 | MTI Corporation OTF-1200X-S compact split tube furnace, 1.5 kW, 1100 C, 110 V 50/60 Hz, chamber 80 mm dia x ... | partial | check-first | used, not stated as tested | 2,000 | 2,300 | 1,096 | listing, 15:52 | [bid-on-equipment.com](https://www.bid-on-equipment.com/metal-shaping-and-finishing/metal-finishing-equipment/heat-treating-equipment/419459~mti-corporation-otf-1200x-s-tube-furnace.htm) |

*Verdict:* Buy used if it powers on. Rank 1 is the BOM's model and voltage with free 30-day returns; add MTI's 1 in. flange set and tube (about $300). The two Bid on Equipment units need nameplate photos (one listing says "dual zone", the photos say otherwise). A refurbished Lindberg/Blue M Mini-Mite ($880, 90-day warranty) suits proofs of concept, but its manual excludes flammable process gas (BOM note, issue 25). A university surplus lot of eleven split-tube heaters (untested, no controllers, $100 bid) is listed as a reference only.

<img src="img/2026-12-11/G1-1-ebay-via-picclick.png" width="420" alt="G1 listing, rank 1"> <img src="img/2026-12-11/G1-2-bid-on-equipment.png" width="420" alt="G1 listing, rank 2">

**G40, Dry scroll pump, Agilent IDP-3, 115 V** (qty 1; new $3,609 to $3,718 per unit, no lead time in the BOM)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Agilent IDP-3 dry scroll pump, rebuilt by PTB Sales (new tip seals, crank pilot bearings and O-rings; final ... | yes | consider | rebuilt (refurbished with warranty) | 2,365 | 2,365 | 1,244 / 1,353 | listing, 16:01 | [ptbsales.com](https://www.ptbsales.com/agilent-idp-3-service.html) |
| 2 | Agilent IDP-3 IDP3B01 dry scroll pump, standard version without inlet isolation valve, new in OEM box (open ... | yes | consider | new, open box (eBay condition 'New - Open box') | 2,850 + 0 | 2,850 | 759 / 868 | search-snippet, 15:59 | [eBay](https://www.ebay.com/itm/407409915205) |
| 3 | Agilent IDP-3 scroll pump, new, sold by Provac Sales on eBay (item 264386310066) | yes | no-saving | new (distributor) | 3,375 | 3,375 | 234 / 343 | search-snippet, 15:58 | [eBay](https://www.ebay.com/itm/264386310066) |

*Verdict:* A good used buy: IDP-3s are plentiful. PTB Sales' rebuilt pump has new tip seals and a one-year warranty; an open-box IDP3B01 with 0.2 h is $2,850. An as-is pump needs Agilent's tip seal kit 5190-9561 ($364 plus shipping) and a base-pressure check against the 250 mTorr spec.

<img src="img/2026-12-11/G40-1-ptbsales.png" width="420" alt="G40 listing, rank 1"> <img src="img/2026-12-11/G40-2-ebay-via-picclick.png" width="420" alt="G40 listing, rank 2">

**G44, Hygrometer, Vaisala DMT153** (qty 1; new $2,767 to $3,500 per unit, no lead time in the BOM)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Vaisala DMT153, new, Scaled Instruments (US distributor) | yes | no-saving | new | 3,182 | 3,182 | -415 / 318 | search-snippet, 16:04 | [scaledinstruments.com](https://www.scaledinstruments.com) |
| 2 | Vaisala DMT152 DRYCAP dew point transmitter with cable, carrying case and accessories (eBay item 178137472902) | partial | check-first | good, used; from a facility closure | 872 + 14 | 1,486 | 1,281 / 2,014 | search-snippet, 16:05 | [eBay](https://www.ebay.com/itm/178137472902) |
| 3 | Vaisala DMT152 DRYCAP dew point transmitter, order code A1DBB2XA10DA1X, in its original box with cable and ... | partial | check-first | used | 725 | 1,325 | 1,442 / 2,175 | search-snippet, 16:04 | [eBay](https://www.ebay.com/itm/880152310726) |

*Verdict:* No used DMT153 exists: Vaisala launched it on March 5, 2026. Its predecessor, the DMT152, covers the range and costs about half with a recalibration (about $600, an estimate; Vaisala publishes no price), but it has no autocalibration, is discontinued, and its output and thread depend on the order code. REQ-305 rests on this reading, so buy the DMT153 new: $3,168 to $3,182, in stock (snippets).

<img src="img/2026-12-11/G44-2-ebay-via-picclick.png" width="420" alt="G44 listing, rank 2">

### Mass flow controllers

**G24, Mass flow controller, C2H4, 1 SLPM** (qty 1; new $1,841 per unit, lead time 3-10 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Alicat MC-1SLPM-D/5M, 1 SLPM, calibrated air, RIN 5IN (analog setpoint option), display, calibrated 2024 ... | partial | consider | used, working pull, tested/working, guaranteed not DOA | 801 + 0 | 1,187 | 654 | search-snippet, 15:53 | [eBay](https://www.ebay.com/itm/168751845653) |
| 2 | Alicat MC-1SLPM-D/5M, RIN 5IN, gas air, with adapter (eBay Spanish category page snippet) | partial | reference | used (de segunda mano) | 375 + 8 | 769 | 1,072 | search-snippet, 16:00 | ebay.com (Google snippet of ... |
| 3 | Alicat MC-1SLPM-D/5M, 1 SLPM, gas air, fully tested (shopping snippet) | partial | reference | used, fully tested (title) | 499 | 885 | 956 | search-snippet, 15:57 | [eBay](https://www.ebay.com/itm/147450381082) |

*Verdict:* Alicat MC units carry Gas Select, whose list includes Ar, H2, He and C2H4, so an air- or N2-calibrated unit switches gas from the front panel or over serial; full scale is fixed in hardware, so the range must match. Every used unit goes to Alicat for recalibration first: the adder is $250 (estimate from Alicat's European service partner's published EUR 160, plus freight) and $136 for the supply and cable. Only one live 1 SLPM unit was found; it is listed under G24 and could serve G25 or G27 instead.

<img src="img/2026-12-11/G24-1-ebay-via-picclick.png" width="420" alt="G24 listing, rank 1">

**G25, Mass flow controller, H2, 1 SLPM** (qty 1; new $1,841 per unit): no used candidate recorded.

*Verdict:* Same candidates as G24 (1 SLPM): only one live unit was found, so G25 stays new unless another turns up.

**G26, Mass flow controller, Ar, 2 SLPM** (qty 1; new $1,841 per unit, lead time 3-10 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Alicat MC-2SLPM-D-DB9M, calibrated N2, RIN 10IN (analog setpoint option as listed), monochrome display, MFG ... | yes | consider | used, excellent pre-owned, fully tested (seller) | 799 | 1,185 | 656 | search-snippet, 15:52 | [eBay](https://www.ebay.com/itm/147604018511) |
| 2 | Alicat MC-2SLPM-D-DB15B-485/5M, calibrated N2, 30 PSIG (also MC-2SLPM-D-DB15B-485/CM air, same seller, same ... | partial | check-first | used, excess inventory from a local company; not tested ... | 490 | 916 | 925 | search-snippet, 15:58 | [eBay](https://www.ebay.com/itm/800788083393) |
| 3 | Broker stock of about ten Alicat MC-2SLPM-D-PROFINET (N2, MFG 2023-2025) plus MC-2SLPM-D-MODTCPIP and ... | no | reference | used, fully tested (seller) | 700 | 1,086 | 755 | search-snippet, 15:52 | [eBay](https://www.ebay.com/itm/147599389559) |

*Verdict:* The one used 2 SLPM unit with the BOM's DB9 connector (made 2024, tested, 30-day returns). The cheaper RS-485 pair is untested; the broker's PROFINET stock has no RS-232.

<img src="img/2026-12-11/G26-1-ebay-via-picclick.png" width="420" alt="G26 listing, rank 1">

**G27, Mass flow controller, He, 1 SLPM** (qty 1; new $1,841 per unit): no used candidate recorded.

*Verdict:* Same candidates as G24 (1 SLPM): only one live unit was found, so G27 stays new unless another turns up.

**G28, Mass flow controller, 1 % O2 in Ar, 100 SCCM** (qty 1; new $1,841 per unit, lead time 3-10 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Alicat MC-100SCCM-D-DB15-SV/5M, 100 SCCM, display, DB15 connector, SV option; Radwell condition: never used ... | partial | consider | never used, Radwell packaging (also refurbished $810 and ... | 891 | 1,277 | 564 | listing, 16:18 | [radwell.com](https://www.radwell.com/Buy/ALICAT%20SCIENTIFIC/ALICAT%20SCIENTIFIC/MC-100SCCM-D-DB15-SV-DIV-5M) |
| 2 | Alicat MC-100SCCM, calibrated CO2, P1 5 barG, P2 1-4 barG (title); item specifics give MPN MC-50SLPM ... | partial | check-first | used, works properly (seller) | 732 + 34 | 1,152 | 689 | search-snippet, 15:57 | [eBay](https://www.ebay.com/itm/137924928118) |

*Verdict:* Radwell has a never-used MC-100SCCM with a two-year Radwell warranty (DB15 connector; ask what "SV" means). 1 % O2 in Ar is not on the Gas Select list: run it as Ar, or as a COMPOSER mix if the firmware has it.

**C12, Purge flow controller, argon, 500 sccm (Alicat kit)** (qty 1; new $1,841 per unit, lead time 3-14 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Alicat MC-500SCCM-D/5M, 500 SCCM, display, 24 V (gas calibration not stated in title) | partial | consider | used or new surplus (condition field not read; NJT terms ... | 750 | 1,136 | 705 | search-snippet, 16:21 | [eBay](https://www.ebay.com/itm/307063844550) |
| 2 | Other brand, semiconductor surplus: Unit Instruments UFC-1100A, 500 SCCM N2 (also Tylan FC-260 500 SCCM HCl ... | no | reference | used, semiconductor pull | 99 | n/a | n/a | search-snippet, 15:50 | [eBay](https://www.ebay.com/itm/326260350527) |

*Verdict:* One 500 SCCM unit from a commercial reseller with a one-year warranty. Semiconductor-surplus MFCs of other brands are analog, VCR-ended and came off corrosive lines: not for an interlocked panel.

### Vacuum hardware, gauges and valves

**G10, 6-way cross, 4.5 in. CF** (qty 1; new $1,767 per unit, lead time 7-35 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Conflat (CF) 6-way cross, 4.5 in. CF flanges, stainless, new in sealed bag with a part label, 'P104720' in ... | partial | check-first | new (sealed bag) | 750 | 750 | 1,017 | search-snippet, 16:11 | [eBay](https://www.ebay.com/itm/358665067649) |
| 2 | Conflat (CF) 6-way cross, 4.5 in. CF flanges, stainless, maker not stated (eBay item 358665075692; 4 ... | partial | check-first | used | 450 | 510 | 1,257 | search-snippet, 16:07 | [eBay](https://www.ebay.com/itm/358665075692) |
| 3 | Conflat (CF) 6-way cross, 4.5 in. CF, stainless (eBay item 358687614641, same seller and title as ... | partial | check-first | not read | 499 | 499 | 1,268 | search-snippet, 16:07 | [eBay](https://www.ebay.com/itm/358687614641) |

*Verdict:* Used 4.5 in. CF 6-way crosses exist, but the ones found look like compact bodies, while the model (`cell_cross`), the gate-valve position and the robot reach (REQ-309) assume the C6-0450's 4.12 in. center to face. Ask for the dimension or re-run `check_interfaces.py` with the real one; inspect the knife edges and helium leak-check after the first bake. Lesker shows the C6-0450 in stock (snippet).

<img src="img/2026-12-11/G10-1-ebay-via-picclick.png" width="420" alt="G10 listing, rank 1"> <img src="img/2026-12-11/G10-2-ebay-via-picclick.png" width="420" alt="G10 listing, rank 2">

**G16, Gate valve, 2.5 in., pneumatic** (qty 1; new $1,715 per unit, lead time 14-56 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | VAT 12136-PA24-0001/0817 Series 12.1 gate valve, DN63 (2.5 in.) ISO-F, aluminum, double-acting pneumatic ... | yes | check-first | new (sealed VAT carton) | 1,250 + 50 | 1,400 | 315 | search-snippet, 16:14 | [eBay](https://www.ebay.com/itm/187929869299) |
| 2 | VAT 12136-PA44-0001 Series 12.1 gate valve, DN63 (2.5 in.) ISO-F, aluminum, double-acting pneumatic actuator ... | yes | check-first | new, in sealed bag | 1,581 + 50 | 1,631 | 84 | search-snippet, 16:15 | [eBay](https://www.ebay.com/itm/145271577962) |
| 3 | MDC GV-2500M-P pneumatic gate valve, 4.5 in. CF (DN63CF), stainless (eBay item 405122529021) | partial | check-first | used; 'tested, works: hooked up to our pneumatic system, it ... | 835 + 0 | 985 | 730 | search-snippet, 16:15 | [eBay](https://www.ebay.com/itm/405122529021) |

*Verdict:* Surplus VAT 12136 valves (Series 12.1, DN63 ISO-F) in sealed cartons are the near equivalent; VAT's new prices are above the Lesker valve, so only surplus saves. VAT's body differs from the modeled AGV0250PVIF, so the `gate_valve` part and the interface checks need VAT's drawing first. A used valve needs a helium leak test across the closed gate and 100 open-close cycles.

<img src="img/2026-12-11/G16-1-ebay-via-picclick.png" width="420" alt="G16 listing, rank 1"> <img src="img/2026-12-11/G16-2-ebay-via-picclick.png" width="420" alt="G16 listing, rank 2">

**G39, Pump isolation valve, KF40, pneumatic NC** (qty 1; new $1,106 per unit, lead time 7-35 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Edwards PV40PKA angle isolation valve, C41411000, used working surplus (eBay item 188723887489) | yes | consider | used, working surplus | 300 + 0 | 300 | 806 | search-snippet, 16:18 | [eBay](https://www.ebay.com/itm/188723887489) |
| 2 | Edwards PV40PKA vacuum valve C41411000, lot of 2 (eBay item 277050550705) | yes | consider | not read | 299 | 299 | 807 | search-snippet, 16:17 | [eBay](https://www.ebay.com/itm/277050550705) |
| 3 | Edwards PV40PKA B C41411000 valve, 24 V 0.25 A, 7 bar, used working (eBay item 196314343703; 10 available) | yes | reference | used, working | 220 + 50 | 270 | 836 | search-snippet, 16:17 | [eBay](https://www.ebay.com/itm/196314343703) |

*Verdict:* Plentiful ex-semiconductor stock; $300 with 60-day returns. Helium leak-check the seat and bellows.

<img src="img/2026-12-11/G39-1-ebay-via-picclick.png" width="420" alt="G39 listing, rank 1">

**G42, Vent valve, KF25, 24 V DC** (qty 1; new $946 per unit, lead time 3-14 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Ideal Vacuum Delta-P P1010137 KF25 (NW25) solenoid vent valve, 110 VAC, new (eBay item 336450260632) | no | reference | new | 367 | n/a | n/a | search-snippet, 16:19 | [eBay](https://www.ebay.com/itm/336450260632) |

*Verdict:* No used unit found; the nearest listing is a 110 VAC valve of another type. Buy new.

**G43, Convection gauge, KF40** (qty 1; new $573 per unit, lead time 7-35 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | InstruTech CVM211GBL Stinger convection-enhanced Pirani gauge with integrated display, KF16 (NW16), 1e-4 to ... | partial | check-first | used (title); not read | 350 | 390 | 183 | search-snippet, 16:20 | [eBay](https://www.ebay.com/itm/147666831872) |
| 2 | InstruTech Stinger CVM211GAL convection Pirani gauge with KF spool adapter (eBay item 198596067652) | partial | check-first | not read | 540 | 540 | 33 | search-snippet, 16:20 | [eBay](https://www.ebay.com/itm/198596067652) |
| 3 | InstruTech CVM211GBA Stinger convection Pirani gauge, used working (eBay item 198796940964) | partial | check-first | used, working | 450 + 49 | 539 | 34 | search-snippet, 16:20 | [eBay](https://www.ebay.com/itm/198796940964) |

*Verdict:* No used KJL275808 found. InstruTech Stinger gauges are a different gauge, need a KF reducer and save under $200. Buy new unless the budget is tight.

**G45, Capacitance manometer, 1000 Torr (option)** (qty 0; new $1,405 to $1,506 per unit, no lead time in the BOM)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | MKS 626B13TBE Baratron, 1000 Torr, 0-10 V out, 8 VCR fitting, +/-15 V supply (eBay item 276774007252) | partial | no-saving | not read | 890 | 1,490 | -85 / 16 | search-snippet, 16:21 | [eBay](https://www.ebay.com/itm/276774007252) |
| 2 | MKS 722A13TGA2FA-S Baratron absolute capacitance manometer, 1000 Torr (eBay item 296305318091) | partial | check-first | not read | 299 | 799 | 606 / 707 | search-snippet, 16:21 | [eBay](https://www.ebay.com/itm/296305318091) |

*Verdict:* Option. No 1000 Torr AA01A was listed; a capacitance manometer can't be re-ranged, and the other Baratrons save nothing at equal accuracy.

### Swagelok valves and filters

**G87, Manual shutoff valves, lockable (HV1 to HV5)** (qty 5; new $300 to $550 per unit, lead time 15-45 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Swagelok 6LVV-DPS4, 316L VIM-VAR UHP diaphragm-sealed valve, 1/4 in. Swagelok tube fitting, manual ... | partial | stay-new | new (listing) | 150 | 210 | 90 / 340 | search-snippet, 16:01 | [eBay](https://www.ebay.com/itm/287538404477) |

*Verdict:* Stays new. No used lockable 6LVV-DPLS4 was found, and the non-lockable DPS4 doesn't meet REQ-910's integral padlock handle.

**G32, Gas shutoff valves, NC, pneumatic (V3, V6, V8)** (qty 3; new $400 to $700 per unit, lead time 1-10 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Swagelok 6LVV-DPS4-C, 2-port diaphragm valve, NC pneumatic, SC-11 cleaned (box label), lot of 5, new surplus | yes | consider | new surplus, unused; boxed (one bagged) per seller | 50 | 75 | 325 / 625 | search-snippet, 16:02 | [eBay](https://www.ebay.com/itm/366721043315) |
| 2 | Swagelok 6LVV-DPS4-C, NC pneumatic UHP diaphragm valve, 1/4 in. Swagelok tube fittings, new (pulled from an ... | yes | consider | new, mounted and plumbed in a new machine kept in ... | 100 + 0 | 140 | 260 / 560 | search-snippet, 16:06 | [eBay](https://www.ebay.com/itm/396970408311) |
| 3 | Swagelok 6LVV-DPS4-C (marking 268437), NC pneumatic diaphragm valve, used, 4 available | yes | consider | used, normal storage and use marks (seller) | 68 + 13 | 106 | 294 / 594 | search-snippet, 16:03 | [eBay](https://www.ebay.com/itm/137655483385) |

*Verdict:* New-surplus lots at $50 to $100 per valve, enough for all three. Every used or surplus valve on the hydrogen and ethylene panel needs a helium leak check (outboard and seat) and actuator cycling before it goes in.

<img src="img/2026-12-11/G32-1-ebay-via-picclick.png" width="420" alt="G32 listing, rank 1"> <img src="img/2026-12-11/G32-2-ebay-via-picclick.png" width="420" alt="G32 listing, rank 2">

**G86, Gas shutoff valves, NC, with position switch (V1 H2, V2 C2H4)** (qty 2; new $650 to $1,000 per unit): no used candidate recorded.

*Verdict:* Stays new: its position switch is an interlock input that proves V1 and V2 closed. The BOM's own alternative (a surplus DPS4-C with a new MS-ISK-DP-CM-2 switch kit, fitted, leak-checked and tested with the interlock) is the only used route worth considering.

**G34, Normally open valves: purge V7 and vent V9** (qty 2; new $400 to $700 per unit, lead time 1-10 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Swagelok 6LVV-DPS4-O, 316L VIM-VAR UHP diaphragm-sealed valve, normally open, FNSP | yes | no-saving | new, factory sealed (seller: FNSP) | 503 | 513 | -113 / 187 | search-snippet, 16:19 | [eBay](https://www.ebay.com/itm/198846021539) |

*Verdict:* Factory-sealed units at $503 are inside the BOM's new range; useful only if Swagelok's lead time is long.

**G56, Inline filters, 7 um (F1 to F5)** (qty 5; new $150 to $260 per unit, lead time 1-10 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Swagelok SS-4FW-7, 1/4 in. tube OD, all-welded in-line filter, NOS, qty 1 | yes | stay-new | new, open box (NOS) | 68 | 78 | 72 / 182 | search-snippet, 16:04 | [eBay](https://www.ebay.com/itm/298559143705) |
| 2 | Swagelok SS-4FW-7 in-line filter, 1/4 in., new, open box | yes | stay-new | new, open box (listing) | 72 | 82 | 68 / 178 | search-snippet, 16:20 | [eBay](https://www.ebay.com/itm/198370908882) |
| 3 | Swagelok SS-4FW-7 in-line filter, 1/4 in., pair | yes | stay-new | not stated in snippet | 75 | 85 | 65 / 175 | search-snippet, 16:04 | [eBay](https://www.ebay.com/itm/198212256263) |

*Verdict:* Stays new: the all-welded 7 um element can't be inspected or cleaned and sits upstream of each MFC. A NOS unit still sealed in Swagelok's bag would be acceptable; an open box would not.

### Enclosure and gas cabinet

**SF28, Ventilated nanomaterial enclosure, 3 ft, ULPA exhaust** (qty 1; new $8,228 to $11,021 per unit, lead time 19-23 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Labconco 3' XPert Filtered Balance System 3950301 with airflow monitor (photos show a TSS face velocity ... | partial | check-first | used, fully tested, excellent working order; minor scuffs ... | 500 + 550 | 2,085 | 6,143 / 8,936 | listing, 16:12 | [labx.com](https://www.labx.com/item/labconco-3-xpert-filtered-balance-system-3950301-with/DIS-162454-23-117553) |
| 2 | Labconco 3' XPert Balance Enclosure 3930301 with FilterMate HEPA blower 3970002, Guardian Jr airflow monitor ... | partial | check-first | used, excellent cosmetic and operational condition (seller) | 4,887 | 5,887 | 2,341 / 5,134 | search-snippet, 16:12 | [eBay](https://www.ebay.com/itm/192919883716) |
| 3 | Labconco 3' XPert Filtered Balance Station with Guardian airflow monitor (cat. no. as listed 39403019162A) ... | partial | check-first | refurbished (seller) | 3,465 | 4,465 | 3,763 / 6,556 | listing, 16:08 | [labx.com](https://www.labx.com/item/labconco-3-xpert-filtered-balance-station-with-guardian/DIS-63231-33495) |

*Verdict:* No used XPert Nano was found. Used 3 ft XPert balance enclosures (HEPA rather than the Nano's ULPA, and no bag-in/bag-out) sell for $500 to $4,900; with a new HEPA filter ($735) and a certification (about $300, estimate), rank 1 comes to about $2,085. Worth it only if Rob and BYU EHS accept HEPA without bag-in/bag-out for CNT handling; otherwise buy the Nano new (new prices seen: $14,072 and $14,257.69, above the BOM). A 4 ft Labconco Purifier Class I enclosure (HEPA, ducted) at a college auction in Arizona opens at $1,500, pick-up only, and needs a decontamination certificate (rank 5).

<img src="img/2026-12-11/SF28-1-ebay-via-picclick.png" width="420" alt="SF28 listing, rank 1"> <img src="img/2026-12-11/SF28-2-ebay-via-picclick.png" width="420" alt="SF28 listing, rank 2">

**SF35, Base stand for SF28** (qty 1; new $800 to $2,000 per unit, no lead time in the BOM)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Labconco 3' telescoping stand with 3' work surface, bundled with the 3930301 XPert Balance Enclosure (SF28 ... | yes | check-first | used, excellent (seller) | n/a | n/a | n/a | search-snippet, 16:12 | [eBay](https://www.ebay.com/itm/192919883716) |
| 2 | Labconco 3746702 4 ft work stand, 48 x 29 in., 1000 lb capacity (new, reseller) | partial | no-saving | new | 1,941 | 1,941 | -1,141 / 59 | listing, 16:11 | [labx.com](https://www.labx.com/item/labconco-3746702-4-foot-work-stand-48-x-29-in-1000-lb-cap/DIS-83192-12f8636e4ec8ca2bf3b36309fec02fae) |

*Verdict:* No standalone used stand; one comes with SF28's rank-2 unit. Any lab table rated for the 116 kg unit at working height would do.

**SF34, Canopy exhaust connection for SF28** (qty 1; new $1,152 per unit): no used candidate recorded.

*Verdict:* No used canopy connection found; buy new.

**SF22, Exhausted gas cabinet, 3 cylinders** (qty 1; new $7,014 per unit, lead time 7-21 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Matheson M1179F cylinder safety gas cabinet, double door with wired-glass windows, cylinder restraint ... | yes | check-first | used | 4,875 | 6,075 | 939 | search-snippet, 16:15 | [eBay](https://www.ebay.com/itm/327270402558) |
| 2 | Ventilated double-cylinder gas cabinet, steel, blue powder coat, factory-installed fire sprinkler head ... | partial | check-first | used, decommissioned (seller does not test such items) | 1,390 | 2,690 | 4,324 | search-snippet, 16:14 | [eBay](https://www.ebay.com/itm/406576483434) |
| 3 | Semi-Gas (Matheson) 3-tank gas cabinet with gas monitoring (semiconductor gas delivery cabinet) | partial | reference | used (not read) | 6,500 | n/a | n/a | search-snippet, 16:15 | [eBay](https://www.ebay.com/itm/375467463325) |

*Verdict:* A used M1179F (the BOM's model) saves under $1,000 after freight, and the new USA Safety CB7300SE ($3,995 before freight, 70 to 84 days) probably costs less delivered. A two-cylinder cabinet from a national laboratory at $1,390 is the only large saving, if the third cylinder can live elsewhere and EHS accepts it.

<img src="img/2026-12-11/SF22-1-ebay-via-picclick.png" width="420" alt="SF22 listing, rank 1"> <img src="img/2026-12-11/SF22-2-ebay-via-picclick.png" width="420" alt="SF22 listing, rank 2">

### Characterization, mechanical testing and power

**G84, Heater power supply, programmable DC, 20 V 10 A (TDK-Lambda Z20-10-U)** (qty 1; new $1,688 per unit, lead time 1-98 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | TDK-Lambda Z20-10-LAN-U (Z+ 200 W, 0-20 V 0-10 A, LAN option, US cord) | yes | consider | Used; seller: 'good physical and working condition' | 650 | 690 | 998 | search-snippet, 15:55 | [eBay](https://www.ebay.com/itm/327068028366) |
| 2 | TDK-Lambda / Programmable Laboratory DC Power Supply / Z+20-10 (eBay seller; feedback not visible) | yes | check-first | Used (Google Shopping: 'This is a used item') | 884 + 70 | 954 | 735 | search-snippet, 15:51 | [eBay](https://www.ebay.com/itm/364322806357) |
| 3 | TDK-Lambda Z+ Z20-10 0-20V 0-10A 200W PSU - USB RS232 RS485 - No LAN - 2U Rack (eBay UK) | yes | check-first | not stated in snippet | 886 | 886 | 802 | search-snippet, 15:54 | [eBay](https://www.ebay.com/itm/136805411910) |

*Verdict:* Buy used. The Z+ is a commodity supply, and the heater loop closes on the thermocouple, so the supply needs no calibration. Rank 1 is the same Z20-10 with a LAN card added, $690 against $1,688 new, with photos of the unit and its output on a meter. Ask whether the rear-panel enable input works and whether the US cord is included. New is also below the BOM elsewhere (TEquipment $1,461.70, snippet).

<img src="img/2026-12-11/G84-1-picclick-ebay.png" width="420" alt="G84 listing, rank 1">

**C1, Telecentric lens, 0.5X, 2/3 in. C-Mount PlatinumTL, WD 173 mm** (qty 1; new $1,915 per unit, lead time 1-7 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Edmund Optics 0.5x 62932 C-Mount Telecentric Lens (eBay, Protech Supply store) | yes | consider | Not stated ('exactly as pictured and described') ... | 446 + 0 | 446 | 1,470 | search-snippet, 15:57 | [eBay](https://www.ebay.com/itm/227554377661) |
| 2 | Edmund Optics 0.5x 62932 C-Mount Telecentric Lens (Protech Supply web store, SKU PAL-15529-P14) | yes | consider | Not stated ('Item comes as pictured and described') | 450 | 470 | 1,445 | listing, 15:57 | [protechsupply.com](https://protechsupply.com/products/edmund-optics-0-5x-62932-c-mount-telecentric-lens) |
| 3 | New Edmund Optics 62-932 PlatinumTL Telecentric Lens 0.5X 2/3 in. C-Mount (eBay seller ML Industrial) | yes | consider | New - open box surplus, 'New Surplus, Factory Packaging' | 800 + 0 | 800 | 1,115 | search-snippet, 15:58 | [eBay](https://www.ebay.com/itm/840192314231) |

*Verdict:* Buy used: a passive lens with the exact stock number, $445.50 with 30-day returns and three in stock, against $1,915 new. Ask about scratches, haze and the iris; the image scale is calibrated in place anyway. The sealed new-surplus unit at $800 is the fallback if the glass isn't clean. Other 0.5X Edmund telecentrics are cheaper but are not PlatinumTL and have shorter working distances than the 173 mm the viewport stack needs (IF-05).

<img src="img/2026-12-11/C1-1-picclick-ebay.png" width="420" alt="C1 listing, rank 1"> <img src="img/2026-12-11/C1-2-protechsupply.png" width="420" alt="C1 listing, rank 2">

**M09, Telecentric lens** (qty 1; new $770 per unit, lead time 3-14 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Edmund Optics 63741 (63-741) 0.5X compact telecentric lens assembly, '65 mm' (eBay seller, 31 feedback, 100%) | partial | check-first | New - open box (listing) | 345 + 15 | 360 | 410 | search-snippet, 16:25 | [eBay](https://www.ebay.com/itm/198643738773) |

*Verdict:* No used 63-729. A new open-box 63-741 compact 0.5X telecentric ($360) fits only if its working distance (the listing's "65 mm") is confirmed against the 60 mm minimum.

**M05, Laser triangulation displacement sensor** (qty 1; new $1,314 per unit, lead time 1-3 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Panasonic HL-G103-S-J laser sensor (eBay seller, UAE, 578 feedback, 100%) | yes | consider | Used; seller: 'still in good working condition', may show ... | 85 + 5 | 115 | 1,199 | search-snippet, 16:00 | [eBay](https://www.ebay.com/itm/376739246834) |
| 2 | 1 PCS Panasonic HL-G103-S-J laser displacement sensor (eBay seller; feedback not visible) | yes | consider | Used; 60-day DOA warranty (AI summary of the listing) | 200 + 5 | 204 | 1,110 | search-snippet, 15:59 | [eBay](https://www.ebay.com/itm/143565466710) |
| 3 | Panasonic HL-G103-S-J sensor HLG103SJ 60days warranty (eBay seller; feedback not visible) | yes | consider | Used | 212 + 75 | 288 | 1,027 | search-snippet, 15:59 | [eBay](https://www.ebay.com/itm/267535273372) |

*Verdict:* Used makes sense with a check on arrival: rank 1 is $115 from the UAE with 30-day returns and photos of the actual head, against $1,314 new. Check linearity over the 8 mm range and the noise at a fixed target against a micrometer stage or gauge blocks inside the return window. Most listings come from Asia or the Middle East, and "new" units at $260 to $700 suggest gray-market stock. The HL-G1CCJ cable is needed either way.

<img src="img/2026-12-11/M05-1-picclick-ebay.png" width="420" alt="M05 listing, rank 1">

**M36, Reed readout through the furnace port** (qty 1; new $500 to $3,000 per unit, lead time 5-30 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Panasonic HL-G112-S-J laser displacement sensor, used, 'Working' (eBay seller, 7,461 feedback, 100%) | partial | check-first | Used, good cosmetic condition, 'Working' (seller) | 265 + 0 | 265 | 235 / 2,735 | search-snippet, 16:32 | [eBay](https://www.ebay.com/itm/257855771962) |
| 2 | Keyence LK-G152 long-distance CCD laser head, used surplus, untested, sold as-is (eBay seller in Korea ... | partial | check-first | Head: used surplus 'from factory warehouse', almost new but ... | 500 + 205 | 1,105 | -605 / 1,895 | search-snippet, 16:33 | [eBay](https://www.ebay.com/itm/205431212963) |

*Verdict:* No part is chosen yet. A used HL-G112-S-J ($265, Texas, 30-day returns) is the same family as M05 and a cheap way to try the reed readout through hot quartz in POC-503, but its 5 kHz sampling covers reed modes only to about 2.5 kHz, short of REQ-508's 5 kHz. A Keyence LK-G152 with a used controller (about $1,105, untested, two sellers) has more bandwidth on paper.

<img src="img/2026-12-11/M36-1-picclick-ebay.png" width="420" alt="M36 listing, rank 1"> <img src="img/2026-12-11/M36-2-picclick-ebay.png" width="420" alt="M36 listing, rank 2">

**M02, Load cell 0-1 N (100 g), at-line and in-situ probe** (qty 2; new $745 per unit, lead time 1-5 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Transducer Techniques GSO-50-C / GSO-50 strain gauge load cell, 50 grams (eBay seller, industrial surplus ... | partial | no-saving | New surplus, no box ('NSNP'); eBay condition New - Open box | 550 | 765 | -20 | search-snippet, 16:05 | [eBay](https://www.ebay.com/itm/316730444884) |
| 2 | Transducer Techniques GSO-50-C / GSO50C strain gauge compression load cell (eBay, 'NSFS') | partial | no-saving | New surplus, factory sealed ('NSFS' in title) | 700 | 715 | 30 | search-snippet, 16:04 | [eBay](https://www.ebay.com/itm/316581234025) |

*Verdict:* Buy new. No used GSO-100 turned up; the 50 g cells are the wrong range (0.5 N instead of 1 N) and, once recalibrated, cost about the same as a new GSO-100 at $745.

<img src="img/2026-12-11/M02-1-picclick-ebay.png" width="420" alt="M02 listing, rank 1">

**M03, Load cell 0-10 N (1 kg), at-line swap-in** (qty 1; new $745 per unit, lead time 1-5 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Transducer Techniques GSO series 1K gram (1000 g) universal load cell, used, removed from a test setup (eBay ... | yes | check-first | Used; deinstalled from a test setup; untested and 'offered ... | 155 | 370 | 375 | search-snippet, 16:21 | [eBay](https://www.ebay.com/itm/168765256421) |

*Verdict:* The exact GSO-1K, untested, for $155; with a recalibration (about $200, an estimate: Transducer Techniques publishes no price) it saves about $375. Worth it if the bridge resistance and zero check out on arrival; no returns are stated.

<img src="img/2026-12-11/M03-1-picclick-ebay.png" width="420" alt="M03 listing, rank 1">

**M01, Motorized vertical compression stage (at-line)** (qty 1; new $1,177 per unit, lead time 1-3 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Thorlabs MTS25/M-Z8 25 mm motorized translation stage, M4 and M3 taps, new open box (eBay seller, 396 ... | yes | consider | New - open box (listing) | 850 | 875 | 302 | search-snippet, 16:27 | [eBay](https://www.ebay.com/itm/389036858711) |
| 2 | Thorlabs MTS25/M-Z8 Motorized Linear Translation Stage, 25 mm travel (eBay seller, 167 feedback, 100%) | yes | check-first | Used; function not stated (generic description) | 650 | 675 | 502 | search-snippet, 16:06 | [eBay](https://www.ebay.com/itm/227470344159) |
| 3 | THORLABS MTS25-Z8 25 mm (0.98 in.) Compact Motorized Translation Stage (eBay) | partial | check-first | not stated in snippet | 849 | 849 | 328 | search-snippet, 16:06 | [eBay](https://www.ebay.com/itm/366692277030) |

*Verdict:* The open-box MTS25/M-Z8 ($875, 30-day returns) saves about $300; the used one at $675 saves more but states no test and no returns. Check either with the KDC101 on arrival: encoder counts over 25 mm against M05, backlash and both limit switches.

<img src="img/2026-12-11/M01-1-picclick-ebay.png" width="420" alt="M01 listing, rank 1"> <img src="img/2026-12-11/M01-2-picclick-ebay.png" width="420" alt="M01 listing, rank 2">

**M01b, DC servo controller for M01 (added: required accessory)** (qty 1; new $827 per unit, lead time 14-42 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Thorlabs KDC101 K-Cube brushed DC servo motor controller (eBay seller in China, 381 feedback, 100%) | yes | no-saving | not stated; 'the warehouse is shipped randomly, and the ... | 710 + 0 | 710 | 117 | search-snippet, 16:24 | [eBay](https://www.ebay.com/itm/356430624905) |

*Verdict:* About 20 used KDC101s are listed, nearly all from sellers in China with random-stock wording at $622 to $927. A saving near $100 isn't worth that; buy new.

**M01c, K-Cube power supply (added: required accessory)** (qty 3; new $43 per unit, lead time 1-3 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Thorlabs KCH601 K-Cube controller hub (6 bays, USB) with power supply, used (eBay seller, 175 feedback, 100%) | partial | no-saving | Used, 'excellent condition', removed from a working ... | 120 | 140 | -11 | search-snippet, 16:23 | [eBay](https://www.ebay.com/itm/128231339320) |

*Verdict:* A used KCH601 hub with its supply ($140) costs the same as three KPS201s but feeds every K-Cube from one supply and one USB cable. A design choice rather than a saving; check that the piezo K-Cube fits a hub bay.

**M07, Piezo driver, USB** (qty 1; new $1,062 per unit, lead time 21-35 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Thorlabs KPZ101 K-Cube Piezo Controller, NEW, box never opened (eBay seller, 1,320 feedback, 100%) | partial | check-first | New, box never opened (seller); contents per seller ... | 925 + 35 | 960 | 102 | search-snippet, 16:08 | [eBay](https://www.ebay.com/itm/317017467991) |
| 2 | New THORLABS KCH301 + KPZ101 + KPA101 assembly (eBay) | partial | check-first | New (title) | 820 | 820 | 242 | search-snippet, 16:07 | [eBay](https://www.ebay.com/itm/137516328863) |

*Verdict:* No used KPC101 (released 2024). An unopened KPZ101, its predecessor, at $960 saves about $100 and the 3 to 5 week lead time; it is open-loop with no strain-gauge reader, which the PAS005 (M06) doesn't need. Worth it only if the lead time matters.

<img src="img/2026-12-11/M07-1-picclick-ebay.png" width="420" alt="M07 listing, rank 1">

**M21, Push actuator for the in-situ probe bellows feedthrough** (qty 1; new $1,088 per unit): no used candidate recorded.

*Verdict:* None found; buy new. Thorlabs' stock pages (DuckDuckGo snippets) mention 5 to 10 days from another warehouse, shorter than the BOM's 3 to 4 weeks.

**M04, Bridge DAQ for the load cells** (qty 1; new $1,054 per unit, lead time 5-8 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | LabJack T7 Pro - Multifunctional DAQ - Brand New in Box (eBay surplus seller, 111 feedback, 100%) | yes | consider | New, unused, original packaging (surplus) | 547 + 0 | 547 | 507 | search-snippet, 16:09 | [eBay](https://www.ebay.com/itm/267815043819) |
| 2 | LabJack T7-PRO Data Acquisition Device, red enclosure, HW V1.35 (eBay seller, 131 feedback, 100%) | yes | consider | Used; dust and light cosmetic wear; 'function has not been ... | 500 | 515 | 539 | search-snippet, 16:09 | [eBay](https://www.ebay.com/itm/128021811788) |
| 3 | LabJack T7-PRO Multifunction USB Ethernet WiFi DAQ V1.35 NEW (eBay) | yes | consider | New (title) | 599 | 599 | 455 | search-snippet, 16:08 | [eBay](https://www.ebay.com/itm/178544923776) |

*Verdict:* Buy surplus: a new-in-box T7-Pro at $547 (five left, 30-day guarantee) against $1,054 new at DigiKey or $850 direct. Same hardware; the calibration constants live in the device and LabJack's software is free.

<img src="img/2026-12-11/M04-1-picclick-ebay.png" width="420" alt="M04 listing, rank 1">

### Other items

**G11, Substrate heater, 1 in. button, 1.00 in. stem (102746-01)** (qty 1; new $2,000 to $5,000 per unit, lead time 42-98 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | HeatWave Labs 101303-03B heater control center, 'powers on, no testing' (eBay item 167513554375) | no | reference | used, powers on, untested | 120 + 0 | n/a | n/a | search-snippet, 16:22 | [eBay](https://www.ebay.com/itm/167513554375) |

*Verdict:* No used heater; only a HeatWave control center. Buy new after POC-302, as the earlier search found.

**G12e, Crimp tool, T-1 contacts** (qty 1; new $1,074 per unit): no used candidate recorded.

*Verdict:* No used Accu-Glass crimp tools found; the BOM note already says to drop them if BYU has one.

**G12f, Crimp tool, T-3 contacts (DCT-3)** (qty 1; new $1,015 per unit): no used candidate recorded.

*Verdict:* As G12e.

### Options (qty 0, outside the total)

**M90, Commercial nanoindenter for at-line tests (fallback)** (qty 0; new $185,000 to $455,000 per unit, lead time 90-180 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Agilent / Hewlett-Packard / Keysight G200 / U9700A Nano Indenter / Universal Tester, 2007, with Minus K ... | partial | check-first | Used; 2007 vintage; working status not stated | n/a | n/a | n/a | on-request, 16:12 | [caeonline.com](https://caeonline.com/buy/lab-equipment-and-accessories/agilent-hewlett-packard-keysight-g200-u9700a/9316062) |

*Verdict:* One complete used G200 (2007) on CAEOnline, price on request. It meets REQ-505 only with the XP head and the 10 N High Load option, which the listing doesn't state, and it needs a KLA quote for installation, recertification and a software license before its price means anything.

<img src="img/2026-12-11/M90-1-caeonline.png" width="420" alt="M90 listing, rank 1">

**M91, Commercial DMA for foil bending and cyclic tests (option)** (qty 0; new $100,000 to $160,000 per unit, lead time 60-150 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | TA Instruments DMA Q800 (985001.901) with Gas Cooling Accessory GCA (991401.905) and LN2 dewar, box of TA ... | partial | check-first | Used | n/a | n/a | n/a | on-request, 16:14 | [labx.com](https://www.labx.com/item/ta-instruments-dma-q800-dynamic-mechanical-analyzer-with/DIS-87816-70035) |
| 2 | TA Instruments Q-800 DMA with optional LN2 cooling (LabX, RT Instruments Inc., refurbished) | partial | check-first | Refurbished (LabX field) | n/a | n/a | n/a | on-request, 16:14 | [labx.com](https://www.labx.com/item/ta-instruments-q-800-dma-with-optional-ln2-cooling/4322726) |
| 3 | TA Instruments DMA Q800, sold as-is, 'testing is welcome' (Craigslist, individual seller, Arizona) | partial | check-first | Used, as-is (snippet) | 3,800 | 3,800 | 96,200 / 156,200 | search-snippet, 16:14 | [craigslist.org](https://www.craigslist.org/view/d/chandler-ta-instruments-dma-q800/ra1TDiELCjvHsq9NUer9H3) |

*Verdict:* No used DMA850. The Q800, its discontinued predecessor, is common: untested units sold for $900 to $5,219 in 2026 and two refurbishers list them on request. It meets most of the spec but not the DMA850's 0.001 Hz floor or the 50 mm three-point span, so Rob decides whether a Q800 is acceptable. A tested unit with the gas cooling accessory and a TA service visit should land far below the DMA850's $100,000.

<img src="img/2026-12-11/M91-1-labx.png" width="420" alt="M91 listing, rank 1">

**C22, Raman spectrometer, 532 nm, f/1.3, TEC-cooled (OPT-5)** (qty 0; new $15,000 to $35,000 per unit, lead time 60-120 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | InPhotonics RS2000-3b-532 echelle Raman spectrometer, 532 nm, 200-3900 cm-1, with Andor DV420-OE CCD ... | partial | check-first | Used; 'has not been powered or tested'; sold as inspected | 5,445 + 400 | 5,845 | 9,155 / 29,155 | search-snippet, 16:17 | [recycledgoods.com](https://recycledgoods.com/inphotonics-rs2000-3b-532-echelle-raman-spectrometer-532nm/) |
| 2 | Ocean Optics QE-Pro high-resolution spectrometer, used (eBay seller in China, 23 feedback, 96%) | partial | check-first | Used; seller: 'excellent condition', 'fully functional with ... | 5,500 + 0 | 5,500 | 9,500 / 29,500 | search-snippet, 16:19 | [eBay](https://www.ebay.com/itm/168713459652) |
| 3 | Anton Paar 532 nm Raman sensor 188328 (2018), used (eBay seller, 2,107 feedback, 100%) | partial | check-first | Used good (C4); 'Unable to test. May have broken or missing ... | 5,600 | 5,600 | 9,400 / 29,400 | search-snippet, 16:18 | [eBay](https://www.ebay.com/itm/197796949598) |

*Verdict:* No used WP-532X. Every used option is partial: a QE Pro needs its grating and slit confirmed from the serial number, and the InPhotonics unit is a project rather than an instrument. New low-cost 532 nm systems (a complete one at $6,100 on eBay) may matter more than the used market.

<img src="img/2026-12-11/C22-1-picclick-ebay.png" width="420" alt="C22 listing, rank 1">

**C22a, Raman laser, 532 nm, 50 mW, fiber-coupled** (qty 0; new $8,000 to $15,000 per unit, lead time 60-120 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Coherent Sapphire 532 OPSL laser head (FTP, fiber-coupled with a short cleaved fiber), 200 mW, with Sapphire ... | partial | check-first | Used; 'tested and in good working condition'; 1.85 A of 3.2 ... | 1,450 | 2,105 | 5,895 / 12,895 | search-snippet, 16:22 | [eBay](https://www.ebay.com/itm/117238202372) |
| 2 | Cobolt Samba 25 532 nm laser head, no cables (eBay industrial surplus seller, 5,280 feedback, 99.8%) | partial | check-first | Used; 'Unable to test. May have broken or missing parts.' ... | 500 | 500 | 7,500 / 14,500 | search-snippet, 16:22 | [eBay](https://www.ebay.com/itm/267546191730) |

*Verdict:* Used Sapphire 532 lasers are plentiful at $1,450 tested; about $2,105 with a heat sink, supply and fiber termination (estimate). Ask for the linewidth, which Raman needs narrow.

<img src="img/2026-12-11/C22a-1-picclick-ebay.png" width="420" alt="C22a listing, rank 1">

**C22b, Raman probe, 532 nm, with long-working-distance lens barrel** (qty 0; new $3,000 to $8,000 per unit): no used candidate recorded.

*Verdict:* No used 532 nm Raman probe found. New lab probes cost $2,500 to $2,950, but they are short-working-distance probes, unlike the long-working-distance barrel in the BOM.

**C20, Hang-down recording microbalance head (OPT-2 option)** (qty 0; new $12,000 to $45,000 per unit, lead time 60-120 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Cahn D-200 Digital Recording Balance control unit (MPN 001-01320), used (eBay seller, 15,604 feedback, 99.9%) | no | reference | Used, very good condition (seller); photos are 'a typical ... | 88 | 114 | n/a | search-snippet, 16:30 | [eBay](https://www.ebay.com/itm/820235206050) |
| 2 | Cahn RG Electrobalance control unit, used, 'pulled from working lab' (eBay seller, 601 feedback, 100%) | no | reference | Used, pulled from a working lab | 450 | 490 | n/a | search-snippet, 16:31 | [eBay](https://www.ebay.com/itm/335477092454) |

*Verdict:* Only Cahn control units were listed, with no weighing unit, and their capacity (1.5 to 2.5 g) is below the 5 g C20 needs. Used doesn't fit C20.

<img src="img/2026-12-11/C20-1-picclick-ebay.png" width="420" alt="C20 listing, rank 1">

**SF27, Hydrogen generator (option C)** (qty 0; new $15,000 to $28,000 per unit, lead time 42-112 days)

| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) | Saving vs new low / high ($) | Basis, read (UTC) | Listing |
|---|---|---|---|---|---|---|---|---|---|
| 1 | VWR H2PEM-510-L1466 (97001-256) PEM hydrogen generator, 510 cc/min, 2016 model (the model number matches ... | partial (outlet pressure and listing to ... | check-first | Used | 999 | 3,999 | 11,001 / 24,001 | listing, 16:10 | [labx.com](https://www.labx.com/item/vwr-h2pem-510-l1466-97001-256-hydrogen-generator-510-cc-min/87999-3375426) |

*Verdict:* Option. A 510 cc/min PEM generator (2016) is $999 on LabX; budget a new cell stack and a service (about $3,000, estimate), and EHS acceptance.

<img src="img/2026-12-11/SF27-1-labx.png" width="420" alt="SF27 listing, rank 1">

## Robotics: does a used arm or another base fit `design/robotics/`?

No complete used MC250, and no other MiR-plus-UR mobile manipulator, was for sale anywhere searched;
Teradyne's distributors integrate those packages and they rarely resell whole. The used route is the
build-up the BOM already carries as options: arm (R1a) + base (R1b) + top module + charger (R11) +
integration (XR1).

1. **Used UR10e + new MiR250 (with a new ER-FLEX 250 top module): fits unchanged.** The UR12e-1300 is
   the UR10e renamed in 2025, mechanically unchanged, and the robotics model already builds the UR12e
   from UR's UR10e meshes ([`design/robotics/cad/model.py`](../design/robotics/cad/model.py) line 166).
   Reach, interference, keep-out and tip-over checks, DEC-705's touch calibration with the built-in
   force/torque sensor, the HND-ES-UR-KIT, the ROS 2 driver and RTDE all carry over. Three open points,
   each a question rather than a blocker:
   - **Power.** Used arms come with UR's standard AC control box, or (the $29,999 listing) an "OEM box".
     UR's OEM control box comes in AC and DC (24 to 48 V) versions, the DC one made for battery-powered
     platforms (UR's OEM control box sheet, read through Google 2026-12-11). Whether the ER-FLEX 250
     powers an AC box through an inverter or needs the DC box decides whether a used arm's box can be
     kept.
   - **Integration.** Whether MiR or Enabled Robotics will sell the MC250 without the arm and commission
     it with a customer's arm, and at what XR1 cost. The robotics quote draft asks for a UR12e-1300 with
     a CB7 controller; a used UR10e runs PolyScope 5 on a CB5 control box.
   - **Warranty.** A used arm carries the reseller's terms, not UR's.
   On the arm alone this saves **$13,137 to $24,170** against the UR12e's $44,636 to $55,669 (the arm
   share of R1's build-up price). It saves little lead time unless the base also comes used: the base
   and top module keep their 30 to 90 days.
2. **Unused MiR250 from the December 23 auction: fits unchanged** (same base). Risks: as-is terms, the
   buyer's premium and freight, battery age in storage, whether a charger comes with a lot, and whether a
   MiR distributor will register and update the robot's software. The hammer prices would also give the
   budget a real used price for a MiR250 after the sale.
3. **Used or refurbished MiR200: partial fit.** 890 x 580 mm (90 mm longer than the MiR250), 200 kg
   payload, a different top interface and the 24 V charger: the ER-FLEX 250 doesn't fit, and the
   tip-over, route and reach checks would need the MiR200's geometry first. Seen: $4,500 with its dock
   (a U.S. listing from April 2025, now gone), EUR 13,000 (2018 unit, Italy), and $43,827 refurbished
   with a two-year warranty at Radwell (snippet).
4. **MiR100: does not fit.** Its 100 kg payload is about what the ER-FLEX (95 kg) and the arm (33.5 kg)
   weigh together.
5. **FANUC CRX-10iA/L on a MiR250 (FANUC's IMR250 pairing): only if the arm choice changes.** A like-new
   CRX-10iA/L with full FANUC warranty is $28,900, but the model, IK checks and top module are built on
   the UR12e.

**Software and licenses.** UR's PolyScope, the Robotiq URCap, the ROS 2 driver and RTDE carry no license
fee, so a used arm needs no license transfer; ask for the PolyScope version and the exported safety
configuration. MiR's robot software ships with the robot, and updates come through MiR distributors: ask
whether a used or auction unit is registered and transferable, and what a distributor charges to support
it. MiR Fleet is not needed for one robot. Enabled Robotics' software comes with the ER-FLEX.

## What the BOM audit (issue 51) should fold in

`bom/bom.csv` and the subsystem BOMs were not edited. Two kinds of findings are for the audit.

**New prices and lead times that differ from the BOM** (seen on 2026-12-11 while pricing the used
units; snippets need a check on the vendor's page):

| BOM id | BOM now | Seen on 2026-12-11 | Basis |
|---|---|---|---|
| R2 Hand-E kit | $8,416.41 to $9,500 (Automation Distribution, read 2026-12-10) | HND-ES-UR-KIT $4,725, in stock (Motion); Hand-E $4,830 (Electromate) | search snippets |
| R11 MiR Charge 48V | $3,000 to $6,000 (estimate) | $6,970.00 (FPE Automation, MIR-130007) | read on the page |
| R1b MiR250 | $30,000 to $50,000 | $51,832 (Allied Automation, part 100151) | search snippet |
| R1a UR12e-1300 | $44,636 to $55,669 | UR10e $49,596, in stock (Devonics): inside the range | search snippet |
| G44 DMT153 | $2,767 to $3,500 (estimate), no lead time | $3,168 (Selectum) and $3,182.05 (Scaled Instruments), both in stock | search snippets |
| SF28 XPert Nano, 3 ft | $8,228 to $11,020.99 | $14,072 (Fisher) and $14,257.69 (Thomas) | search snippets |
| G84 Z20-10-U | $1,688.30 (DigiKey) | $1,461.70 + $44 shipping (TEquipment) | search snippet |
| C1 62-932 | $1,915 (Edmund) | $1,684.20 + $36 (Wilco Imaging) | search snippet |
| G10 C6-0450 | lead 7 to 35 days | in stock at Lesker | search snippet |
| M21 DRV225 | lead 21 to 35 days | 5 to 8 or 7 to 10 days from another Thorlabs warehouse | DuckDuckGo snippets of Thorlabs' stock pages |
| G40 IDP-3 | no lead time | spare tip seal kit 5190-9561 is $364 + $10 shipping (Agilent store) | search snippet |

**Used options to record** in each line's `alternative` or `notes` (rank-1 candidates marked `consider`
or `check-first`; the verdict above each table says what decides a `check-first`). These are evidence for
a lower price, not quotes, and the listings will not last; a budget line based on a used unit needs a
broker's representative quote at proposal time.

| BOM id | Used option | Used total per unit ($) | Rec. | Listing |
|---|---|---|---|---|
| R1 | Build-up with a used arm: the UR10e with OEM control box (R1a rank 1) in place of the new ... | 31,499 | check-first | [surplusrecord.com](https://surplusrecord.com/listing/universal-robots-ur10e-cobot-robot-with-control-box-teach-pendant-1100521/) |
| R1a (option) | Universal Robots UR10e with OEM control box and teach pendant; several available | 31,499 | consider | [surplusrecord.com](https://surplusrecord.com/listing/universal-robots-ur10e-cobot-robot-with-control-box-teach-pendant-1100521/) |
| R1b (option) | Mobile Industrial Robots MiR250 AMR, unused, auction of 41 units in lots (12/23/26 sale) | n/a | check-first | [btmindustrial.com](https://btmindustrial.com/auctions) |
| R1c (option) | FANUC CRX-10iA/L, new aged stock, under 1 operating hour, full FANUC warranty | 29,900 | consider | [cobotteam.com](https://www.cobotteam.com/product-page/unit-fanuc-crx-10ia-l) |
| R11 | MiR Charge 48V (part MiRCharge48V; internal ZIVAN SG3 charger), used, tested | 3,308 | consider | [eBay](https://www.ebay.com/itm/177793308980) |
| R2 | Robotiq Hand-E gripper (2023), used, 'fully tested', sold as shown | 2,400 | consider | [eBay](https://www.ebay.com/itm/336567029941) |
| G1 | MTI OTF-1200X-S split tube furnace, 110 V (eBay item 940131138563); photos show the furnace only ... | 2,717 | consider | [eBay](https://www.ebay.com/itm/940131138563) |
| G40 | Agilent IDP-3 dry scroll pump, rebuilt by PTB Sales (new tip seals, crank pilot bearings and ... | 2,365 | consider | [ptbsales.com](https://www.ptbsales.com/agilent-idp-3-service.html) |
| G24 | Alicat MC-1SLPM-D/5M, 1 SLPM, calibrated air, RIN 5IN (analog setpoint option), display, calibrated ... | 1,187 | consider | [eBay](https://www.ebay.com/itm/168751845653) |
| G26 | Alicat MC-2SLPM-D-DB9M, calibrated N2, RIN 10IN (analog setpoint option as listed), monochrome ... | 1,185 | consider | [eBay](https://www.ebay.com/itm/147604018511) |
| G28 | Alicat MC-100SCCM-D-DB15-SV/5M, 100 SCCM, display, DB15 connector, SV option; Radwell condition ... | 1,277 | consider | [radwell.com](https://www.radwell.com/Buy/ALICAT%20SCIENTIFIC/ALICAT%20SCIENTIFIC/MC-100SCCM-D-DB15-SV-DIV-5M) |
| C12 | Alicat MC-500SCCM-D/5M, 500 SCCM, display, 24 V (gas calibration not stated in title) | 1,136 | consider | [eBay](https://www.ebay.com/itm/307063844550) |
| G10 | Conflat (CF) 6-way cross, 4.5 in. CF flanges, stainless, new in sealed bag with a part label ... | 750 | check-first | [eBay](https://www.ebay.com/itm/358665067649) |
| G16 | VAT 12136-PA24-0001/0817 Series 12.1 gate valve, DN63 (2.5 in.) ISO-F, aluminum, double-acting ... | 1,400 | check-first | [eBay](https://www.ebay.com/itm/187929869299) |
| G39 | Edwards PV40PKA angle isolation valve, C41411000, used working surplus (eBay item 188723887489) | 300 | consider | [eBay](https://www.ebay.com/itm/188723887489) |
| G43 | InstruTech CVM211GBL Stinger convection-enhanced Pirani gauge with integrated display, KF16 (NW16) ... | 390 | check-first | [eBay](https://www.ebay.com/itm/147666831872) |
| G32 | Swagelok 6LVV-DPS4-C, 2-port diaphragm valve, NC pneumatic, SC-11 cleaned (box label), lot of 5 ... | 75 | consider | [eBay](https://www.ebay.com/itm/366721043315) |
| SF28 | Labconco 3' XPert Filtered Balance System 3950301 with airflow monitor (photos show a TSS face ... | 2,085 | check-first | [labx.com](https://www.labx.com/item/labconco-3-xpert-filtered-balance-system-3950301-with/DIS-162454-23-117553) |
| SF35 | Labconco 3' telescoping stand with 3' work surface, bundled with the 3930301 XPert Balance ... | n/a | check-first | [eBay](https://www.ebay.com/itm/192919883716) |
| SF22 | Matheson M1179F cylinder safety gas cabinet, double door with wired-glass windows, cylinder ... | 6,075 | check-first | [eBay](https://www.ebay.com/itm/327270402558) |
| G84 | TDK-Lambda Z20-10-LAN-U (Z+ 200 W, 0-20 V 0-10 A, LAN option, US cord) | 690 | consider | [eBay](https://www.ebay.com/itm/327068028366) |
| C1 | Edmund Optics 0.5x 62932 C-Mount Telecentric Lens (eBay, Protech Supply store) | 446 | consider | [eBay](https://www.ebay.com/itm/227554377661) |
| M09 | Edmund Optics 63741 (63-741) 0.5X compact telecentric lens assembly, '65 mm' (eBay seller, 31 ... | 360 | check-first | [eBay](https://www.ebay.com/itm/198643738773) |
| M05 | Panasonic HL-G103-S-J laser sensor (eBay seller, UAE, 578 feedback, 100%) | 115 | consider | [eBay](https://www.ebay.com/itm/376739246834) |
| M36 | Panasonic HL-G112-S-J laser displacement sensor, used, 'Working' (eBay seller, 7,461 feedback, 100%) | 265 | check-first | [eBay](https://www.ebay.com/itm/257855771962) |
| M03 | Transducer Techniques GSO series 1K gram (1000 g) universal load cell, used, removed from a test ... | 370 | check-first | [eBay](https://www.ebay.com/itm/168765256421) |
| M01 | Thorlabs MTS25/M-Z8 25 mm motorized translation stage, M4 and M3 taps, new open box (eBay seller ... | 875 | consider | [eBay](https://www.ebay.com/itm/389036858711) |
| M07 | Thorlabs KPZ101 K-Cube Piezo Controller, NEW, box never opened (eBay seller, 1,320 feedback, 100%) | 960 | check-first | [eBay](https://www.ebay.com/itm/317017467991) |
| M04 | LabJack T7 Pro - Multifunctional DAQ - Brand New in Box (eBay surplus seller, 111 feedback, 100%) | 547 | consider | [eBay](https://www.ebay.com/itm/267815043819) |
| M90 (option) | Agilent / Hewlett-Packard / Keysight G200 / U9700A Nano Indenter / Universal Tester, 2007, with ... | n/a | check-first | [caeonline.com](https://caeonline.com/buy/lab-equipment-and-accessories/agilent-hewlett-packard-keysight-g200-u9700a/9316062) |
| M91 (option) | TA Instruments DMA Q800 (985001.901) with Gas Cooling Accessory GCA (991401.905) and LN2 dewar, box ... | n/a | check-first | [labx.com](https://www.labx.com/item/ta-instruments-dma-q800-dynamic-mechanical-analyzer-with/DIS-87816-70035) |
| C22 (option) | InPhotonics RS2000-3b-532 echelle Raman spectrometer, 532 nm, 200-3900 cm-1, with Andor DV420-OE ... | 5,845 | check-first | [recycledgoods.com](https://recycledgoods.com/inphotonics-rs2000-3b-532-echelle-raman-spectrometer-532nm/) |
| C22a (option) | Coherent Sapphire 532 OPSL laser head (FTP, fiber-coupled with a short cleaved fiber), 200 mW, with ... | 2,105 | check-first | [eBay](https://www.ebay.com/itm/117238202372) |
| SF27 (option) | VWR H2PEM-510-L1466 (97001-256) PEM hydrogen generator, 510 cc/min, 2016 model (the model number ... | 3,999 | check-first | [labx.com](https://www.labx.com/item/vwr-h2pem-510-l1466-97001-256-hydrogen-generator-510-cc-min/87999-3375426) |

**Lines to keep new** (no used alternative to record): SF13, SF16 and SF1 (life-safety sensing and the
safety controller), G86 and G87 (interlock position switches and lockout handles), G56 (filters), G44 (no
used DMT153 exists), M02 (no used GSO-100), M01b (only random-stock listings), and the lines where
nothing used was found (G42, M21, G11, G12e, G12f, SF34, C22b).

## Safety-critical parts stay new

The brief asked for the gas detector (SF13), the oxygen monitor (SF16) and any other alarm sensors to stay
new and calibrated. One search each (16:16 to 16:17 UTC) found used units, recorded in the CSV as
`stay-new` rows without a rank: a Macurco GD-6 at $119.99 to $125, Macurco OX-6s only at $548 to $716
(apparently new), and a used Banner XS26-2 safety controller (SF1) at $269.99. They are not recommended:

- **Sensor life.** Catalytic-bead (LEL) and electrochemical (O2) sensors age from manufacture whether used
  or not. A used unit's remaining life is unknown, and an O2 cell near its end reads low or drifts.
- **Poisoning.** Silicones, sulfur compounds, lead and halogenated vapors poison a catalytic bead; a
  poisoned GD-6 can read low without a fault, which defeats the 10 % and 25 % LFL trips.
- **Gas setting and records.** The GD-6 must be set and spanned for hydrogen. A used one may be set for
  methane or propane, with no as-found data, calibration certificate or bump-test history, and no record
  that its relays and 4-20 mA output were tested.
- **The safety controller.** SF1 is the core of the interlock chain. A used unit's firmware,
  configuration, fault history and authenticity are unknown, the resale market carries counterfeit risk,
  and the maker's warranty and safety documentation assume a traceable new unit.
- **Acceptance.** BYU EHS and the fire marshal will expect new, documented life-safety devices in a
  hydrogen and ethylene lab. The savings, about $100 to $820 per unit, are small against that.

The same reasoning keeps these new: **G86** (its position switch is the interlock input that proves the
flammable-gas valves closed), **G87** (the lockout handle REQ-910 asks for), **G56** (an all-welded filter
upstream of each controller can't be inspected), and, if they are bought, the options **E801** (a second
safety controller) and **E816** (the exhaust O2 analyzer, if it becomes the purge check before hydrogen
flows). Used MFCs, valves and fittings on the flammable panel are acceptable only after an Alicat
recalibration or a helium leak check, as each verdict says.

## Questions for sellers

For Sterling to ask, if any of these is worth pursuing; nobody was contacted. Listings are named by BOM id
and rank (see the CSV for the links). Brokers are named as businesses; individual sellers by location.

**Robotics**
- UR10e (R1a ranks 1 and 2, both Half Price Robots, rank 1 listed on Surplus Record; rank 3, Zuronix): serial number and
  build date; power-on and motion hours; PolyScope version; control box variant (standard AC, or the OEM
  box, and if so AC or DC) and its serial; pendant, cables and calibration included; a joint-health or log
  export and the safety checksum; any collision or joint replacement; warranty in writing, and whether UR
  registers the transfer; crated freight to Provo, Utah. Would the reseller rent one for the proofs of
  concept?
- MiR250 auction (R1b rank 1, BTM Industrial, ends December 23, 2026): what each lot holds (robot,
  charger, top module, battery); build and battery dates; software version and registration with MiR;
  power-on before the sale; buyer's premium; loading, freight and inspection.
- MiR or Enabled Robotics (not a seller, but the question decides R1): will they integrate and commission
  a customer-supplied UR arm on a new MiR250 and ER-FLEX top module, and at what price?
- MiR Charge 48V (R11 rank 1, eBay 177793308980): revision and firmware; condition of the contact plate
  behind the dents; floor plate and power cord included; returns.
- Hand-E (R2 ranks 1 and 2, eBay 336567029941 and 840192105702): are the e-Series coupling, the 10 m
  cable and the fingertips included; serial and build date; cycle count; returns.
- "MIR 250 shelf Carrier" (R1b rank 3, eBay, $14,000): is the robot included, or only the top module?

**Growth: furnace, pump and hygrometer**
- G1 rank 1 (eBay 940131138563): does it power on and reach 1000 C; which tube and flanges was it used
  with; nameplate photo (model, voltage, power, serial); the handling fee?
- G1 ranks 2 and 3 (Bid on Equipment 419459 and 419462): nameplate photos; powered up before consignment;
  freight to Provo and the prep fee; which is the OTF-1200X-S?
- G1 rank 4 (American Laboratory Trading 27685): does the refurbishment include a new element or thermocouple, and
  a process tube?
- G40 rank 1 (PTB Sales): is a rebuilt 115 V IDP3B01 in stock at $2,365 or is that an exchange price; is
  the base-pressure result supplied; freight?
- G40 rank 2 (eBay 407409915205): does Agilent's warranty transfer (proof of purchase date); serial
  number? Rank 9 (eBay 375379690436): hour meter and base pressure when removed; what does S5245B01 denote?
- G44 rank 2 (DMT152, eBay 178137472902): the full order code (output and thread); a Transcat
  calibration certificate? Rank 3 (eBay 880152310726): is A1DBB2XA10DA1X a 4-20 mA unit with an ISO G1/2 thread; what are the
  "spare parts"; was it ever installed?

**Mass flow controllers**
- All Alicat sellers: process ports (1/8 in. NPT female?), connector (DB9 or 8-pin mini-DIN), protocol
  (RS-232 or RS-485), firmware, last calibration date and certificate, gases the unit has seen.
- G26 rank 1 (Santa Clara, California): is the DB9 RS-232? G26 rank 2, the RS-485 pair (Fremont,
  California): has either been powered and tested? G28 rank 2 (France): MC-100SCCM or MC-50SLPM (title
  against item specifics), NPT or BSPP, customs papers? Radwell (G28 rank 1): in stock, what "SV" means, and the gas and date of
  its calibration?
- Alicat service (quote only): a standard recalibration for MC units bought used; price and turnaround to
  calibrate for H2, C2H4, He and Ar with as-found data; whether re-ranging is possible; and whether the
  warranty carries over to a second owner after a factory recalibration.

**Vacuum hardware**
- G10 ranks 1 and 2 (eBay 358665067649 and 358665075692): center-to-face, tube OD and wall, maker, 304 or
  304L, tapped or through holes, rotatable flanges; for the used one, photos of each knife edge and whether
  it was baked or saw process gases.
- G16 rank 1 (eBay 187929869299): sealed by VAT, with a test certificate? Rank 3 (eBay 405122529021):
  leak-checked with the gate closed; position switches and solenoid fitted; elastomer and last seal
  change? Rank 4 (eBay 407426220901): what the "I" in VGA063IE24DP means; cycle count?

**Swagelok valves**
- G32 rank 1 (lot of 5): is $250 for all five, and how many are left? Oregon seller: what the source
  machine ran, whether the valves were ever actuated, and three in one shipment? Germany seller: what
  service the valves came from?

**Enclosure and gas cabinet**
- SF28 rank 1 (NTC Tech, LabX): HEPA filter part number and age; last certification and face velocity;
  interior dimensions; voltage; crate weight and freight to Provo. N&R Scientific: still available; filter
  age; would they fit a new filter and certify it? American Laboratory Trading: what the refurbishment
  covered, warranty, voltage.
- SF28 rank 5 (Public Surplus auction 4139784, through the site's question form after signing in, which
  only Sterling can do): is the base stand included; filter age and last certification; what it was used
  for, and is there a decontamination certificate (it is a biosafety enclosure); the reserve price?
- SF22 ranks 1 and 2: nameplate photo (maker, model, listing, date); steel gauge; self-closing door
  hardware; exhaust collar size and rated flow; sprinkler head condition; gases it held; crated weight and
  freight to Provo.

**Characterization, mechanical testing and power**
- G84 rank 1: shipping to Utah; US cord included; firmware version; does the rear-panel enable input
  work; any logged errors; returns if dead on arrival? Rank 4: what is the caveat in "READ"?
- C1 rank 1 (Protech Supply): scratches, digs, haze or fungus on either element; does the iris move and
  lock; from a working system; a photo of a grid target through it?
- M05 rank 1 (UAE): is the unit photographed (its serial) the one shipped; removed from a working machine;
  any cable; exact shipping and customs to Utah; tracked courier?
- M36 rank 1: is the cable shown the head's own, with an intact connector; did it read without an alarm?
  Rank 2: can the seller power the head on a controller and photograph a reading?
- M03 rank 1: none needed before a bridge-resistance check, but ask whether returns are accepted.
- M01 rank 1: shipping; ever mounted or run; is Thorlabs' test sheet in the box? Rank 2: tested with a
  KDC101 or TDC001; homes and reaches both limits; noise or binding; returns?
- M04 rank 1: USB cable and screwdriver in the box; firmware version on the label?
- M90 (CAEOnline): price; head type (XP or DCM) and serial; High Load option fitted; PC, NanoSuite and its
  license; last calibration or service; working when removed; location and crating?
- M91 (SpectraLab Scientific, RT Instruments): price; serial and year; which clamps (three-point bending
  spans, film tension); tested, with a calibration report; PC and software with license; gas cooling
  accessory condition; freight to Utah; warranty?
- C22 rank 2 (QE Pro): serial number, grating, slit, range, a spectrum of a known source, and are the
  photos of this unit? Rank 1 (InPhotonics): Andor controller or interface included, fiber input adapter,
  ever powered?
- C22a rank 1 (Sapphire 532): linewidth; hours; fiber type and length; controller and heat sink included?

## Sites, blocks and limits

- **Exit network:** AS6510, Brigham Young University (`rig.sh check`).
- **Page loads:** 307, from 15:44 to 16:37 UTC and 17:07 to 17:13 UTC: PicClick 133, Google 67, LabX 23,
  DuckDuckGo 18, Public Surplus 14, AllSurplus 10, Radwell 5, Machinio 4, BioSurplus 4, Half Price Robots
  3, Bing, Bid on Equipment and Surplus Record 2 each, and one each on eBay, BidSpotter, HiBid, HGR,
  CAEOnline, BTM Industrial, Zuronix, Exapro, RobotsTrader, Robot Overflow, Cobot Team, PTB Sales, Protech
  Supply, TEquipment, FPE Automation, Allied Automation, Alicat, Swagelok, TruMetric and Panasonic. No item
  took more than 11 loads.
- **University and government surplus** (17:07 to 17:13 UTC): AllSurplus, which carries GovDeals'
  university and agency lots (tube furnace, scroll pump, Alicat, Universal Robots, gas cabinet, Labconco
  balance, mass flow controller), Public Surplus (tube furnace, furnace, scroll pump, Alicat, Universal
  Robot, Raman, Labconco, vacuum pump, mass flow, gas cabinet, spectrometer, Thorlabs, Edmund Optics) and
  BioSurplus (four searches, no results). Two finds: a university lot of eleven split-tube heaters (G1,
  reference only) and a Labconco Class I enclosure at a college auction (SF28 rank 5). The MiR250 auction
  is listed only on BidSpotter, which stayed off limits after its bot check.

| Site | Time (UTC) | What happened | What was done |
|---|---|---|---|
| ebay.com | 15:44 | 403 "Something went wrong on our end" error page on the first search | Blocked for the session; eBay listings read through Google and DuckDuckGo snippets and PicClick instead |
| bidspotter.com | 15:55 | "Let's confirm you are human" page (HTTP 405) on the MiR250 auction catalog | One screenshot, not clicked; blocked for the session; the lot contents are unread |
| labx.com | 15:47 | False positive: the footer's "protected by reCAPTCHA" text tripped the detector | Checked the screenshot (a normal page), narrowed the detector, kept using LabX |
| google.com | 16:25 | False positive: "not a robot" appeared in result snippets from auction sites | Checked the screenshot (a normal results page), cleared it at 16:33, narrowed the detector to the title, the first 400 characters and Google's /sorry/ page |

Other limits: the shared Chrome closed once at about 15:52 UTC and was restarted with the same profile;
one load was repeated. Radwell's search URL and a guessed product URL returned 410 (page removed),
Machinio's search URL and Robot Overflow's listing returned 404, and a RobotsTrader MiR200 listing
redirected (gone); none of these was a bot check.

## Done and not done

**Done**

- `rig.sh check` first (exit network AS6510, Brigham Young University); headed Chrome through the Pi,
  driven over CDP with plain loads, typing and scrolling; nothing installed or written on the Pi.
- Every item in the brief searched, in order: R1, R11, R2; G1, G40, G44; G24 to G28 and C12; G10, G16 and
  the Lesker gauges and valves (G39, G42, G43, G45); G87, G32, G86, G34, G56; SF28, SF35, SF34, SF22; G84,
  C1, M05, M02. Also the other lines over about $1,000 with a used market: M01, M01b, M01c, M03, M04,
  M07, M09, M21, M36, G11, G12e, G12f and the options R1c, R14, M90, M91, C22, C22a, C22b, C20 and SF27.
- 143 candidate rows in [`used-candidates.csv`](used-candidates.csv), each with configuration against the
  BOM spec, condition, evidence, returns, origin, mains, price and shipping, adders, savings, the time
  read, the URL, seller type and reputation, and whether the photos show the unit.
- Ranked tables, verdicts and savings per BOM id; the robotics fit check against `design/robotics/`; the
  safety-critical parts kept new with reasons; the seller questions; the list for the BOM audit; 42
  cropped listing screenshots with seller names covered and no contact details.

**Not done**

- **eBay pages were never opened** (blocked), so eBay prices, shipping and returns come from snippets
  and PicClick, and eBay's sold listings were not searched. Open each eBay listing by hand before relying
  on it.
- **The MiR250 auction catalog** (BidSpotter) is unread, so the lots' contents and prices are unknown.
- **No seller or vendor was contacted** and no quote form was used, so on-request prices (LabX, CAEOnline,
  the auction, Exapro) are unknown, and recalibration prices for Alicat, Vaisala, MKS and Transducer
  Techniques are estimates.
- **Dimensions not checked:** the used 4.5 in. CF crosses and the VAT 12.1 valve body; `check_interfaces.py`
  was not re-run with them.
- **University and government surplus** was searched in one short round (AllSurplus with GovDeals' lots,
  Public Surplus, BioSurplus); EquipNet and BYU's own surplus were not opened.
- **Not searched:** R13 (tool changer option), M37 (reed excitation; its part is chosen in POC-503), the
  options E801 and E816 (they stay new), C23 (counted as G44), and lines with no used market (shop time,
  custom quartz and machined parts, services, freight).
- `bom/bom.csv` and the subsystem BOMs were not changed (issue 51 owns them).

## CSV columns

[`used-candidates.csv`](used-candidates.csv) has one row per candidate listing, keyed by BOM id.

| Column | Meaning |
|---|---|
| `bom_id`, `bom_item` | The BOM line the candidate could replace |
| `rank` | Rank within the BOM id (1 is best); blank for unranked reference rows |
| `recommend` | `consider`, `check-first`, `no-saving`, `avoid`, `stay-new` or `reference` (defined above the tables) |
| `qty_available` | Units the listing offers, when it says; savings use the smaller of this and the BOM quantity |
| `candidate` | Maker, model and the listing's own description, shortened |
| `config_vs_spec`, `spec_match` | How the unit differs from the BOM spec, and `yes`, `partial` or `no` |
| `condition`, `hours_or_age` | Condition as stated, and hours, age or build date if given |
| `test_cal_evidence` | Test reports, calibration certificates or photos of the unit working |
| `warranty_returns` | Warranty and return terms as stated |
| `origin`, `mains` | Country of manufacture and line voltage, when stated |
| `price_usd`, `shipping_usd` | Asking price and shipping (estimated if marked so in `notes`) |
| `adders_usd`, `adders_basis` | Cost to make the unit equal to the BOM line (recalibration, missing parts, filters), with its basis |
| `used_total_usd` | Price + shipping + adders |
| `new_low_usd`, `new_high_usd` | The BOM's new unit price, low and high |
| `savings_vs_new_low_usd`, `savings_vs_new_high_usd` | New price minus used total, per unit |
| `lead_time_new_days`, `lead_time_used_days` | The BOM's lead time, and the listing's handling and shipping time |
| `price_basis` | `listing` (read on the listing page), `search-snippet` (a search result or PicClick's copy of an eBay listing), `on-request` or `sold` |
| `listing_date`, `read_utc` | When the listing went up (if shown) and when it was read |
| `site`, `url` | Where it was read and the listing's address |
| `seller_type`, `seller_reputation` | Broker, dealer, recycler, auction or individual; feedback score and count, years, if shown (no usernames) |
| `photos_show_unit` | Whether the photos show this unit or a stock image |
| `risks` | What could make it a bad buy |
| `screenshot` | The cropped screenshot under `img/2026-12-11/`, if any |
| `notes` | Everything else, including the source of each estimate |
