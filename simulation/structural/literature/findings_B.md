# Vendor and maker data for the structural FEA and modal analysis (helper B)

Read 2026-12-11. Methods: `plain-fetch` (curl from the runner, or the WebFetch tool where marked),
`pi-browser` (plain headed Chrome on a virtual display driven by xdotool, read from screenshots, traffic
leaving through the lab Pi; exit network Brigham Young University, Utah, US), `not-found`, `search-snippet`
(search summary only, unverified), `derived` (my arithmetic). PDFs and screenshots stayed in /tmp.
Pages and outcomes: [sources_B.md](sources_B.md); values: [vendor_data_B.json](vendor_data_B.json).

## Summary for the model

| Quantity | Value | Confidence |
|---|---|---|
| Closest maker match to 5537T902 | Misumi HFSL6-3030: A = 280 mm², Ix = Iy = 2.68 x 10⁴ mm⁴, 0.76 kg/m | high |
| E of 6xxx T-slot profiles | 70,000 N/mm² (Rexroth); 68,947.6 N/mm² (80/20) | high |
| Yield, 6560 | McMaster page blocked; ASTM B221 6560 minimum Rp0.2 &gt;= 110 MPa (aggregator) | low |
| IDP-3 forcing | 3200 RPM at 60 Hz = 53.3 Hz | high |
| IDP-3 mass, vibration | 9.5 kg; &lt;= 1.5 mm/s at inlet (ISO 10816-1) | high |
| MTI OTF-1200X-S | 35 kg net (not the repo's 18 kg); has cooling fans | medium-high |
| TDK-Lambda Z20-10 | 1.9 kg; temperature-controlled fan | high |
| Lesker AGV0250PVIF | 11.0 lb (5.00 kg) | high |
| Lesker C6-0450 | not published; about 14 to 16 lb (6.4 to 7.1 kg) by scaling | low |
| SCE-16H1208LP | 22 lb shipping weight | medium |
| Alicat MC (100 SCCM to 20 SLPM) | about 1.2 lb (0.5 kg) | high |
| Camera head on the TR6 | lens 432 g + camera 60 g = 492 g, plus clamp (unpublished) | high |
| Post resonance, 4 in. tall, 74 g | 0.5 in. 272 Hz; 1.0 in. 680 Hz; 1.5 in. 622 Hz (Newport) | medium |

## 1. McMaster-Carr rail, gusset and leveling mount

**Product pages blocked.** https://www.mcmaster.com/5537T902/ in the Pi browser: "Access has been restricted
... We detected something unusual in your configuration"; the next load (Chrome autocompleted the home page
to the same URL) gave "403 - Forbidden: Access is denied". Earlier runs saw the same
(design/growth/sources.md, design/safety/worklog.md). I stopped (no retries or stealth). curl returns only
the JavaScript shell; WebFetch returns an empty page. So every product-page row for 5537T902, 5537T536 and
5537T983 is `not-found`: yield strength, temper, weight per length, moment of inertia, section modulus,
deflection data, straightness and twist tolerances, gusset load capacity.

**5537T902, current family page** (`plain-fetch` WebFetch,
https://www.mcmaster.com/products/slotted-framing/t-slotted-framing-component~rail, section "Cut-to-Length
Single Four Slot Rails - Sold per Centimeter"; column mapping read by the tool, medium confidence):
"Order custom lengths of our most common rail, available in 0.25 cm increments." "These rails have a slot on
every side for attaching fittings." Row 5537T902 (Silver Anodized Aluminum): Smooth Rail; Ht. 30 mm; Wd.
30 mm; Hollow; T-slot Wd. 8 mm; T-slot Dp. 9 mm; 5.00 to 599.00 cm. No material, strength or tolerance
footnote. Filters list "6063 Aluminum" and "6560 Aluminum", "T5" and "T6", unmapped. The 6560 filter page
(https://www.mcmaster.com/products/aluminum-bars/material~aluminum-2/material~6560-aluminum) lists the
T-slot diagonal braces (5537T603 to T606 for 30 mm rail) as "Anodized 6560 Aluminum": the line is 6560,
no properties given.

**Archived 2019 McMaster catalog print** ("T-Slotted Framing | McMaster-Carr", printed 2/4/2019, 19 pp.;
a NOAA PSL MOSAiC purchasing file now 404 at NOAA, `plain-fetch` from
http://web.archive.org/web/20241218172724/https://downloads.psl.noaa.gov/Projects/MOSAiC/documents/purchases/T-slots/T-Slotted%20Framing%20_%20McMaster-Carr.pdf):
- p. 1, Single Rails—Aluminum: "Solid rails are stronger than hollow rails." "Hollow rails are lighter and
  more economical than solid rails." 5537T902: 30 mm x 30 mm, Hollow, T-slot 8 mm, silver anodized.
- pp. 1-2, Corner Brackets: "Gusset corner brackets limit sway in structures for more structural stability
  than other brackets." 5537T536: gusset, rail ht. 30 mm, mounting lg. 1 1/8 in., fasteners included.
- pp. 9-10, Leveling Mounting Feet: "Leveling mounting feet swivel 15° to compensate for uneven floors. One
  tapped hole is required for installation." 5537T983: rail ht. 30 mm, 40 mm; Steel; Lg. 2 1/16 in.;
  750 lbs.; M8. (The repo BOM G70g says 7.5° swivel; the part may have changed.)

**5537T983, current family page** (`plain-fetch` WebFetch, https://www.mcmaster.com/t-slotted-framing-feet,
"Leveling Mounts", Antislip; medium confidence on columns): "Leveling mounts swivel to compensate for uneven
floors." "To install, tap a hole in the end of the rail and screw in the stem." "A rubber cushion under the
base grips surfaces so vibrating equipment doesn't slide." Row: rail ht. 30 mm, 40 mm; Lg. 2 1/16 in.
(column group ambiguous: base or overall); M8; stem 1 1/4 in.; 750 lb; zinc-plated steel. Pad durometer,
thickness, diameter, stiffness or damping: `not-found`. The BOM's "25 mm base, natural rubber cushion" could
not be confirmed; the 2 1/16 in. (52 mm) column makes the 25 mm worth a recheck by a person.

**5537T536:** material and screws only from repo BOM G70e (6063-T5; two M6 x 12 button-head screw and
drop-in nut sets), not re-verified. Brackets family page (WebFetch): "Connect T-slotted rails for structural
stability." Load capacity or stiffness: `not-found`.

**6560 alloy** (`plain-fetch`, low confidence, aggregator): Total Materia, ASTM B 221 6560
(https://www.totalmateria.com/en-us/material/3244147, citing B221M:2021), free subset: Cu 0.05 to 0.20 %,
Cr &lt;= 0.05 %, tensile &gt;= 150 MPa, Rp0.2 &gt;= 110 MPa, elongation &gt;= 8 %, generic E 69 to 79 GPa; temper not
shown. Use only as a strength floor.

**Pointer (not published here):** McMaster's STEP of 5537T902 (304.8 mm stock) is in the private,
gitignored cad/vendor-cache/mcmaster-carr/5537T902/; A, Ix, Iy and J can be computed from its section. Do
not commit or publish the file. (Run 4 did this in a child process: see ../out/section_5537T902.json, which
publishes only the numbers.)

## 2. Maker section properties of comparable 30 x 30 mm profiles (`plain-fetch`)

| Maker, part | Slot | A (cm²) | Ix = Iy (cm⁴) | It (cm⁴) | W (cm³) | kg/m | Alloy, E, yield | Source |
|---|---|---|---|---|---|---|---|---|
| **Misumi HFSL6-3030 (light)** | 8 | **2.80** | **2.68** | - | - | **0.76** | "EN AC-51400-T5 Equiv." as printed | Misumi EU catalog pp. 2-571/2-572, https://cz.misumi-ec.com/pdf/fa/2014/P2_0571-0572_F40_EN.pdf |
| Misumi HFS6-3030 | 8 | 3.33 | 2.83 | - | - | 0.90 | same | same table |
| Misumi EFS6-3030 | 8 | 2.96 | 2.85 | - | - | 0.80 | - | same table |
| Misumi GFS6-3030 (high rigidity) | 8 | 3.77 | 3.47 | - | - | 1.02 | "A6061SS-T6 Equiv." | same table |
| Bosch Rexroth 3842990720, 30x30, 4 open slots | 8 | 3.1 | 2.8 | 0.29 | 1.8 (Wt 0.33) | 0.9 | EN AW-6060, E 70,000 N/mm², Rp0.2 195 | https://www.boschrexroth.com/en/us/p/strut-profile-3842990720/ |
| item Profile 6 30x30 light (0.0.419.06) | Line 6 | 3.43 | 2.9 | 0.3 | 1.94 | 0.93 | "Al, anodized"; yield point 195 N/mm² | https://www.item24.com/en-us/profile-6-30x30-light-natural-41906 |
| item Profile 6 30x30 (0.0.451.03) | Line 6 | 4.67 | 4.15 | 0.41 | 2.77 | 1.26 | same | https://www.item24.com/en-us/profile-6-30x30-natural-45103 |
| 80/20 30-3030 | 30 series | 3.144 ("Surface Area") | 2.7221 | - | - | 0.870 (0.0487 lb/in) | 6063-T6; E 68,947.6 N/mm²; yield 172.37 N/mm² | https://8020.net/30-3030.html |
| FramingTech 30 x 30, 4 x 8 mm | 8 | 3.10 ("Surface Area") | 2.75 | - | - | 0.80 | 6063-T6 | https://www.framingtech.com/shop/30x30-6m-30mm-x-30mm-t-slot-profile-4-8mm-tslots-403553 |

- **Closest match:** your computed 281 mm² for 5537T902 matches Misumi's light HFSL6-3030 (280 mm²); Misumi's
  6 series also has the 9 mm slot depth, and its 30 mm drawings show a Ø6.8 mm center hole (McMaster: 7 mm).
  That they are the same profile is my inference. HFSL6 has 95 % of HFS6's inertia for 84 % of its area.
- **Misumi 6 series** (overview, https://hu.misumi-ec.com/files/images/products/docs/aluminiumextrusions.pdf):
  "Aluminum extrusions with 8mm slot width. Available in 30mm, 50mm and 60mm in size. Applicable to M6
  bolts." "Slot Depth 9mm, T Slot Dimension 16.5mm, L Dimension Tolerance ±0.5mm". On the 6063 versions:
  "Cross Sectional Moment of Inertia is equal to that of HFS, EFS and HFSL Series, however proof stress and
  tensile strength slightly decrease." No torsion constant or E in these pages; "EN AC-51400-T5 Equiv." is
  what the EU catalog prints (looks like a mistranslated equivalent; do not use for properties).
- **Rexroth material** (Rexroth "Technical data for strut profiles", MGE 14.0 p. 18-12, Bosch Rexroth AG
  3 842 540 392 (2019-07); third-party copy at
  https://res.cloudinary.com/dqr43pg19/image/upload/v1747832186/s_cp-11086_attachment_1, medium confidence):
  EN AW-Al MgSi / EN AW-6060 (DIN EN 573); Rm = 245 N/mm² minimum; Rp0.2 = 195 N/mm² (both "in direction of
  pressure"); A5 = 10 %, A10 = 8 %; E = 70000 N/mm²; 75 HB; expansion 21.8e-6 1/K (-50 to +20 °C),
  23.4e-6 1/K (+20 to 100 °C). Rexroth's page lists "Mass [m] [kg]" 0.9; per meter (3.1 cm² x 2.7 g/cm³ =
  0.84 kg/m, `derived`). Page values are rounded to two figures.
- **Correction:** Bosch Rexroth 3842992888 is the 20x20, slot 6 profile (A 1.6 cm², I 0.7 cm⁴, It 0.08 cm⁴).
- item Line 6 groove width is not stated on the pages read. item: "a Profile 6 30x30 light weighs around 27
  percent less than a Profile 6 30x30"; "The area moments of inertia against profile deflection and the
  maximum groove load-bearing capacity ... must be given due consideration".
- **Joint or connector stiffness or strength tables: `not-found`.** Only item's permissible groove extraction
  force (500 N light, 1750 N standard) bounds T-nut pull-out. Rexroth's connector chapters are only on very
  large RS-hosted PDFs (403 to the runner and to curl through the Pi; too large for WebFetch).

## 3. Rotating machinery and masses

**Agilent IDP-3, IDP3B01 (115 V 60 Hz)** - `plain-fetch` of Agilent's IDP-3 Dry Scroll Vacuum Pump User
Manual, part 699904350, Edition H.00, July 2023, Ideal Vacuum's copy:
https://www.idealvac.com/files/manuals/Agilent-IDP3-Dry-Scroll-Vacuum-Pump-User-Manual_2023.pdf (Agilent's
own pages: 403 / "Access Denied" to the runner, curl through the Pi and the Pi browser).
- p. 153: "IDP3B01 IDP-3 Dry Scroll vacuum pump, 1 phase motor, 115 V, 60 Hz".
- Table 1, pp. 154-155: operating speed "60 Hz: 3200 RPM, 50 Hz: 2600 RPM" (53.3 Hz and 43.3 Hz, `derived`;
  equal to the orbit rate if direct drive, which the manual does not state); motor 0.16 HP (0.12 kW); 115 VAC
  60 Hz 2.41 FLA; air-cooled; weight pump only 9.5 kg (21 lbs), shipping 10.5 kg (23 lbs); "Vibration level
  at inlet, per ISO 10816-1 ≤1.5 mm/sec"; noise ≤55 dBA (ISO 11201); 60 L/min at 60 Hz.
- If 1.5 mm/s is RMS (ISO 10816 convention), inlet displacement at 53.3 Hz is about 4.5 µm RMS (`derived`).
- Outline drawing item 9: "Mounting Holes; (4) for 1/4" or M6 Hardware".
- p. 166: "Insert a bellows or flexible vacuum hose between the pump and vacuum chamber to provide both
  vibration isolation and strain relief."
- Table 10, p. 179: "IDP3VIBISOKIT Vibration Isolation Kit" (optional accessory; not stated as required).
- p. 151: "There must be a clear space of at least 60 cm (24") on all sides of the equipment. The bench in
  your laboratory must be able to support the entire system and other laboratory equipment." p. 143: "If
  placing the IDP-3 pump inside an enclosure, provide ample room to supply ambient air to both the front and
  rear air intakes of the pump."

**TDK-Lambda Z20-10-U** - `plain-fetch`, TDK-Lambda Z+ Series shortform datasheet ("Z+ Feb13 v4"), Rapid
Online copy https://static.rapidonline.com/pdf/515765_da_en_01.pdf (TDK EMEA copy 403 to runner and Pi
curl): Z20-10 0-20 V, 0-10 A, 200 W; "Weight ... 200W &amp; 400W: Standard body 1.9kg"; 83 x 70 x 350 mm (H x W
x D); "Cooling - Internal temperature controlled fan"; fan speed `not-found`; vibration (non-operating)
IEC 60068-2-64; shock &lt; 20 G, 11 ms.

**AutomationDirect SCE-16H1208LP** - `plain-fetch` (a cookie jar for the silent sign-in redirect; no
account) https://www.automationdirect.com/adc/shopping/catalog/enclosures_-a-_racks/wall-mount_enclosures/sce-16h1208lp
and cut sheet https://cdn.automationdirect.com/static/specs/cutsheet/SCE-16H1208LP_cutsheet.pdf: "Item
Shipping Weight: 22 lb"; 14-gauge carbon steel; 16.00 x 12.00 in., depth 9.07 in.; subpanel separate. Net
weight `not-found`.

**Lesker AGV0250PVIF** - `plain-fetch`
https://www.lesker.com/valves/gate-valves-pneumatic-aluminum/part/agv0250pvif (server omits its intermediate
certificate; I fetched Sectigo's intermediate from the certificate's AIA link and verified the chain):
"Weight Lbs (kg) 11.0 (5.00)"; aluminum body; pneumatic double acting; ISO63-F; 24 VDC solenoid.

**Lesker C6-0450** - `plain-fetch` https://www.lesker.com/flanges/fittings-cf-crosses/part/c6-0450: DN63CF
(4.50 in. OD), 304L, 2-1/2 in. tube, Dim A 4.12 in. (104.648 mm). Weight `not-found`. Comparables: Nor-Cal
4C-250 (4-way, DN63CF, 2-1/2 in. tube, 3.38 in. ports, 304) 9.4 lbs (`plain-fetch`,
https://www.n-c.com/crosses/conflat-cf/4c-250); MDC 5-way, 4.5 in. flange, length 4.12, 13.00 lb
(`search-snippet`; MDC page 404). Scaled per port: about 14 to 16 lb (6.4 to 7.1 kg) (`derived`, low).

**MTI OTF-1200X-S** - `plain-fetch` https://mtixtl.com/products/otf-1200x-s?variant=44631001071864: "Net
Weight 35kg"; shipping 110 lbs; lid closed 350 x 390 x 400 mm (L x W x H), with tube about 750 x 440 x 560
mm; 1.2 kW; "Double-layer steel structure and cooling fans to keep surface temperature &lt;70°C" (fan speed
`not-found`). Contradicts the repo's 18 kg (cad/library/mti/OTF-1200X-S/part.yaml, from the S50-LVT
manual); the page gives one net weight and lists the 1 in. 110 V version as a customized size.

**Alicat MC** - `plain-fetch` DOC-SPECS-MC-MID Rev 6, July 2025
(https://documents.alicat.com/specifications/DOC-SPECS-MC-MID.pdf), Dimensions/Weight: 100 SCCM to 20 SLPM
≈ 1.2 lb (≈ 0.5 kg); 10 to 50 SCCM ≈ 1.1 lb; mounting 2 x 8-32 UNC, 0.350 in. deep.

**Labconco 3887320 (3 ft XPert Nano)** - `plain-fetch` https://www.labconco.com/product/3-xpert-nano-enclosure
and the XPert Nano Enclosures manual (Part #3881800, Rev. J, © 2018,
https://www.labconco.com/download/xpert-nano-enclosures-manual/7JIW2emUGIoKHD5jLMRCu): "Vibration-Isolated
Motorized Impeller has vibration isolation supports, which eliminates transfer of vibration to the work
surface. The impeller wheel is also dynamically balanced." rpm `not-found`. "Each enclosure model weighs
between 173 to 443 lbs."; "All models use less than 5 amps"; 3 ft: 200 cfm at 90 fpm. Chapter 2: "Avoid
tubular stands or mobile benches that have the potential of moving when touched." "The bench with the
balance enclosure should not contain any vibration-producing equipment, such as shakers or pumps." In the
repo it stands on its own base (SF35), not the T-slot bench.

## 4. Thorlabs post stack and camera (`pi-browser` unless noted)

| Part | Title | Package weight | Construction | Source |
|---|---|---|---|---|
| TR6 | "Ø1/2" Optical Post, SS, 8-32 Setscrew, 1/4"-20 Tap, L = 6"" | 0.33 lbs (150 g) | "virtually non-magnetic 303 stainless steel (SS) posts are precision ground to Ø1/2"" | https://www.thorlabs.com/item/TR6; https://www.thorlabs.com/optical-posts-half-inch-and-12-mm |
| PH6 | "Ø1/2" Post Holder, Spring-Loaded Hex-Locking Thumbscrew, L = 6"" | 0.35 lbs (159 g) | "Black Anodized Aluminum" | https://www.thorlabs.com/item/PH6; https://www.thorlabs.com/half-inch-post-holders |
| BA2 | "Mounting Base, 2" x 3" x 3/8"" | 0.18 lbs (82 g) | anodized aluminum | https://www.thorlabs.com/item/BA2; https://www.thorlabs.com/slotted-bases |

- Package weights match the parts: solid 303 SS Ø12.7 x 152.4 mm post about 154 g; PH6 aluminum body about
  151 g (`derived`). Dimensions in the repo (Thorlabs drawings): PH6 Ø25.0 x 152.4 mm, bore Ø12.8 x 145.5 mm,
  so a 6.1 mm wall (`derived`).
- PH6: "Extra Wide Relief Cut Provides a Two-Line Stable Contact for Post"; thumbscrew maximum torque
  28 in·lbs (3.2 N·m). Insight "Post Holders: Rectangular Channel in the Inner Bore": "Contact with the two
  edges of the channel eliminates four of the post's six degrees of freedom ... the friction between the side
  of the post and the edges of the channel resists the post's movement along and around the X axis". The
  post-to-holder joint is two line contacts plus a setscrew, held by friction (a compliant joint).
- Bases: "All bases are machined parallel and perpendicular to within 0.002" (0.05 mm) and contain bottom
  relief cuts that enhance stability." Insight "Bases: For Stability Orient the Side with the Undercut Down"
  (last edit Dec. 9, 2019): "For maximum stability, the base should be oriented with its pads in contact with
  the table or breadboard." Flexure bases BA2E/BA2F mount the post "within the base to provide more stability
  and allow the components to be closer to the optical table surface". BA2 showed "In Stock Overseas".
- Ø1 in. pedestal posts (https://www.thorlabs.com/1-inch-25.0-mm-pedestal-pillar-posts): "provide
  unparalleled strength and rigidity" (303 SS, Ø25.0 mm). **Thorlabs quantitative rigidity or resonance data:
  `not-found`** on the pages read.
- **Newport substitute** (`plain-fetch`): Photonics Tech Briefs, Sept. 2011
  (https://www.newport.com/medias/sys_master/images/images/h24/hbe/8797243670558/PTB-Feature-Newport-VC.pdf),
  "Dynamic performance test data": posts 4 in. tall, 2.6 oz (74 g) at the top, on an actively damped
  SmartTable: 0.5 in. 272 Hz, 33.1 milli-in/lb (189 µm/N); 1.0 in. 680 Hz, 4.3 (24.6 µm/N); 1.5 in.
  622 Hz, 1.6 (9.1 µm/N) (µm/N `derived`). "the 0.5-in. post would exhibit more than 7x the displacement at a
  significantly lower frequency than the 1.0-in. diameter post." "basic optical tables (4 ft. x 8 ft.)
  experience their primary resonant frequency at around 250 Hz - 275 Hz". The body text says "micro-in/lb";
  the table and plot say milli-in/lb, which is consistent. Our 6 in. post in a 6 in. aluminum holder with
  about 0.5 kg on top will sit well below 272 Hz. Newport, "Stability of Optical Posts vs. Pedestals"
  (https://www.newport.com/n/stability-of-optical-posts-vs-pedestals): "minimize beam height, use fewer parts
  ... and use parts made of thick, stiff material such as steel." "Pedestals ... offer significantly more
  stability because of their wider diameters".
- **Camera** (`plain-fetch`): Allied Vision Alvium 1800 U-319 datasheet V1.3.0, 2024-Jun-13
  (https://www.alliedvision.com/assets/support/Camera-Documentation/Allied-Vision/Cameras/Alvium/Alvium-USB/Data-Sheets/Alvium_1800_U-319_DataSheet_en.pdf):
  mass 60 g; 38 x 29 x 29 mm; 2.2 W on USB. Edmund 14-871 page agrees (60 g). Lens Edmund 62-932
  (https://www.edmundoptics.com/p/05x-23-c-mount-platinumtltrade-telecentric-lens/17562/): 432 g, 174.90 mm
  long, 50.0 mm max diameter. Clamp 63-442 (https://www.edmundoptics.com/p/mounting-clamp-335mm-inner-diameter/18056/):
  33.5 mm ID, weight `not-found`. Payload: 492 g plus clamp, filter cell, filter and cable.

## 5. Literature through the Pi

Google Scholar (Pi browser), query "aluminum profile frame joint rotational stiffness": reCAPTCHA. Stopped;
the second query was not run. OpenAlex and Semantic Scholar APIs: HTTP 429 from the runner; Crossref: off-
topic hits only. No key paper identified, so no publisher pages visited. T-slot joint stiffness came from
helper A instead ([findings_A.md](findings_A.md), section 4.2).
