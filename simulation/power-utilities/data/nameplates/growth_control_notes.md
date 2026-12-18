# Nameplate search A: notes (accessed 2026-12-11)

Companion to `nameplates_A.csv` (31 rows, one per device or part number). Every quote in the CSV was
checked by script against the saved text of its source, except two: the HDR-150 "No load power
consumption<0.3W" line (read from the rendered datasheet image, since the feature list is not extractable
text) and the Raspberry Pi documentation power table (read through WebFetch; curl gets 403).
Basis "stated" means the maker's own datasheet or manual, even when the copy is hosted by a distributor
(this is said in `source_url`). Mean Well efficiencies are measured at 230 VAC; their "AC CURRENT (Typ.)"
is at full load.

## Things that matter for the power and heat budget

1. **Furnace G1 needs its own 20 A circuit.** MTI states "120VAC, 20 A" and "1.2 KW" for the 110 V
   OTF-1200X-S. The heater alone is 10 A at 120 V, so it fits within the 12 A continuous limit of a
   15 A circuit only if nothing else shares the circuit. MTI asks for 20 A (an older MTI manual for the
   same family says "16Amp air breaker required"). MTI does not state the plug. A 20 A rating at
   120 V points to a NEMA 5-20P plug and a 5-20R receptacle; ask MTI before the lab plans the outlet.
   MTI gives no holding power. My estimate is 300-500 W at 1000 C and 200-350 W at 700-800 C (1-D
   conduction through about 60 mm of alumina fiber, plus tube-end losses). Measure it with a clamp
   meter during the first bake-out.
2. **AC total is more than one 20 A circuit.** These figures are nameplate or full-load: furnace 10 A,
   IDP-3 2.41 A FLA (2.0 A running), Z+ 2.76 A at 100 VAC (about 2.3 A at 120 V), HDR-150 3 A,
   SDR-240 2.6 A, DRC-100B 1.8 A, SDR-120 1.4 A, two E5CCs 0.1 A. Together that is about 24 A and
   2.4 kVA. Put the furnace on its own 20 A circuit and everything else (about 14 A at nameplate,
   far less in practice) on a second 20 A circuit.
3. **The HDR-150-24 is derated at 120 V.** At 115 VAC it is rated only 5.31 A / 127.4 W. The 6.25 A /
   150 W rating applies only at 230 VAC. It has no active PFC: 3 A typical at 115 VAC for about 141 W
   real gives a PF of about 0.4 (derived). No-load draw is under 0.3 W. It is Class II, so there is no FG
   terminal.
4. **The 27.6 V DRC-100B (UPS) bus is above the rating of several 24 V devices.** The P1-540 CPU needs
   "24VDC ±2%" (23.5-24.5 V). Alicat MC is now specified "12 – 24 Vdc" (Rev 6, Jul 2025). WEG CWBS DC
   coils run at 0.8-1.1 x Us (at most 26.4 V). The Swagelok pilot solenoid kit allows -15/+10% (at most
   26.4 V). Devices that do accept 27.6 V: DMT153 (11-28 V), KJL 275i (12-28 V), the STRIDE switch
   (12-48 V) and the DDR-30G-5 (9-36 V). On battery the bus falls toward the 20 +/-1 V cut-off (the
   battery-low relay trips below 22 V). That is below the P1-540 window, and below the DMT153's 21 V
   minimum at low temperature or high pressure. Turning the DRC-100B down to 24 V would stop it from
   float-charging a 24 V lead-acid battery properly. A DC-DC stage (or a separate 24 V supply) is
   needed for the PLC, MFCs, coils and valves.
5. **24 VDC load estimate** (all on, from the CSV): P1-540 plus 4 modules 10 W; P1 field I/O about 4 W;
   six Alicat MC 36 W (0.25 A each); six WEG CWBS coils 34.8 W (5.8 W each, no economizer); SE024D3XX
   4.5 W; Vacuum Sentry about 7 W (continuous while the pump runs); AGV gate-valve coil 0.4 W; six pilot
   valves 12.6 W (2.1 W Swagelok type; 27 W if 4.5 W Humphrey type); KJL275808 2 W; DMT153 about 1 W
   (5.3 W pulsed); SE3-SW8U 2.2 W; DDR-30G-5 input for the Pi 5 and SSD about 8 W (35 W at its 30 W
   rating). That comes to **about 123 W (5.1 A) typical and 168 W (7.0 A) worst case**. Only the
   SDR-240-24 (10 A) can carry all of it. The SDR-120-24 (5 A) and the HDR-150-24 at 115 VAC (5.31 A)
   cannot. Split the loads, and keep the PLC CPU on its own supply (AutomationDirect: "Use different
   24VDC supplies for the CPU and inductive loads").
6. **Inrush current.** Cold-start inrush at 115 VAC: HDR-150 35 A, SDR-120 35 A, SDR-240 33 A,
   DRC-100B 30 A. Z+ is under 15 A at 100 VAC and under 30 A at 200 VAC. IDP-3 starts at 3.3 A for
   500 ms. On the DC side, P1-540 inrush is 35 A and DDR-30G-5 is 15 A at 24 V. If one switch or
   contactor energizes all the DIN supplies at once, the combined pulse can trip a B-curve breaker or a
   GFCI. Stagger the switch-on, or check the breaker curve.
7. **Pi 5 USB current limit.** The Pi 5 allows 1.6 A to USB devices only when it detects a 5 A supply;
   otherwise the limit is 600 mA. The DDR-30G-5 (5 V 6 A, no USB-PD) feeding the GPIO 5 V pins does not
   tell the Pi it is a 5 A supply. Set `PSU_MAX_CURRENT=5000` in the EEPROM, or power the LabJacks from
   a powered hub. Two T7s draw 280 mA each typical and up to 500 mA each with VS loads, before counting
   any USB-serial adapters. Raspberry Pi's whitepaper gives a minimum of 4-5 W for the Pi 5. The docs
   give 800 mA typical bare-board. The SSD kit's HAT+ can supply up to 3 A to the SSD, but no SSD power
   figure is published (I estimate 1-3 W).
8. **IDP-3 (G40).** Agilent says run current is "approximately constant from minimum to maximum intake
   pressure", so power at ultimate is about the same as at atmospheric inlet: 2.0 A at 115 V
   (230 VA). FLA is 2.41 A and the motor is rated 0.16 HP (0.12 kW). Watts are not stated in the manual or the
   datasheet (ChemTech copy), and I estimate 150-200 W real. The datasheet conflicts with the manual: it
   says "3 to 6A typical" for all AC versions. Budget 2.41 A and check with a clamp meter. The pump has an IEC-320 inlet, and the
   North America cord is 15 A / 125 VAC (NEMA 5-15P). All of its input ends up as heat in room air.
9. **Contactors G85 and SF10.** The WEG CWBS9-38 DC coil draws 5.8 W both closing and holding, about
   0.24 A at 24 V each. All six together draw about 35 W, and they have no built-in suppressor. That is
   well within the P1-08TD2 rating of 1 A per point. AutomationDirect notes that a DIB diode suppressor
   on CWB DC coils lengthens opening time about 6x. Check that against the interlock response time.
10. **E5CC-QX2ASM-800 (G83).** It draws 5.2 VA max each. Omron's datasheet calls the E5CC-800 a
    "Simple Type" PID controller with a voltage (SSR-drive) output and two relay outputs. If it is meant
    as the independent over-temperature limit, confirm that a latching alarm plus an external latching
    relay meets the hazard analysis. It is not a certified limit controller.
11. **Small items.** The KJL275808 is a **KF40 (NW40KF)** flange gauge, 12-28 VDC 2 W, with a 9-pin
    D-sub and no power supply included; check the KF size in the BOM. The ASVQF25-24DC is MKS's Vacuum
    Sentry 145. MKS gives "7 Watts @ 115 VAC" even on the 24VDC model page, so 7 W at 24 V is an
    estimate. Its solenoid limit is 50-55 C: keep it away from the furnace. The SE024D3XX 4.5 W in
    the BOM is confirmed by Lesker. The AGV0250PVIF uses an SMC SY3140-5MZ coil (0.35-0.4 W), and its two
    position switches are dry contacts.
12. **Room heat.** Nearly all input power ends up in the lab air (the exhaust gas carries little). My
    estimate is about 0.7-1.0 kW steady (2,400-3,400 BTU/h) with the furnace holding, and up to about
    2.3 kW (7,800 BTU/h) during a furnace ramp with every supply fully loaded. Inside the enclosure, the
    DIN supplies add roughly 6-10% of their DC load as loss. The Z+ adds about 45 W at full output, and
    the contactor coils 35 W.

## Blocked or rate-limited URLs (for the lab-browser retry)

| URL | Result | What was used instead |
|---|---|---|
| https://www.agilent.com/store/en_US/Prod-IDP3B01/IDP3B01 | 403 (curl) | Agilent manual copy on idealvac.com |
| https://agilent.com/cs/library/datasheets/public/IDP-3_5991-7601EN_DataSheet_LR.pdf | 403 (curl and WebFetch) | 2023 datasheet copy at docs.chemtechsci.com (no watts in it either), so a retry is low priority |
| https://www.digikey.com/en/products/detail/tdk-lambda-americas-inc/Z20-10-U/3542997 | 403 | TDK datasheet (Farnell copy), Z+ manual (Rapid copy) |
| https://www.digikey.com/en/products/detail/mean-well-usa-inc/HDR-150-24/9764639 | 403 | meanwell.com datasheet |
| https://www.digikey.com/en/products/detail/mean-well-usa-inc/DRC-100B/7702892 | 403 | meanwell.com datasheet |
| https://www.digikey.com/en/products/detail/omron-automation-and-safety/E5CC-QX2ASM-800/7495140 | 403 | E5CC-800 datasheet copy (baa.vn) |
| https://www.digikey.com/en/products/detail/labjack-corporation/T7/10447019 | 403 | support.labjack.com datasheet |
| https://www.ia.omron.com/products/family/3316/specification.html | 403 (Akamai) | as above; retry to confirm 5.2 VA from Omron itself |
| https://www.fa.omron.co.jp/product/item/E5CC-QX2ASM-800/en/pdf/ | 403 | as above |
| https://www.us.lambda.tdk.com/products/programmable-power/z-plus.html | 403 | Farnell / Rapid copies |
| https://www.emea.lambda.tdk.com/de/KB/Zplus-User-Manual-low-voltage-models-10V-to-100V.pdf | 403 (URL guessed from the HV manual name; may not exist) | Rapid copy of the manual |
| https://lv.mouser.com/pdfdocs/Zplus_Low_Voltage_Brochure.pdf | bot-check HTML instead of the PDF | not needed |
| https://www.raspberrypi.com/products/raspberry-pi-5/ | 403 (curl) | product brief PDF on datasheets.raspberrypi.com |
| https://www.raspberrypi.com/documentation/computers/raspberry-pi.html | 403 (curl); WebFetch worked | WebFetch |
| https://th.misumi-ec.com/en/vona2/detail/221300029706 | 429 | SMC's own guide page |
| https://mtixtl.com/products/otf-1200x-s?variant=44631001071864 | 429 (WebFetch) | curl of the store's `.json` worked |
| https://www.trcelectronics.com/products/mean-well-sdr-240-24 (also -120-24, -ddr-30g-5) | 429 (WebFetch); curl 200 but no electrical data | meanwell.com datasheets |

Access notes: lesker.com serves an incomplete TLS chain, so WebFetch and plain curl both fail with
"unable to verify the first certificate". Adding the Sectigo "Public Server Authentication CA OV R36"
intermediate (from the certificate's AIA URL) to the CA bundle fixes it without disabling verification.
automationdirect.com loops on redirects unless curl keeps a cookie jar.
