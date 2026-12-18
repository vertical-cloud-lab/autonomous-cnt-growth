# Nameplate research B: notes (accessed 2026-12-11)

Companion to `nameplates_B.csv` (40 rows: 36 BOM/option lines + 4 chiller candidates CH1-CH4).
Basis counts: 28 stated, 4 distributor, 3 derived, 4 estimate, 1 BLOCKED. Every number in the CSV
has its source URL and a short quote; "derived" values show the arithmetic in the cell.

## 1. SF31 Power-Sonic PS-1270 F2 (12 V 7 Ah VRLA; two in series = 24 V, 12 cells)

Source: Power-Sonic datasheet v1.6 (10/29/2025),
https://www.power-sonic.com/wp-content/uploads/datasheets/ps-1270-12701.pdf

Rated capacity (per battery, 20 C): 20 h 7.0 Ah (0.35 A to 10.5 V); 10 h 6.53 Ah (0.65 A to 10.5 V);
5 h 6.05 Ah (1.21 A to 10.2 V); 1 h 4.27 Ah (4.27 A to 9.6 V). Internal resistance about 33 mOhm;
max short-circuit current 196 A. Terminals F2 = 0.250 in. quick-connect. Note: the PDF text layer
prints a stray "6.53Ah" on the 20-hr line; 0.35 A x 20 h = 7.0 Ah confirms 7.0 Ah.

Constant-current discharge, A per battery (same current through the 2-battery string):

| end V/cell (24 V string) | 15 min | 20 min | 30 min | 45 min | 1 h | 1.5 h | 2 h | 3 h | 5 h | 10 h | 20 h |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.67 (20.0 V) | 11.3 | 9.01 | 6.67 | 4.98 | 4.17 | 3.08 | 2.51 | 1.81 | 1.22 | 0.665 | 0.356 |
| 1.70 (20.4 V) | 11.1 | 8.86 | 6.57 | 4.92 | 4.13 | 3.05 | 2.49 | 1.79 | 1.21 | 0.66 | 0.354 |
| 1.75 (21.0 V) | 10.7 | 8.6 | 6.43 | 4.83 | 4.06 | 3.0 | 2.45 | 1.77 | 1.19 | 0.653 | 0.35 |

Constant-power discharge, W per cell (datasheet), and derived W for the 12-cell (2 x PS-1270) string:

| end V/cell | 30 min | 45 min | 1 h | 1.5 h | 2 h | 3 h | 5 h | 8 h | 10 h |
|---|---|---|---|---|---|---|---|---|---|
| 1.67 W/cell | 12.7 | 9.5 | 8.02 | 5.95 | 4.87 | 3.53 | 2.39 | 1.61 | 1.32 |
| 1.67 string W | 152 | 114 | 96 | 71 | 58 | 42 | 29 | 19 | 16 |
| 1.70 W/cell | 12.5 | 9.4 | 7.95 | 5.9 | 4.84 | 3.5 | 2.37 | 1.6 | 1.31 |
| 1.70 string W | 150 | 113 | 95 | 71 | 58 | 42 | 28 | 19 | 16 |
| 1.75 W/cell | 12.3 | 9.3 | 7.84 | 5.82 | 4.77 | 3.46 | 2.35 | 1.58 | 1.29 |
| 1.75 string W | 148 | 112 | 94 | 70 | 57 | 42 | 28 | 19 | 15 |

The datasheet table headers carry no units in the text layer; W/cell is confirmed by the check
4.06 A x 6 cells x about 1.93 V average = 47 W = 6 x 7.84 W.

Temperature (Power-Sonic Technical Manual, p. 9-11 and 18; the power-sonic.com copy is 404, used
https://files.batteryjunction.com/frontend/files/POWERSONIC-TECHNICAL-MANUAL.pdf):
"At 20°C (68°F) rated capacity is 100%"; capacity rises slowly above 20 C and falls below it; still
"better than 30%" of rated capacity at -40 C (20 h rate); the capacity-vs-temperature curve is a figure
only (not digitized). Life "is halved for each 10°C (18°F) above normal room temperature". Datasheet
ranges: discharge -15 to 50 C, charge -20 to 40 C. Charging: float 2.25-2.30 V/cell (13.5-13.8 V per
battery, 27.0-27.6 V per string) at 20 C; cyclic 2.35-2.45 V/cell; initial current under C/5 (1.4 A);
float coefficient -2 mV/cell/C below 20 C (cyclic -6 mV/cell/C). Self-discharge about 3%/month at 20 C.

Derived ride-through for the 24 VDC safety panel (section 6 load tally, to 1.75 V/cell, 20 C, new
batteries): about 17 W normal (all detectors in standby, one stack-light color) gives roughly 9 h;
about 32 W in alarm gives roughly 4 h. Add whatever the safety outputs drive (valves, contactors) and
derate for age and cold.

## 2. R1 / R11 MiR250 + MC250 + UR12e, MiR Charge 48V

MiR250 Specifications (MiR, 2025-04-14; copy at https://cdn.elmark.com.pl/34520):
- Battery Li-ion, "47.7 V nominal, minimum 42 V, maximum 54 V"; "1.63 kWh (34.2 Ah at 47.7 V)";
  11 kg; 3,000 full cycles to 80%.
- Charging 10-90%: 52 min on MiR Charge 48V (22 C ambient); 1 h 10 min on cable charger. Charging
  current from MiR Charge 48V up to 35 A. Robot needs at least 3% to dock; an empty battery can only
  be charged by cable charger.
- Runtime (base robot): 13 h at max payload, 17 h 30 min no payload, 22 h idle standby (100-0%).
  Charge-to-run ratios with max payload: 10 min gives 2 h 40 min; 60 min gives 10 h 20 min.
- Derived: idle 22 h on 1.63 kWh is about 74 W idle draw for the base.
- Operating ambient 5-25 C continuous, 40 C max for 1 h.

MC250 (Enabled Robotics/MiR) system figures (AHP one-pager and ER-FLEX brochure): "Operating time:
4.5 hours (100%-10%)", "Charging time: 40 min. (20%-80%)", up to 20 h/day utilization. Derived: 1.63 kWh
x 0.9 / 4.5 h = about 330 W average total draw, consistent with UR's 350 W average arm figure.
The MC250 sources list UR5e/UR10e/UR16e only; UR12e-1300 is UR's current name for the 12.5 kg,
1300 mm arm (UR's Nov 2026 Gen 7 datasheet).

UR12e-1300 (Gen 7, Nov 2026 datasheet): "Maximum power consumption 615 W"; "Average power
consumption 350 W"; tool flange "12 or 24 Vdc", "2 A (dual pin), 1 A (single pin)"; controller CB7
Core / CB7 Core Compact. An older UR12e techsheet lists power source 100-240 VAC, 47-440 Hz (AC box).
How the arm is powered on the MC250 is not published. UR's DC route for AMRs is the OEM DC control
box: input 19 min / 24-48 typical / 72 max VDC, stand-by under 7 W, external fuse 100 A, inrush up to
400 A, control-unit max heat dissipation 130 W for UR10e/UR16e class.

MiR Charge 48V (MiR operating guide v1.3, 2019; IDEC and Phoenix Mecano pages): input 100-240 VAC,
50-60 Hz; output 48 V, max 40 A. Cords supplied: NEMA L6-15 (230/240 V), NEMA 5-15P (110/120 V,
"only delivers 50% of the max. rated charging power"), CEE 7/7. Circuit breaker 15 A (US) / 16 A (EU).
Keep side air vents clear. No efficiency or standby figure is published; a Konica Minolta AU listing
(via search; page now 404) gave 14 A max input. Derived: about 1.2 kW from a 120 V outlet, about 2.4 kW
at 230-240 V. Expect longer than 52 min for 10-90% on a US 120 V outlet (about 20 A charge current
instead of up to 35 A): plan an L6-15 (208/240 V) receptacle if fast charging matters.

## 3. Chiller candidates for IF-13 (100-500 W at about 20 C, 120 V)

| id | model (part number) | cooling at 20 C | electrical | pump | notes |
|---|---|---|---|---|---|
| CH1 | Thermo Scientific Polar Accel 500 LC, cat. 223322800 (force pump, 115 V/60 Hz) | 500 W | 115 V 60 Hz; amps and plug not stated; 1.2 kW heater | 15 L/min, 4.4 psi max (force/suction 223422800 for more head) | best size match; 2.8 L reservoir; -10 to 80 C; price by quote |
| CH2 | Solid State Cooling ThermoCube 400 air-cooled, P/N configured, e.g. 10-400-1C-1-CP | about 400 W (family 200-500 W at 20 C, 20 C ambient) | 100-240 VAC universal, 7 A at 100 V / 5 A at 240 V max; IEC C14 inlet | 9 choices, 1-3 L/min; diaphragm/gear up to about 50 psi | thermoelectric: no compressor, no vibration, +/-0.05 C; low flow; heat to room up to about 1.1 kW |
| CH3 | Thermo Scientific ThermoFlex 900 (TF900) 115 V/60 Hz with P1 or P2 (Fisher 13-875-654) | 900 W | 115 V/60 Hz available; amps not in spec sheet | P1 2.1 gpm at 60 psig; P2 4.0 gpm at 60 psig | about 2x oversized; good if the cell needs high pressure |
| CH4 | PolyScience LS51MX1A110C (LS5, 1/2 HP) | 1290 W | 120 V/60 Hz/1 ph/12 A | centrifugal 13.2 L/min, 14.5 psi | oversized; 12 A wants its own circuit; R404A |

Heat rejected to the room is the process load plus the chiller's electrical input. For a 500 W
cell load expect roughly 0.9-1.1 kW into the lab from a compressor unit (CH1) and up to about
1.1 kW from the thermoelectric unit (CH2, COP below 1); these are estimates because none of the
makers publish input power at part load. No public list prices were found for any of the four
(all quote-only). Not used: Julabo FL601 (0.6 kW at 20 C, 23 L/min, 14.5 psi, 115/60/10 A on a
dealer datasheet) is listed as discontinued on JULABO USA's site.

## 4. BLOCKED or not reachable (for the lab-browser retry)

- https://www.kele.com/product/sku?kid=OX6 (403, Cloudflare). Used Macurco's OX-6 manual instead.
- https://www.tainstruments.com/wp-content/uploads/DMA850-site-prep.pdf (403 Akamai "Access Denied"
  to curl; WebFetch timed out). M91 numbers come from the search-engine snippet of this PDF: retry
  to confirm GCA V3 0.9 kVA and the DMA 850 base rating.
- https://www.fishersci.com/shop/products/polar-series-accel-500-lc-cooling-heating-recirculating-chillers/13874665
  (403). Used thermofisher.com catalog page instead.
- Thorlabs item pages (https://www.thorlabs.com/item/KPS201, /item/KDC101, /item/PAS005 and the
  thorproduct.cfm links in the BOM) are a JavaScript app with no static content (not a 403). Manuals
  were found through the site's own public GraphQL asset list; KPS201 and PAS005 have no manual
  there, so the KPS201 mains rating (100-240 V, 1 A max, 47-63 Hz) is from a search snippet of an
  archived Thorlabs catalog page that now redirects to the app. A real browser could read the
  KPS201 and PAS005 spec tabs.
- https://www.intelrealsense.com/depth-camera-d405/ (DNS no longer resolves; RealSense is now at
  realsenseai.com, used that).
- https://www.konicaminolta.com.au/products/robotics/mir-charge-48v (404; the "14 A max" input
  figure is from the search index only).
- https://punchout.acklandsgrainger.com/ec/pdf/36CF89_1.pdf (DNS fails from the runner; not needed).
- https://www.power-sonic.com/wp-content/uploads/2018/12/Technical-Manual.pdf (404; used the
  BatteryJunction-hosted copy of the same manual).
- https://www.airgas.com/.../p/AR0GD-6 (BOM link for SF13) loads but says "We are currently unable
  to find the product" (likely delisted).
- Not published at all (needs a vendor document, not a browser): KLA G200X site requirements,
  NETZSCH TMA 512 electrical data, CI Precision MK2 control-unit rating, Wasatch ENG-0157 per-model
  power draw (sales-only), Matheson GSM-12 is published but the 1179F exhaust CFM is only in an
  image-only drawing.

## 5. Surprises and things that change the budget or the BOM

1. UPLED (M10b) is not USB-powered: USB is control only. It "requires an external power supply (not
   included)", 12 V +/-5%, at least 1 A (Thorlabs DS12 or equal). Check the BOM has that supply.
2. MiR Charge 48V on a 120 V NEMA 5-15 outlet gives only half the rated charging power.
3. Macurco launched the HD-6 hydrogen detector (UL 2075, 10-year sensor, silicone-poisoning
   resistant) as "an iteration and upgrade" of the GD-6; worth a look for SF13. GD-6 and OX-6 draw only
   23 mA standby / 75 mA alarm at 24 VDC (3 W max each).
4. The Matheson 1179F cabinet itself needs no electrical power (ground stud and sprinkler water
   only). Power enters only with option G (GSM-12, 25 W max, 120/240 V selectable). The 450 scfm in the
   BOM could not be confirmed from public text; a Matheson hydrogen-cabinet drawing (MNUM-0114) says
   175 SCFM for that design, and the 1170 manual gives the code basis (200 fpm average across the
   window, 150 fpm minimum, -0.5 to -1 in. H2O).
5. Labconco XPert Nano 3 ft (3887320) recirculates ULPA-filtered air into the room, so all of its
   about 102 W (78 W blower + 24 W lamp) is room heat; nameplate 3 A at 115 V. Exhaust 200 CFM at
   90 fpm only matters if the optional canopy/remote blower is fitted.
6. Robotiq's 2024 Hand-E manual lists peak current 680 mA (the 2019 manual said 1.1 A).
7. The Thorlabs K-Cube supplies (KPS201) are sized for 2.66 A, but the cubes draw far less:
   KDC101 0.5 A peak, KPC101 0.13-0.25 A, KST201 1 A peak at 15 V.
8. Peak Precision Hydrogen 1200 (SF27 example): 600 W, 110/230 V, 10 A max, up to 2.1 L/day of
   1 uS water; its "Heat output: 1000" has no unit on the datasheet.
9. KLA, NETZSCH and TA do not publish site power figures on their product pages; get the site-prep
   guides before costing the option scenario.

## 6. Derived 24 VDC safety-panel tally (from the CSV rows; excludes loads the safety outputs drive)

| item | normal A | alarm/max A |
|---|---|---|
| SF1 XS26-2 base (no-load) | 0.100 | 0.100 |
| SF2 XS16si (bus) | 0.090 | 0.410 |
| SF3 XS2so (no-load ext. + bus) | 0.095 | 0.095 (+ output loads up to 3 A) |
| SF6 TL50GYRAQ (one color / all + horn) | 0.045 | 0.160 |
| SF13 GD-6 x3 | 0.069 | 0.225 |
| SF16 OX-6 | 0.023 | 0.075 |
| SF17 PSD25 x3 | 0.075 | 0.075 |
| SF20 SI-RFDT-HP8 x2 | 0.100 | 0.100 |
| M05 HL-G103-S-J | 0.100 | 0.100 |
| total | about 0.70 A (17 W) | about 1.34 A (32 W) |
