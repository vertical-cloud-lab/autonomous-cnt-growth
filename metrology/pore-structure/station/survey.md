# Droplet station: commercial goniometer or a built station (issue 122)

**Revised 2027-01-01:** the station no longer has a top camera. Rob's list in PR 124 ([`porosity-test.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/1e24cf6/research/proposal-background/porosity-test.md))
asks for a side view as in a contact angle goniometer and says a camera above would not help; the needle stays in the
drop and the pump's volume is the reading (DEC-267, [`../side-view.md`](../side-view.md)). The top view's parts stay in
the BOM as options at qty 0 (PS2, PS4, PS8 to PS10). The survey below is kept as written; where it counts the top view
against the commercial units, that reason no longer applies, and DEC-265 rests on the interface (REQ-101), the custom
handling and the price.

**Status (2026-12-31): survey, agent-proposed.** Nothing here was sent, quoted or bought; no vendor was contacted and
no form was filled. Prices are public list prices, search snippets or estimates, each marked. The candidate BOM lines
are in [`candidate-bom.csv`](candidate-bom.csv) (PS1 to PS45, the columns of [`../../bom.csv`](../../bom.csv)); they are
not yet in `metrology/bom.csv` or the roll-up.

## What the station has to do (agent-proposed, from the issue 122 plan)

After every growth run the robot (UR12e on a MiR250, Robotiq Hand-E) brings the plain twin (7 x 15 mm Si, forest 50 um
to 1 mm tall). The station puts one drop of 0.1 to 2 uL (a low-volatility oil such as 5 to 20 cSt silicone oil or
hexadecane, perhaps water or an alcohol) on it and films, at 10 to 100 fps for seconds to minutes:

- the **side profile** (contact angle, drop height and volume as the drop soaks in), field 3 to 6 mm;
- the **top view** (the wetted spot growing as liquid wicks sideways, then its final area), field at least 8 x 15 mm.

Drop volume known to about 2 % (dispensed or measured from the side image). Driven entirely by the instrument's own code
(REQ-101). Loaded from above or the front; on a bench; vapors handled; oiled pieces never go back to vacuum or furnace
modules. At the cell's planned pace of 25 to 40 coupons a day
([`alumina_supply.md`](../../../design/substrate/sputter-module/out/alumina_supply.md)) that is 25 to 40 drops a day.

## The answer in brief

- **No commercial goniometer found publishes an interface the instrument's code can call.** Only KRUSS names one: a
  "Remote Control API (optional)" on the DSA100 pages, "for integration in custom-designed, complex automations";
  its protocol and license terms are not public, and the DSA25 pages do not list it. DataPhysics, Biolin, rame-hart,
  First Ten Angstroms, Kyowa, Ossila and Droplet Lab show no API, SDK or command interface on their public pages.
- **Top view is rare:** DataPhysics lists a top-view video system (TV-VS) for the OCA series, and First Ten Angstroms
  lists top view for transparent samples on the FTA100 series. None of the others shows one.
- **Prices:** Ossila $3,000 (fetched; manual syringe, no API); Droplet Lab $6,485 with its auto dropper (fetched;
  smartphone camera, 10 fps); rame-hart "approximately $5,000 to $25,000" by model (maker's statement); Biolin by quote
  (a US seller's bands: $5,000 to $15,000 entry, $15,000 to $40,000 mid-range); KRUSS, DataPhysics, FTA and Kyowa
  by quote only (estimates $15,000 to $100,000 by model; KRUSS's own shop listed refurbished DSA25 units at EUR 13,300
  to 15,700, search snippet).
- **The built station** (two USB3 machine-vision cameras, a 1X telecentric side lens with a collimated backlight, a
  25 mm top lens with a ring light, a valve syringe pump, a Zaber needle stage and nest shuttle, enclosure and holders)
  costs **$11,669 to $14,637** (PS1 to PS29, 16 of its 29 lines at fetched prices), or **$9,059 to $12,027** if the
  layout needs no shuttle. Every part has a documented driver.
- **Recommendation (agent-proposed): build it,** after a cheap first test (about $4,500, mostly parts of the build) shows
  that the wetted spot is visible from above on a black forest. Reasons in section 6.

## 1. Commercial instruments

Prices in USD unless stated. "Estimate" ranges are the agent's and should be replaced by quotes; a model with no public
price is marked so. All pages read 2026-12-31 unless a date is given.

| Model | Price (basis; source) | Lead time | Dosing; smallest drop | Camera; fps | Top view | Stage | Footprint; weight | Software; can our code drive it? | Robot-loading notes |
|---|---|---|---|---|---|---|---|---|---|
| **KRUSS DSA25B / S / E** | No public new price. Estimate $25,000 to $45,000 (S to E). KRUSS shop, refurbished: DSA25S EUR 13,311.20 (was 16,639.00), DSA25E EUR 15,696.75 (was 20,929.00), excl. VAT (search snippets; the shop returned HTTP 500 on 2026-12-31) | Not published; estimate 6 to 16 weeks | B: manual syringe. S: one software-controlled syringe, 20 nL resolution, 0.004 to 25 uL/s (450 uL glass or 900 uL disposable). E: adds Liquid Needle pressure dosing (0.1 uL resolution) | CF04, USB 3.0, 1920 x 1200, "up to 2300 fps" (CF10 5 MP optional); 6.5x manual zoom, field 3.2 to 18.5 mm | None found | Manual z, 45 mm, horizontally slidable | 610 x 250 mm, 430 mm high; 10 kg | ADVANCE (Windows), automation programs inside it. Remote API not listed for DSA25: **no, unless KRUSS confirms the API** | Sample space 320 mm x open x 165 mm (front to back open): a hand can slide in from the front under the needle |
| **KRUSS DSA30E** | No public price. Estimate $35,000 to $60,000. Refurbished DSA30E EUR 16,614.75 (was 22,153.00) excl. VAT (search snippet) | Not published | Up to two software-controlled syringes (20 nL); multi-dosing up to 4 liquids optional | As DSA25 | None found | At least one software-controlled axis in the E version (data sheet table; confirm) | 610 x 250 mm, 610 mm high; 10 kg | ADVANCE; **as DSA25** | As DSA25 |
| **KRUSS DSA100E** | No public price. Estimate $60,000 to $100,000 | Not published; estimate 8 to 20 weeks | Up to two software-controlled syringes; multi-dosing up to 8 liquids optional | As DSA25 | None found | Software-controlled positioning ("automated position-dependent contact angle measurement") | 555 x 375 mm, 490 mm high; 24 kg | ADVANCE with **"Remote Control API (optional)"**, "remote control of ADVANCE for integration in custom-designed, complex automations". **Possibly**, if the API's documentation and license allow it (not public) | Motorized positioning helps; still needs our nest and robot path |
| **DataPhysics OCA 15EC** | No public price. Estimate $15,000 to $25,000 | Not published | Manual direct dosing, or one or two electronic syringe modules (ESr-N) | USB 3 camera, 6.5x zoom | Not stated | Manual x/y slide, z hand wheel | Portable (transport case) | SCA (Windows); **no API found** | Manual stage |
| **DataPhysics OCA 25** (with DDE dosing and TV-VS) | No public price. Estimate $30,000 to $50,000 | Not published | Manual, or electronic DDE with one to four ESr-N; FlexDrop (FDDS) | 2048 x 1088 at 75 fps, 2450 fps at 640 x 60 (data sheet); current page: "up to 4276 frames/s" | **Yes: TV-VS top-view video system** (accessory list) | Manual xyz, 100 x 104 x 42 mm; table 100 x 100 mm | 660 x 220 x 365 mm; 16 kg | SCA modules (SCA 20 contact angle, video based); **no API found** | Open-ended sample space (220 mm x open x 70 mm); manual stage |
| **DataPhysics OCA 50 / OCA 200** | No public price. Estimate $50,000 to $100,000 | Not published | Up to four ESr-N; OCA 200: FlexDrop "down to 25 pL" | As OCA 25; OCA 200 has software-controlled focus and viewing angle | TV-VS (series accessory) | Electronic x, y and z axes; automated mapping | Not stated | SCA automation dialog; **no API found** | Motorized stage helps |
| **Biolin Attension Theta Lite** | Quote only. Distributor's entry-level band "$5,000 to $15,000" (Nanoscience Instruments, 2024-12-11); estimate $8,000 to $20,000 with an automatic dispenser | Not published | Manual (C205M), automatic syringe (C201) or automatic disposable-tip dispenser (C320); up to two | 1936 x 1216, up to 2347 fps; field 2.3 to 7.8 mm | Not shown | Sample up to open x 45 x 200 mm | Not read | OneAttension (Windows; "fully automated measurements"); **no API found** | Small, portable frame ("protective and small-footprint design"); front loading |
| **Biolin Attension Theta Flex** | Quote only. Distributor's mid-range band "$15,000 to $40,000" | Not published | Up to four dispensers; picoliter dispenser module | 1936 x 1216, 2347 fps (table) | Not shown (a 3D topography module measures roughness) | Software-controlled tilting cradle 0 to 90 deg; sample up to open x 100 x 360 mm | 765 x 230 x 435 mm; 26 kg | OneAttension; **no API found** | Front loading |
| **rame-hart Model 90-U3-CA** | Maker: "Model prices range from approximately $5,000 to $25,000"; low end, estimate $5,000 to $8,000 | Not published | Manual syringe | U3, 720 x 540 at 25 fps | No | 51 x 76 mm, z only | 40 x 20 x 40 cm; 2.61 kg | DROPimage CA; **no** | Manual |
| **rame-hart Model 290 / 590** | Same maker range; estimate $15,000 to $25,000 | Not published | Automated Dispensing System 100-22 included: 0.02 uL steps (with a 50 uL syringe), +/-0.002 uL, USB to serial adapter | U6, 1920 x 1200, 160 fps full window, up to 2320 fps | No | 51 x 76 mm (590: advanced 3-axis) | 290: 489 x 267 x 508 mm; 590: 616 x 267 x 508 mm; 6.10 kg | DROPimage Advanced (PC included), "video replay"; dispenser serial protocol not published; **no API found** | Open bench layout |
| **First Ten Angstroms FTA1000 B frame** (FTA125 and FTA200 are legacy; FTA32 is FTA's software) | No public price. Estimate $20,000 to $45,000 | Not published | All-manual, or automated dispensing with tip Z touch-off; FTA4000: automated nanoliter and picoliter dispensing | FTA4000: 60 fps, high-speed options | FTA100 series: "options for topview transparent samples" | Not read | Not read | Same software on every FTA instrument, laptop included (search snippet); **no API found** | Not assessed |
| **Ossila L2004A1** | **$3,000** ex. VAT, "No tariffs to pay on this item" (fetched through the lab Pi tunnel) | "Rapid dispatch"; site: "Most orders dispatched in one business day" | Manual 25 uL glass syringe | 1920 x 1080, up to 30 fps, manual focus, USB 2.0 | No | Tilt stage 50 x 50 mm | 95 x 170 x 320 mm | Windows program; saves .avi video and .png images; **no API; manual dosing fails REQ-101** | Cheap reference instrument, not a station |
| **Droplet Lab Dropometer** | **$4,990** base kit + **$1,495** auto dropper (+$1,500 auto tilt), maker's comparison page, prices "checked" 2026-12-23 | Not published | Auto dropper option; one spec sheet: 0.05 uL minimum with automatic dosing (search snippet) | Smartphone camera, 10 fps (30 fps announced for Pixel) | No | Positioning manual | Not read | Phone app; **no API** | Not suited |
| **Kyowa DMs-401 / DMo-701 / MCA-3** | No public price. Estimate $25,000 to $50,000 (DMs-401 with automatic dispenser) | Not published | DMs-401: manual standard, computer-controlled dispenser optional; MCA-3: picoliter inkjet drops | DMs-401: 60 fps CMOS (search snippet) | Not found | Not read | Not read | FAMAS (Windows); **no API found** | NSF MRI-RAPID award CMMI 1058436 bought an MCA-3 to study oil droplets on graphene (search snippet) |

**Picoliter and piezo dosing** exists (DataPhysics FlexDrop to 25 pL, Biolin's picoliter module, Kyowa MCA-3, FTA4000),
but a 0.1 to 2 uL drop is 10^5 to 10^6 times larger; it is only useful for probing single pattern features, which is
not what issue 122 asks.

## 2. Interfaces: what the instrument's code could drive

| Option | Interface found on public pages | Raw video | REQ-101 |
|---|---|---|---|
| KRUSS DSA100 class | Optional Remote Control API for ADVANCE; protocol, language bindings and license not public | Not stated | Possible; ask for the API documentation before any quote |
| KRUSS DSA25 / DSA30 | Automation programs inside ADVANCE; API not listed | Not stated | No (as listed) |
| DataPhysics OCA | SCA modules; automation dialog and mapping inside SCA | "Video based measurement" | No API found; ask |
| Biolin Theta | OneAttension, "fully automated measurements" | Not stated | No API found; ask |
| rame-hart | DROPimage; the dispenser is controlled from DROPimage Pro/Advanced or "standalone software" over a USB-serial adapter | "Video replay" | No API found |
| FTA, Kyowa | Vendor software only | Not stated | No API found |
| Ossila, Droplet Lab | Windows program; phone app | Ossila saves .avi and .png | No |
| **Built station** | Cameras: Allied Vision Vimba X with VmbPy (BSD-2), or any GenICam USB3 Vision library (Aravis, Harvesters); Basler pypylon (BSD-3) and FLIR Spinnaker/PySpin are the alternatives. Stages: Zaber ASCII over RS-232 (the instrument's other Zaber stages use the same). Pump: Cavro DT/OEM protocol over RS-232 (9,600 or 38,400 baud; open drivers for the same protocol in the navigate project's XCaliburPump and in north-devices); New Era: RS-232 command set in the manual, NESP-Lib on PyPI. Lights: 24 V switched by the cell controller's digital outputs | Every frame with its timestamp, straight into the run record | **Yes** |

## 3. The built station: parts list (agent-proposed)

Lines PS1 to PS29 of [`candidate-bom.csv`](candidate-bom.csv). Prices marked "fetched" were read on the vendor's page on
the date given (2026-12-31 through the lab Pi browser tunnel for Edmund and Ossila, whose pages return 403 to the
runner; older dates are reused from lines already in `bom/bom.csv`).

| Id | Part | Vendor, part number | Unit price (basis, date) | Lead time |
|---|---|---|---|---|
| PS1, PS2 | Side and top cameras: Allied Vision Alvium 1800 U-319m, mono, 2064 x 1544, 3.45 um, >= 50 fps | Edmund 14-871 | $610 each (fetched 2026-12-10, as C2) | 1 to 30 days (estimate) |
| PS3, PS4 | USB3 locking cables, 3 m | Edmund 14-903 | $123 each (fetched 2026-12-10, as C14) | 1 to 7 days |
| PS5 | Side lens: CompactTL telecentric 1X, WD 110 mm, DOF +/-1.2 mm (field 7.1 x 5.3 mm on PS1) | Edmund 63-731 | $645 (fetched 2026-12-31) | 20+ in stock |
| PS6, PS7 | Side backlight: collimated 470 nm, 2 x 2 in. (Advanced Illumination BX2), and its 24 V supply | Edmund 73-830, 66-855 | $670 + $95 (fetched 2026-12-10, as C3, C4) | 2 to 8 weeks (page said "contact us") |
| PS8 | Top lens: 25 mm C Series, f/1.4 to f/16, WD 100 mm to infinity (field about 26 x 19 mm, agent's thin-lens estimate) | Edmund 59-871 | $374 (fetched 2026-12-31) | 20+ in stock |
| PS9, PS10 | Top ring light: 2.95 in. white, WD 75 to 150 mm, and its 24 V supply | Edmund 88-484, 66-855 | $450 + $95 (fetched 2026-12-31; 2026-12-10) | 6 in stock |
| PS11 | Valve syringe pump: Tecan Cavro XLP 6000, 3-port valve, RS-232 | Tecan (OEM) | $1,000 to $2,500 (estimate; quote only) | 2 to 8 weeks (estimate) |
| PS12 | 50 uL syringe for the pump | Tecan | $60 to $150 (estimate) | estimate |
| PS13 | Needle: Hamilton 91032, 32 ga blunt, Luer lock, pack of 6 | Fisher Scientific (Hamilton 91032) | $102 per pack (search snippet) | estimate |
| PS14, PS15 | FEP line and fittings to the needle; 30 mL reservoir bottle | IDEX; to source | $60 to $150; $20 to $80 (estimates) | estimate |
| PS16 | Needle stage, vertical, 101.6 mm (retracts the needle clear of the robot) | Zaber X-LSM100A | $2,610 (fetched 2026-12-12, as MTR2) | 1 to 5 days |
| PS17 | Nest shuttle, horizontal, 101.6 mm (load end has nothing overhead) | Zaber X-LSM100A | $2,610 (fetched 2026-12-12) | 1 to 5 days |
| PS18, PS19 | Zaber USB-serial cable and daisy-chain cable | Zaber X-USBDC, X-DC02 | $46 + $15 (fetched 2026-12-12) | 1 to 5 days |
| PS20 | Breadboard 600 x 300 mm, M6 | Thorlabs MB3060/M | $323.76 (fetched 2026-12-10, as M11) | 3 to 4 weeks (out of stock locally then) |
| PS21 | Posts, holders, clamps, brackets | Thorlabs | $300 to $600 (estimate) | estimate |
| PS22, PS23 | Shop parts (needle arm, slide nest with fiducials, brackets); enclosure with robot opening and 2 in. exhaust port | BYU shop | $200 to $500 each (estimates) | 1 to 4 weeks |
| PS24 | Duct and blast gate to the lab exhaust | McMaster-Carr | $50 to $150 (estimate) | 1 to 5 days |
| PS25, PS26 | Disposable glass slides 25 x 75 mm (72/pack); lidded waste bin | McMaster-Carr | $12 to $30; $20 to $60 (estimates; a 72-pack was $11.99 at Zoro, snippet) | 1 to 5 days |
| PS27, PS28 | Station computer: Raspberry Pi 5, 8 GB (as E814); NVMe storage | DigiKey 2648-SC1432-ND | $175 (fetched 2026-12-10); $40 to $90 (estimate) | estimate |
| PS29 | Test liquid, 100 mL (choice pending the droplet-physics study) | to source | $30 to $150 (estimate) | estimate |

| Group | Low | High |
|---|---|---|
| Cameras, lenses, lights (PS1 to PS10) | $3,795 | $3,795 |
| Dispensing (PS11 to PS15) | $1,242 | $2,982 |
| Motion (PS16 to PS19) | $5,281 | $5,281 |
| Mechanics, enclosure, exhaust (PS20 to PS24) | $1,074 | $2,074 |
| Holders, waste, computer, liquid (PS25 to PS29) | $277 | $505 |
| **Built station total** | **$11,669** | **$14,637** |
| Without the shuttle (PS17), if the layout allows | $9,059 | $12,027 |

Not included: BYU purchasing time (a purchase order above the BYU threshold adds weeks), commissioning labor, and the
slides consumed in operation (about 9,000 to 15,000 a year at 25 to 40 tests a day, roughly $1,500 to $6,000 a year,
agent estimate).

**Alternatives kept as qty 0 lines:** New Era NE-500 OEM pump, $520, plus its OEM Starter Kit, $42.50 (both fetched from
the maker's page; RS-232; no valve, so a 50 uL syringe lasts about one day at the cell's pace), with a Hamilton
1705 TLL 50 uL syringe ($60 to $120, snippets) (PS30 to PS32); Zaber X-LSM025A, $2,208, 1 to 5 days (fetched) (PS33).
Hamilton's PSD/4 (RS-232, RS-485 or CAN; 12.5 uL to 12.5 mL syringes) is a second valve pump, quote only.

## 4. Pros and cons

**Commercial goniometer**

- For: validated optics, calibrated contact-angle and volume fitting, vendor service; automated models dose with
  20 nL (KRUSS) or 0.02 uL (rame-hart) steps.
- Against: no public API (KRUSS's optional API is the only one named, on instruments estimated at $60,000 or more), so
  REQ-101 fails unless Rob and Sterling accept an exception (RISK-103); no top view except DataPhysics TV-VS and FTA's
  transparent-sample option; manual stages on the lower-priced models; Windows programs on a lab PC. Motorized or
  API-capable models are estimated at $50,000 to $100,000, about 3 to 9 times the built station; the cheapest automated ones
  (rame-hart 290, Biolin Theta Lite) cost about as much as the built station but have neither an interface nor a top
  view. Lead times are not published. Robot loading still needs our own nest, enclosure and a way to dispose of
  oiled pieces.

**Built station**

- For: every device has a documented driver the instrument's code already uses or can use (one camera family as the
  in-situ side view, one stage family as the at-line stages); side and top views filmed together on one clock, raw
  frames kept; the layout is designed around the robot from the start; most parts in stock (Edmund 20+ in stock,
  Zaber 1 to 5 days), the long items being the Cavro quote, the breadboard (3 to 4 weeks) and the backlight; about
  $12,000 to $15,000.
- Against: the drop analysis (profile fit, contact angle, volume, wetted area) must be written and validated by the
  project; open-source drop-shape code exists (for example OpenDrop, not evaluated here) but needs checking against a
  reference. Calibration needs a reference (a precision sphere or needle of known diameter, and a cross-check of a few
  drops on a commercial goniometer). Commissioning takes student time.

## 5. Robot loading and handling concerns

1. **Nothing overhead at the hand-off.** The top camera sits about 100 mm above the drop (PS8's working distance), so the
   Hand-E cannot come down from above at the measuring spot. PS17 moves the nest from a load end to the measuring spot,
   as the at-line ellipsometer design did with MTR2. If the concept layout finds a front-loading path (the hand coming in
   horizontally below the top optics), drop PS17.
2. **The robot never touches oil.** Oiled pieces must not reach the gripper, or the gripper carries oil to the next clean
   carrier and into the vacuum modules. Proposed: the robot puts a clean slide in the nest, then the twin on it; after
   the test it lifts the slide by its clean end into the waste bin. Whether the Hand-E's carrier fingers can pick a
   7 x 15 mm piece off the quartz carrier and a 25 x 75 x 1 mm slide is a robotics question.
3. **The quartz carrier stays dry:** only the twin goes to the station, never the carrier.
4. **Placement:** the needle, not the robot, sets where the drop lands, so the robot only needs the twin's top surface
   within the side lens's +/-1.2 mm depth of field and its 5.3 mm tall field; a nest pocket does that. Forest heights of
   50 um to 1 mm move the drop baseline by under 1 mm. Fiducials on the nest give the top view its scale.
5. **Commercial instruments** are open front to back (KRUSS: 320 mm x open x 165 mm), so a hand can reach the stage, but
   their stages are manual or vendor-driven and the measurement starts in their program.
6. **Vapors and drafts:** silicone oil and hexadecane give off little vapor; an alcohol drop evaporates during the
   measurement, so the enclosure matters more for drafts than for safety. Keep the exhaust gentle (a blast gate) so it
   does not blow on the drop.

## 6. Recommendation (agent-proposed)

**Build the station (PS1 to PS29), and buy no commercial goniometer for it.**

1. **REQ-101:** of the eight makers surveyed, only KRUSS names an interface (an optional Remote Control API on its most
   expensive class), and none documents one publicly. The built station is driven entirely by the instrument's code
   and keeps raw video.
2. **The top view is the measurement that sees wicking into the forest,** and only two makers list a top view at all.
   The built station films side and top together.
3. **Robot loading and oil handling need custom parts either way** (nest, shuttle, enclosure, disposal), so a
   commercial instrument would not save that work.
4. **Cost and time:** $11,669 to $14,637, against an estimated $8,000 to $25,000 for the cheapest automated commercial
   units (no interface, no top view) and $60,000 to $100,000 for the only class with a named API; most parts ship within
   a week.
5. **Commonality:** the same camera as the in-situ side view (C2) and the same stage family as the at-line stages
   (MTR2, M93), so no new driver family except the pump.

**First, a cheap test (about $4,500; all but the NE-500 pump and its syringe go into the build):** the side camera,
lens and backlight (PS1, PS3, PS5 to PS7), the top camera, lens and ring light (PS2, PS4, PS8 to PS10), an NE-500 with its kit and a 50 uL
syringe (PS30 to PS32) and a needle pack (PS13), on a lab jack. It answers, before the stages and the Cavro pump are
bought: is the wetted spot visible from above on a black forest (ring, low-angle or coaxial light), are 30 fps and these
fields enough, and does the side image give the drop volume to 2 %? A few drops on an existing BYU goniometer, if one
is available, would cross-check the contact angles.

## 7. Open items (to confirm)

- Cavro XLP 6000 price, lead time, the 3-port polymer valve's ordering number and the smallest syringe offered; Hamilton
  PSD/4 as a second quote. Drafts would go under `outreach/vendors/` for Sterling to send (not written here).
- If a commercial instrument is still wanted: KRUSS's API documentation and license, raw-video export, and whether it
  exists for the DSA25; DataPhysics TV-VS price and any remote interface.
- Zaber X-LSM100A used vertically: holding position when unpowered (no brake listed).
- The top lens's field and focus at 100 mm (thin-lens estimate only), and how the needle arm stays out of the top view
  (only if the top view returns as an option, DEC-267).
- Exact Hamilton, IDEX and McMaster part numbers (Hamilton's pages return 403 to the runner; McMaster's part numbers
  were not readable in search results; IDEX parts not looked up).
- Does BYU already have a goniometer for cross-checks? (question for Rob and Sterling)

## Sources (read 2026-12-31 unless stated)

Commercial instruments

- KRUSS DSA25 data sheet (DSA25-20251126): https://www.kruss-scientific.com/files/kruss-techdata-dsa25-en.pdf ; DSA30: https://www.kruss-scientific.com/files/kruss-techdata-dsa30-en.pdf ; DSA100: https://www.kruss-scientific.com/files/kruss-techdata-dsa100-en.pdf
- KRUSS DSA25E and DSA25S pages: https://kruss-scientific.com/en/products-services/products/dsa25e , https://kruss-scientific.com/en/products-services/products/dsa25s ; DSA100E (remote control of ADVANCE): https://kruss-scientific.com/en/products-services/products/dsa100e ; DSA100B ("Remote Control API (optional)"): https://kruss-scientific.com/en/products-services/products/dsa100b/compare
- KRUSS refurbished shop (search snippets; the pages returned HTTP 500): https://shop.kruss-scientific.com/products/dsa25s-r01 , https://shop.kruss-scientific.com/products/dsa25e-r02 , https://shop.kruss-scientific.com/products/dsa30e-r01 ; DSA25E bundle (up to 20 % off, no price): https://visit.kruss-scientific.com/dsa25e-wetting-dewetting-bundle
- DataPhysics OCA series: https://www.dataphysics-instruments.com/products/oca/ ; OCA 25 data sheet (distributor copy): https://eko.co.jp/wp/wp-content/uploads/2019/04/OCA25_EN.pdf
- Biolin Theta Flex: https://www.biolinscientific.com/attension/optical-tensiometers/theta-flex ; Theta Lite and the comparison table: https://www.biolinscientific.com/attension/optical-tensiometers/theta-lite ; Theta Lite modules brochure: https://qd-europe.com/fileadmin/Mediapool/products/biolinscientific/_pdf/Attension-Theta-Lite-Modules-and-Accessories-Brochure-2024-web.pdf
- Nanoscience Instruments, "How Much Does a Contact Angle Meter Cost?" (2024-12-11): https://www.nanoscience.com/?p=61062
- rame-hart: https://ramehart.com/goniometer.htm (price range), https://ramehart.com/90.htm , https://ramehart.com/290.htm , https://ramehart.com/590.htm , https://ramehart.com/dispenser.htm , https://www.ramehart.com/llms.txt
- First Ten Angstroms: https://www.firsttenangstroms.com/pro , https://www.firsttenangstroms.com/copy-of-instrumentselection-1 , https://www.firsttenangstroms.com/copy-of-howmuchspend ; legacy-model sheet (2007; search snippet): https://www.firsttenangstroms.com/_files/ugd/d1ca68_d5169095840047e38d651942cedebfda.pdf
- Ossila product page (through the lab Pi tunnel): https://www.ossila.com/en-us/products/contact-angle-goniometer ; manual: https://downloads.ossila.com/manuals/contact-angle-goniometer.pdf
- Droplet Lab comparison pages (prices "checked" 2026-12-23 and 2026-12-19): https://dropletlab.com/resources/buying-guides/contact-angle-goniometers/dropometer-vs-biolin-scientific-attension-theta-theta-flex/ , https://dropletlab.com/blog/definitive-guide-to-buying-goniometers/
- Kyowa: DMs brochure (distributor copy): https://exactalabcenter.it/wp-content/uploads/2018/12/Brochure_DMs.pdf ; Kyoto University listing (search snippet): https://macbes.kufsc.kyoto-u.ac.jp/equipment/494 ; NSF CMMI 1058436 (search snippet): https://grantome.com/grant/NSF/CMMI-1058436

Built-station parts and interfaces

- Edmund 63-731 (through the lab Pi tunnel): https://www.edmundoptics.com/p/1x-110mm-wd-compacttl-telecentric-lens/18464/ ; 59-871: https://www.edmundoptics.com/p/25mm-c-series-fixed-focal-length-lens/16528/ ; 88-484: https://www.edmundoptics.com/p/295quot-white-advanced-illumination-high-intensity-ring-light/30736/
- Lines reused from `bom/bom.csv` with their own read dates: C2, C3, C4, C14, M11 (2026-12-10), MTR2, MTR4, MTR5 (2026-12-12), and `control/bom-control.csv` E814 (2026-12-10).
- Zaber X-LSM025A: https://www.zaber.com/products/linear-stages/X-LSM/specs?part=X-LSM025A
- Tecan Cavro XLP 6000: https://partnering.tecan.com/cavro-xlp-6000-pump-for-oem-liquid-handling ; yen range and part number (search snippets): https://pr.mono.ipros.com/en/tecan_oem/product/detail/2001624170/ ; used unit (search snippet): https://www.ebay.com/itm/265394611704
- Hamilton PSD/4: https://www.hamiltoncompany.com/oem-components/syringe-pumps/psd4 ; Hamilton 91032 price (search snippet of Fisher's family page): https://preview.fishersci.com/shop/products/hamilton-metal-hub-blunt-point-needles-luer-lock-24/p-4121861 ; 7803-05 (search snippet): https://pipette.com/hamilton-7803-05.html ; 80922 (search snippet): https://pipette.com/hamilton-80922.html
- New Era NE-500 and OEM Starter Kit: http://www.syringepump.com/oem.php ; NE-1000: http://www.syringepump.com/NE-1000.php ; NESP-Lib: https://pypi.org/project/nesp-lib ; discontinued note (search snippet): https://www.sisweb.com/lc/new-era-ne500.htm
- Cavro protocol drivers: https://thedeanlab.github.io/navigate/05_reference/_autosummary/navigate.model.devices.pump.tecan.XCaliburPump.html , https://pypi.org/project/north-devices/0.2.3/
- Camera SDKs: https://github.com/alliedvision/VmbPy , https://github.com/basler/pypylon , https://www.teledynevisionsolutions.com/products/spinnaker-sdk/
- Glass slides (search snippet): https://www.zoro.com/united-scientific-microscope-slides-plain-3-x-1-in-pk-72-msl3x1/i/G3643045/

Blocked or unreadable from the runner: edmundoptics.com, hamiltoncompany.com, spectraservices.com and fishersci.com
(403 or timeout); thorlabs.com (script-only page); ossila.com and ramehart.com (429 to plain requests). Edmund and Ossila
were read one page at a time through the lab Pi browser tunnel (exit network: Brigham Young University), no sign-ins.
