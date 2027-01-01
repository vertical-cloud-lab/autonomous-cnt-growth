# Shared load lock: process, pumps, cooling and safety

Issue 119, 2027-01-01. Rob and Sterling agreed on a shared load lock between the sputter chamber and the growth tube
(DEC-214, option B) so that the sputtered iron never meets room air. This folder checks the process that
[`../CONCEPT.md`](../CONCEPT.md) describes: the transfer step by step, the oxygen and water the iron still meets, the
pace against option A, Rob's pump and cooling proposals, and the safety case. **Everything here is agent-proposed**
unless it quotes Rob, Sterling or a maker. Nothing is measured, drawn or quoted; numbers carry a source or are marked
as an estimate or assumption.

| File | What it gives |
|---|---|
| [`common.py`](common.py) | shared numbers (with sources) and small physics helpers: pump-down, bypass, outgassing, dose, cooling |
| [`transfer.py`](transfer.py) → [`out/transfer.md`](out/transfer.md), `.json` | every step and sub-step: lock pressure, minutes, the iron's surroundings; oxygen and water doses for UHP and purified argon; option A and the vacuum link; the round-trip experiment; runs a day; hydrogen and ethylene reaching the lock |
| [`pumps.py`](pumps.py) → [`out/pumps.md`](out/pumps.md), `.json` | HiCube 300 Neo (argon load, rating, foreline, base pressure, cooling, prices); lock pump options, soft start, the bypass (orifices and line size) and the gate-opening pressure; the growth chiller; the gun's and the crystal sensor's water |
| [`safety.md`](safety.md) | flammable gas near the lock pump and the gun, the flush, the interlock matrix, the pumps' ratings in the makers' words; soot and loose tubes; what BYU EHS has to approve |
| [`records-proposals.md`](records-proposals.md) | BOM, requirement, risk and decision rows for the main run to apply |

Run (Python 3, no third-party packages; reads `design/substrate/sputter-module/out/*.json`,
`design/growth/options/cycle-time.json` and `bom/bom.csv`):

    python3 design/substrate/shared-lock/process/transfer.py
    python3 design/substrate/shared-lock/process/pumps.py

## 1. Key numbers

| | Value | Where |
|---|---|---|
| Runs a day, fast tube (slow), B as drawn | 36 (24), against A's 40 (25) | transfer.md section 5 |
| ... with the IDP-3 (G40) as the lock pump instead of a diaphragm pump | 39 (26) | transfer.md section 5 |
| ... with the carrier lifted off the sled to cool | 42 (30) | transfer.md section 5 |
| ... and an argon curtain at the lid (to be measured) | 43 (31) | transfer.md section 5 |
| ... with a 2-slot buffer (one lid opening a run) | 48 (35) | transfer.md section 5 |
| Lock pump-down, room to 4 mbar, 7.5 L | 1.6 min (MVP 030-3) to 2.3 min (MVP 020-3) | pumps.md (b) |
| Step 3 before the gate opens (pump, 3 argon dilution cycles, bypass) | 7.2 to 10.1 min | transfer.md section 1 |
| Bypass, 4 to 0.05 mbar, flow held to 0.7 to 1 hPa l/s | 1.9 to 2.6 min (two orifices, about 1.5 to 1.8 mm, then 4.7 to 5.7 mm, and the 3/4 in. line drawn, 1.3 m) | pumps.md (b) |
| ... through a 3/8 in. line (the CAD's first draft) | about 6 min | pumps.md (b) |
| Sputter gate may open at | 0.05 mbar (burst 0.4 mbar L, a fifth of a second of the turbo's rating) | pumps.md (b) |
| Argon while sputtering | 41 sccm = 0.69 hPa l/s = 35 % of the HiPace 300 TC 110's 2 hPa l/s | pumps.md (a) |
| Foreline while sputtering (MVP 030-3) | about 3.7 hPa, against 15 hPa | pumps.md (a) |
| O2 exposure of the waiting coupon from the bypass | about 2e4 L undiluted; 1 to 2 L after three argon cycles | transfer.md section 2 |
| O2 exposure in the 0.9 bar argon fill | 5e4 to 7e4 L (UHP); 50 to 70 L (purified) | transfer.md section 2 |
| Water exposure while the coupon waits in vacuum (20 to 39 min) | about 90 to 1,700 L | transfer.md section 2 |
| Option A, room air on the way (22 to 27 min) | about 2e11 L of O2 | transfer.md section 3 |
| Flammable gas in the lock after the flush (tube purged; not purged) | under 0.005 %; 0.3 to 0.7 % | transfer.md section 6 |
| HiCube 300 Neo | $10,562 to $11,995 (AJVS $11,250 read today) against $23,106 for SB34 to SB39 | pumps.md (a) |
| Growth chiller G57 and fittings still counted in option C | $3,278 to $3,340 that nothing uses | pumps.md (c) |

## 2. What the numbers say

- **"Never meets air" is not "stays metallic".** At 0.9 bar even 1 ppm of oxygen is 760 L a second by exposure;
  diffusion caps what reaches the film at about half a monolayer a minute in still argon. Vacuum is not clean either:
  the coated coupon waits 20 to 39 min in the sputter chamber, whose water covers the iron with O and OH. And the
  tube's own gas, before hydrogen flows, can bring more oxygen in a few minutes than a 1 nm film holds if it carries
  ppm of water or oxygen. What B removes is the room air (21 % oxygen, 1 % water, hydrocarbons) that oxidizes the film
  through in A.
- **The bypass sends the lock's leftover air past the waiting coupon.** Three short argon dilution cycles (to 100
  mbar and back to 4 mbar) before the bypass bring that from about 2e4 L to 1 or 2 L of oxygen, at 3.9 to 5.5 min on
  the tube's critical path.
- **Whether the dose matters is open and needs an experiment.** The shared lock allows a round trip that A cannot:
  coat, hold in the lock for t minutes in a chosen gas, return, read the ellipsometer again at the same spot, then grow
  paired coupons (transfer.md section 4). Surface science says oxide starts forming on iron above about 20 L of oxygen
  at room temperature (Sakisaka et al. 1984, [doi:10.1103/PhysRevB.30.6849](https://doi.org/10.1103/PhysRevB.30.6849));
  forest density rises with how fully the catalyst is reduced (Carpena-Nunez et al. 2019,
  [doi:10.1021/acsnano.9b01382](https://doi.org/10.1021/acsnano.9b01382)); no study of air-exposed Fe/Al2O3 followed by
  a hydrogen anneal was found.
- **Pace:** as drawn, B makes about 4 fewer runs a day than A at the fast end (one fewer at the slow end), mostly from the
  dilution cycles, which run on the lock pump; with the IDP-3 (G40) as the lock pump the gap is about one run. Lifting
  the carrier off the sled to cool (it cools in 2 to 5 min alone, against 7 to 17 min on the sled) puts B ahead of A;
  a 2-slot buffer goes further but leaves a fresh forest in the lock while the sputter gate is open.
- **Rob's pumps check out,** with four corrections: the HiCube's TC 110 drive allows 2 hPa l/s of argon, so the
  bypass cannot take 15 s (it takes about 1.9 min at half the rating, the level above which the manual asks for sealing
  gas, and only if the bypass line is 3/4 in.: a 3/8 in. line takes about 6 min); the 10 mbar piston pump
  cannot reach 4 mbar; the lock pump sits on the critical path, so the faster IDP-3 (G40) is worth about three runs a
  day; and none of the small pumps is rated for flammable gas except the ATEX Vacuubrand MD 4C EX (EUR 9,110), so the
  argon flush before any pumping carries the safety case.
- **Cooling:** nothing in option C needs water; G57 and its fittings are still in option C's total. The gun's water is
  probably at the cathode's potential, so the building water's conductivity decides whether it can be used directly.

## 3. Changes to CONCEPT.md's sequence (agent-proposed)

1. **A flow-through argon flush to the exhaust** after every inner-gate opening, before the lid opens or the lock pump
   runs (3 lock volumes, 2 to 4 min, during the cool-down), with a flow switch and a hardwired timer. The lock needs an
   outlet near its top with a check valve to the lab exhaust.
2. **Argon dilution cycles in step 3** (three times to 100 mbar with purified argon) before the bypass, so the waiting
   coated coupon does not see the lock's room air.
3. **A two-stage bypass** (two orifices behind two valves) holding the turbo's load to 0.7 to 1 hPa l/s; the sputter gate
   opens at 0.05 mbar, after a 15 to 30 s rate-of-rise check. **The bypass line should be 3/4 in. tube, not the 3/8 in.
   of the CAD's first draft:** the thin line limits the flow below about 1 mbar and stretches the bypass to about 6 min,
   on the critical path (pumps.md (b)). The CAD now draws 3/4 in., 1.3 m long: about 1.9 min.
4. **Purified argon for every fill** (a point-of-use purifier rated below 100 ppt, 3 slpm), and for the tube's argon.
5. **The lift takes the hot carrier off the sled at once** so it cools alone; the flush sets step 2's length.
6. **Try an argon curtain at the open lid** (argon fed at the lock's bottom while the lid is open) and measure the
   oxygen left with a sensor on the vent line; if it leaves 10 % of the air or less, drop one dilution cycle.

## 4. Building chilled water

**What the gun and the crystal sensor need** (pumps.md (d)): about 3.8 L/min for the gun (1 gal/min from an older
TORUS 3 listing, unconfirmed for the TMK3) and 0.15 to 0.20 L/min for the crystal sensor (Inficon: at most 30 C, no
chlorides, flow measured leaving the sensor). Inlet at about 15 to 25 C: Lesker's linear TORUS guns ask for 20 C and
at most 25 psi; an AJA sputter manual gives 15 to 20 C and warns against water above 3 megohm-cm; lab process water
is typically kept at least 14.4 C and above the room's dew point (NIH design guidance). The flow switch SP06 stays in
the gun's hardwired chain.

**What we need to know about the building water** (for BYU Facilities; shortest first):

1. Is there process chilled water in or near the room, and who at BYU connects to it (Facilities, a plumbing permit)?
2. Supply temperature and its range over a year, and the room's dew point (22 C at 40 % humidity is a 7.8 C dew point):
   water below the dew point sweats onto the gun, its 1 kV connector and the chamber. Comfort chilled water at 6 to 7 C
   would need a mixing valve or insulated lines.
3. Supply and return pressures and the difference between them (the gun's circuit and the sensor need about 1 gal/min
   through small passages; Lesker's linear guns allow at most 25 psi at the inlet), and the flow available.
4. Water quality: **conductivity first** (if the gun's water is at the cathode's 300 to 600 V, 2,000 uS/cm water would
   need about 13 m of hose per line for 2 megohm; 20 uS/cm needs 0.13 m), then particles (a 50 um filter), inhibitors
   and glycol (compatibility with the gun's copper, the brass fittings and the stainless sensor; the sensor's maker
   forbids chlorides), pH (Pfeiffer asks 7 to 9 for its water-cooled pumps, snippet).
5. Outages and the shutdown schedule (the gun's supply trips on SP06; a planned outage means no coating).
6. Backflow rules for connecting equipment, and whether a drain and a drip tray with a leak sensor are required.

**Hookup (SL39 in records-proposals.md, agent's estimate):** supply and return ball valves, a 50 um strainer, a pressure regulator if the
supply exceeds 25 psi, a mixing or bypass valve if it is colder than the dew point, a flow meter, SP06 on the gun's
return, a second flow indicator on the sensor's return, non-conductive hose of the length the conductivity needs,
quick couplings, a drip tray and a leak sensor: about $600 to $1,500 (records-proposals.md). If the conductivity is
high, a small water-to-water heat exchanger with a clean loop (about $1,500 to $3,000, estimate) replaces the direct
connection, still without SB45.

## 5. Open questions

**For Rob** (shortest first):

1. Does the iron's state before the hydrogen step matter for your forests? The round trip (transfer.md section 4) can
   measure it; until then it is open.
2. May the coated coupon wait in the sputter chamber through the next growth (20 to 39 min of vacuum water), or should
   it be coated just in time?
3. Accept three argon dilution cycles (about 4 to 5.5 min a run) to keep the lock's air off the waiting coupon, or take
   the dose and the pace?
4. Lift the carrier off the sled to cool? A 2-slot buffer?
5. Purified argon for the lock and the tube (about $2,500 to $5,000 for two purifiers)?
6. The HiCube's mounting under the cross, and a Pfeiffer quote that answers air cooling at 35 % of the argon rating.
7. The lock pump: keep the IDP-3 (G40; about three runs a day more than an MVP 020-3 class pump, and already in the
   BOM), the ATEX MD 4C EX if EHS asks (nearly as fast), or your MVP 020-3 class?
8. The bypass line: 3/4 in. tube (now drawn; about 1.9 against 6 min a transfer for 3/8 in.)?

**For BYU safety (EHS)** (shortest first): section 3 of [`safety.md`](safety.md): argon use; the exhaust tie-in;
nanotube debris from the lock; the powered lid beside the robot; the water hookup; the lock pump's rating; the flush
rule and the interlock matrix; the gun's 1 kV next to the lock; the inner gate as the boundary of a lock pumped during
growth.

## 6. Sources read on 2027-01-01

Pfeiffer HiPace 300 leaflet and manual PT 0200 BEN/I; AJVS listings of the HiCube 300 Neo (PM Q121 013 00) and the MVP
020-3; Pfeiffer MVP 030-3 DC data sheet and manual; Agilent IDP-3 manuals; Vacuubrand MD 4C EX and KNF N 820 G pages;
MKS 225 valve page; Lesker TORUS Mag Keeper page, datasheet and linear TORUS page; Inficon front-load sensor datasheet
and manual; Telemark flow switch page; Airgas AR UHP300; Matheson Nanochem PuriFilter and Entegris GateKeeper data;
NIH process water guidance; an AJA sputter manual. Blocked (values are Rob's of 2026-12-31 or search snippets, marked
"not re-read"): Ideal Vacuum, Marshall Scientific, laboratory-equipment.com, agilent.com, Restek. URLs are in the
scripts next to each value.
