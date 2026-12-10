# Robots, mobile bases, grippers, tool changers and robot safety: vendor lookup

Read on 2026-12-09 by plain web fetch and web search from the GitHub runner. Nobody was contacted, no
form was submitted, no account was used and nothing was added to a cart. Price basis tags follow the
request: `fetched` (vendor's or reseller's own page, read today), `public-record`, `listing`,
`search-snippet` (seen only in a search result) and `estimate` (our reasoning, basis stated). The web
search budget for this run (shared by all agents) ran out at about 07:58 UTC, so the later sections rely
on direct page fetches and are thinner (KUKA, Kinova, Omron, SCHUNK, Pilz).

## Summary

1. **UR on MiR is the low-risk choice with the most precedent.** MiR sells its own UR-armed "Mobile Cobot" (MC250 on the MiR250, MC600 on the MiR600). Enabled Robotics (Denmark) sells the ER-FLEX (MiR250 with UR7e, UR12e, UR16e, UR15 or UR8 Long). Argonne's Polybot uses a MiR200 with a UR5e, programmed in Python, to carry samples between stations.
2. **The UR10e name is retired.** UR renamed it UR12e in May 2025 (same hardware: 12.5 kg, 1300 mm, ±0.05 mm). Vention lists the UR10e as obsolete and sells the UR12e for $44,636, shipping next day (`fetched`). Since UR's Gen 7 launch (September 14, 2026) the UR12e comes either on a CB5 controller (PolyScope 5) or on a CB7 controller (PolyScope X). The new g-Series arms have a tool flange that carries data, power and safety signals. Pick the controller before asking for quotes. A DC control box for 24-48 V AMRs exists.
3. **No public US price exists for a MiR250 or for a UR-on-MiR bundle.** The anchors are a FANUC IMR250 (CRX arm on a MiR250) distributor listing at $159,615 (`search-snippet`) and a UK university award of £110,369 for a MiR250 with training, software and delivery (`public-record`). Our estimate for a UR12e on a MiR250 with top module, charger, gripper and commissioning is $140k-$200k (`estimate`). UR and MiR's joint education pricing ended in November 2026.
4. **Utah channel:** no UR or MiR partner with a Utah office was confirmed. Applied Automation's West region, "locally known as Olympus Controls" (Sherwood, OR), lists Utah and carries UR. A search snippet says MiR's partner directory lists Olympus Controls too; that is unverified.
5. **US manufacture exists only for the arm and the accessories.** Standard Bots (Glen Cove, NY) sells the Core (18 kg, 1.3 m) from $39,900 (`fetched`), and Productive Robotics (Carpinteria, CA) makes the OB7. ATI (Apex, NC; tool changers) and Banner (safety scanners) are the US options for accessories. We found no US-made mobile base with a lab precedent.
6. **Biggest gaps:**
   - We don't know how accurately a docked MiR plus UR places a holder at the furnace or test-frame fixture. This sets the holder tolerances. Liverpool's KUKA robots report ±0.12 mm.
   - MiR's REST API documents are behind a sign-in.
   - Neither UR nor MiR claims a rating for hazardous (classified) locations, so the gas system design has to keep the robot outside any classified zone.
   - We haven't shown that a mobile base answers a science question. If every station fits in one cell, a fixed UR12e or one on a rail is cheaper, more accurate and avoids R15.08. A base is justified only by named stations outside the cell, such as a shared SEM or Raman instrument in another room.

## 1. Universal Robots (Teradyne Robotics): the arm

- **Sells:**
  - **e-Series:**
    - UR7e (formerly UR5e; payload raised to 7.5 kg).
    - UR12e (formerly UR10e): 12.5 kg, 1300 mm reach, ±0.05 mm, 33.5 kg arm, Ø190 mm base, 4 m/s TCP. Vention lists it as IP54, EN ISO 13849-1 PLd Cat. 3, EN ISO 10218-1 and ISO Class 6 cleanroom. Power is 350 W typical and 615 W maximum average.
    - UR16e.
  - **UR Series:** UR15 (launched May 2025), UR20, UR30 and UR8 Long.
  - **Gen 7 (IMTS, September 14, 2026):**
    - g-Series arms UR10g-1750, UR17g-1300 and UR18g-950 (payload in kg, reach in mm).
    - Built-in force-torque sensing and impedance control.
    - The flange delivers "data, power, and safety" to the tool. The SP7 Smart Panel adds freedrive and buttons at the flange.
    - CB7 controller: 40% more compute in a 30% smaller footprint, and it works with e-Series and UR Series arms.
    - TP7 Core pendant and PolyScope X.
  - **The UR12e is now sold two ways:** "UR12e on CB5", whose page links both PolyScope 5 and PolyScope X manuals, and "UR12e-1300" on CB7 with PolyScope X. Robotiq says the UR12e is "mechanically and technically identical to the UR10e" and all UR10e accessories fit. UR's FAQ says existing units keep the old name (search snippet).
  - **For mobile bases:** the CB5.6 OEM DC control box is "designed for 24–48V battery-operated systems such as AMRs" and weighs 4.3 kg.
  - **UR+ ecosystem:** certified grippers (Robotiq, OnRobot), tool changers (ATI) and bases (Robotnik RB-Kairos+).
  - **Fit to this instrument:** the holders weigh well under 1 kg, so payload doesn't drive the choice. Reach and the arm's mass on the base do: UR7e for a compact fixed cell, UR12e to reach into load-locks from a base, UR10g-1750 only if 1.75 m of reach is needed.
- **Price:**
  - UR12e with control box and pendant (PolyScope 5), part PR-UR-012-0000: $44,636 at Vention (`fetched`). Vention shows the same price for the obsolete UR10e, part PR-UR-010-0000 (`fetched`).
  - A UR10e reseller listing at $49,000, on backorder (`listing`, search snippet).
  - Third-party price guides give $45k-$60k for a UR10e (`search-snippet`).
  - UR's pages show only "Get pricing".
  - Federal brand-name purchases exist (NASA Langley 2022 solicitation for a UR10e; NIST Engineering Laboratory 2025 for two UR10e), but no award price is public (`fetched`).
  - Education: "special education pricing" on UR and MiR robots ran "until the end of November" 2026, with one free training seat per robot (vouchers valid to March 31, 2027). The discount size isn't stated (`fetched`).
  - Gen 7 and g-Series prices aren't published.
- **Lead time:** Vention says the UR12e "Ships next day" (`fetched`; reseller stock). No ship dates were given for the g-Series at launch; CB7 was "available at launch" (`fetched`).
- **Precedent:**
  - Argonne's Polybot: UR5e on a MiR200 with finger and vacuum grippers, "controlled and programmed by Python". It carries samples between a Chemspeed synthesis robot and characterization stations (search snippet of the ANL page, whose fetch was blocked; IEEE Spectrum snippet).
  - NIST Engineering Laboratory got a Made in America nonavailability waiver (June 2025) for two UR10e arms. The stated reasons were the integrated wrist torque sensor and compatibility with its existing ROS 2 work (`fetched`).
  - A MiR200 with a UR5e mounted on an aluminum frame automates polymer-synthesis steps (arXiv 2506.11384, search snippet).
  - A Clearpath Ridgeback with a UR5e serves as a mobile manipulator in a self-driving lab (arXiv 2510.19081; hardware from a search snippet, abstract fetched).
- **Interface:**
  - RTDE, with an official Python client in UR's GitHub organization (BSD-3, Python 3.6+). It records selected channels to CSV, an open log format (`fetched`).
  - ROS 2 driver in UR's GitHub organization (`fetched`):
    - Supports Humble, Jazzy, Lyrical and Rolling.
    - Covers every arm from UR3 to UR30, including ur7e, ur12e, ur15, ur8long and the g-Series.
    - Runs on PolyScope X, PolyScope 5 or CB3.
  - URScript.
  - PolyScope X advertises "open APIs" and ROS 2 communication. The Robot Report quotes a UR executive saying the robot "will reject commands from the AI that don't play nicely with the safety settings" (`fetched`). That matches the plan for an agent to act inside limits people approve.
  - Teradyne Robotics is certified to IEC 62443-4-1 ML3 for cybersecurity (`fetched`).
- **Made in / US presence:**
  - Denmark. The NIST waiver says the manufacturer is "located in Denmark"; the plant location isn't stated on the pages read.
  - US office in Novi, MI (`fetched`). Regional offices in Plano, TX and Irvine, CA (search snippet).
  - Not US-made; federal buyers have needed a waiver.
- **Contact route:**
  - https://www.universal-robots.com/distributors/ (Contact Sales form)
  - The "Get pricing" button on https://www.universal-robots.com/products/ur12e-1300/
  - Education: https://www.universal-robots.com/2026/teach-the-next-generation-of-automation-talent/
- **Ask:**
  1. Quote the UR12e on CB5 (PolyScope 5) and the UR12e-1300 on CB7 (PolyScope X), each with the OEM DC control box for a 48 V base. How long are quotes valid (an award could come in late 2027), and will education pricing run again in 2027?
  2. Under PolyScope X, can an external agent stream motion over RTDE or ROS 2 while the safety configuration stays password-locked and checksummed? Is every rejected command logged with a timestamp?
  3. The intended-use page says nothing about explosive atmospheres. Please give a written statement on operating near ethylene and hydrogen: no hazardous-location rating, and what separation UR recommends.
  4. Can wrist force-torque data stream at full rate during transfers, so we can log handling loads on fragile forests? Does the CB7 or g-Series flange carry Ethernet for an in-hand camera or sensor?

## 2. Mobile Industrial Robots (MiR, Teradyne Robotics): base and UR mobile cobot

- **Sells:**
  - **MiR250** (`fetched`):
    - 250 kg payload, 2 m/s, 580 × 800 mm, 30 cm tall; passes 80 cm aisles.
    - ESD version; variants MiR Hook 250 and MiR Shelf Carrier 250; MiR Go top modules.
    - Runtime "up to 20 hours a day" on MiR's page, 17 h 30 min on UR's MiR page.
  - **Current documents are for "HW 2.0, SW 2.x"** (`fetched`): a Risk Assessment Guide, a Cybersecurity Guide, an Interface Guide, a 48 V battery guide and a SICK scanner configuration file.
  - **Larger bases:** MiR600, MiR1350 and the MiR1200 Pallet Jack.
  - **No MiR250 successor was found.** The 2026 launches were MiR600 and MiR1350 updates and MiRHook 250 (search snippet).
  - **UR-arm top modules:**
    - MiR's own MC250: MiR250 with a UR5e, UR10e or UR16e, base payload 186 kg (arm list from search snippets). Its software comes from MiR Go partner Enabled Robotics. MiR says it is "especially popular in semiconductor fabrication" (`fetched`).
    - MC600: MiR600 with a UR20 or UR30, "available directly through MiR", announced November 20, 2024 (`fetched`).
    - Enabled Robotics ER-FLEX: MiR250 base with a UR7e, UR12e, UR16e, UR15 or UR8 Long. Arm payload up to 17.5 kg, base up to 186 kg, ESD option. Sold through local ER integrators and distributors (`fetched`).
    - FANUC's IMR250 puts a CRX-10iA/L on a MiR250 (search snippet).
- **Price:**
  - No MiR list price was found.
  - Heriot-Watt University (UK) awarded £110,369 to RARUK Automation on February 12, 2024 for "Purchase of MiR250 Base Robot" (Lot 1), including training, software and delivery (`public-record`, fetched). The number of units and any top module aren't stated, and the award was justified by "no other suppliers available … in the form factor required".
  - A used 2024 MiR250 Shelf Carrier ESD listed at €42,500 plus VAT (`listing`, search snippet).
  - Aggregators give $30,000 and $50k-$80k (`search-snippet`; unreliable).
  - Bundle anchor: an IMR250 (MiR250 with CRX-10iA/L) at $159,615 on a distributor listing (`search-snippet`; the page was blocked).
  - Our estimate for a UR12e on a MiR250 with ER-FLEX or MC250 top module, charger, gripper and commissioning: $140k-$200k (`estimate`). It is based on the IMR250 listing and the $44,636 UR12e price.
- **Lead time:** not found. Our estimate is 8-16 weeks for a configured mobile cobot, because of integration and commissioning (`estimate`).
- **Precedent:**
  - Polybot (MiR200 with UR5e) at Argonne's Center for Nanoscale Materials (search snippet).
  - MiR200 with UR5e for chemistry automation (arXiv 2506.11384, search snippet).
  - MC250 in semiconductor fabs (`fetched`).
- **Interface:**
  - REST API over HTTP/JSON (base path /v2.0.0, basic authentication) and a separate MiR Fleet API.
  - The reference sheets for each software version are on the MiR Support Portal, "(Sign in required)" (`fetched`; the authentication detail is from search snippets of the Fleet manual).
  - Any HTTP client works, so Python control is practical; Polybot does it.
  - MiR plans an open VDA 5050 adapter (REST to MQTT); the year isn't stated (`fetched`).
  - Raw log export format: not found.
- **Made in / US presence:**
  - Denmark (Odense; HQ shared with UR since 2024, per a search snippet). The country of manufacture isn't stated on the pages read.
  - Sold through partners in "250+ places". The US entity isn't described.
- **Contact route:**
  - Partners: https://mobile-industrial-robots.com/get-in-touch/partner
  - Quote button on https://mobile-industrial-robots.com/products/robots/mir250
  - Enabled Robotics: https://www.enabled-robotics.com/
- **Ask:**
  1. Price and lead time for an ER-FLEX or MC250 with a UR12e and with a UR7e, including charger, docking markers and the OEM DC control box. Will education pricing apply in 2027?
  2. What placement repeatability does the arm achieve at a station after docking, with and without marker calibration? A search snippet says ER-VISION calibrates "to 1 mm". We need this to size holder chamfers and fixtures.
  3. Can we get the REST API documents and log exports without a portal sign-in? Can the robot and fleet run on an isolated lab network with no cloud link?
  4. What are the battery chemistry and charger siting requirements? Please confirm there's no hazardous-location rating, and tell us what the MiR250 Risk Assessment Guide assumes about the environment.

## 3. UR and MiR sales channel for Utah and the Mountain West

- **Who:** no UR or MiR partner with a Utah office was confirmed.
  - **Applied Automation (Applied Industrial Technologies), West Coast region:** "locally known as Olympus Controls". It serves Washington, Oregon, California, Montana, Idaho, Nevada, Utah, Wyoming, Colorado, New Mexico and others, and carries UR (UR technology filter, UR Core and Advanced training) (`fetched`).
  - **Olympus Controls (Sherwood, OR):** calls itself "a proud subsidiary of Applied Automation" (`fetched`). A search snippet says MiR's directory lists it as a MiR partner; unverified, because the directory loads no names without scripts.
  - **AFS (Automation & Factory Solutions, a SunSource company):** lists Universal Robots and MiR among its brands. Its nearest branch is Phoenix, AZ (`fetched`).
  - **Productivity Inc.:** has a Salt Lake City regional office and sells "industrial robots and collaborative robots", but the brands aren't stated (`fetched`).
  - **Vention (online; Montreal-based, not verified this session):** posts prices and next-day shipping for the UR12e, FANUC CRX and OnRobot (`fetched`).
- **Price / lead time:** set by the distributor; see sections 1 and 2.
- **Precedent:** Applied's West region page shows UR training only in Kent, WA and Sherwood, OR (`fetched`), so training is likely out of state.
- **Interface:** not applicable.
- **Made in / US presence:** US companies, except Vention (Canada; not verified).
- **Contact route:**
  - https://olympus-controls.com/get-in-touch/
  - https://www.appliedindustrialautomation.com/regions/west-coast/
  - https://afsautomation.com/
  - https://productivity.com/company/locations/utah/
  - https://vention.com/
- **Ask:**
  1. Who holds the UR and MiR territory for Utah County, and will they install and service on site?
  2. Can one partner quote the arm, base, gripper, tool changer and scanners as one package, to cut the vendor count?
  3. Where are the nearest UR and MiR training centers, and are training seats included?

## 4. Standard Bots (US-made arm)

- **Sells** (`fetched`):
  - Spark: 7 kg, 950 mm.
  - Core: 18 kg, 1.3 m.
  - Thor: 30 kg, 2 m.
  - Bolt: "Droid" class, 7 kg, 1.3 m, private beta; its form isn't described.
  - Repeatability isn't stated. The earlier RO1 (18 kg, 1.3 m) was listed at $37,000 (search snippet).
- **Price:** starting at $29,900 (Spark), $39,900 (Core) and $49,900 (Thor) (`fetched`). No education price is shown.
- **Lead time:** "Delivers in 4 weeks" on a standardbots.com form page (`search-snippet`, query "Standard Bots RO1 price $37,000 made in USA API Python ROS 2 lead time"; the exact URL wasn't captured).
- **Precedent:** works with "more than two dozen colleges, universities and trade schools" (`fetched`). No mobile manipulation in a lab was found.
- **Interface:**
  - A Python package on PyPI, "standardbots" ("Standard Bots RO1 Robotics API", version 2.20261027.45) (`fetched`).
  - An education page mentions a developer API, and a ROS 2 driver marked "coming soon" (search snippet).
  - Log export: not found.
- **Made in:** "Designed and assembled in Glen Cove, New York" (`fetched`). **US-made.**
- **Contact route:** https://standardbots.com/
- **Ask:**
  1. Are Core and Thor certified to ISO 10218-1:2025 and UL 1740, and do they have safety-rated I/O for an external interlock chain?
  2. Is there a DC-powered variant, and what is Bolt?
  3. Can external code stream joint and force data and send motion commands? What is the ROS 2 driver's status?
  4. What are the education price and lead time?

## 5. Productive Robotics (US-made arm)

- **Sells:** the OB7 family of 7-axis cobots (search snippets of datasheets and dealer listings):
  - OB7: 5 kg, about 1 m reach, 0.1 mm repeatability.
  - Also OB7-Max 8/12 and OB7-Stretch.
  - A seventh axis can help reach around obstacles into a load-lock (our reasoning).
- **Price:** $24,900-$27,000 on a price aggregator citing US distributors (`search-snippet`; unverified).
- **Lead time:** not found.
- **Precedent:** none found in lab automation.
- **Interface:** no API, SDK or ROS driver was found (search snippets). Not found.
- **Made in:** the datasheets say "designed and manufactured in the USA" (Carpinteria, CA), and the company has a CMTC "Made in California" profile (search snippets). **US-made.**
- **Contact route:** https://www.productiverobotics.com/ (the fetch returned only the title)
- **Ask:**
  1. Is there a documented TCP/IP, Python or ROS 2 interface for external control?
  2. Which safety certifications does it have, and what safety I/O?
  3. What are the price, education discount and lead time, and has it been integrated on a mobile base?

## 6. FANUC (CRX cobots; IMR250 on a MiR250)

- **Sells:**
  - CRX-10iA/L: 10 kg, 1418 mm reach, ±0.04 mm (Vention, `fetched`; FANUC America lists a 39 kg arm, search snippet).
  - The CRX family also includes the 5iA, 10iA, 20iA/L, 25iA and 30iA.
  - The IMR250 is a CRX-10iA/L on a MiR250 (search snippet).
  - **McMaster-Carr lists the "FANUC CRX Arm with R30iB Mini Plus Controller"** (10iA: 10 kg, 1249 mm, McMaster 7714N11). The price didn't render in the fetch (`fetched`). This is relevant to the rule of consolidating on McMaster-Carr.
- **Price:**
  - CRX-10iA/L, part PR-FA-001-0500: $56,931.82 at Vention (`fetched`).
  - IMR250 package: $159,615 (`search-snippet`, query "\"MiR250\" price \"$\" mobile robot cost USD"; howtorobot.com page blocked).
  - A used 2022 CRX-10iA/L at $25,000 (`listing`, search snippet).
- **Lead time:** Vention says "Ships next day" (`fetched`).
- **Precedent:** the IMR250 shows FANUC-on-MiR integration exists. No lab precedent was found.
- **Interface:**
  - Official ROS 2 driver for the CRX series, open source at github.com/FANUC-CORPORATION/fanuc_driver, with "ultra-high-speed control at 1ms" (`fetched`).
  - A search snippet says the "FANUC ROS 2 Interface" is a licensed controller option.
  - Python: not stated.
- **Made in / US presence:** made in Japan; FANUC America is in Michigan. Neither was verified this session. Not US-made.
- **Contact route:**
  - https://www.fanucamerica.com/products/robot/crx-10ia-l
  - McMaster-Carr part 7714N11
- **Ask:**
  1. Is the ROS 2 Interface controller option needed for the open-source driver, and what does it cost?
  2. What are the IMR250's price and lead time, and who integrates it in the Mountain West?
  3. Can McMaster supply the CRX with its controller as a catalog line, and at what price and lead time?

## 7. Clearpath Robotics: Ridgeback research base

- **Sells:** the Ridgeback, an omnidirectional (Mecanum-wheel) indoor base (`fetched`):
  - 100 kg payload, 960 × 793 × 311 mm, 135 kg, 1.1 m/s.
  - A "UR5e Manipulation Package"; Franka and UR10 are listed as accessories.
  - ROS 2 Jazzy drivers and Gazebo.
  - It is still listed and not marked discontinued.
- **Price:** $37,500 on a reseller listing, on backorder (`listing`, search snippet). Clearpath shows only "Get a Quote".
- **Lead time:** not found; the reseller shows backorder.
- **Precedent:** a Ridgeback with a UR5e is the mobile manipulator in a self-driving lab (arXiv 2510.19081, 2025; arXiv 2602.07005 on admittance control; both search snippets).
- **Interface:** ROS 2 Jazzy (`fetched`). ROS bags give open logs (our reasoning).
- **Made in / US presence:** the address is Kitchener, ON, Canada (`fetched`); the manufacturing site isn't stated. The page doesn't confirm its ownership by Rockwell Automation (not verified this session).
- **Contact route:** https://clearpathrobotics.com/ridgeback-indoor-robot-platform/ ("Get a Quote")
- **Ask:**
  1. Is the Ridgeback in production and supported through 2030?
  2. Does it meet ANSI/A3 R15.08-1, or is it a research platform that leaves the whole safety case to the user?
  3. What are the price and lead time with a UR12e package?

## 8. Other lab mobile manipulators (thin: KUKA, Robotnik, Kinova, Omron)

- **KUKA:**
  - The Liverpool "mobile robotic chemist" (Nature 2020, DOI 10.1038/s41586-020-2442-2) used a KUKA KMR iiwa. This comes from the paper; we didn't re-read it this session because Nature redirected to a sign-in.
  - Liverpool's 2024 Nature paper (DOI 10.1038/s41586-024-08173-7) used "KUKA robot agents" that position to "±0.12 mm over any distance of travel", with "no positioning or placement errors" (`fetched` via PMC). It put light curtains on the synthesizer, and the robots carried sample racks to LC-MS and NMR.
  - KUKA's current mobile manipulator lineup, price and US availability weren't checked: the guessed product URLs returned 404 and search was exhausted. Made in Germany (not verified).
- **Robotnik RB-Kairos+** (`fetched`, UR+ page):
  - A UR+ certified mobile base for UR3/UR3e through UR16e, including the UR12e.
  - The base is commanded from PolyScope through a URCap.
  - Price isn't shown ("One-time purchase" license).
  - Made in Spain (not confirmed on the page).
- **Kinova Gen3 and Gen3 lite:**
  - Kortex API in Python and C++ (BSD-3), with Modbus since release 2.3.0 (`fetched`, GitHub).
  - The product pages returned only titles. Price and lab precedents were not found.
  - Made in Canada (not verified).
- **Omron (LD-series AMRs, TM cobot mobile manipulator):** the page fetch returned empty and search was exhausted. Not checked.
- **Contact route:**
  - https://www.universal-robots.com/plus/products/robotnik/rb-kairosplus/
  - https://www.kinovarobotics.com/product/gen3-robots
- **Ask:**
  - Robotnik: ROS 2 support, base payload, battery, R15.08 status, and price with a UR12e.
  - Kinova: price, payload at full reach, and any self-driving-lab installations.

## 9. Robotiq (grippers)

- **Sells:**
  - Hand-E parallel gripper: 50 mm stroke, 20-185 N (search snippet).
  - Hand-E C-10.
  - 2F-85 and 2F-140 adaptive grippers.
  - UR+ kit with a fingertip starter kit and UR coupling (search snippet).
- **Price:** "STARTING AT $4 725 (MSRP)" for the Hand-E, "$ 5 700" for the Hand-E C-10 and "$5 240" for the 2F-85 and 2F-140 (`fetched`, Robotiq buy-direct page). Resellers ask $4,675-$8,416 (`listing`, search snippets).
- **Lead time:** not stated.
- **Precedent:** common on UR arms; Robotiq says every UR10e accessory works on the UR12e (`fetched`). No lab-specific precedent was checked.
- **Interface:** URCap on PolyScope. The UR12e tool connector offers "1x RS-485" (`fetched`), the usual path for the gripper's Modbus RTU. External access needs confirming.
- **Made in:** Canada (Lévis, QC; not verified this session).
- **Contact route:** https://robotiq.com/products
- **Ask:**
  1. Can we have custom or printed fingertips for 10-25 mm coupon holders, with force low enough never to crush a holder?
  2. Can an external Python agent read position and force while the URCap runs?
  3. Is it supported on PolyScope X and the g-Series flange, and what are the lead time and education price?

## 10. OnRobot (grippers and quick changer)

- **Sells:**
  - 2FG7 parallel gripper with a built-in quick changer and an ISO 50 flange (`fetched`).
  - RG2 and RG6 grippers, and the Quick Changer (search snippets).
- **Price:**
  - 2FG7, part ST-RB-028-0010: $4,892.00 at Vention (`fetched`).
  - RG2: £5,698.40 ex VAT at RS UK (`listing`, search snippet).
  - Quick changer kit: £1,334.14 ex VAT at RS UK (`listing`, search snippet).
- **Lead time:** Vention says "Ships next day" (`fetched`).
- **Precedent:** UR+ certified (search snippet); no lab precedent was checked.
- **Interface:** URCap; nothing else was checked.
- **Made in:** Denmark (Odense; not verified). US presence not checked.
- **Contact route:** https://onrobot.com/ (not fetched)
- **Ask:**
  1. Can an external agent read grip force and width?
  2. Is there an actuated changer, so a tool stand can swap tools automatically? The Quick Changer is manual.
  3. Is it supported on PolyScope X and the g-Series?

## 11. SCHUNK (grippers; thin)

- **Sells:** the "Robot PLUS" end-of-arm portfolio. The US site has an online cart and a quote request (`fetched`). Specific cobot gripper models and prices weren't seen.
- **Price / lead time:** not found.
- **Precedent:** not checked.
- **Interface:** not checked.
- **Made in:** Germany (SCHUNK SE & Co. KG on the page); the US subsidiary's location isn't shown.
- **Contact route:** https://schunk.com/us/en ("Your quote request")
- **Ask:** is there a UR+ certified electric parallel gripper for PolyScope X with fine force control, and what are its price and US stock?

## 12. ATI Industrial Automation (tool changers; US)

- **Sells:**
  - QC-11 automatic tool changer (`fetched`):
    - Suggested payload 35 lb; coupled weight 0.54 lb.
    - Patented fail-safe locking, with 240 lb locking force at 80 psi.
    - Six M5 pass-through ports and electrical modules (A15 shown).
    - UR+ certified in 2019, "the first automated tool changer developed in the Americas" to be (search snippet).
  - QC-7 on the UR+ marketplace (search snippet).
- **Price:** not found. Treat any figure as unknown until quoted.
- **Lead time:** not found.
- **Precedent:** UR+ certification (search snippet). No lab precedent was checked.
- **Interface:**
  - The changer locks and unlocks pneumatically. A mobile base has no shop air, so it would need an onboard compressor, air supplied at the dock, or a manual or electric changer (our reasoning).
  - Electrical modules pass tool signals.
- **Made in:** HQ at 1031 Goodworth Dr., Apex, NC, USA (`fetched`). The manufacturing site isn't stated, so US manufacture is likely but unconfirmed.
- **Contact route:** https://www.ati-ia.com/company/requestinfo.aspx
- **Ask:**
  1. Price and lead time for a QC-11 or QC-7 master, three tool plates, electrical modules and a tool stand for a UR12e or g-Series arm.
  2. Is there a changer that needs no compressed air, for use on a mobile base?
  3. What is the country of manufacture, for a domestic-content statement?

## 13. SICK (safety laser scanners)

- **Sells:**
  - nanoScan3 (`fetched`):
    - 80 mm tall.
    - EtherNet/IP CIP Safety, I/O and EFI-pro.
    - safeHDDM detection, with AGV and AMR protection listed.
    - Rated PL d, SIL 2, Type 3 (search snippet of the SICK datasheet).
  - MiR publishes a SICK configuration file for the MiR250 HW 2.0 (`fetched`). The base already uses SICK scanners, though the model isn't named.
- **Price:** on DigiKey (`fetched`, as displayed on 2026-12-09):
  - 1100333 NS3 CORE IO: $3,558.83
  - 1100334 NS3 PRO IO: $4,530.88
  - 1126792: $5,093.09
  - 1126793: $5,317.78
  - 1126794 (EtherNet/IP): $5,757.32
- **Lead time:** DigiKey showed 21 units of 1100333 and 8 of 1100334 in stock (`fetched`).
- **Precedent:** AGV and AMR safeguarding (`fetched`).
- **Interface:** EtherNet/IP CIP Safety, plus measurement data over Ethernet (`fetched`).
- **Made in / US presence:** Germany; US subsidiary not verified this session.
- **Contact route:** DigiKey part pages; https://www.sick.com/us/en/
- **Ask:**
  1. Is there a reference design for a docking station, where a fixed scanner guards the furnace and test-frame zone and switches field sets when the mobile manipulator docks?
  2. Can field sets be switched from UR safety I/O or a safety PLC?

## 14. Banner Engineering (safety scanners; US)

- **Sells:** SX5 safety laser scanners (SX5-B, SX5-B6) (`fetched`):
  - 275° scan.
  - "three independent safety outputs".
  - "70 unique safety zone sets" and encoder inputs.
  - "suitable for horizontal, vertical, and mobile applications".
- **Price:** not shown. It is probably comparable to the SICK nanoScan3 (`estimate`, from the DigiKey SICK prices).
- **Lead time:** not found.
- **Precedent:** the page lists an AGV solutions flyer (`fetched`).
- **Interface:** not checked.
- **Made in:** a US company headquartered in Minnesota (not verified this session; the about-page URL we tried returned 404).
- **Contact route:** https://www.bannerengineering.com/us/en/products/machine-safety/safety-laser-scanners.html
- **Ask:**
  1. What are the price, lead time and DigiKey availability?
  2. Where is the SX5 made?
  3. How does it wire to UR safety I/O and a safety controller in the furnace interlock chain?

## 15. Pilz (blocked)

- The Pilz US scanner page returned 403 (blocked). Pilz sells PSENscan scanners and PNOZmulti safety controllers, from general knowledge and not verified. Nothing else was recorded; ask later through a lab-Pi search.

## Cross-cutting: robot safety standards and the flammable-gas risk assessment

**Standards status on 2026-12-09:**

- **ISO 10218-1:2025 (robots) and ISO 10218-2:2025 (applications and cells)** were published in January 2025 (search snippets).
  - The collaborative content that used to sit in ISO/TS 15066 is folded into the revision.
  - "Collaborative robot" became "collaborative application".
  - ANSI/A3 R15.06-2025 adopts both parts in full and replaces R15.06-2012. Its Part 3 (users) is a national document.
- **The ANSI/A3 R15.08 series is complete** (search snippets):
  - Part 1 covers manufacturers (2020, reaffirmed in 2026).
  - Part 2 covers integrators (2023). A mobile manipulator is an IMR "Type C".
  - Part 3 covers users (2026). It requires users to "conduct a risk assessment, implement and maintain the risk reduction measures … and maintain documentation" (77 pages, $165 from A3).
  - ISO 3691-4 and UL 3100 for AMRs also apply but weren't checked.
- **Product certifications:**
  - UR g-Series: TÜV certified to ISO 10218-1 and UL 1740, PLd Cat. 3 (`fetched`).
  - UR12e: EN ISO 10218-1 and EN ISO 13849-1 PLd Cat. 3 (Vention, `fetched`).
  - UR's intended use: indoor, pollution degree 2. Collaborative applications are "only intended for non-hazardous applications", and explosive atmospheres aren't addressed (`fetched`).
  - We found no hazardous-location rating for either UR or MiR.

**What the risk assessment for this instrument would need** (our reasoning, to confirm with BYU EHS and the integrator; the codes are named but weren't checked this session):

1. **Classify the area first.** Ethylene's lower flammable limit (LFL) is 2.7% and hydrogen's is 4%.
   - Show by design that the robot's operating area is unclassified (NFPA 70 Art. 500/505; NFPA 45, NFPA 55 and NFPA 2 for hydrogen). The design measures are:
     - small gas inventories, in an exhausted gas cabinet
     - welded or face-seal lines with flow-limiting orifices
     - an exhausted reactor enclosure
     - gas detectors interlocked to close the source valves
   - Then neither the arm, the AMR, its 48 V battery nor its charger becomes an ignition source in a classified zone.
2. **List the Type C hazards:**
   - the arm moving while the base moves, and base collisions
   - transfers at 650-800 °C: hot holders, burns, a dropped hot sample
   - pinch points at load-lock doors
   - gas release during loading
   - lost localization
   - battery thermal runaway near gas storage
   - unsafe commands from the AI agent, which has SSH access
3. **Reduce the risks:**
   - The robot never enters the gas enclosure.
   - A hardware interlock keeps the load-lock shut until purge and temperature conditions are met.
   - Each dock has a fixed scanner or light curtain.
   - UR safety planes and speed limits, plus MiR safety fields.
   - The agent is confined to RTDE or ROS 2 inside a locked safety configuration.
   - E-stops on the base and at each station.
   - Gas detection both stops the robot and closes the gas valves.
4. **Keep the R15.08-3 record:** the assessment, the measures, their verification, and a re-assessment whenever the station layout or the operating envelope changes. Start from MiR's Risk Assessment Guide and Cybersecurity Guide (HW 2.0) and UR's safety manual.

## Sources

All read on 2026-12-09.

| URL | How read |
|---|---|
| https://www.universal-robots.com/products/ur12e-cb5/ | fetched |
| https://www.universal-robots.com/products/ur12e-1300/ | fetched |
| https://www.universal-robots.com/products/cb5-oem/ | fetched |
| https://blog.robotiq.com/knowledge/understanding-the-difference-between-ur10e-and-ur12e | fetched |
| https://www.universal-robots.com/products/autonomous-mobile-robots-mir/ | fetched |
| https://www.universal-robots.com/news-and-media/news-center/universal-robots-unveils-gen-7-new-platform-industrial-automation-physical-ai | fetched |
| https://www.therobotreport.com/universal-robots-launches-its-seventh-generation-robot-platform-at-imts/ | fetched |
| https://www.universal-robots.com/distributors/ | fetched |
| https://www.universal-robots.com/2026/teach-the-next-generation-of-automation-talent/ | fetched |
| https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/guide-inst_man_e-series/liabilityAndintended_use.htm | fetched |
| https://www.universal-robots.com/news-and-media/news-center/universal-robots-introduces-its-fastest-ever-cobot-to-enable-unprecedented-performance-in-collaborative-automation/ (rename with the UR15 launch, May 2025) | search snippet, query "UR10e renamed UR12e UR5e renamed UR7e announcement date" |
| https://www.universal-robots.com/products/faq (old names stay on existing units) | search snippet, same query |
| https://universal-robots.com/articles/ur/documentation/product-change-notification-upgraded-controller-for-e-series-robots-on-polyscope-5 (CB5.5 and CB5.6) | search snippet, query "Universal Robots \"CB5\" control box e-Series UR7e UR12e new controller" |
| https://github.com/UniversalRobots/Universal_Robots_ROS2_Driver | fetched |
| https://github.com/UniversalRobots/RTDE_Python_Client_Library | fetched |
| https://vention.com/parts/universal-robots-ur12e-collaborative-robot-arm-3443 | fetched |
| https://vention.com/parts/universal-robots-ur10e-2444 | fetched |
| https://www.roboticscenter.ai/store/product/universal-robots-ur10e (UR10e $49,000, backorder) | search snippet, query "GSA Advantage Universal Robots UR10e OR UR12e price contract" |
| https://cobotcost.pages.dev/vendor/ur10e/ (third-party UR10e price guide) | search snippet, query "Universal Robots UR10e price 2026" |
| https://www.madeinamerica.gov/waivers/nonavailability/6814ff092e75b2ff36a67314 | fetched |
| https://www.highergov.com/contract-opportunity/universal-robots-ur10e-80nssc22811828q-o-b72c4 | fetched |
| https://mobile-industrial-robots.com/products/robots/mir250 | fetched |
| https://mobile-industrial-robots.com/product-documents/mir250-hw-20-sw-2-v1 | fetched |
| https://mobile-industrial-robots.com/news-center/interoperability-the-vda5050-standard-and-mir-s-approach | fetched |
| https://mobile-industrial-robots.com/blog/new-mobile-collaborative-robot-combines-high-payload-autonomous-mobility-and-precision-robotics-arm-to-drive-industrial-automation-to-new-heights | fetched |
| https://www.machinedesign.com/markets/robotics/article/55246756/mir-mir-offers-mobile-cobot-with-heavier-payload | fetched |
| https://mobile-industrial-robots.com/get-in-touch/partner | fetched (no partner names render); also the search snippet listing Olympus Controls, query "Olympus Controls Universal Robots MiR mobile robots distributor Salt Lake City OR Utah office" |
| https://mobile-industrial-robots.com/contacts/contact-a-partner | fetched (no names render) |
| https://mobile-industrial-robots.com/contacts/approved-system-integrators | fetched (no names render) |
| https://www.konicaminolta.com.au/products/robotics/mc250 (MC250 arm options, 186 kg) | search snippet, query "MiR250 UR arm mobile manipulator top module integrator ..." |
| https://thelogisticsworld.com/actualidad-logistica/mir-lanzo-al-mercado-tres-innovaciones-para-el-segmento-de-robots-moviles/ (2026 MiR launches) | search snippet, query "MiR250 successor Mobile Industrial Robots 2026 new AMR launch" |
| https://manualslib.com/manual/1919196/Mir-Fleet.html?page=45 (REST basic authentication) | search snippet, query "MiR REST API documentation robot api v2.0.0 Python MiR250 MiR Fleet" |
| https://www.enabled-robotics.com/ | fetched |
| https://www.universal-robots.com/plus/products/robotnik/rb-kairosplus/ | fetched |
| https://www.stotles.com/explore/notices/44f1ba88-35cd-4f65-93f7-8f67eeee5418/purchase-of-mir250-base-robot | fetched |
| https://howtorobot.com/products-catalog/imr250-industrial-mobile-robot-mir250-and-crx10l (IMR250 $159,615) | search snippet, query "\"MiR250\" price \"$\" mobile robot cost USD"; fetch blocked (403) |
| https://robotomated.com/explore/warehouse/mir250 and https://www.originofbots.com/robot/mir250-by-mobile-industrial-robots-details-specifications-rating | search snippet, same query |
| https://www.machineseeker.ie/mir-mir250+shelf+carrier+esd+und+zubeh%C3%B6r/i-21127667 (used, €42,500) | search snippet, same query |
| https://www.appliedindustrialautomation.com/regions/west-coast/ | fetched |
| https://olympus-controls.com/ | fetched |
| https://afsautomation.com/ | fetched |
| https://productivity.com/company/locations/utah/ | fetched |
| https://ai.motion.com/suppliers/universal-robots/ | blocked (403) |
| https://cnm.anl.gov/pages/polybot (Polybot: MiR200, UR5e, Python) | search snippet, query "Argonne Polybot hardware mobile robot arm UR5e ..."; fetch blocked (403) |
| https://spectrum.ieee.org/autonomous-lab-argonne-polybot | search snippet, same query |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC11602721/ (Nature 2024, DOI 10.1038/s41586-024-08173-7) | fetched |
| https://www.nature.com/articles/s41586-020-2442-2 (Nature 2020, KUKA KMR iiwa) | blocked (sign-in redirect); the hardware is from the paper as previously read |
| https://arxiv.org/abs/2510.19081 | fetched (abstract only); Ridgeback and UR5e hardware from a search snippet, query "mobile manipulator self-driving laboratory MiR UR5e ..." |
| https://arxiv.org/pdf/2506.11384 (MiR200 with UR5e) | search snippet, same query |
| https://researchwith.montclair.edu/en/projects/mri-acquisition-of-a-multimodal-collaborative-robot-system-mcros--2/ (an NSF MRI-funded mobile manipulator for hazardous chemistry; vendors not named) | search snippet, query "NSF MRI award abstract mobile manipulator ..." |
| https://standardbots.com/ | fetched |
| https://pypi.org/pypi/standardbots/json | fetched |
| standardbots.com pages (RO1 $37,000; "Delivers in 4 weeks") | search snippet, query "Standard Bots RO1 price $37,000 made in USA API Python ROS 2 lead time" |
| https://www.walkerindustrial.com/v/vspfiles/pdf/datasheet/ProductiveRobotics/OB7-data.pdf, https://www.cmtc.com/made-in-california-profile/productive-robotics, https://cobotcost.pages.dev/vendor/productive-robotics-ob7/ | search snippets, query "Productive Robotics OB7 price made in USA Carpinteria cobot API" |
| https://www.productiverobotics.com/ | fetched (title only) |
| https://vention.com/parts/fanuc-crx-10ial-collaborative-robot-arm-1922 | fetched |
| https://www.mcmaster.com/products/robot-arms/manufacturer-model-number~10ia/ | fetched (price not rendered) |
| https://www.fanucamerica.com/solutions/ros-2-driver | fetched |
| https://www.fanucamerica.com/products/robot/crx-10ia-l and https://surplusrecord.com/listing/fanuc-crx-10ia-l-collaborative-robot-only-6-hours-excellent-2022-1050122/ | search snippets, query "FANUC CRX-10iA/L price USD collaborative robot ROS 2 driver FANUC America 2025" |
| https://clearpathrobotics.com/ridgeback-indoor-robot-platform/ | fetched |
| https://www.roboticscenter.ai/store/product/clearpath-robotics-clearpath-ridgeback ($37,500, backorder) | search snippet, query "Clearpath Ridgeback discontinued OR ..." |
| https://github.com/Kinovarobotics/kortex | fetched |
| https://www.kinovarobotics.com/product/gen3-robots and https://www.kinovarobotics.com/ | fetched (title only) |
| https://www.kuka.com/en-us/products/mobility/mobile-robots/kmr-iisy and https://www.kuka.com/en-us/products/mobility/mobile-robots | fetched, 404 (guessed URLs) |
| https://automation.omron.com/en/us/products/family/LD | fetched (empty) |
| https://palletizing.robotiq.com/buy-robotiq-grippers-direct-adaptive-plug-and-play-cobot-grippers | fetched |
| https://www.universal-robots.com/plus/products/robotiq/hand-e and https://reach.dog/shop/thinkbot-solutions-llc/products/robotiq-hand-e | search snippets, query "Robotiq Hand-E gripper price USD UR+ kit buy online" |
| https://vention.com/parts/onrobot-2fg7-2-finger-parallel-gripper-1240 | fetched |
| https://uk.rs-online.com/web/p/robot-grippers/0122635 (RG2 and quick changer, GBP) | search snippet, query "OnRobot 2FG7 OR RG2 gripper price USD Quick Changer UR kit vention" |
| https://schunk.com/us/en | fetched |
| https://www.ati-ia.com/products/toolchanger/QC.aspx?ID=QC-11 | fetched |
| https://www.universal-robots.com/news-and-media/news-center/universal-robots-certifies-ati-s-new-automated-tool-changer | search snippet, query "ATI Industrial Automation QC-11 ..." |
| https://www.digikey.com/en/product-highlight/s/sick/nanoscan3-laser-scanner | fetched |
| https://cdn.sick.com/media/docs/5/75/075/Product_information_nanoScan3_en_IM0087075.PDF (PL d, SIL 2) | search snippet, query "MiR250 safety ISO 3691-4 ANSI R15.08 PL d SICK nanoScan3 certification" |
| https://www.bannerengineering.com/us/en/products/machine-safety/safety-laser-scanners.html | fetched |
| https://www.bannerengineering.com/us/en/company/about-banner.html | fetched, 404 |
| https://www.pilz.com/en-US/products/sensor-technology/safety-laser-scanner | blocked (403) |
| https://www.automate.org/robotics/industry-insights/ansi-a3-publish-revised-r15-06-industrial-robot-safety-standard, https://webstore.ansi.org/standards/ria/ansia3r15062025, https://www.mmh.com/article/iso-updates-industrial-robot-safety-standards-2025/Safety | search snippets, query "ISO 10218-2:2025 published ISO/TS 15066 incorporated ..." |
| https://blog.ansi.org/ansi/ansi-a3-r15-08-2-2023-industrial-mobile-robots/ | search snippet, query "ANSI/A3 R15.08-2 2023 ..." |
| https://blog.ansi.org/ansi/ansi-a3-r15-08-3-2026-industrial-mobile-robot/, https://www.robotics247.com/article/a3-announces-r15.08-part-3-safety-standard-for-industrial-mobile-robot-users-is-now-available, https://blog.ansi.org/ansi/ansi-a3-r15-08-1-2020-r2026-mobile-robot-safety/ | search snippets, query "\"R15.08-3\" 2026 industrial mobile robots users published ANSI A3" |
