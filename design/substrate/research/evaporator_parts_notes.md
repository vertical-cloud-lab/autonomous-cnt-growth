# E-beam evaporator parts: sourcing notes (2026-12-12)

Raw sourcing for the robot-loaded e-beam evaporator (about 10 nm Al2O3 and 1 nm Fe on Si coupons). The parts are in
`evaporator_parts_raw.csv`. Each row's `notes` starts with one of three tags:

- **PRIMARY qty N**: counted in the total.
- **ALTERNATIVE**: not counted.
- **NEEDED ... QUOTE ONLY**: needed, but has no public price, so it is not counted.

Prices were read on 2026-12-12 from US-region pages. Nothing was ordered, quoted or requested, and no vendor was
contacted.

## Totals (primary rows x qty)

| Line | Low (USD) | High (USD) |
|---|---:|---:|
| 1 10 in. CF 6-way cross | 5,500 | 8,000 |
| 2 10 in. CF nipple, 8 in. | 1,200 | 1,200 |
| 3 Blank, reducers, multiports | 4,511 | 4,511 |
| 4 Gaskets and bolts | 821 | 821 |
| 5 Viewports | 698 | 698 |
| 6 E-beam source + flow switch | 12,550 | 20,550 |
| 7 HV supply, sweep, feedthrough kit, HV cover | 29,525 | 39,025 |
| 8 Liners and materials | 1,313 | 1,313 |
| 9 QCM | 6,724 | 6,724 |
| 10 Transfer arm (manual) | 5,270 | 5,270 |
| 11 Shutter + linear feedthrough | 4,191 | 4,191 |
| 12 Gate valve | 2,985 | 2,985 |
| 13 HiPace 300 + OmniControl + cables | 17,270 | 17,270 |
| 14 IDP-7 | 5,836 | 5,836 |
| 15 PKR 361 + TPG 366 | 5,960 | 5,960 |
| 16 KF40 valves, vent, chiller | 9,386 | 9,386 |
| **Total** | **113,740** | **133,740** |

The ranges come from estimates on four rows: the cross, the source, the HV supply and the sweep. All four are quote
only.

**Not in the total:**
- Motorized pocket indexer (Telemark 39x series; quote only).
- Motorized transfer arm (UHV Design LPP40 or DAPP40; quote only).
- Shutter blade and arm.
- Source pedestal.
- Substrate stage.
- A 6 in. CF spool between the reducer and the gate valve (see below).
- KF fittings and the foreline bellows.
- Gate-valve solenoid SE024D4XX (call for price).
- Telemark grounding probe 110-0016-1.
- HV interlock switches and cabling.

**Seven primary vendors:** Lesker, Telemark, Ideal Vacuum, Nor-Cal, Accu-Glass, Ladd and TEquipment. Two swaps
would cut this:
- Lesker STM-2 ($852) in place of the Ladd SQM-160 and oscillator, saving about $4,000.
- Lesker PMP03901C ($17,930) for the turbo, which costs $4,180 more.

## Key dimensions (mm)

| Line | Part | Dimensions | Source |
|---|---|---|---|
| 1 | Lesker C6-1000 | flange OD 254.0; tube OD 203.2; center-to-face 190.5, face-to-face 381.0 on all axes; wall not published (3.05 typical, ID about 197, inferred) | Lesker page Dim A; Nor-Cal 6C-800 page |
| 1 alt | Lesker C6-0800 (8 in. CF) | tube OD 152.4; face-to-face 333.2 | Lesker page |
| 2 | FN-CA13D080 | OAL 203.2; tube OD 203.2 | Lesker Nipple Builder |
| 3 | F1000X000N / RF1000X600 / RF1000X275 | 24.64 thick; reducer bores 101.6 and 38.1; small sides tapped | Lesker pages |
| 6 | Telemark 244-28 | body 163.45 x 100.48 x 92.96 H; 182.22 long to the coil connector, 233.7 with the water fittings; pocket top 81.53 above the base; 4x 5.59 holes on 100.33 x 109.73 | Telemark drawing R244-0001 |
| 6 alt | Thermionics HCL 4x7 cc on a 10 in. flange | flange to pocket 216-230; rail reaches 388.6; air side 432.1; 25.4 kg | Thermionics drawing |
| 7 | Telemark ST-6 | HVPS 222 x 483 x 599, 25.4 kg; filament transformer 118 x 161 x 392 | ST manual sec. 2.2 |
| 9 | INFICON SL-A0E48 sensor | head 27 x 61.47 x 17.53; in-vacuum length 203-711 | Lesker page |
| 10 | Nor-Cal MLR-275-050-36 | stroke 914.4; air side 1118.6; magnet OD 88.1; probe 12.7, 88.9 into vacuum retracted | Nor-Cal page and catalog |
| 11 | Accu-Glass HTR-275 pneumatic / HTL-275-2 stepper | rotary air side 105.9, actuator 73.7 x 139.7; linear air side 230.1, travel 50.8 | Accu-Glass drawings |
| 12 | Lesker SG0400PVCF | face-to-face 75.4; width 143.5; height 459.0; 15.0 kg | Lesker valve catalog Fig. 2 |
| 13 | HiPace 300 DN100CF-F | 207 from base to inlet; housing 144 dia; TC 400 reaches 118 from the axis; 8.7 kg | Pfeiffer manual |
| 13 alt | HiPace 80 Neo DN63CF-F | 135.2 high; housing 97 dia; TC 80 reaches 67.4; 3.1 kg | Pfeiffer data sheet |
| 15 | PKR 361 | 44 x 44 body, about 102 long | Pfeiffer PKR 36x instructions |

## Fit and mating findings for the CAD

1. **The Telemark 244 does not fit inside a 10 in. arm.** It is 233.7 mm long with its water fittings, and the bore
   is about 197 mm.
   - Fix: put it on a pedestal of about 92 mm (inferred) on the bottom flange. Its body then sits in the cross
     center, with the water fittings in a side arm, and the pocket top is about 16 mm below center.
   - The flange-mounted Thermionics gun needs a 1 in. spool: its rail reaches 388.6 mm, past the 381.0 mm
     face-to-face.
2. **Two flange joints in the gate-valve stack need the right hardware.** Both are tapped 5/16-24:
   - the SG0400 valve flanges;
   - the small side of the RF1000X600 reducer.

   Two tapped flanges cannot be bolted to each other, so add a short 6 in. CF spool with clearance flanges, or use a
   reducer nipple. The HiPace CF-F flange uses Pfeiffer stud screws (manual Fig. 14 and 15).
3. **Foreline sizes do not match the KF40 valves.** The HiPace 300 foreline is DN16 ISO-KF; the KF40 valves need
   adapters.
4. **HV feedthrough rating.** Telemark's source manual asks for HV feedthroughs rated 15 kV at 70 A. Its own kit
   feedthrough (275-0001-3) is rated 12 kV. Ask Telemark which applies with the 10 kV ST-6.
5. **Chiller capacity.** The 1.4 kW DuraChill covers about 1 kW beam runs plus the turbo. A sustained 6 kW beam would
   need building water.

## Blocked or unavailable pages

- **Pfeiffer shop** (pfeiffervacuum.com, which now redirects to shop.buschgroup.com): HTTP 502 "Site Maintenance"
  all day. The OmniControl Gauge/IO prices are therefore missing.
- **fishersci.com:** 403 on two chiller pages.
- **mdcprecision.com:** product pages return 404 (crosses, nipples, feedthroughs).
- **Ideal Vacuum:** no listing for the 10 in. 6-way cross (Nor-Cal 6C-800).
- **Lesker:** no part page for the built nipple FN-CA13D080 or for the oscillator kit 783-500-109-10.
- **eBay:** item and search pages answer 403 with a robot check (seen by the sub-search).
- **No captchas were met.** Lesker's site needed `curl -k`, because the certificate check failed on the runner, and a
  US-region cookie.

## Searches run

**Lesker:**
- transfer arm; pneumatic shutter; 10 in. multiport
- SG0400 gate valve (twice); KF40 right-angle valve
- Fe liner; Al2O3 material; Nipple Builder

**QCM:**
- INFICON SQM-160 price; SQM-160 oscillator
- SL-A0E40/SL-A0E48 price; idealvac SQM-160 and crystals

**Pumps and gauges:**
- idealvac IDP-7 and IDP-3
- idealvac and Pfeiffer HiPace 300 CF; HiPace 80 CF; HiPace 300 Plus
- idealvac PKR 361, TPG 361 and TPG 362; OmniControl Gauge/IO

**Motion:**
- Nor-Cal motorized magnetic arms; MDC transfer arm
- UHV Design PowerProbe price and LPP40; MDC linear stepper; MDC pneumatic shutter
- Accu-Glass part numbers

**Valves and chiller:**
- idealvac Super-Seal solenoid; idealvac KF16 vent
- PolyScience DuraChill; ThermoFlex 900

**Chamber parts:**
- 10 in. CF 6-way cross (idealvac, MDC, general price)
- 10 in. nipple wall; 10 in. full nipple (Nor-Cal, idealvac, MDC)

**E-beam sources and supplies:**
- Telemark crucible indexer price
- Telemark 244/246/264/265 sources; ST-6 and TT-6
- Ferrotec EV M-6 and CV-6SLX; Thermionics HCL and SVA-6; BeamTec EBL6; Lesker KL6

**Federal purchase records:**
- usaspending.gov API queries for Telemark, Ferrotec, Thermionics, Lesker, "UHV Design" and "PowerProbe"
