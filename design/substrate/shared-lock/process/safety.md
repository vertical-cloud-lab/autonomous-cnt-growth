# Safety of the shared load lock

Status (2027-01-01, issue 119): **agent-proposed.** Nothing here is approved. It follows the rules of
[`design/safety/interlocks.md`](../../../safety/interlocks.md): hardwired permits work with the control computer off;
software can drop a permit but never close one; trips latch and need a person's reset; every final element fails safe.
Numbers come from [`out/transfer.md`](out/transfer.md) and [`out/pumps.md`](out/pumps.md) (estimates unless a source is
named). The hazard rows this adds are in [`records-proposals.md`](records-proposals.md) (RISK-215 to RISK-222).

## 1. Hydrogen and ethylene near the lock pump and the gun

### 1.1 Where the flammable gas is, and how it could reach the lock

- **Source:** the growth tube, at the room's pressure, with hydrogen and ethylene flowing during the reduction and the
  growth. It sits inside the growth enclosure (exhausted, with detectors at 25 % of the lower flammable limit, SF13).
  The enclosure's east wall runs between the inner gate and the lock (CONCEPT.md), so the lock, its pump, the sputter
  chamber, the gun and its 1 kV lead are outside it.
- **Path 1, the inner gate opens before the tube is purged.** About 0.8 to 2.2 L of tube gas crosses into the 7.5 L
  lock while the gate is open for the forest (transfer.md section 6). Purged (5 tube volumes, REQ-905), that is
  0.04 to 0.1 % flammable in the lock, a few percent of the lower limit, in argon. Not purged, 5 to 15 %.
- **Path 2, a leak across the closed inner gate while the lock is pumped during growth (new in B).** In option C's
  own lock the inner gate never had the tube's growth gas on one side and vacuum on the other; in B it does, every
  run, during step 5. A seated Viton gate leaks far too little to matter; a gate that did not close fully, or a
  damaged seat, would feed the lock pump directly. Controls: the gate's closed switch in the pump's permit, the
  lock's rate-of-rise check before every bypass (a leaking gate shows as a fast rise), and a check that the inner gate
  (Lesker AGV0400PVIF, GC08) is rated to seal with one atmosphere on the tube side and vacuum on the lock side.
- **Path 3, the flush and pump exhausts.** The lock's argon flush and the lock pump's exhaust both go to the lab
  exhaust through a check valve, never into the room.

### 1.2 The argon flush before any pumping

- **What:** argon flows in at the lock's bottom (the vent tee, through the sintered diffuser) and out near the top
  through a check valve (cracking about 30 mbar) to the lab exhaust. Hydrogen and ethylene are both lighter than
  argon, so argon from below pushes them up and out.
- **How long:** 3 lock volumes (95 % exchanged, well mixed): 2.0 min at 10 slpm or 4.0 min at 5 slpm of UHP argon
  (transfer.md step 2.1). It runs during the forest's cool-down, so in the drawn sequence it costs no time.
- **When:** after every opening of the inner gate, before the lid may open and before the lock pump's valve may open.
  Step 2 (forest out) and step 5 (next coupon in) both follow an inner-gate opening, so both start with a flush.
- **How it is verified (hardwired):** a flow switch on the flush line and a timer in the safety relay. The timer runs
  only while the flow switch is made and the roughing, bypass and sputter-gate valves are closed; it resets whenever
  the inner gate leaves its closed position. Its output, "flush done", is a permit for the lid and the roughing valve.
- **How the setting is proved (commissioning):** run the sequence with helium in place of hydrogen in the tube and
  sniff the flush exhaust and the lock (leak detector in sniffer mode): the helium after the flush sets the margin.
  Then run it with the tube purge deliberately cut short, to show the flush alone brings the lock below a tenth of
  the lower limit.
- **Why a flow-through flush and not pump-and-backfill:** pumping first would send whatever came from the tube
  through the lock pump, which most candidates are not rated for (section 1.4).

### 1.3 Interlock matrix

**H** = hardwired permit (safety relay, works with the computer off). **S** = software permit (supervisor; it can
stop an action but cannot override an H). Blank = no condition. Every action also needs the existing chain:
E-stop, exhaust flow, gas detectors, room oxygen (interlocks.md).

| Action | Flammable valves closed | Tube purge done | Inner gate closed | Sputter gate closed | Lid closed and latched | Lock at room pressure | Lock below 5 mbar | Lock below 0.05 mbar | Flush done | Roughing valve closed | Bypass valves closed | Vent and flush valves closed | Gun supply off | Robot clear of the lid | Arms home, lift parked | Rate-of-rise passed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Open the inner gate | H | H | | H | H | H | | | | H | H | S | | | S | |
| Open the flammable gas valves (tube) | | | H | | | | | | | | | | | | | |
| Open the sputter gate | | | H | | H | | | H | | H | | H | H | | S | S |
| Open the lid | | | H | H | | H | | | H | H | H | | | S | S | |
| Close the lid | | | | | | | | | | | | | | H | | |
| Move the lift (up into the lid zone, or through a sled plane) | | | | | | | | | | | | | | S | S | |
| Open the lock pump's roughing valve | | | H | H | H | | | | H | | H | H | | | | |
| Open the bypass valves | | | H | H | H | | H | | | H | | H | S | | | |
| Open the argon vent, fill or flush valve | | | | H | | | | | | H | H | | | | | |
| Switch on the gun's DC supply | | | | H | | | | | | | S | | | | | |
| Start the lock pump | | | | | | | | | | S | | | | | | |
| Move the tube arm or sputter arm through a gate | | | | | | | | | | | | | | | S | |

Notes on the matrix:

1. **The gun** keeps RISK-208's hardwired chain (cooling water flowing on SP06, chamber in its process range, the
   connector cover on, the gun in its lowered stop) and adds one contact: the sputter gate closed. So the plasma is
   never open to the lock, and the lock is never open to the room while the chamber's gate is open (the lid needs the
   sputter gate closed).
2. **The flammable valves** gain one contact: the inner gate closed. With the existing purge timer (REQ-905) this
   makes the tube and the lock exclusive: flammable gas flows only with the gate shut, and the gate opens only after
   the purge.
3. **Pressure switches, not gauge readings, carry the H permits:** an atmosphere switch on the lock (room pressure
   minus about 20 mbar) and two relay set points on the lock's gauge controller (5 mbar and 0.05 mbar). The gauge
   controller's relays work without the computer (TPG 366, SB41, has them).
4. **The lid** may open only with both gates closed, the lock at room pressure and the flush done; it closes only with
   the robot's safety-rated "clear of the lid" output or a person's hold-to-run enable (RISK-213's rule for the old
   sputter lid). On loss of power or air the lid holds where it is (closed-center valve) and never drops.
5. **The roughing valve and the bypass** are never open together (the diaphragm pump sits at 2 to 3 mbar and would
   feed the chamber through the bypass), and neither opens with a gate or the vent open.
6. **Fail-safe states:** the flammable valves, roughing, bypass and vent valves are normally closed and spring-return;
   the gates hold their position on air loss and close on loss of the open signal (to check against the valves'
   actuators); the gun's supply drops on its interlock input.
7. **Software only:** the rate-of-rise check (the supervisor isolates the lock for 15 to 30 s and compares the rise
   with its limit before it asks to open the sputter gate; a fast rise means a leak, a wet lock, a leaking inner gate
   or something outgassing), the pump-down curve check, arm and lift positions (collisions damage parts, not people).

### 1.4 The pumps and flammable gas, in the makers' words

| Pump | Where | Maker's words | Reading |
|---|---|---|---|
| Pfeiffer HiPace 300 (in the HiCube 300 Neo) | sputter chamber | improper use includes "pumping of corrosive or explosive media" and "operation in potentially explosive areas" (operating instructions PT 0200 BEN/I, section 2.4, read 2027-01-01); no HiCube-specific wording found | not rated; it must never see flammable gas, which the sputter-gate and bypass permits ensure |
| Pfeiffer MVP 030-3 (HiCube's backing pump) | sputter chamber | improper use includes "Pumping of explosive media" and "Pumping vapors from combustible liquids"; "use inert gas for supplying the flushing gas in order to avoid a potential ignition"; install "in a non-explosive, dry environment" (manual V2 2021, read 2027-01-01) | not rated |
| Pfeiffer MVP 020-3 (a lock pump candidate) | lock | same MVP family; its own manual not read | not rated (assumed as the MVP 030-3) |
| Rob's oil-free piston pump | lock | not found (the seller's site blocked the runner) | unknown; it also cannot reach 4 mbar |
| Agilent IDP-3 (G40 today, a lock pump candidate) | lock | older manual: "not intended to pump corrosive, explosive, or particulate-forming gases" and "absolutely forbidden to use it with potentially explosive or inflammable substances"; newer Instructions for Use: flammable gas only "at less than one quarter of the gases' published lower explosive limit (LEL)" (read 2027-01-01) | allowed below a quarter of the lower limit, which the verified flush keeps it under |
| Agilent IDP-7 (SB39, replaced by the HiCube) | was the sputter module's | "air or inert gases ... not intended to pump ... explosive" (manual X3807-90007, search snippet; agilent.com blocked) | not rated |
| **Vacuubrand MD 4C EX** (20696930) | lock, if EHS asks | pumping chamber "II 2G Ex h IIC T3 Gb X"; surroundings "II 2G Ex h IIB T4 Gb X" with inert purge gas, "II 3G Ex h IIB T4 Gc X" without; "The ATEX approval includes the interior of the pump" (read 2027-01-01); EUR 9,110 | **rated inside for hydrogen and ethylene** (group IIC covers both; T3 is a 200 C surface limit, below both gases' ignition temperatures) |
| KNF LABOPORT N 820 G | lock | "(Ex) II 2/-G IIB+H2 T3 internal atmosphere only" (read 2027-01-01) | rated inside, but its 6 mbar ultimate cannot reach 4 mbar |

**What this means for the lock pump.** With the flush verified, the lock pump sees at most tens of ppm of flammable
gas, in argon (transfer.md section 6), well under a quarter of the lower limit. A non-rated diaphragm pump is then
defensible only if EHS accepts the hardwired flush as the control; the IDP-3's newer instructions state exactly that
limit. If EHS wants a pump rated for flammable gas inside, the MD 4C EX is the one found (about $9,600 to $10,500,
a US-voltage motor to confirm), against $3,380 to $3,995 for an MVP 020-3. For pace the agent proposes keeping the
IDP-3 (G40): the lock pump is on the critical path every run (pumps.md (b)).

### 1.5 The gun and its 1 kV lead

- The gun, its HN cable and the DC supply are outside the flammable-gas enclosure, with the lock between them and the
  inner gate. The supply's output needs the sputter gate closed (note 1), and the sputter gate needs the inner gate
  closed and the lock pumped below 0.05 mbar after a flush. At 0.05 mbar even pure hydrogen would be 0.05 mbar of
  fuel with no oxygen: nothing in the sputter chamber can burn.
- **New: the gun's cooling water is probably at the cathode's potential** (Lesker asks for "1 megohm of resistance
  between the cathode and earth ground" on its linear TORUS guns, read 2027-01-01; to confirm for the TMK3). Then the
  building water's conductivity and the hose length set a leakage current to ground: see [`README.md`](README.md)
  section 4 and RISK-219.

### 1.6 Argon

The lock uses about 60 standard litres of argon a run (two 3-volume flushes, two fills, dilution cycles): 2 to 3 m3 a
day at 40 to 50 runs, a quarter to a third of an Airgas UHP300 cylinder (about 336 cu ft, 9.5 m3). All of it leaves through
the exhaust or stays in the lock. The room oxygen monitor (SF16) stays in the chain.

## 2. Soot and loose nanotubes reaching the sputter chamber

### 2.1 The path

- Every finished forest comes into the lock on the tube's carbon-coated quartz sled, is lifted off it and raised to
  the lid. The tube sled is in the lock during every transfer.
- The sputter sled visits the lock twice a run (steps 3 and 5). Its pocket stops under the lift, where forests have
  been lifted, and then goes back into the sputter chamber.
- Gas moves in the lock at every vent, pump-down, bypass and gate opening. Loose tubes on the lock's floor, the lift's
  prongs or the rails can be lifted by those flows or carried on the sputter sled.
- Hydrocarbons: a freshly grown forest carries tars from the ethylene. In the drawn sequence it leaves through the lid
  before the lock is pumped, so most of what it gives off goes to the flush and the room; the walls keep some and
  give it back during the next pump-down and bypass, past the waiting coated coupon.
- What does not happen: the tube's sled never enters the sputter chamber, and no forest does (the two sleds,
  CONCEPT.md).

### 2.2 What stops them

1. **Two sleds** (CONCEPT.md). The sputter sled's pocket never holds a forest.
2. **The forest leaves before the lock is pumped.** The drawn sequence keeps this; the 2-slot buffer (transfer.md) and
   the 10-sample rack break it (a forest in the lock while the sputter gate is open), so they need a covered parking
   slot and a baffle before they are used.
3. **Soft venting and pumping.** Vent through a sintered diffuser, slowly to 10 mbar; the small lock pump moves gas at
   a few cm/s in the lock, and a 2 mm orifice opened first removes the valve's pulse (pumps.md).
4. **A gentle bypass and a low gate-opening pressure.** The bypass's orifices hold the flow to 0.7 to 1 hPa l/s, and
   the sputter gate opens at 0.05 mbar, where the gas rushing through the gate drags on little.
5. **A baffle and a catch tray.** A slotted sheet-metal baffle in the spool between the lock and the sputter gate (the
   sputter sled passes through its slot) and a removable tray under the lift and the rails, lifted out through the lid
   (agent-proposed, to draw).
6. **Rate-of-rise check before the gate opens** (software, every transfer): a lock that outgasses from debris or a
   forest fragment rises fast and the gate stays shut.
7. **Cleaning interval.** Vacuum and wipe the lock's floor, the tray, the prongs and the rails through the lid, weekly to
   start (about 300 runs), then at the interval the monitoring below supports. Wipes are kept for counting.

### 2.3 How we would notice

| Signal | What it sees | Cost | When |
|---|---|---|---|
| Ellipsometer reading of the bare Al2O3 before each coating (REQ-205 reads it at the same spot) and a fixed witness piece read daily | a film or particles arriving on coupons before the iron | none (already measured) | every run, daily witness |
| Crystal monitor: rate at a fixed power, and mass gained with the gun off over an idle hour | carbon or hydrocarbons arriving in the chamber; flakes on the target | none (SB28, SB30) | daily |
| Sputter chamber base pressure and rate of rise with its gate closed | hydrocarbons and water coming with the transfers | none | daily |
| The DC supply's arc count | carbon flakes on the target (arcs) | none (PD500X2 counts arcs; to confirm) | every run |
| A camera on the lock's front viewport | debris on the floor and rails, a forest shedding as it is lifted, the exchange itself | a small camera (SL37, $200 to $600, estimate) | every transfer, stored with the run |
| Particle counts on the lock's wipes | how fast the lock collects debris; sets the cleaning interval | a microscope count or a weighed wipe | weekly |

How much a forest sheds has not been measured. As an illustration only: a 3 mm forest on the 13 mm window at
0.05 g/cm3 is about 25 mg; if 0.01 % of it came off in each transfer, that is about 2.5 ug a run. Spread over the
chamber it is nothing; as a single bundle on a coupon it is a defect. So the signals above watch for arrival, not mass.

## 3. What BYU safety (EHS) has to approve, shortest first

1. **Argon use** in the lock (about 2 to 3 m3 a day to the exhaust) under the existing room oxygen monitor.
2. **The exhaust tie-in** of the lock's flush line and the lock pump's exhaust (check valve, into the process exhaust).
3. **Nanotube debris from the lock**: wiping and vacuuming through the lid, gloves and a mask as the nanomaterial
   policy asks, and the wipes' waste stream.
4. **The powered lid beside the robot** (pinch point): the robot's safety output or a hold-to-run enable, flow
   restrictors, no drop on air loss.
5. **The building water hookup** at the gun (with Facilities): backflow protection, a drip tray and a leak sensor, the
   flow switch SP06 in the gun's chain, and the leakage current through the water if the gun's water is at 1 kV.
6. **The lock pump**: the IDP-3 (G40; its newer instructions allow flammable gas below a quarter of the lower
   limit) or a non-rated diaphragm pump, either behind the verified flush, or the ATEX MD 4C EX.
7. **The flush-before-pump and flush-before-lid rule** and the interlock matrix (section 1.3), with the helium
   commissioning test.
8. **The gun's 1 kV next to the lock**, outside the flammable-gas enclosure, one closed inner gate from the tube.
9. **The inner gate as the boundary** between the flammable-gas tube and a lock that is pumped during growth: its
   pressure rating in that direction, its closed switch, the rate-of-rise check, and the tube's own leak check
   (REQ-306 as rewritten in records-proposals.md).
