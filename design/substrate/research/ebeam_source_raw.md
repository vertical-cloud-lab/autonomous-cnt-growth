# E-beam source (BOM line 6) and e-beam power supply with sweep (BOM line 7): raw research notes

Research date: 2026-12-12. Web pages and public PDFs only. No vendor was contacted, no quote or contact form
was submitted, no sign-in was used and no captcha was hit. Downloaded PDFs were read for checks only and are
not committed.

**How to read this file.** A number is **read** when it was copied from the cited page or drawing. It is
**inferred** when it is my own calculation or judgment; those are marked "(inferred)". None of the e-beam guns
or HV supplies has a public list price; every vendor sells them by quote only. The price ranges below are
**estimates** built from US federal purchase records on usaspending.gov. The feedthroughs and crucibles do have
listed web prices, read on 2026-12-12.

Chamber assumed (from the coordinator):

- 10 in. CF (DN200CF) 6-way cross: 8 in. OD tube, 7.50 in. (190.5 mm) center-to-face, 15.0 in. (381 mm)
  face-to-face, bore about 195 mm.
- The Thermionics drawing below shows its gun inside a 7.83 in. (198.9 mm) ID tube. That matches an 8 in. OD
  tube with a 0.083 in. wall (inferred).
- Measure the real cross bore before freezing the design.

## 1. Does a 4-pocket gun fit in the 10 in. CF cross? (summary; all fit conclusions inferred from the cited drawings)

| Candidate | Mounting | Fits the 10 in. CF cross? |
|---|---|---|
| Telemark 244/246/249, 4 x 7 cc (base-mounted) | On the bottom flange, inside the bottom arm | **No.** The body is 163.45 x 100.48 mm (191.9 mm diagonal). It is 182.22 mm long including the coil connector, and the rear water fittings add 22.7 to 51.4 mm. The bore is 195 to 199 mm. |
| Same, raised into the central volume on a pedestal, long axis along one side arm | Pedestal from the bottom flange | **Yes, if the pedestal is at least 105 to 107 mm tall** above the bottom flange face, so the gun's base sits no lower than about 84 mm below the cross center. At that height the 100.5 mm wide body fits inside the side arm's circular section, and the coil connector and water fittings run into the side arm. The pocket top then sits 2 to 4 mm below the cross center, and the top of the body about 9 mm above it. Not checked in CAD. With a lower pedestal (92 mm, base level with the bottom of the side arms), clearance is only 1.5 to 3.5 mm per side, which is too tight. |
| Thermionics HCL 4 x 7 cc linear gun on a 10.0 in. OD CF source flange | Horizontal, on one side port | **Yes, by design.** The vendor drawing shows it inside a 7.83 in. ID tube. With the minimum flange-to-pocket distance D = 8.5 in. plus the 7.0 in. crucible rail, the reach is 393.7 mm against 381 mm face-to-face. So add a 1.0 in. (25.4 mm) long 10 in. CF spacer on the gun side; that puts the pocket on the cross axis with about 12 mm to spare at the far flange. Alternatively, give the opposite port at least 13 mm of extra depth. Check the gun's posted STEP file against the actual bore (the drawn tube is 2 to 4 mm bigger than 195 mm). |
| Ferrotec Temescal 1CK SuperSource with a 4 x 7 cc crucible | Base mount | **No.** The body is 249 mm long (plus 44 mm of fittings) and 145 mm wide. |
| BeamTec EB M-6 II, 4 x 8 cm3 | Base mount | **No.** It is 250 mm long. |
| BeamTec EBL6-407-UHV, 4 x 7 cm3 | ISO160CF or ISO200CF horizontal flange | **Unknown.** No dimensions are published. It is the only flange-mounted 4 x 7 option seen that might suit the 8 in. CF cross. |
| Telemark 224-63, 4 x 4 cc, 4 kW | 6 in. CF side flange | Fits by design on a side port through a 10 in. to 6 in. CF reducer. Use it only if 4 cc pockets are acceptable. |

For the 8 in. CF cross (6 in. tube), the HCL is out because it needs a 10 in. flange. The Telemark 244 might fit
the central volume on a pedestal, but it would be very tight (inferred, not checked).

## 2. Line 6: e-beam source

### 2.1 Recommended: Thermionics HCL linear e-gun, 4 pockets x 7 cc, 6 kW, on a 10.0 in. OD CF source flange

- **vendor / manufacturer:** Thermionics Laboratory, Inc. (sells direct).
- **manufacturer_pn:** **HCL-0607-4, inferred.**
  - The flyer pattern is "HCL-0607-X", where X is the pocket count (7 cc, 6 kW, 3 to 6 or more pockets).
  - The Z-series page lists HCL-0607-X-ZST-M (manual indexing) and HCL-0607-X-ZST-MS (stepper-motor indexing, the
    one that suits autonomous use).
  - The page also shows "/XXX" option suffixes; the suffix for the 10 in. flange version is not published.
    Confirm the full PN at quote.
- **links:**
  - Series: https://thermionics.com/uhv-products/high-capacity-hc-series-multiple-crucible-linear-e-guns/
  - Z-series: https://thermionics.com/uhv-products/hcl-e-gun-7cc-10cc-and-15cc-z-series-crucible-indexing-translator/
- **drawing (read):** https://thermionics.com/wp-content/uploads/2024/02/HCL_4_POCKET_7cc_MANUAL_ACTUATED_10.0_O.D._SOURCE_FLANGE_2024.pdf
  - Titled "HCL 4-POCKET e-GUN 7cc, 10.0" O.D. C.F. SOURCE FLANGE, MANUAL CRUCIBLE INDEXING".
  - Flange OD 9.97 in. (253.3 mm). The gun is drawn inside a 7.83 in. ID tube.
  - Gun body 4.8 in. (120.7 mm) wide.
  - Flange face to working pocket: "9.06 in. SHOWN, 'D' 8.5 in. MIN." (230.1 mm as drawn; 215.9 mm minimum).
  - The crucible rail extends 7.0 in. (178.3 mm) beyond the working pocket.
  - The top of the crucible is 0.14 in. (3.6 mm) above the flange centerline.
  - Air side 17.0 in. (432 mm); the indexing handle sits at 9.3 in. or 15.3 in. for the 4th or 1st pocket
    (6.0 in. of travel).
  - Weight 56 lb (25.4 kg).
  - The drawing's parts list includes a 2.75 in. CF medium-current feedthrough, a 1.33 in. CF 4-pin
    instrumentation feedthrough, a manual indexer and VCR water fittings. One BOM item reads "10kW HCL e-GUN,
    4-POCKET 10cc", which looks like a template error.
- **mounting text (read):** "Standard mounting is on a 12″ O.D. CF flange... Mounting on a 10″ O.D CF flange on
  15cc and smaller."
- **specs (series page and flyer, read):**
  - 270° deflection, permanent-magnet beam positioning, XY sweep coils included.
  - Maximum 15 kW, -6 to -15 kV, 0 to 1 A. The 0607 model is rated 6 kW.
  - Filament 700 W (page); "12 VAC 60A" (flyer).
  - Cooling water: 3 gpm at 25 psi pressure difference (page); 2 gpm (flyer). The two disagree.
  - Metal-sealed UHV, 2e-11 Torr measured. Bakeout 230 °C, or 200 °C for the Z-series.
  - STEP files are posted on the product page.
- **price:** $25,000 to $45,000 new, **estimate, low confidence.** The site is quote-only; its cart shows a $0 or
  $1 placeholder.
  - The nearest public figure is an Army Research Laboratory purchase of a Thermionics "electron beam
    evaporation source": $24,165, 2012-12-10, PIID W911QX13P0020 on usaspending.gov. The model is not stated.
  - Scaled to 2026 and adjusted for the motorized Z-series option (inferred).
- **lead time:** not published.
- **utilities it needs:** two HV/filament conductors, sweep, a thermocouple or instrumentation line and water,
  all through feedthroughs on its own flange.

### 2.2 Alternative: Telemark Model 244, 4 pockets x 7 cc, 6 kW, base mount (no flange)

- **vendor / manufacturer:** Telemark (sells direct).
- **manufacturer_pn (read):**
  - **244-28**, bottom drive (drawing assembly 244-9928-1).
  - **244-27**, side drive (244-9927-1). The side drive may suit a pedestal mount better because its shaft
    can run along a side arm (inferred).
- **link:** https://telemark.com/electron-beam-sources/r-and-d-multi-pocket-sources/ (Telemark has no per-model
  page).
- **drawing (read), R244-0001:** https://telemark.com/wp-content/uploads/Drawings-Model-244-E-Beam-Source.pdf
  - Body 6.435 x 3.956 in. (163.45 x 100.48 mm); 7.174 in. (182.22 mm) long including the coil connector.
  - The 3/8 in. tube water fittings protrude 2.025 in. (51.44 mm) at the rear.
  - Overall height 3.660 in. (92.96 mm). Pocket top 3.210 in. (81.53 mm) above the base.
  - Mounting tabs: 4 holes of 0.220 in. (5.59 mm) on a 3.950 x 4.320 in. (100.33 x 109.73 mm) pattern.
- **manual (read):** https://telemark.com/wp-content/uploads/Manual-Model-244-264-273-274-294-E-beam-Source.pdf
  - 6 kW, -6 to -10 kV, 0 to 500 mA at 10 kV, 270°, permanent magnet.
  - Filament 600 W maximum (50 A at 12 VAC).
  - Sweep coils ±1.5 A. Coil resistance 7.5 ohm lateral and 9.5 ohm longitudinal (the web page says 8.5 and 7.5).
  - Water: 2 gpm minimum at 60 °F; the manual adds 60 to 70 °F, 60 psi, through a 3/8 in. line.
  - Rated for 1e-7 Torr.
  - It needs two HV feedthroughs "rated at 15 kV @ 70 amps", an 8-pin octal sweep feedthrough, water, a 1/4 in.
    rotary feedthrough for the drive, and #6 AWG wire from the feedthroughs to the filament transformer.
  - Installation kit 244-0723-1 includes HV lead kit 273-0038-1 (no price found).
- **price:** $9,000 to $19,000 new for the source alone, **estimate**, from NASA purchases from Telemark (award
  pages at https://www.usaspending.gov/award/CONT_AWD_<PIID>_8000_-NONE-_-NONE-/):
  - Model 264 4-pocket source: $9,542.62, 2015-08-19 (NNG15LK86P).
  - Model 276-12: $11,800, 2020-04-20 (80NSSC20P0987).
  - Unspecified "electron beam source": $19,295, 2020-12-10 (80NSSC21P0476), and $19,250, 2022-03-10
    (80NSSC22PA260).
- **lead time (read):** "normally delivered in one-two weeks ARO".
- **related items with listed prices (read 2026-12-12):**
  - Feedthrough Kit, Bottom Drive, 2-3/4 CFF, **275-0703-3, $3,400**, in stock:
    https://telemark.com/shop/feedthroughs/feedthrough-kits/feedthru-kit-bottom-drive-2-3-4-cff/
    It contains two 275-0001-3 HV feedthroughs, a 275-0002-3 1/4 in. rotary feedthrough, a 275-0003-4 water
    feedthrough and a 275-0008-3 8-pin octal feedthrough.
  - Feedthrough Kit, UHV, 2-3/4 CFF, 275-0705-3, $3,100:
    https://telemark.com/shop/feedthroughs/feedthrough-kits/feedthru-kit-uhv-2-3-4-cff/
  - Spare crucible for the 244/246, $1,000:
    https://telemark.com/shop/e-beam-source/crucibles/eb-source-crucible-244-246/
- **chamber parts this needs (not priced here):**
  - Five 2.75 in. CF ports for the kit; the cross has none, so put them on a 10 in. CF multiport flange
    (inferred).
  - A pedestal of about 105 to 107 mm (see section 1).
  - A drive-shaft extension through the pedestal if 244-28 is used.
- **variants (read):**
  - 246-28: bolt-through with integral feedthroughs and a quad-ring seal. 246-9928-1 is the 1 in. bolt version
    and 246-9928-2 the 1.25 in. bolt version. It needs a chamber floor 1.00 ± 0.25 in. thick right under the gun,
    with 9.865 in. (250.6 mm) of air side below it.
    https://telemark.com/wp-content/uploads/Drawings-Model-246-E-Beam-Source.pdf
  - 249-28: near UHV (1e-9 Torr), ferrofluid rotary drive, external assembly on a 4.5 in. CF flange.
    249-9928-1 has VCR fittings and 249-9928-2 has CF fittings. Chamber floor 1.08 ± 0.25 in. Pocket top
    3.230 in. (82.04 mm). Rear fittings 22.73 mm (CF) or 51.13 mm (VCR).
    https://telemark.com/uhv-e-beam-sources/near-uhv-multi-pocket-sources/ and
    https://telemark.com/wp-content/uploads/Drawings-Model-249-E-Beam-Source.pdf

### 2.3 Other candidates checked

- **Telemark 224-63:** 4 x 4 cc, 4 kW, side-mounted on a 6 in. CF flange (drawing R224-0063-5, assembly
  224-9963-5), with an in-vacuum reach of 11.06 in. (281 mm).
  https://telemark.com/wp-content/uploads/Drawings-Model-224-E-Beam-Source.pdf
  The pocket position relative to the reach was not extracted. A fallback if 4 cc pockets are acceptable.
- **Telemark 221:** 4 x 2 cc, 3 kW. Too small.
- **Telemark 265:** replaced by the 264 (10 kW, 4 x 25 cc or 8 x 7 cc), per the model tree:
  https://telemark.com/wp-content/uploads/telemark-e-beam-source-model-tree-1.pdf
- **Telemark 528, 575 and 578:** larger UHV linear sources.
- **Ferrotec Temescal STIH-270-1CK SuperSource:** side drive 0715-9134-0, bottom drive 0715-9144-0, 4 x 7 cc
  crucible 0715-9284-0, 4-pocket cover 0715-9303-0, feedthrough kit 0503-0201-1.
  - 8 kW, 4 to 10 kV, 23.5 lb.
  - Water 2.75 gpm, 100 psi maximum inlet, 50 psi minimum pressure difference.
  - Filament 70 A at 12 VAC. It needs two HV feedthroughs rated 12 kV at 70 A.
  - Too big: 9.82 in. long plus 1.75 in. of fittings, 5.70 in. wide.
  - https://e-beam.ferrotec.com/products/e-beam-guns/standard-multi-pocket-e-guns and datasheet
    https://e-beam.ferrotec.com/wp-content/uploads/sites/7/Tem1CKGunDS080810.pdf
  - The EV M-6 and EV M-8 have no specs online; the EV M-4 and EV S-6 were not found.
- **Lesker KL6:** 5 or 10 kW, 4 to 10 kV, 4 x 8 cc (crucible EVCEB-4) or 6 x 4 cc (EVCEB-22), with an M.A.P.S.
  supply. Only a Major Components Sheet exists:
  https://www.lesker.com/newweb/Vacuum_Systems/pdf/MCS/13-134-MCS-SY-KJLCKL6E-BeamSource.pdf
  It is sold inside Lesker's PVD 75 system; there is no standalone PN or price. Lesker sells no standalone
  e-beam guns or supplies online. The EVCEB-4 liner page reads "7CC POCKET VOL, 4.4CC LINER VOL", $92.00 US.
- **BeamTec** (https://www.beamtec.de/en/uhv-evaporators/):
  - EBL6-xxx-UHV linear: 6 kW, 5 to 10 kV, ±1 A coils, on an ISO160CF or ISO200CF horizontal flange carrying the
    HV, magnet, water and shutter feedthroughs. The 4 x 7 cm3 option is "-407". No dimensions or price found.
  - EB M-6 II (4 x 8 cm3): 130 x 112 x 250 mm, too long.
- **Thermionics HM2 rotary R0607-4:** 6 kW, 4 x 7 cc, water 3.0 gpm at 70 psi (50 psi minimum pressure
  difference), filament 12 VAC 60 A. No dimensions extracted.
  https://thermionics.com/uhv-products/uhv-products-rotary-pocket-e-gun/
- **PVD Products:** no standalone source found.

## 3. Line 7: e-beam HV power supply and sweep

Pair the supply with the gun vendor:

- Telemark 244 gun: Telemark ST-6 plus Telemark Digital Sweep.
- Thermionics HCL gun: Thermionics SVA-6 plus a Thermionics sweep controller. The SVA-6 matches the ST-6 spec for
  spec (read on both pages), so the ST-6 should also drive the HCL (inferred).
- Filament: the 244 draws up to 50 A and the HCL is rated 60 A maximum. The ST-6 and SVA-6 give 40 A, with 50 A
  optional. Order the 50 A option and confirm it at quote (inferred).

### 3.1 Recommended: Telemark ST-6 solid-state supply, 208 V, 10 kV, part 107-9961-1

- **links (read):**
  - Page: https://telemark.com/e-beam-power-supplies/solid-state/
  - Manual: https://telemark.com/wp-content/uploads/Manual-ST-Series-E-Beam-Source-Power-Supply.pdf
  - Brochure: https://telemark.com/wp-content/uploads/Brochure-E-beam-Source-Power-Supplies.pdf
- **part numbers (read):**
  - 107-9961-1: 0 to -10 kV, 0 to 600 mA, 208 V.
  - 107-9951-1: 8 kV, 750 mA option.
  - 107-9964-1: 400 V CE version.
- **specs (manual, read):**
  - HV supply: 5U, 8.73 x 19.00 x 23.58 in. (221.7 x 482.6 x 598.9 mm), 56 lb (25.4 kg).
  - Input: 198 to 220 VAC three-phase, 50/60 Hz, 23 A (the 400 V version draws 12 A); 10 AWG 4-conductor mains.
  - ST controller 107-0500-1: 1U, 4 lb.
  - Filament output transformer 105-0012-5: 4.63 x 6.31 x 15.42 in. (117.6 x 160.3 x 391.7 mm), 5.5 lb, mounted
    near the chamber. Filament output 0 to 40 A, 50 A optional.
  - Cable kit 122-5104-1: HV output cable 122-3105-2-15 (15 ft, RG coax) and filament power cable 122-3103-2-15
    (15 ft). The HV cable ends are configured to suit the feedthroughs. Whether the kit ships with 107-9961-1 is
    not confirmed.
  - No sweep is included.
- **price:** $20,000 to $28,000 new, **estimate**, from these records:
  - NASA paid $21,995 on 2016-07-07 for an ST-6 plus an HV grounding probe and the TT/ST remote (NNG16LP13P).
  - NASA paid $29,850 on 2026-08-05 (80NSSC26P1207) and $29,850 on 2026-10-08 (80NSSC26P1151), each titled
    "TO PROCURE A HIGH-VOLTAGE POWER FOR E-BEAM TOOLS".
  - The July 2026 NASA sole-source notice 80NSSC26938359Q is probably the same purchase (that link is
    inferred): https://app.govly.com/public/opportunities/16847545
    It listed a solid-state supply (-8 kV/750 mA or -10 kV/600 mA), remote 123-1130-2-15, grounding probe
    110-0016-1 and a Model 861 deposition controller.
- **lead time:** 8 to 10 weeks, from that notice (read).

### 3.2 Sweep for the ST-6: Telemark Digital Sweep

- **links (read):** https://telemark.com/e-beam-power-supplies/sweep-controllers/ and manual
  https://telemark.com/wp-content/uploads/Manual-Digital-E-Beam-Sweep.pdf
- **specs (read):** 2U, 9 3/8 in. deep, 10.6 lb (4.8 kg). Input 90 to 264 VAC single-phase, 0.4 A. Output
  ±1.5 A per channel into less than 15 ohm, which suits the 244's coils. A Programmable Sweep with a ±3 A
  option also exists.
- **part numbers:** the pack list shows chassis 135-0600-1, handheld 135-0501-1 and cable kit 122-4002-4. **The
  top-level orderable PN was not found.**
- **price:** $3,500 to $6,000, **estimate.** NASA paid $3,550.83 on 2015-12-03 for a stand-alone digital sweep
  (NNG16PC42W).

### 3.3 Alternatives

- **Thermionics SVA-6** (single-vendor pairing for the HCL gun):
  https://thermionics.com/uhv-products/electron-beam-6-kw-power-supply/
  - Its specs, dimensions, weights and 40 A filament output are identical to the ST-6 (read).
  - Orderable PN not recorded. No price found; assume the same as the ST-6 (inferred).
  - Sweep controllers:
    https://thermionics.com/ultra-high-vacuum-products/electron-beam-guns/electron-beam-gun-sweep-controllers-and-monitors/
- **Ferrotec CV-6SLX:** https://e-beam.ferrotec.com/products/e-beam-power-supplies/cv-6slx-electron-beam-power-supply/
  - SKUs: 0620-9600-2 (208 V, single gun control plus install kit), 0620-9600-0 (208 V, GUI), 0620-9600-3 and
    0620-9600-1 (400 V).
  - Output 0 to 10 kV, 0 to 600 mA.
  - Input 208 VAC (+10%/-5%), 60 Hz, 30 A, three-phase delta (4 wire).
  - Power module 8.75 x 19 x 23 in. (222 x 483 x 584 mm), 55 lb.
  - Filament supply: input 220 VAC single-phase, 6.25 A; output 10 VAC, 50 A, at 28.5 kHz; 6.6 x 6.0 x 11 in.,
    10 lb.
  - Sweep goes through Ferrotec's TemEBeam EBC controller; no public SKU or price.
  - Price: $25,000 to $40,000 including a controller, **estimate.** NASA paid $30,870 on 2023-04-25 for a
    Ferrotec "power supply and controller for e-beam evaporator" (80NSSC23PA971). The Navy (NRL) paid $15,673
    on 2025-09-16 for a spare Genius controller (N0017325P0375).
- **Telemark TT-6** (tetrode tube): 6 kW, 750 mA at 8 kV, -6 to -8 kV, 19 in. rack. An older design that turns
  up on the used market; no price captured. https://telemark.com/e-beam-power-supplies/tetrode-tube/

## 4. HV feedthroughs, cover and cable

The Telemark source manual asks for two HV feedthroughs "rated at 15 kV @ 70 amps", wired with #6 AWG. Telemark's
own CF feedthrough is rated 12 kV / 70 A, so ask Telemark which rating applies. The Ferrotec 1CK asks for
12 kV / 70 A. The Thermionics HCL carries its own feedthroughs on its source flange.

| Item | Vendor PN | Rating | Flange | Price (read 2026-12-12) | Link |
|---|---|---|---|---|---|
| HV feedthrough (need 2) | Telemark 275-0001-3 | 12 kV / 70 A, with coating shield | 2.75 in. CF | $1,000 each, in stock | https://telemark.com/shop/feedthroughs/hv/hv-feedthru-2-3-4-cff/ |
| Dual-pass HV feedthrough, 8 AWG | Telemark 275-0019-1 | 12 kV / 70 A | 2.75 in. CF | $1,100 | https://telemark.com/shop/feedthroughs/hv/dual-pass-hv-feethru-cff-8awg/ |
| HV cover assembly, 2-pass | Telemark 275-0212-2 | - | 2.75 in. CF | $625 | https://telemark.com/shop/feedthroughs/hv/hv-cover-assembly-2-3-4-cff-2-pass/ |
| HV cover assembly, 1-pass | Telemark 275-0211-2 | - | 2.75 in. CF | $925 | https://telemark.com/shop/feedthroughs/hv/hv-cover-assembly-2-3-4-cff-1-pass/ |
| Power feedthrough, 2 conductors (0.25 in. Cu) | Lesker EFT1223253 | 12 kV, 185 A per conductor, no coating shield | DN40CF | $235.00 US; availability "KJLC will contact you." | https://www.lesker.com/feedthroughs/power-feedthroughs/part/eft1223253 |
| Power feedthrough, 1 conductor | Lesker EFT1213253 | 12 kV, 185 A | DN40CF | $160.00 US | https://www.lesker.com/feedthroughs/power-feedthroughs/part/eft1213253 |
| Water feedthrough | Telemark 275-0003-4 | - | 2.75 in. CF | $450 | https://telemark.com/shop/feedthroughs/water/water-feedthru-assy-2-3-4-cff/ |
| Rotary feedthrough, 1/4 in. | Telemark 275-0002-3 | - | 2.75 in. CF | $375 | https://telemark.com/shop/feedthroughs/rotary/rotary-1-4-feedthru-2-3-4-cff/ |
| Water flow switch (interlock) | Telemark 271-0831-3 | - | - | $550 | https://telemark.com/shop/feedthroughs/water/water-flow-switch/ |
| HV and filament cables, 15 ft | Telemark cable kit 122-5104-1 (122-3105-2-15 HV, 122-3103-2-15 filament) | - | - | not found | ST manual (above) |

- Lesker also lists 14 kV, 50 A options (EFT1223093 with two conductors, EFT1213093 with one) on DN40CF; prices
  not recorded.
- MDC 9452023 (12 kV, 150 A, 2-pin, 2.75 in. CF, $451.50) and MDC 9452102 (15 kV, 70 A, 2-pin, water-cooled,
  $563.85) come from search-result snippets only. Their product pages returned 404, so they are unverified.

## 5. Federal purchase records used for the estimates (usaspending.gov, public)

| Agency | Date | Amount (USD) | Recipient | What (as recorded) | PIID |
|---|---|---|---|---|---|
| NASA | 2015-08-19 | 9,542.62 | Telemark | Model 264 4-pocket source plus shipping | NNG15LK86P |
| NASA | 2020-04-20 | 11,800 | Telemark | Model 276-12 (10 kW, 6 x 15 cc, integral feedthrough, arc suppression) | 80NSSC20P0987 |
| NASA | 2020-12-10 | 19,295 | Telemark | "electron beam source" | 80NSSC21P0476 |
| NASA | 2022-03-10 | 19,250 | Telemark | "electron beam source" | 80NSSC22PA260 |
| Army (ARL) | 2012-12-10 | 24,165 | Thermionics | "electron beam evaporation source" | W911QX13P0020 |
| NIST | 2018-08-20 | 13,729 | Thermionics | "UHV silicon e-gun" (a different product) | not recorded |
| NASA | 2016-07-07 | 21,995 | Telemark | ST-6, HV grounding probe and TT/ST remote | NNG16LP13P |
| NASA | 2026-08-05 | 29,850 | Telemark (as recorded in my notes; confirm on the award page) | "TO PROCURE A HIGH-VOLTAGE POWER FOR E-BEAM TOOLS" | 80NSSC26P1207 |
| NASA | 2026-10-08 | 29,850 | same | same title | 80NSSC26P1151 |
| NASA | 2015-12-03 | 3,550.83 | Telemark | stand-alone digital sweep | NNG16PC42W |
| NASA | 2012 | 16,200 | Telemark | "electron beam power supply" | not recorded |
| Commerce | 2008 | 22,900 | Telemark | "electron beam power supply" | not recorded |
| NASA | 2023-04-25 | 30,870 | Ferrotec | "power supply and controller for e-beam evaporator" | 80NSSC23PA971 |
| Navy (NRL) | 2025-09-16 | 15,673 | Ferrotec | spare Genius controller | N0017325P0375 |

NASA award pages: https://www.usaspending.gov/award/CONT_AWD_<PIID>_8000_-NONE-_-NONE-/

## 6. Blocked or missing pages

- eBay search and item pages (https://www.ebay.com/sch/i.html?_nkw=... and https://www.ebay.de/itm/146877647043)
  returned a 403 robot check. Not bypassed, so no used-market prices were captured.
- The Megatech BeamTec EBL6 pages (https://www.megatech.com/brands/beamtec/uhv-evaporators/ebl6xxxuhv and
  related URLs) returned 404.
- MDC Precision product pages (for example
  https://www.mdcprecision.com/9452023-powerfeedthrough-12kv-150amps-2pins-2-75-inchconflatflange) returned 404.
- FPDS ezSearch now redirects to the SAM.gov JavaScript app, so no data came from it.
- BeamTec downloads sit behind a download-manager form (not used).
- Ferrotec and Thermionics prices sit behind "add to quote" (not used).
- No captcha was hit.

## 7. Searches run

- **Telemark:** the 265 and 4-pocket 7 cc sources; 244-27, 244-28 and 246-28 prices; 246 for sale; ST-6 and TT-6
  specs, prices and eBay sold listings; sole-source justifications; TFI Telemark contract awards.
- **Ferrotec:** EV M-4, EV M-6, EV S-6 and EV 1-8.
- **Lesker:** KL6 part number; M.A.P.S. KL6 6 kW; 4-pocket 7 cc part pages; 12 kV 2-pin 2.75 in. CF HV
  feedthroughs.
- **Thermionics:** e-guns with 4 pockets x 7 cc (HM2 and flange-mounted); HCL used prices; 6 kW power supplies;
  quotes and purchase orders.
- **BeamTec:** Megatech EBL6 ISO160CF 4 x 7; EBL6 datasheet.
- **Other vendors:** CeramTec 12 kV 50 A 2.75 in. CF; MDC 9452023 price; PVD Products 4-pocket e-beam.
- **Federal records:** NASA solicitations 80NSSC23833220Q, 80NSSC26938359Q and 80NSSC26937629Q.
  - USAspending API by recipient: Telemark, Ferrotec, Lesker, Thermionics.
  - USAspending API by keyword: electron beam source, e-beam source, e-beam/electron beam power supply, CV-6SLX,
    TT-6, EBEAM SOURCE, E-GUN.
- **Direct fetches:** Telemark, Ferrotec, Thermionics, BeamTec, Lesker (US region), govly and highergov pages,
  and the PDFs cited above.

## 8. Open items for the BOM owner

1. Confirm the Thermionics HCL full PN, its flange-mounted option suffix and the motorized indexer (ZST-MS),
   along with price and lead time, by a quote request. Draft only; Sterling sends.
2. Confirm the Telemark Digital Sweep's orderable PN and whether the cable kit 122-5104-1 ships with the ST-6.
3. Ask Telemark whether the 244 needs 15 kV-rated feedthroughs, since its own CF part is rated 12 kV.
4. Measure the real cross bore, then check the HCL STEP file, or the 244 pedestal layout, in CAD.
5. Plan a 1.0 in. 10 in. CF spacer (HCL) or a 10 in. CF multiport flange with 2.75 in. CF ports (244). Both are
   outside this note's scope.
