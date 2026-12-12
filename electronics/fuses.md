# Fuse and breaker schedule, and 24 V power budgets

Agent-proposed (2026-12-12). Every load current below says where it came from: a maker document (named), or
"estimate" when the part is not chosen or its sheet was not read. `build_harnesses.py` re-checks the fuse table
against [`connections.csv`](connections.csv): for each device it walks every conductor on the load side (through
terminal blocks, comb jumpers and contactor poles) and finds the smallest one.

## Basis and what is not verified

- **Ampacity table: NFPA 79, Table 12.5.1, 60 °C column (copper, machine wiring).** The edition could not be confirmed
  and the table could not be read: nfpa.org was in maintenance on 2026-12-12 and the free viewer needs a sign-in (not
  attempted). The values below are as recalled for the current edition (NFPA 79-2024, also not confirmed) and are
  **not verified**. The 20 to 30 AWG values match the supply-lead protection table in Banner's XS/SC26 manual
  (174868 p. 27), which is a maker requirement, not NFPA 79. UL 508A Table 28.1 was not read either.
- **Rules checked for each device:** rating ≤ ampacity of the smallest conductor it protects, and rating ≥ 125 % of
  the continuous load. Both must hold for "pass".
- **Not covered by the table:** the 0 V return conductors (each is the same size as or larger than its supply
  lead, except the 0 V bus jumpers, which are DN-24J2Y comb jumpers), the conductors between a supply's output
  terminals and its first fuse (sized for the supply's overload range instead, see below), and the heater circuit
  from G84 (current limited by the supply at 10 A, run in 12 AWG to the feedthrough and 16 AWG OFE copper, doubled,
  in vacuum, where the table does not apply).

<!-- ampacity-table -->
| AWG | ampacity A (NFPA 79 Table 12.5.1, 60 °C, as recalled, not verified) |
|---|---|
| 30 | 0.5 |
| 28 | 0.8 |
| 26 | 1 |
| 24 | 2 |
| 22 | 3 |
| 20 | 5 |
| 18 | 7 |
| 16 | 10 |
| 14 | 15 |
| 12 | 20 |
| 10 | 30 |
<!-- /ampacity-table -->

## Fuse and breaker schedule

`load_terminals` are the device's load-side terminals as named in `connections.csv`. "min AWG" is what the
netlist walk found.

<!-- fuse-table -->
| device | BOM | protects | type and curve | rating_A | load_terminals | continuous_load_A | load source | min AWG | ampacity_A | result |
|---|---|---|---|---|---|---|---|---|---|---|
| QF0 | E819 (retired, replace) | P1 main: PS1, PS2, PS3 inputs | 2-pole breaker, C curve | 10 | QF0:2,QF0:4 | 5.8 | nameplate input at 115 VAC: SDR-240 2.6 A + SDR-120 1.4 A + DRC-100B 1.8 A (Mean Well specs) | 16 | 10 | pass |
| F1 | E825 (retired, replace) | PS1 SDR-240 input | 1-pole, C curve | 4 | F1:2 | 2.6 | SDR-240 input current at 115 VAC (spec) | 16 | 10 | pass |
| F2 | E825 (retired, replace) | PS2 SDR-120 input | 1-pole, C curve | 4 | F2:2 | 1.4 | SDR-120 input current at 115 VAC (spec) | 16 | 10 | pass |
| F3 | E825 (retired, replace) | PS3 DRC-100B input | 1-pole, C curve | 4 | F3:2 | 1.8 | DRC-100B input current at 115 VAC (spec) | 16 | 10 | pass |
| F4 | E825 (retired, replace) | UPS bus 27.6 V: safety base, both XS16si, base outputs, FU5 branch | 1-pole, C curve, DC use | 4 | F4:2 | 1.94 | UPS budget below, worst case | 18 | 7 | pass |
| F5 | E825 (retired, replace) | PLC output modules DO, DO2 (V+) | 1-pole, C curve, DC use | 4 | F5:2 | 0.96 | control budget below | 18 | 7 | pass |
| F6 | E825 (retired, replace) | control 24 V: CPU, modules, switch, PS4 (5 V), switch feeds | 1-pole, C curve, DC use | 4 | F6:2 | 2.3 | control budget below | 20 | 5 | pass |
| FU4 | EL (fuse terminal + 3 A fuse) | PS2 output: XS2so, K1-K4 and KM1-KM2 coils, FLAM+ pilots | 5x20 mm time-lag fuse in DN-F10L24 | 3 | FU4:out | 1.93 | safety-output budget below | 18 | 7 | pass |
| FU5 | EL (fuse terminal + 1 A fuse) | UPS sensor branch: GD-6 x3, OX-6, PSD25 x3, SI-RF x2, valve position loop | 5x20 mm time-lag fuse in DN-F10L24 | 1 | FU5:out | 0.56 | UPS budget below | 22 | 3 | pass |
| FB1 | SF38 + SF39 | battery lead to DRC-100B | ATO blade fuse in line | 10 | FB1:OUT | 1.94 | battery discharge = UPS bus worst case | 16 | 10 | pass |
| QF1 | G80c | furnace G1 circuit through K1, K2 | FAZ-C20-2-NA-L, 2-pole UL 489, C curve | 20 | QF1:2,QF1:4 | 10 | 1.2 kW at 120 V (MTI page); MTI's "20 A" read as the circuit it needs | 12 | 20 | pass |
| QF2 | G80d | G84 input through K3, K4; PS6; TL1, TL2 power | FAZ-C6-2-NA-L, 2-pole UL 489, C curve | 6 | QF2:2,QF2:4 | 1.9 | estimate from output power (see note) | 18 | 7 | pass |
| FU1 | EL (fuse terminal + 2 A fuse) | MFC bus power, 6 Alicat MC | 5x20 mm time-lag fuse in DN-F10L24 | 2 | FU1:out | 1.5 | Alicat 250 mA each (DOC-MANUAL-MPL), x6 | 20 | 5 | pass |
| FU2 | EL (fuse terminal + 1 A fuse) | G43 gauge, G44 dew-point transmitter | 5x20 mm time-lag fuse in DN-F10L24 | 1 | FU2:out | 0.39 | DMT153 20 mA + 220 mA pulses (Vaisala); G43 0.15 A estimate | 24 | 2 | pass |
<!-- /fuse-table -->

Result: **14 of 14 pass** (ampacity values not verified, see above). Notes:

1. **QF2 passes only at the estimated load.** Nameplate inputs add to 5.7 A (Z20-10 2.62 A at 100 VAC, HDR-150
   3 A at 115 VAC, two E5CC about 0.1 A), and 125 % of that is 7.2 A, more than 6 A. The estimate: G84 at 88 W out
   (9.3 V, 9.5 A) is about 0.95 A in, PS6 at 46 W out (budget below, no power-factor correction) about 0.85 A in,
   E5CCs 0.1 A: 1.9 A. Measure at commissioning; if it is above 4.8 A, move PS6 to its own breaker.
2. **F1 to F3 and the supplies' inrush.** Mean Well gives 33 to 35 A cold-start inrush; a 4 A C-curve trips
   magnetically between 20 and 40 A, so a cold start can trip it. The replacements (QF0 and F1-F6 are retired parts)
   should be 6 A or D curve for F1-F3; 6 A still passes (16 AWG, 10 A).
3. **F4 to F6 on DC.** The replacements must carry a DC rating; Eaton's FAZ-NA-L line is rated 48 VDC per pole (cut
   sheet), enough for the 27.6 V UPS bus.
4. **FU4 margin.** 125 % of 1.93 A is 2.41 A against 3 A. The four pilots on the FLAM+ bus are estimates (parts not
   chosen, 0.1 A each); if the chosen pilots draw more than 0.25 A each, use a 4 A fuse (18 AWG still allows 7 A).
5. **Supply leads.** Supply output leads to their first fuse are sized for the supply's overload range, not the
   fuse: PS1 (SDR-240, 10 A) 14 AWG, PS2 (SDR-120, 5 A) 16 AWG, PS6 (HDR-150) 16 AWG, PS3 (DRC-100B, 3.5 A total)
   18 AWG.

## 24 V budgets per supply

### PS3: DRC-100B UPS bus (27.6 V; CH1 load 2.25 A rated, battery charge 1.25 A) via F4 and FU5

| load | tag | draw A | source |
|---|---|---|---|
| XS26-2 base, no load | SF1 | 0.10 | Banner 174868 |
| XS16si (bus powered from the base), 0.09 no load, 0.41 max | SF2 | 0.09 (0.41) | Banner 175120 |
| second XS16si (proposed) | SI2 | 0.09 (0.41) | Banner 175120 |
| V6, V7 pilots on SO2a, SO2b | YV6, YV7 | 0.20 | estimate, 0.1 A each (G76 not chosen) |
| status outputs: DI inputs (7.5 mA), stack red, green, horn (45 mA per segment) | SF1 IO3-IO7 | 0.16 | P1-16ND3 and TL50 specs; horn current estimate |
| safety input circuits (17 inputs) | SF1, SF2 | 0.10 | estimate |
| FU5 branch: GD-6 x3 | SF13 | 0.30 | estimate, 0.1 A each (GD-6 manual not reachable) |
| FU5 branch: OX-6 | SF16 | 0.075 | OX-6 manual (max) |
| FU5 branch: PSD25 x3 | SF17 | 0.075 | AutomationDirect, under 25 mA each |
| FU5 branch: SI-RFDT-HP8 x2 | SF20 | 0.10 | estimate, 0.05 A each (supply current not read) |
| FU5 branch: valve position loop | V1SW, V2SW | 0.005 | estimate |
| **total, typical (worst with both XS16si at 0.41 A)** | | **1.30 (1.94)** | 58 % (86 %) of the 2.25 A CH1 rating |

Hold-up: two PS-1270 batteries (12 V 7 Ah, in series, 24 V); DRC-100B cuts off at 20 V. At 1.94 A the nominal
time is 7 Ah / 1.94 A = 3.6 h; even halved for discharge rate and age it is 1.8 h, against the 30 min in REQ-932.
The tight part is the 2.25 A CH1 rating at the worst case (86 %): keep new loads off the UPS bus.

### PS2: SDR-120-24 safety-output supply (24.0 V, 5 A) via FU4

| load | tag | draw A | source |
|---|---|---|---|
| XS2so module supply | SF3 | 0.075 | Banner 175121 |
| K1-K4 coils (CWBS12, 24 VDC, 5.8 W each) | K1-K4 | 0.97 | WEG 50070878 |
| KM1, KM2 coils (CWBS9, 24 VDC, 5.8 W each) | KM1, KM2 | 0.48 | WEG 50070878 |
| V1, V2 pilots on FLAM+ | YV1, YV2 | 0.20 | estimate, 0.1 A each (G76 not chosen) |
| cabinet source pilots on FLAM+ | YVS1, YVS2 | 0.20 | estimate (SF22 not chosen) |
| **total** | | **1.93** | 39 % of 5 A |

The coils sit here, not on the UPS bus, because WEG's 24 VDC coils take 0.8 to 1.1 Us (19.2 to 26.4 V) and the UPS
bus runs at 27.6 V.

### PS1: SDR-240-24 control supply (24.0 V, 10 A) via F5 and F6

| load | tag | draw A | source |
|---|---|---|---|
| P1-540 CPU with 5 modules (5 W + 1.25 W per module) | CPU | 0.47 | P1-540 spec |
| P1-08ADL-1 isolated analog supply | AI | 0.03 | P1-08ADL-1 spec |
| Ethernet switch | SW | 0.25 | estimate (manual not read) |
| DDR-30G-5 input at full load (5 V 6 A) for the supervisor Pi 5 | PS4 | 1.50 | DDR-30 spec |
| switch feeds and status contacts into DI (7.5 mA each) | G16, G39, PS1, PS3 | 0.05 | P1-16ND3 spec |
| **F6 subtotal** | | **2.30** | |
| V3 and V8/V9 pilots | YV3, YV8V9 | 0.20 | estimate, 0.1 A each |
| G41 pilot solenoid, 4.5 W | G41 | 0.19 | BOM line G41 |
| G42 vent valve | G42 | 0.25 | estimate (Lesker page blocked) |
| G16 gate valve solenoid | G16 | 0.25 | estimate (Lesker page blocked) |
| stack light yellow | SF6 | 0.045 | Banner 142406 |
| request outputs into SF2 inputs | DO ch1-4 | 0.02 | estimate |
| **F5 subtotal** | | **0.96** | |
| **total** | | **3.26** | 33 % of 10 A |

### PS6: HDR-150-24 growth supply (24 V, 5.31 A at 115 VAC) via FU1 and FU2

| load | tag | draw A | source |
|---|---|---|---|
| Alicat MC x6 (RS-485 option, no 4-20 mA) | G24-G28, C12 | 1.50 | DOC-MANUAL-MPL, 250 mA each |
| DMT153 dew-point transmitter (20 mA, 220 mA pulses) | G44 | 0.24 | Vaisala |
| convection gauge controller | G43 | 0.15 | estimate (Lesker page blocked) |
| **total** | | **1.89** | 36 % of 5.31 A |

### PS4: DDR-30G-5 (5 V, 6 A), supervisor only

The Pi 5 takes up to 5 A at 5 V (Raspberry Pi product brief): 83 % of 6 A. The pigtail has no USB-PD negotiation,
so the Pi 5 limits its USB ports unless configured; keep USB devices on the station computers.

## 120 V circuits (REQ-932)

| circuit | loads | draw A | source |
|---|---|---|---|
| FAC-A (20 A) | panel P1 (PS1, PS2, PS3) | 5.8 | Mean Well nameplates |
| FAC-B (20 A, dedicated) | furnace G1 via QF1, K1, K2 | 10 | 1.2 kW (MTI page) |
| FAC-C (20 A) | G84, PS6, TL1, TL2 via QF2 | 1.9 (5.7 nameplate) | note 1 |
| FAC-D (20 A) | plug-in supplies: 7 x 27 W Pi supplies, Thorlabs and Zaber supplies, backlight, hub, station computers (13 cords) | about 5 | estimate; use a listed power strip or a relocatable power tap per the facility's rules |
| FAC-E (20 A, dedicated) | MiR Charge 48V | not verified | MiR guide: the US 5-15P cord charges at 50 %; full rate needs 240 V |
| FAC-F (20 A) | scroll pump G40 | not verified | Agilent page blocked |
