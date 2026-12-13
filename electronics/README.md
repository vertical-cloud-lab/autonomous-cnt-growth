# Electronics: harnesses, netlist, protection and pinouts

Agent-proposed wiring for the whole instrument (2026-12-12): every conductor from the 120 V facility receptacles to
the last thermocouple jack, in one netlist that the harness drawings, the fuse check and the pinout check all read.
Nothing here has been built or measured. Values read from a maker's document say so (see [`pinouts.md`](pinouts.md)
and [`fuses.md`](fuses.md)); everything else is marked "estimate", "not verified" or "agent-proposed".

## What is here

| file | what it is |
|---|---|
| [`connections.csv`](connections.csv) | the netlist and the source of truth: one row per conductor (wire id, harness, signal, both ends with device tag, BOM id and terminal, gauge, NFPA 79 color, length, termination at each end, crimp or solder and why, label text at each end, io-list id) |
| [`devices.csv`](devices.csv) | the 187 device tags used in the netlist, with BOM id, part, location |
| [`harnesses/`](harnesses/) | WireViz 0.4.1 YAML, one per harness H1-H7, generated from `connections.csv` (do not edit by hand) |
| [`out/`](out/) | rendered drawings (SVG full detail, PNG capped at 6000 px) and WireViz BOM TSV per harness |
| [`build_harnesses.py`](build_harnesses.py) | renders the harnesses and runs the checks below; exits 1 on any failure |
| [`fuses.md`](fuses.md) | fuse and breaker schedule with the ampacity table, and the 24 V budget of each supply |
| [`pinouts.md`](pinouts.md) | every connector pin used, with the maker's document it was checked against |
| [`bom-electronics.csv`](bom-electronics.csv) | 66 lines (EL1-EL66), DigiKey and AutomationDirect, $6,184 to $6,680 |
| [`tools-needed.csv`](tools-needed.csv) | hand tools the build needs (not in the BOM) |

## How to rebuild

```bash
pip install wireviz==0.4.1 pillow pyyaml      # plus Graphviz (dot) on the PATH
python electronics/build_harnesses.py          # writes harnesses/*.yml and out/, then runs every check
python electronics/build_harnesses.py --no-render   # checks only
python .claude/skills/bom-and-sourcing/scripts/bom_check.py electronics/bom-electronics.csv
```

To change the wiring, edit `connections.csv` (and `devices.csv` for a new tag), then rerun. The checks:

1. every conductor has a gauge, a color, a termination and a label at both ends;
2. every id in [`control/io-list.csv`](../control/io-list.csv) maps to a conductor or to a row that states why it
   has none;
3. every fuse and breaker is rated at or below the ampacity of the smallest conductor on its load side (found by
   walking the netlist through terminal blocks, jumpers and contactor poles) and at or above 125 % of its continuous
   load;
4. every connector pin used in the netlist has a row in `pinouts.md`.

Last run (2026-12-12): **all checks pass.**

## Conventions

- **Wire ids and labels.** `W-H<harness>-<nnn>`; the label at each end is the wire id plus the device and terminal
  it lands on, for example `W-H2-014 PS2:TB2-4` at one end and `W-H2-014 FU4:in` at the other.
- **Colors: NFPA 79 section 13.2 (identification of conductors), as recalled; edition and text not verified**
  (nfpa.org was in maintenance on 2026-12-12; the current edition is believed to be NFPA 79-2024). Black: ungrounded AC power. Red: AC control. Blue:
  ungrounded DC control (24 V). White with blue stripe: grounded DC (0 V, PELV, bonded to PE once, in P1). White:
  AC neutral. Green or green/yellow: protective earth. Orange: circuits that stay live with the P1 disconnect off
  (the 27.6 V UPS bus and the battery leads). Multicore cables keep their own core colors and rely on the labels.
- **Terminations.** Ferrules on every stranded conductor in a screw or spring clamp (crimped, not soldered:
  solder-tinned ends cold-flow under a screw). Solder only in the DB9 cups of the MFC drops (no crimp D-sub
  contacts were sourced, and a cup needs no special tool). Thermocouple alloy wires go into the jack screws
  stripped, with no copper ferrule. Eaton FAZ breakers take bare stripped ends (Eaton advises against ferrules).
- **Terminal strips.** X0 (AC neutral, P1), X1 (P1 field strip, 143 positions numbered 1-139 with .2 and .3 sub-positions), X2 (P2 growth enclosure), X3
  (new gas-panel junction box). Where more than two conductors share a potential, they land on adjacent positions
  joined by DN-24J2Y comb jumpers (79 bridges), so no clamp holds more than two conductors.

## Harnesses

| harness | drawing | conductor records | made by us | comb jumpers | factory cables | stated reason |
|---|---|---|---|---|---|---|
| H1 AC mains, disconnect, supplies, battery | [svg](out/H1_ac_mains.svg) | 81 | 55 | 7 | 19 | 0 |
| H2 safety chain (E-stops, detectors, safety controller, contactors, stack light) | [svg](out/H2_safety_chain.svg) | 261 | 212 | 47 | 0 | 2 |
| H3 heater power and thermocouples | [svg](out/H3_heater_thermocouples.svg) | 41 | 33 | 0 | 8 | 0 |
| H4 MFC bus (RS-485) and furnace serial | [svg](out/H4_mfc_bus.svg) | 66 | 40 | 16 | 10 | 0 |
| H5 valves, vacuum, gauges, PLC I/O | [svg](out/H5_valves_vacuum.svg) | 104 | 94 | 9 | 1 | 0 |
| H6 instruments, cameras, network | [svg](out/H6_instruments_cameras.svg) | 79 | 24 | 0 | 55 | 0 |
| H7 robot and charger interfaces | [svg](out/H7_robot_charger.svg) | 6 | 0 | 0 | 2 | 4 |
| **total** | | **638** | **458** | **79** | **95** | **6** |

H3 notes where a copper-to-thermocouple junction adds cold-junction error: none in the heater, stage-limit, furnace
and gas thermocouple paths (alloy from the junction to each instrument's own CJC terminals, through type K
feedthrough contacts, mini type K jacks and EXPP-K-20 extension wire); one in the in-situ probe (item 15 below).
H4 uses Alicat's DB9M pins 3 (B), 5 (A), 7 (power) and 8/9 (ground) on one 2-wire RS-485 bus through an FTDI
USB-RS485-WE-1800-BT cable, Belden 3105A cable and a 120 ohm resistor at the far end. H7 is mostly wireless: the
MiR250 talks only over Wi-Fi, so robot stop and robot-clear signals are not wired (items 5 and 6).

Clip (unlisted, 42 s): [DQHplrCvWH8](https://www.youtube.com/watch?v=DQHplrCvWH8), H1 to H6 each whole, then one cable
close up with every wire's id, gauge, color, length, pins and terminations
([`harness_clip.py`](harness_clip.py); still: [`out/harness-clip-frame.png`](out/harness-clip-frame.png)). H7 is
not in it because it has no wires to make: the charger's contacts and the MC250's internal safety I/O are factory
work, the robot's link is Wi-Fi, and its two safety-controller inputs are reserved. The clip was made before
the datasheet check renamed terminals in H2, H5 and H6 (items 29 to 37): its six close-up cables are unchanged,
and its whole views of those three show the old names at 13 to 22 % scale, too small to read; the drawings in
`out/` are current.

io-list: **43 of 43 ids mapped** (38 to conductors, including USB and Ethernet cables; 5 by stated reason: IO-23
analog channel reserved, IO-30 robot stop not wireable, IO-34 laser cover inputs reserved, IO-36 robot_clear replaced
by IO-06, IO-42 merged into IO-41).

## Fuses and breakers

**14 of 14 protective devices pass** (rating at or below the ampacity of the smallest conductor protected, and at
least 125 % of the continuous load), using NFPA 79 Table 12.5.1 (60 °C column) values that could not be checked
against the standard (not verified). Two pass with little margin: QF2 passes at the estimated 1.9 A but would fail
at the 5.7 A nameplate sum, and FU4 has 3 A against 2.41 A (125 % of 1.93 A, with estimated pilot currents). The
24 V budgets: UPS bus 1.30 A typical, 1.94 A worst (86 % of the DRC-100B's 2.25 A); safety-output supply 1.93 A
(39 % of 5 A); control supply 3.26 A (33 % of 10 A); growth supply 1.89 A (36 % of 5.31 A). Details in
[`fuses.md`](fuses.md).

## Pinout verification

607 connector pins are used; all 607 have a row in [`pinouts.md`](pinouts.md). Of its 122 rows: **82 verified**,
**18 partly verified**, **17 not verified** and 5 n/a (our own terminal-strip numbering). The pages that blocked the
runner (lesker.com, edmundoptics.com, the Macurco portal, Dwyer Omega, Thorlabs) were read through the lab Pi
(blocked-site-search skill, no sign-ins), which moved 13 rows to verified and 6 to partly verified and found the
conflicts in items 29 to 37 below. Still not verified: parts not chosen yet, the MTI furnace (plug and DB9 pinout not
published), Agilent's IDP-3 page (403 on both routes), and the FTDI cable and IDEC HW1B contacts (bot checks, not
retried).

## Custom PCB: none

No custom PCB is justified, for three reasons.

1. **Thermocouple accuracy.** Every thermocouple runs in alloy from the junction to the instrument's own
   cold-junction sensor. A board would put copper traces and a second cold junction in that path; the error is the
   temperature difference between that junction and the reference, which the bought route avoids.
2. **Listing.** The safety chain (E-stops, detectors, contactors) must pass an NRTL field evaluation if any part is
   unlisted (design/safety/bom.csv XS1). An unlisted board in that chain would need its own evaluation; listed
   terminal blocks, fuse terminals and cordsets do not.
3. **Bought parts already do the job:** LabJack CB37 (DB37 to screw terminals), DN-T12-A terminal blocks with
   DN-24J2Y comb jumpers (bus distribution), DN-F10L24 fuse terminals (branch fusing), Adafruit 3122 (DB9 to screw
   terminals), Omega SMPW-K-F mini type K jacks and EXPP-K-20 wire (thermocouple joints), Banner M12 cordsets and
   AutomationDirect CD12L cables (sensors), and FTDI wire-end RS-485 cables (MFC bus).

The only board-like job left, splitting the RS-485 bus to six DB9 drops, is done with a terminal strip (X3) and six
solder-cup DB9 plugs, which costs about $10 in parts.

## Design changes the wiring forced

All agent-proposed; none has been made in the other subsystems' files. Each needs an owner's decision.

1. **Safety inputs ran out.** The netlist uses 17 of 18 inputs and all 8 convertible I/O on the XS26-2 (SF1) and
   all 16 terminals of the XS16si (SF2; 4 reserved for the laser cover and a robot-station sensor). Two new inputs
   (KM1/KM2 mirror-contact EDM, V1/V2 position loop) have 1 spare left (SF1 IN9): add a second XS16si (SI2, EL63,
   $464), which leaves 14 spare inputs on SI2 plus SF1 IN9.
2. **UPS voltage too high for the contactor coils.** The DRC-100B bus runs at 27.6 V; WEG's 24 VDC coils accept
   19.2 to 26.4 V (0.8 to 1.1 Us). The coils of K1-K4 and KM1-KM2 are driven from the XS2so (SF3), powered from
   the 24.0 V SDR-120 (SF11, mains only), not from the UPS. The V6/V7 pilots on SF1's own outputs see up to 27.6 V:
   G76 must accept 27.6 V (15 % above 24 V). Banner says the XS2so must be powered before or within 5 s after the
   base; with the base on the UPS, confirm with Banner that a mains loss gives a latched fault that the reset clears.
3. **Mains loss was not sensed.** interlocks.md says the chain latches on mains loss, but no input saw mains. Added:
   SF11's DC-OK relay contact into SF1 IO8 (mains_ok).
4. **PNP switches cannot be chained.** The H2 and C2H4 pressure switches (PSD25, PNP outputs) cannot be wired in
   series: IO-37 takes 2 inputs (SF2 IN10, IN11).
5. **No hard-wired robot stop.** The MiR250 uses Wi-Fi only (one radio at a time) and its guide documents no
   wireless safety link, so IO-30 (robot stop from the chain) is not wired; SF1 SO1 stays spare (laser shutter).
   The MC250's own UR-to-MiR safety wiring belongs to the integrator.
6. **robot_clear and endcap_closed had no device.** IO-36 robot_clear is replaced by the G16 gate-valve closed
   switch (IO-06, dual channel, 2 contacts), with SF2 IO1/IO2 reserved for an optional station presence sensor.
   IO-06 endcap_closed had no device in any BOM. G16's switch contacts are not verified (lesker.com blocked).
7. **PLC outputs ran out.** 10 outputs are needed (4 requests to SF2, V3, V8/V9, G41, G42, G16, stack yellow) and
   the P1-08TD2 has 8: add a second P1-08TD2 and P1-10RTB (EL64, EL65, $50.50). IO-41 and IO-42 share one V8/V9
   pilot (G76 note).
8. **Terminal strips are five times larger than drawn.** X1 needs 143 positions (panel.py draws 28 DN-T12-A, about
   0.15 m of rail; 143 take about 0.75 m), X2 needs 29 (G80e lists 16), X0 needs 5, and X3, a new 35-position
   junction box at the gas panel, is in no BOM: 212 positions against 44, so 170 more DN-T12-A (EL42) and about 1 m
   more DIN rail.
9. **Retired breakers.** E819 (WMZT2C10) and E825 (WMZS1C04, 6 used) redirect to AutomationDirect's retired-products
   pages. QF0: Eaton FAZ-C10-2-NA-L (UL 489, EL41). F1-F6: 1-pole FAZ part numbers were not found at
   AutomationDirect (FAZ-C4-1-NA-L and FAZ-C6-1-NA-L return 404). F1-F3 should be 6 A or D curve: the Mean Well
   supplies' 33 to 35 A cold-start inrush falls inside a 4 A C-curve's 20 to 40 A magnetic band. F4-F6 need a DC
   rating (FAZ-NA-L: 48 VDC per pole).
10. **Fuses added.** FU4 3 A on the SDR-120 output (it feeds 18 AWG); FU5 1 A on the sensor branch (22 AWG
    cordsets carry 3 A, F4 is 4 A); FU1 2 A for the six MFCs; FU2 1 A for G43 and G44. The OX-6 and DMT153 manuals
    ask for a Class 2 supply, which a fused bus is not: if EHS requires it, feed them from a listed Class 2 module
    (not sourced).
11. **QF2 is sized for the running load, not the nameplates.** G84 2.62 A + HDR-150 3 A + two E5CC 0.1 A = 5.7 A
    nameplate; 125 % is 7.2 A against the 6 A breaker (G80d). The estimated running load is 1.9 A. Measure it at
    commissioning. The HDR-150-24 gives 5.31 A at 115 VAC, not the 6.25 A of its 230 VAC rating.
12. **The UPS is tight on current, not on time.** Worst case 1.94 A of the DRC-100B's 2.25 A (86 %); hold-up about
    3.6 h nominal (1.8 h halved) against the 30 min of REQ-932. Keep new loads off the UPS bus.
13. **Alicat MFCs need the RS-485 option.** Default is RS-232, and Alicat's BB8-DB9 box is RS-232 only: order
    G24-G28 and C12 with RS-485 (ids A-F on one bus). Alicat's current manual calls pin 3 B(+) and pin 5 A(-); the
    older 7V manual swaps the signs. The TDK Z+ (G84) uses 4-wire RS-485, so it stays on USB.
14. **IO-21 has no gauge.** The io-list assumes a 4-20 mA tube pressure gauge; none is in any BOM. The G43
    convection gauge's analog output (range not verified) goes to LabJack G81 AIN4 instead.
15. **In-situ probe thermocouple has a copper junction.** M26 (type K) leaves the vacuum through M23b, 28 AWG
    silver-plated copper ribbon, so its cold junction sits in the KF50 tee (up to 180 °C). Uncorrected, the reading is
    low by the tee-to-reference difference, up to about 155 °C. Use the type K feedthrough M32 (qty 0 now) or measure
    the tee temperature and correct for it.
16. **LabJack T7 needs a CB37.** Its screw terminals carry only AIN0-AIN3; AIN4-AIN11 and DAC0 are on the DB37:
    CB37 on G81 and on M04 (EL35, 2 x $58-83). The T7's internal CJC adds about 2 °C error on the heater TC.
17. **USB does not reach the wall panel.** 4 USB devices at the growth bench and 7 at the at-line station are farther
    than USB's 3 to 5 m from the supervisor: station computers PCG and PCA (Pi 5) and a powered USB hub are proposed;
    none is in a BOM yet.
18. **Ethernet ports ran out.** 15 Ethernet links (PC, PLC, PCG, PCA, two LabJacks, access point, 7 camera units,
    uplink) against the 8-port SE3-SW8U: second switch SW2 for the cameras (EL66, $118). The Wi-Fi access point for
    the MiR is in no BOM.
19. **Instrument supplies missing.** UPLED needs a 12 V DS12 supply (paired with a 15 V KPS201 now); DRV225's listed
    controllers are BSC20x and MST602, not KST201 (0.85 A per phase against 750 mA peak); X-LSM150A needs a Zaber
    24-48 V supply and X-USBDC; HL-G1 needs a 24 V supply (PS7) and an RS-485 adapter (U3, EL30). Only U3 is in a
    BOM.
20. **D405 connector.** The D405 has a USB3 Micro-B receptacle (RealSense D400 datasheet Table 3-44); R4a is a
    USB-C cable. Change R4a.
21. **MiR charging rate.** The US 5-15P cord charges at 50 % on 120 V; full rate needs a 240 V L6-15 circuit, which
    REQ-932 does not list.
22. **Dry-circuit contacts.** The Swagelok indicator switches (1/4 A at 115 VAC, no DC rating) and Dwyer ADPS
    standard contacts (no DC rating; gold option 0.1 A at 24 VDC) switch a few mA at 24 V here: order the ADPS gold
    option and confirm the Swagelok switch at low current.
23. **Heater margin and interlock.** HeatWave 102746 needs 9.5 A at 1200 °C from a 10 A Z20-10 (5 % margin). The
    Z+ ILC interlock is off by default: enable it; it is wired through K3 and K4 aux contacts 13-14.
24. **Furnace interface.** The MTI OTF-1200X-S plug type and DB9 pinout are not published and it has no
    over-temperature output: the independent limit is TL2 (E5CC) with SF8, opening K1/K2.
25. **SF8 plug size.** KQIN-18U-12 reads as a standard-size type K plug in Omega's code (MQ means miniature):
    its jack TJ3 must be a standard-size jack (not sourced).
26. **Supply leads upsized.** PS1 output leads 18 to 14 AWG (SDR-240: 10 A rated, about 13 A before its limit acts,
    18 AWG carries 7 A); PS2 and PS6 leads 18 to 16 AWG; battery leads orange and white/blue (were red and black).
27. **13 cords on one facility circuit.** FAC-D (at-line station and camera units) has 13 plug-in supplies (about
    5 A): use a listed power tap or add receptacles.
28. **Detector supply range.** BOM line SF13 says the GD-6 takes 12-48 VDC; Macurco's page and manual say 12-32 VDC. The
    27.6 V UPS bus is inside both.
29. **Gas detector 4-20 mA returns and alarm sense (GD-6).** The netlist wires only 4-20+ (W-H2-070, 081, 092): add
    a 4-20 mA return conductor per detector (the manual does not tie it to power 0 V). gas_ok must be closed with no
    alarm, but the detector's alarm relay defaults to NO (closed on alarm): set it to nC in the Arc menu (GD-xx manual
    p. 23) and test that the contact opens when the detector loses power. Terminal names are now A/B and COM/NO.
30. **G16 gate valve has one close switch, not two (AGV0250PVIF).** The KJLC manual shows one open and one close
    microswitch, each a single contact on pins 1-2 of a 3M 3-pin connector. The dual-channel gate-closed input
    (W-H2-141 to 144, CLOSED-1 and CLOSED-2) cannot get two independent contacts from the valve as delivered: add a
    second close-position switch on the actuator or use a single-channel input the safety controller monitors
    another way, and order the mating 3M connectors. The SAIA contacts are rated 3 A: check them at test-pulse
    currents.
31. **Convection gauge on a flammable foreline (G43, KJL275808).** Its manual says not to use it on combustible gases
    or gas mixtures (the sensor wire runs at 125 °C), and G43 sits on the H2/C2H4 foreline. Proposed for the hazard
    register (RISK-984): a gauge rated for flammable service, or G43 valved off whenever flammable gas flows. Its
    DE-9 pins are now 3 (power), 4 (ground), 5 (analog out) and 8 (analog ground); its output is 0.375 to 5.659 V,
    which the LabJack AIN4 reads directly (item 14's 4-20 mA question is closed). Its case needs a 12 AWG or larger
    ground to the chamber, and 18 AWG cores do not fit standard DE-9 solder cups: use 22 AWG on this run or a DE-9
    screw-terminal adapter.
32. **Vent valve G42 (ASVQF25-24DC).** MKS says to wire the coil in parallel with the pump's power and to ground the
    solenoid by its lug. Here DO ch8 switches it (W-H5-058/059): keep it energized whenever the pump runs, or the
    valve isolates and vents the running pump; add the ground conductor.
33. **Ethernet switch power (SE3-SW8U).** Power goes on V1+/V1- (renamed from PWR+/PWR-); with one supply, jumper
    V1+ to V2+ and V1- to V2-, or the fault relay stays open and the fault LED on; bond the chassis screw.
34. **Backlight leads (73-830, BX2 with the IC controller).** Four flying leads: brown 24 V, blue ground, white
    0-10 V dimming, black gate low. W-H6-024 is one conductor: wire brown and blue from the 66-855's + and -, and
    decide the white and black leads (open behavior is in the IC controller manual, not read).
35. **Piezo voltage and cable (PAS005).** Rated 0 to 75 V, not 150 V: set the KPC101's output limit to 75 V. Its
    cable is 3 m (netlist length now 3.0 m).
36. **Enclosure subpanel ground (SCE-30H2408LP).** Saginaw lists ground studs on the door and body only; W-H1-025's
    "subpanel stud" needs a defined landing (a collar stud with bonding hardware or a stud added to the SCE-30P24).
37. **Smaller items.** PV40PKA terminals are 3 (common) and 2 (NO); its maker warns against using the switch where
    its failure could cause harm, so IO-43 stays status-only. The 6LVV-DPS4 indicator switch leads end in an inline
    clip: cut it off for the butt splices (W-H5-049 to 051) or use the mating clip. The HL-G1's RS-485 - lead
    (W-H6-069) is still unassigned (likely sky blue).

## Not sourced (no BOM line yet)

NEMA 5-20R receptacles XS1, XS2 and 5-20P cords; C15 cord for G84; 1/4 in. rings for the G84 bus bars; M3 forks
for the E5CC terminals; USB-C power pigtail for the supervisor; Samtec IPL1 crimp parts or cable assemblies for
G84 J1 and J3; 100 kohm bias resistors (LabJack TC inputs); butt splices for the Kapton ribbon; standard type K jack
TJ3; Vaisala 223263SP cable; second XS16si's extra DIN space; station computers, USB hub, access point and the
instrument supplies in item 19.

## Sources and limits

Maker documents read on 2026-12-12 are cited row by row in `pinouts.md` and `fuses.md`. NFPA 79 and UL 508A were
not read (nfpa.org in maintenance, no sign-in attempted). Prices were read on 2026-12-12 from DigiKey and
AutomationDirect part pages; AutomationDirect pages that redirect to a sign-in were not read and are priced as
estimates (6 lines). No vendor was contacted and nothing was ordered.
