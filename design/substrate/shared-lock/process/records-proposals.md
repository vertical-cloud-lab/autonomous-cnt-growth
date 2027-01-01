# Proposed changes to the shared records (for the main run to apply)

From this folder's work (issue 119, 2027-01-01). Nothing here is applied: `bom/`, `requirements/`, `decisions/` and
`docs/` are untouched. Ids are suggestions: the SL lines match the ids `../cad/model.py` already uses (SL01 to SL10,
SL20, read 2027-01-01) and the new ones start at SL30 to stay clear of them; check every id against what the main run
adds today. Prices are web prices or the BOM's, not quotes; "estimate" means the agent's. Lead times are unknown
unless a page gave one. Numbers come from `out/transfer.md`, `out/pumps.md` and `safety.md`.

## 1. BOM lines

### 1.1 Set to quantity 0

| Id | Item | Now (USD) | Why |
|---|---|---|---|
| SB34 | HiPace 300 with TC 400 (Ideal Vacuum P103387) | 13,750 | replaced by the HiCube 300 Neo (SL20), proposed (Rob) |
| SB35 | OmniControl 300 | 2,835 | the HiCube carries its own drive and display (its link to the control PC to confirm in the quote) |
| SB36 | Power cable, TC 400 to OmniControl | 366.48 | goes with SB34 |
| SB37 | RS-485 cable, M12 to M12 | 258.94 | goes with SB35; keep one if the HiCube is read over RS-485 |
| SB38 | Mains cord, NEMA 5-15 to IEC C13 | 59.31 | goes with SB35 (the HiCube's own cord to confirm) |
| SB39 | Agilent IDP-7 | 5,836.23 | the HiCube's MVP 030-3 backs the turbo; the lock has its own pump |
| SB45 | PolyScience DuraChill CA03 chiller | 7,585 | proposed (Rob): building water for the gun and the crystal sensor; the HiCube is air cooled |
| G57, G57a | Laird NRC400 chiller and its 2 CPC couplings | 3,252 to 3,264 | nothing in option C uses water (pumps.md (c)); add them to bom_delta.py's removed list for option C |
| G50a, G50e, G50f | The water coil's fittings, hose and clamps | 26 to 76 | G50 and G51 are already removed for option C; these were left behind |
| SB47, SB48 | The sputter module's own load lock and lid | 4,000 to 8,000 | the shared lock replaces them (load_lock_options.py's option B); confirm they are out |

SB34 to SB39 total $23,106 (Rob's figure; matches bom/bom.csv). **Keep:** G40 (Agilent IDP-3) and G39 (its KF40
NC angle valve) move from option C's tube lock to the shared lock (DEC-216 below); SB44's second vent valve, freed by
SB47's removal, becomes the lock's argon vent (as the CAD draws).

### 1.2 Lines the CAD already names: what to put in them

| Id (CAD part) | Item | Vendor | Part number | Link | Qty | Unit low | Unit high | Price basis and date | Lead time |
|---|---|---|---|---|---|---|---|---|---|
| SL20 (sp_turbo, sp_hicube) | Turbo pumping station, Pfeiffer HiCube 300 Neo: HiPace 300 with TC 110, DN 100 CF-F, MVP 030-3 backing pump, air cooled | AJVS (also Ideal Vacuum, Marshall Scientific) | PM Q121 013 00 | https://www.ajvs.com/product_info.php?products_id=41239&category_id=2025 | 1 | 10,562 | 11,995 | Ideal Vacuum $10,562 and Marshall $11,995 (Rob, 2026-12-31; not re-read, both blocked the runner); AJVS $11,250 against a $18,100 list, read 2027-01-01 | unknown |
| SL07 (lock_pump) | Lock pump. **Agent: no new line; G40 (IDP-3) serves the lock.** If Rob keeps his proposal: Pfeiffer MVP 020-3 AC, 20 L/min, 2 hPa (then G40 to 0) | AJVS | PK T01 110 B | https://www.ajvs.com/pfeiffer-vacuum-mvp-020-3-ac-diaphragm-pump-7540 | 0 (or 1) | 3,380 | 3,995 | AJVS $3,995 read 2027-01-01; Marshall $3,380 (Rob; search snippet) | 7 to 10 weeks (Marshall snippet) |
| SL07-alt | Lock pump rated for flammable gas inside, if BYU EHS asks: Vacuubrand MD 4C EX (ATEX, 3.7 m3/h, 3 mbar; then G40 to 0) | Vacuubrand | 20696930 | https://shop.vacuubrand.com/en/chemistry-diaphragm-pump-md-4c-ex-20696930.html | 0 (option) | 9,566 | 10,476 | EUR 9,110 read 2027-01-01 at 1.05 to 1.15 USD/EUR (assumed rate); the page lists a 230 V 50 Hz motor, a US version to confirm | unknown |
| SL05 (softstart_valve) | Roughing valve with soft start: **use G39** (Lesker C41411000, KF40 NC angle valve, already in the BOM) with a 2 mm orifice in a small valve around it, opened first for about 10 s (SL30) | Kurt J. Lesker | C41411000 (G39) | https://www.lesker.com/valves/anglevalves-block-al-pneu/part/c41411000 | 0 new | 0 | 0 | G39 in bom/bom.csv, fetched 2026-12-10 | as G39 |
| SL08 (bypass_valve, bypass_line) | Two-stage bypass: two KF16 NC valves, 24 VDC (as SB44), a 3/4 in. 316L line of about 1.3 m (as drawn) and a 2.75 in. CF to 3/4 in. tube adapter on the far multiport's lower port. **3/4 in., not 3/8 in.:** the thin line stretches the bypass from about 1.9 to about 6 min (pumps.md (b)) | Ideal Vacuum (valves); line and adapter to-source | P107132 (valves) | https://www.idealvac.com/en-us/Ideal-Vacuum-KF-16-Bidirectional-Right-Angle-Intermittent-Duty-ElectroMAG-Electromagnetic-Nickel-Coated-Aluminum-Solenoid-Valve-24-VDC/pp/P107132 | 1 set | 1,096 | 1,346 | valves $472.83 each (SB44's unit price, fetched 2026-12-12); line and adapter $150 to $400, estimate | as SB44; line 1 to 3 weeks (estimate) |
| SL10 (viewport_ny) | Front viewport on the lock | as the CAD | | | 1 | | | the CAD's line; a camera is added as SL37 | |

### 1.3 New lines

| Id | Item | Vendor | Part number | Link | Qty | Unit low | Unit high | Price basis and date | Lead time |
|---|---|---|---|---|---|---|---|---|---|
| SL30 | Orifice inserts in KF16 centering rings: about 1.8 mm and 5.7 mm (bypass stages), 2 mm (soft start); drilled in house, set on the bench | to-source (Lesker or MDC centering rings) | | | 3 | 30 | 100 | estimate | 1 to 3 weeks (estimate) |
| SL31 | Vent diffuser, sintered stainless, KF16 | to-source | | | 1 | 100 | 300 | estimate | 1 to 3 weeks (estimate) |
| SL32 | Argon flow controller for the lock's fill and flush, 0 to 10 slpm, with a flow-switch output for the flush timer | Alicat (as the growth panel's) | to-source | | 1 | 1,800 | 2,800 | estimate | 2 to 4 weeks (estimate) |
| SL33 | Check valve to the lab exhaust, about 1/3 psi cracking, with a 1/4 in. line | Swagelok | SS-4C-1/3 (to confirm) | | 1 | 100 | 300 | estimate (valve and line) | 1 to 2 weeks (estimate) |
| SL34 | Atmosphere pressure switch on the lock (about 20 mbar below room pressure), for the inner-gate and lid permits | to-source | | | 1 | 100 | 400 | estimate; the 5 mbar and 0.05 mbar permits use SB41's set-point relays | 2 to 4 weeks (estimate) |
| SL35 | Capacitance manometer, 1 Torr full scale, for a sharper rate-of-rise check (optional; the PKR's Pirani gives a coarse one) | to-source (Inficon or MKS) | | | 0 (option) | 1,500 | 2,500 | estimate | 2 to 6 weeks (estimate) |
| SL36 | Shared-lock interlocks: safety relay with the purge and flush timers, contacts on the three gates, lid, valves and pressure switches, I/O | to-source | | | 1 | 1,500 | 3,000 | estimate; replaces load_lock_options.py's $1,000 to $2,000 for the third gate | 2 to 6 weeks (estimate) |
| SL37 | Small camera at the front viewport (SL10), watching each exchange | to-source (as the lab's other cameras) | | | 1 | 200 | 600 | estimate | 1 to 3 weeks (estimate) |
| SL38 | Trace oxygen sensor (ppm range) on the lock's vent line: the argon-curtain test and the fill checks | to-source | | | 1 | 1,500 | 4,000 | estimate | 2 to 8 weeks (estimate) |
| SL39 | Building-water hookup for the gun and the crystal sensor: valves, 50 um strainer, regulator, mixing valve if needed, flow indicator, non-conductive hose, couplings, drip tray, leak sensor | McMaster-Carr | to-source | | 1 lot | 600 | 1,500 | estimate; a water-to-water heat exchanger with a clean loop instead ($1,500 to $3,000, estimate) if the water conducts too well | 1 to 2 weeks (estimate) |
| SL40 | Slotted baffle in the spool at the sputter gate, and a removable catch tray under the lift and rails | shop-made | | | 1 set | 300 | 800 | estimate | 2 to 4 weeks (estimate) |
| SP20 (change) | Argon purifier, inert media, below 100 ppt O2 and H2O, 3 slpm at most, 1/4 in. face seal: one on the lock's fill, one on the tube's argon | Matheson | Nanochem PuriFilter, UEQ 10600376020 | https://store.mathesongas.com/nanochem-purifilter-gas-purifier-with-0-003-micron-filter/ | 2 | 2,480.63 | 2,480.63 | read 2027-01-01; was one trap at $500 to $1,500 (estimate). Cheaper fallback: Restek 20601 oxygen trap, 15 ppb O2, about $195 to $309 (search snippets) | ships within 3 weeks (page) |
| SP06 (keep) | Water flow switch, 24 VDC, in the gun's hardwired chain | Telemark | 271-0831-3 | https://telemark.com/shop/feedthroughs/water/water-flow-switch/ | 1 | 550 | 550 | bom/bom.csv, 2026-12-12; the page (read 2027-01-01) gives an adjustable trip point, 1/4 in. FNPT, 24 VDC, no range: set it to the gun's minimum flow | as now |

### 1.4 What it adds up to (parts)

- **Pumps and cooling:** SB34 to SB39 and SB45 out (-$30,691), SL20 in (+$10,562 to +$11,995), the G57
  group out of option C (-$3,278 to -$3,340): **-$23,469 to -$21,974**, then the water hookup SL39 (+$600 to +$1,500).
- **The lock's process lines** (SL08 as a two-stage bypass, SL30 to SL34, SL36 to SL38, SL40): **+$6,786 to
  +$13,846**; SL35 is optional (+$1,500 to +$2,500).
- **Purifiers** (SP20 as two): +$3,461 to +$4,461 over SP20's estimate.
- **Lock pump:** keeping G40 adds nothing. Rob's MVP 020-3 in G40's place: -$338 to +$386. The MD 4C EX in G40's
  place: +$5,848 to +$6,868.

### 1.5 Outreach drafts to extend (for Sterling; nothing sent)

- `outreach/vendors/kurt-j-lesker-sputter-2026-12-31.md`, question 6: add the TMK3's minimum flow, inlet temperature
  range and pressure limit; whether its water passages are at the cathode's potential; the resistance to ground the
  water path must keep (Lesker's linear TORUS guns ask for 1 megohm); the water quality it accepts; and whether the
  inner gate (the tube side at room pressure, the lock side pumped) seals in that direction.
- A Pfeiffer request for SL20: air-cooled operation at 0.7 hPa l/s of argon (35 % of the TC 110's rating) and at
  1 hPa l/s for two minutes at a time; whether sealing gas is needed above 50 %; mounting below a 10 in. CF cross through
  a spool; the interface to the control PC.

## 2. Requirements

### 2.1 Rewrite REQ-306 (growth)

Now: "Run at 760 Torr by default and at any set point from 10 to 800 Torr within 1 % of reading; pump and backfill
the cell to below 10 ppm O2 within 3 min of a load; pass a rate-of-rise leak check (below 4 mTorr/min at 1 Torr, about
1e-4 mbar L/s in 1.2 L) before every run." That was written for a pumped cell. In option C the tube runs at the
room's pressure, and with the shared lock the pump-and-backfill and the rate-of-rise check move to the lock.

```yaml
- id: REQ-306
  statement: >-
    Run the growth tube at the room's pressure (about 880 mbar in Provo) with argon flowing, and keep it tight: start
    no growth until the exhaust baseline shows water below 10 ppm (REQ-305) and, once a trace sensor is fitted, oxygen
    below 1 ppm; weekly and after any tube, seal or furnace change, pass a pressure-decay check of the closed, cold tube
    at +20 mbar (below the supervisor's 2.5 kPa fault and PS-1's 4.5 kPa), a fall under 1 mbar in 10 min after 10 min
    to settle (about 4e-3 mbar L/s in 2.4 L). After every opening of the shared lock's lid, pump the lock to 4 mbar and
    backfill it with purified argon to 100 mbar three times (or until its vent-line oxygen reads below 20 ppm) before
    the bypass to the sputter chamber opens; before the sputter gate opens, isolate the lock at 0.05 mbar or below for
    15 to 30 s and pass a rise below 5e-3 mbar L/s (about 7e-4 mbar/s in 7.5 L); fill the lock with purified argon to
    the room's pressure before the inner gate opens. If the cold-wall cell (DEC-301, still open) is built, its
    pump-and-backfill and rate-of-rise check stay as written before (760 Torr default, 10 to 800 Torr, below 10 ppm O2
    within 3 min, below 4 mTorr/min at 1 Torr).
  traces_to: [SQ-31, SQ-32, SQ-01, SQ-02, SQ-03, SQ-08]
  enabling: safety
  subsystem: growth
  source: >-
    agent-proposed (issue 119, shared lock, 2027-01-01): design/substrate/shared-lock/process/ (out/transfer.md
    sections 1 and 2, out/pumps.md (b)); the lock's sequence replaces the cell's pump and backfill; the leak limits are
    for the safety task to confirm. A 0.1 K drift moves the decay reading by about 0.3 mbar, so the check runs cold.
  standard: null
  verification: test
  verified_by: POC-304 (as now); the shared lock's commissioning (pump-down curves, rate of rise with a deliberate leak, the tube's decay check)
```

### 2.2 Add

| Id | Subsystem | Enabling | Traces to | Statement | Source | Verification |
|---|---|---|---|---|---|---|
| REQ-207 | substrate | | SQ-08, SQ-02 | Move each coated coupon from the sputter chamber to the tube sled without room air: open the sputter gate only with the lock at or below 0.05 mbar, after the lock's argon dilution and rate-of-rise check (REQ-306); hold the bypass flow into the sputter turbo at or below 1 hPa l/s; fill the lock with argon purified to 1 ppb or less of O2 and H2O at the lock. | agent-proposed (issue 119): out/transfer.md, out/pumps.md | test: commissioning (flows, pressures, the purifier's outlet on SL38) |
| REQ-208 | substrate | | SQ-08, SQ-02 | Record for every coupon, in the run's record: minutes from the end of its coating to the sputter gate opening; the lock's pressure when the bypass and the gate opened; the lock's rate of rise; the argon grade; minutes from the fill to the hydrogen step; and, for option A or a deliberate hold, minutes in room air. | agent-proposed; REQ-204's minutes in air are zero in option B, so REQ-204 points here | test: log check in the first dry run |
| REQ-209 | substrate | | SQ-08, SQ-02 | Return a coated coupon from the shared lock to the sputter position for a second ellipsometer reading at the same spot, after a hold of 0 to 60 min in the lock in vacuum, UHP argon, purified argon or room air, so the effect of the iron's dose before growth can be measured (out/transfer.md section 4). | agent-proposed (issue 119); an open question that needs an experiment | test: five round trips of one coupon with no hold repeat within REQ-205's 0.02 nm |
| REQ-210 | substrate | | SQ-08 | Watch the sputter chamber for carbon from the lock: log the bare Al2O3 reading before each coating, the crystal monitor's mass gain over an idle hour and the chamber's rate of rise daily, the supply's arc count every run, and a particle count from wipes of the lock weekly; clean the lock at the interval these support (weekly to start). | agent-proposed (issue 119): safety.md section 2 | test: the first month of operation |
| REQ-923 | gas | safety | | After every opening of the inner gate, flush the shared lock with at least 3 lock volumes of argon to the lab exhaust, proved by a flow switch and a hardwired timer, before the lid or the lock pump's valve may open. | agent-proposed (issue 119): safety.md section 1.2 | test: interlock function test; helium tracer test at commissioning |
| REQ-924 | operation | safety | | Build the shared lock's interlocks in hardwired logic (safety.md section 1.3): flammable valves open only with the inner gate closed; the inner gate opens only after the tube's purge, with the sputter gate, lid, roughing and bypass valves closed and the lock at room pressure; the sputter gate opens only with the inner gate and lid closed, the lock at or below 0.05 mbar and the gun's supply off; the roughing and bypass valves never open together; the gun's supply runs only with the sputter gate closed and water flowing. | agent-proposed (issue 119) | test: interlock function test with the computer off |
| REQ-925 | gas | safety | | The lock pump sees flammable gas only below a quarter of its lower flammable limit (REQ-923's flush); if BYU EHS asks, the lock pump is rated for flammable gas inside (ATEX category 2G, group IIC). | agent-proposed (issue 119): safety.md section 1.4, out/transfer.md section 6 | analysis; EHS review |
| REQ-933 | facility | facility | | Cool the sputter gun and the crystal sensor with water at or above the gun's minimum flow (about 3.8 L/min assumed, to confirm with Lesker) and the sensor's 150 to 200 cm3/min, at 15 to 25 C and at least 2 C above the room's dew point; keep the resistance from the gun's cathode to ground through the water at or above 1 megohm; trip the DC supply on low flow (SP06). | agent-proposed (issue 119): out/pumps.md (d), README section 4; Inficon datasheet; Lesker's linear TORUS page | test: commissioning (flow, temperature, insulation resistance) |

Also: REQ-204 (minutes in air) gains "in option A; in option B see REQ-208". REQ-203's check can cite transfer.py:
step 5's lock work (14 to 22 min) fits in the growth and tube purge (19 to 26 min). Option C's run time in
cycle-time.md leaves out the tube's argon purge after growth (REQ-905: 5 tube volumes, 2.4 to 6 min); it belongs in
A and B alike (REQ-310's basis).

## 3. Risks (rows for requirements/risks.csv, in its column order)

Safety rows use consequence, probability and level; project rows use severity and likelihood (1 to 5), as the file does.

```csv
id,kind,hazard_class,hazard_or_failure,cause,effect,consequence,probability,level,severity_1to5,likelihood_1to5,controls,residual_consequence,residual_probability,residual_level,verified_by,status,evidence
RISK-215,safety,explosion,"Hydrogen or ethylene from the tube reaches the shared lock, its pump or the room through the lid",the inner gate opens before the tube's purge ends; gas trapped in the gate's cavity; the flush skipped or cut short,"a flammable mixture in the lock pump or its exhaust, or a puff at the open lid beside the robot",moderate injury,B,I,,,"hardwired purge timer; flammable valves closed before the inner gate opens (REQ-905, REQ-924); flow-proved flush timer before the lid or the pump (REQ-923); flush and pump exhaust to the lab exhaust through a check valve; helium tracer test at commissioning",slight injury,A,I,interlock function test; helium tracer test,open,design/substrate/shared-lock/process/safety.md section 1; out/transfer.md section 6
RISK-216,safety,explosion,Flammable gas leaks across the closed inner gate while the lock is pumped during growth (new in option B),"the gate not fully closed, a dirty or damaged seat, or a gate not made to hold room pressure on the tube side against vacuum on the lock side",hydrogen and ethylene through the lock pump into its exhaust,moderate injury,A,I,,,the gate's closed switch in the roughing valve's permit; the lock's rate-of-rise check before every bypass; the gate's rating in that direction confirmed with Lesker; exhaust to the lab exhaust; a yearly seat leak check,slight injury,A,I,commissioning: lock rate of rise with the tube at room pressure in argon,open,design/substrate/shared-lock/process/safety.md sections 1.1 and 1.3
RISK-217,project,technical,"The iron is still partly oxidized at the hydrogen step in option B, so the shared lock gains less than assumed over option A",the chamber's water during a 20 to 39 min wait; the lock's leftover air in the bypass; 1 ppm of oxygen in UHP argon at 0.9 bar; the tube's water and oxygen before hydrogen,the iron's starting state still varies from run to run; a benefit claimed for B that growth does not show,,,,3,3,argon dilution before the bypass (REQ-306); purified argon (REQ-207); shorter waits; every dose logged (REQ-208); the round-trip experiment before any claim (REQ-209),,,,the round-trip experiment (out/transfer.md section 4),open,design/substrate/shared-lock/process/out/transfer.md sections 2 to 4
RISK-218,project,technical,Soot and loose nanotubes from finished forests reach the sputter chamber and land on coupons or the target,"forests and the tube's sooted sled pass through the lock; venting, pumping, bypass and gate flows lift debris; the sputter sled visits the lock twice a run; a buffer or rack would keep forests in the lock with the gate open",particle defects in catalyst films; arcs on the target; a dirtier chamber,,,,3,3,two sleds; forest out before pumping; diffuser and soft venting; orifice-limited bypass; gate at 0.05 mbar; baffle and catch tray (SL40); cleaning interval and monitoring (REQ-210),,,,the first month's monitoring (REQ-210),open,design/substrate/shared-lock/process/safety.md section 2
RISK-219,safety,shock,"Leakage current through the gun's cooling water to grounded building pipes, if the water is at the cathode's 300 to 600 V",conductive building water; short hoses,"current to ground, corrosion at grounded fittings, a shock path at a wet fitting",slight injury,B,I,,,confirm with Lesker whether the water is at cathode potential; Facilities gives the conductivity; non-conductive hose long enough for 1 megohm (out/pumps.md (d)) or a clean loop through a water-to-water heat exchanger; drip tray; insulation test at commissioning (REQ-933),no injury,A,I,commissioning insulation-resistance test,open,design/substrate/shared-lock/process/out/pumps.md (d); safety.md section 1.5
RISK-220,project,technical,The bypass or the gate opening overloads the HiCube's turbo or its foreline,bypass flow above the TC 110's 2 hPa l/s argon rating (air cooled); the gate opened at several mbar; the roughing and bypass valves open together,the turbo slows or trips; the coating waits; rotor wear,,,,2,2,two orifices holding 1 hPa l/s or less; hardwired gate permit at 0.05 mbar; roughing and bypass valves exclusive (REQ-924); the turbo's speed and current logged,,,,commissioning: bypass and gate opening with the turbo's current logged,open,design/substrate/shared-lock/process/out/pumps.md (a) and (b)
RISK-221,safety,other,"Building chilled water condenses on the gun, its 1 kV connector or the chamber, or a hose leaks under the module",supply water colder than the room's dew point (7.8 C at 22 C and 40 %); a failed coupling,water on a high-voltage connector; water on the floor,slight injury,B,I,,,supply at least 2 C above the dew point (mixing valve if needed); insulated lines; drip tray and leak sensor (SL39); SP06 trips the supply on low flow; couplings checked at each target change,no injury,A,I,commissioning,open,design/substrate/shared-lock/process/README.md section 4
RISK-222,project,schedule,"Building chilled water is shut down or drifts out of range, so the gun cannot run",planned Facilities outages; warm supply water in summer,no coating during the outage; the tube idles,,,,2,3,Facilities' shutdown schedule in the planner; supply temperature logged; the water-to-water exchanger option if the supply proves unreliable,,,,Facilities' answers (README section 4),open,design/substrate/shared-lock/process/README.md section 4
```

## 4. Decisions (rows for decisions/decisions.csv, in its column order)

`decided_by` says which are Rob's proposals and which the agent's; none is accepted yet. `approval_quote` stays empty
until Rob or Sterling accepts one.

```csv
id,date,subsystem,decision,options_considered,chosen,why,traces_to,decided_by,approval_quote,evidence,supersedes
DEC-215,2027-01-01,substrate,Turbo pumping for the sputter chamber,"HiPace 300 with TC 400, OmniControl and IDP-7 (SB34 to SB39, $23,106); HiCube 300 Neo with TC 110 and MVP 030-3, air cooled ($10,562 to $11,995)",HiCube 300 Neo (SL20),"41 sccm of argon is 0.69 hPa l/s, 35 % of the TC 110's 2 hPa l/s; foreline about 3.7 hPa against 15; saves about $11,000 to $12,500; air cooling at this load and the mounting to confirm in a Pfeiffer quote",REQ-201;REQ-203,proposed (Rob); agent checked (out/pumps.md (a)),,design/substrate/shared-lock/process/out/pumps.md; https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/119#issuecomment-8273041625,SB34 to SB39 in the sputter module's BOM
DEC-216,2027-01-01,substrate,Pump for the shared lock,"Rob's 10 mbar piston pump ($1,307); MVP 020-3 ($3,380 to $3,995); keep G40, the IDP-3 ($3,609 to $3,718, already in the BOM); Vacuubrand MD 4C EX (ATEX inside, EUR 9,110)",Agent: keep G40 for the lock; the MD 4C EX if BYU EHS asks for a pump rated for flammable gas inside; Rob's MVP 020-3 class also works,"the piston pump cannot reach 4 mbar; the lock pump is on the tube's critical path every run, and the IDP-3 makes step 3 about 4.4 min against 7.2 with an MVP 030-3 (39 against 36 runs a day, B as drawn, fast tube); its newer instructions allow flammable gas below a quarter of the lower limit, which the flush provides; its tip-seal dust stays on the exhaust side if its valve closes before the lock vents",REQ-306;REQ-923;REQ-925,proposed (Rob): a small oil-free pump in place of G40; agent-proposed refinement: keep G40,,design/substrate/shared-lock/process/out/pumps.md (b); out/transfer.md section 5; safety.md section 1.4; https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/119#issuecomment-8273041625,
DEC-217,2027-01-01,substrate,Cooling for the sputter gun and the crystal sensor,"SB45 chiller ($7,585); building chilled water with a hookup ($600 to $1,500); a water-to-water heat exchanger with a clean loop ($1,500 to $3,000)","building chilled water, pending Facilities' answers on temperature, pressure and conductivity","the HiCube is air cooled; the gun needs about 1 gal/min for 200 W to 1 kW; if its water is at cathode potential, the building water's conductivity decides between direct use and a clean loop",REQ-201;REQ-933,proposed (Rob),,design/substrate/shared-lock/process/out/pumps.md (d); README.md section 4; https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/119#issuecomment-8273041625,SB45
DEC-218,2027-01-01,growth,Chiller for option C,keep G57 and its fittings; none,"none: G57, G57a, G50a, G50e and G50f to zero in option C (bom_delta.py's removed list)","the hot-wall tube has no water-cooled cell and nothing in design/growth/options/ draws a water line; bom_delta.py already removes G50 and G51 but left $3,278 to $3,340 counted",REQ-306,proposed (Rob); agent checked (out/pumps.md (c)),,design/substrate/shared-lock/process/out/pumps.md (c); https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/119#issuecomment-8273041625,
DEC-219,2027-01-01,substrate,The shared lock's pumping and venting sequence,"CONCEPT.md's flush, pump to 4 mbar, bypass and gate; the same with a flow-through flush after every inner-gate opening, three argon dilution cycles before the bypass, a two-stage orifice bypass and a 0.05 mbar gate permit after a rate-of-rise check",the latter,"keeps flammable gas out of the pump and the room (tens of ppm after the flush); keeps the lock's air off the waiting coated coupon (about 2e4 L of oxygen undiluted, 1 to 2 L after three cycles); holds the turbo at half its argon rating; the burst at the gate is a fifth of a second of the rating",REQ-207;REQ-306;REQ-923;REQ-924,agent-proposed (issue 119); for Rob and Sterling,,"design/substrate/shared-lock/process/out/transfer.md sections 1, 2 and 6; out/pumps.md (b); safety.md section 1",
DEC-220,2027-01-01,substrate,Argon purity for the lock and the tube,"UHP as delivered (1 ppm O2 and H2O); a cheap oxygen trap (15 ppb O2); point-of-use purifiers below 100 ppt, 3 slpm",two point-of-use purifiers (SP20 changed),"at 0.9 bar the argon's oxygen sets the iron's dose: 5e4 to 7e4 L in a UHP fill, 50 to 70 L purified; the fill runs at 3 slpm, the purifiers' maximum",REQ-207;REQ-204;SQ-08,agent-proposed (issue 119); for Rob and Sterling,,design/substrate/shared-lock/process/out/transfer.md section 2,
DEC-221,2027-01-01,substrate,Where the finished forest cools in the lock,on the tube sled (as option C); lifted off at once on the lift's prongs,"lifted off at once, once the CAD and a bench test check the prongs' heat",the carrier alone cools to 60 C in 2.2 to 5.1 min against 7.4 to 17.2 on the sled; B as drawn goes from 36 to 42 runs a day (fast tube),REQ-203;REQ-705,agent-proposed (issue 119); for Rob and Sterling,,design/substrate/shared-lock/process/out/transfer.md section 5,
DEC-222,2027-01-01,substrate,Buffer slots in the shared lock,none (as drawn); a 2-slot buffer; Rob's 10-sample rack,none in the base; the buffer and the rack stay options,"the buffer would lift the pace to about 48 runs a day and the rack gives hours without the robot, but both keep fresh forests in the lock while the sputter gate is open; decide after REQ-210's monitoring",REQ-203;REQ-210,agent-proposed (issue 119); for Rob and Sterling,,design/substrate/shared-lock/process/out/transfer.md section 5; safety.md section 2,
DEC-223,2027-01-01,substrate,Whether the iron's oxygen and water dose before the hydrogen step matters for growth,settle it by a model; leave it open and measure,open: the round-trip experiment (REQ-209) before any claim that the shared lock changes growth,"'never meets air' is not 'stays metallic': the chamber's water, the argon and the tube still dose the iron; the hydrogen step reduces the oxide and only growth can show whether the particles it leaves differ",REQ-209;SQ-08;SQ-02,agent-proposed (issue 119); Rob decides,,design/substrate/shared-lock/process/out/transfer.md sections 2 to 4,
DEC-224,2027-01-01,substrate,Size of the bypass line from the lock to the sputter chamber,"3/8 in. tube as drawn (7.75 mm bore); 1/2 in. (10.9 mm); 3/4 in. (16.6 mm), each about 0.8 m","3/4 in. tube into the far multiport's lower 2.75 in. CF port, KF16 valves","below about 1 mbar the line, not the orifices, limits the flow: 4 to 0.05 mbar takes about 6 min through 3/8 in., 2.9 through 1/2 in. and 1.7 through 3/4 in. at 0.8 m, 1.9 at the 1.3 m drawn (Knudsen's formula), and the bypass is on the critical path",REQ-207;REQ-203,agent-proposed (issue 119); for the CAD,,design/substrate/shared-lock/process/out/pumps.md (b),the 3/8 in. bypass line of ../cad/model.py's first draft (now drawn 3/4 in.)
```

