# Fidelity of the integrated model, by subsystem

How much of the instrument is real parts after the eleven fidelity runs of 2026-12-10 and their integration
pass (PR 38): (a) the share of BOM lines with an exact part number, and (b) where the geometry of each modeled
bought part comes from and how closely it fits. (b) was brought up to date after the 18 reconstruction runs of
PR 40 and their integration pass (2026-12-11). Recomputed by:

```bash
python design/integrated/fidelity/bom_exact.py        # (a), from design/growth/bom.csv and bom/bom.csv
python design/integrated/fidelity/geometry_sources.py # (b), from the class table inside the script;
                                                      # also writes sources_pr40.csv (one row per part)
```

(b) rests on a hand classification: each library part is classed from the CAD-source column of the fidelity
run that made it, and the table in `geometry_sources.py` records the class, the run and the reason per part.
Review that table, not the totals, when a part's CAD changes. The per-part table with the fit uncertainty is
[`sources_pr40.csv`](sources_pr40.csv).

**Exact part numbers in the BOM.** These are lines with qty > 0. Growth lines come from `design/growth/bom.csv`, which is newer than the roll-up. All other lines come from `bom/bom.csv`.

| Subsystem | Lines | Exact part number | Drawn or custom part, no catalog no. | Service line | Missing a catalog no. it should have | Exact, of lines that need one |
|---|---|---|---|---|---|---|
| Growth | 141 | 124 (88 %) | 7 | 3 | 7 | 95 % |
| In-situ characterization | 27 | 24 (89 %) | 3 | 0 | 0 | 100 % |
| Mechanical testing (all `mechanical/*`) | 61 | 51 (84 %) | 1 | 1 | 8 | 86 % |
| Robotics | 28 | 20 (71 %) | 7 | 1 | 0 | 100 % |
| Control and safety (with all `safety*`) | 62 | 57 (92 %) | 1 | 2 | 2 | 97 % |
| **All** | **319** | **276 (87 %)** | **19** | **7** | **17** | **94 %** |

- Missing a catalog number (17):
  - growth: G3, G31, G50, G51, G59, G62 and G76 (the gas-panel screws G58 and G96 to G99 and the locknut G79 got McMaster numbers from the cached maker's files in the integration pass);
  - mechanical: M12, M29, M31 (raw stock), M33, M34, M36, M37, M42;
  - safety: SF23 (807435065-XXX; the gas filler sets the XXX burst code) and SF35.
- Drawn or custom (19): G30, G61, G61a, G77, G93, G93b, G94, C7, C11, C24, M30, R3, R5 to R10, E828.
- Services (7): X1 to X3, XM1, XR1, XS1, XS2.

**Where the geometry of modeled bought parts comes from.** Each part is counted once per subsystem. The last row counts the five parts shared between subsystems once. The last column is the median of the per-part fit uncertainties, over the parts whose `part.yaml` states one (their number in brackets).

| Subsystem | Modeled parts | Maker's own CAD | Dimensioned drawing or datasheet | Photos or video | Standard, estimate or envelope | Median fit uncertainty |
|---|---|---|---|---|---|---|
| Growth | 98 | 65 (66 %) | 28 (29 %) | 0 (0 %) | 5 (5 %) | 0.02 % (59) |
| In-situ characterization | 26 | 16 (62 %) | 4 (15 %) | 1 (4 %) | 5 (19 %) | 0.08 % (5) |
| Mechanical testing | 42 | 24 (57 %) | 5 (12 %) | 3 (7 %) | 10 (24 %) | 0.02 % (21) |
| Robotics | 7 | 4 (57 %) | 3 (43 %) | 0 (0 %) | 0 (0 %) | 0.53 % (3) |
| Control and safety | 43 | 24 (56 %) | 16 (37 %) | 2 (5 %) | 1 (2 %) | 0.00 % (16) |
| **All, distinct parts** | **210** | **129 (61 %)** | **56 (27 %)** | **6 (3 %)** | **19 (9 %)** | **0.02 % (101)** |

Before PR 40 the distinct parts were 202: 73 (36 %) maker's CAD, 94 (47 %) drawings, 7 (3 %) photos and 28 (14 %) standards or estimates.

- **Maker's own CAD (129):**
  - Swagelok's SS-400-3 union tee was checked against Swagelok's STEP, downloaded from TraceParts in issue 50, at issue 48's tight gates (by hand; the results are in its `part.yaml` and the fidelity table). Its arms and thread relief were fixed from the file.
  - 34 Lesker parts were measured on or checked against Lesker's own 3D-viewer models (runs 11 to 13): the CF flanges, cross, nipple, reducer, gaskets, bolt sets and viewports, all 18 KF and ISO parts, and the gate valve, pilot solenoid, isolation valve and check valve.
  - 25 parts were checked in the integration pass against the maker's STEP (the IGES for the Omron E5CC), now cached privately: 22 McMaster parts (six of them, the gas panel's M5 and 8-32 screws and the M5 locknut, are new library parts drawn to the cached files), Agilent's IDP-3, TDK-Lambda's Z20-10-U and the E5CC. The part-by-part differences, and the five reconstructions this fixed, are in [`vendor_vs_reconstruction.md`](vendor_vs_reconstruction.md) (`vendor_table.py`).
- **Photos or video (6):**
  - The KLA G200X, TA DMA 850 and NETZSCH TMA 512 come from camera and silhouette fits to the makers' renders, images and video, with only a few documented overall sizes.
  - CI Precision's MK2-M5 comes from two calibrated maker's photos and its three published sizes.
  - Macurco's GD-6 and OX-6 come from bench-video SfM and nine product photos; only the height and depth are published.
  - Lesker's ISO63 claw, KF25 and KF16 clamps and pilot solenoid left this class (now checked against Lesker's 3D view), and so did the convection gauge, now from the manual and calibrated photos.
- **Standard, estimate or envelope (19):**
  - 15 screws, set screws and DIN rails drawn to ISO, ASME or EN 60715.
  - 4 estimates or envelopes: the KASW025025 adapter's neck and hex (its 1.47 in. length is Agilent's), Edmund's 66-855 supply, Accu-Glass's 101040 cable and McMaster's 1986K22 spring. The QF63-SAVR ring, the MK2-M5 and IDEC's HW1B button are no longer estimates.
- **Fit uncertainty:**
  - The fit uncertainty is the median of the relative uncertainties and deviations a part's `part.yaml` states for its dimensions; the rules are in the header of `geometry_sources.py`.
  - A dimension drawn from a drawing and checked against it counts as 0, so the drawing- and CAD-based rows sit near 0 %.
  - The photo-fitted parts have a median of 1.6 %: the DMA 850 7.7 %, the MK2-M5 2.3 %, the NETZSCH TMA 2.2 %, the G200X 1.1 % and the Macurco detectors 0.6 %.
  - 103 parts state nothing and are left blank:
    - 58 earlier-round parts built from or checked against the maker's CAD, with no number in `part.yaml`;
    - 13 of the 19 parts checked in the integration pass, whose comparison isn't in `part.yaml` yet;
    - 15 earlier drawing-based parts, and 16 earlier standard parts (screws and a DIN rail), estimates and envelopes;
    - one PR 40 part read straight off Lesker's page and drawing, the VZCUA38 gasket.
  - MTI's FL25 flange takes its 0 from run 1's fit table, since its `part.yaml` states no uncertainty.
- **Included:** 12 modeled options with qty 0 (the MKS manometer and valve, the in-situ options, the Accu-Glass 100791 feedthrough, the KLA G200X, the TA DMA 850 and the NETZSCH TMA 512).
- **Left out:**
  - the project's own drawn parts, raw stock, and cables and tools that aren't modeled;
  - stand-ins that no report tabulates and that have no library folder;
  - SS-400-9 and MB3030/M (unused) and SS-CHS8-1/3 (SF25 merged into G112);
  - six McMaster gas-panel fasteners (91292A125 to 91292A128, 92196A198, 93625A200), whose STEP is cached but which no model places yet.

**Method.** In (a), a line counts as exact when `vendor_pn` or `manufacturer_pn` is filled in and isn't a placeholder (TBD, quote only, an XXX dash number), so model names of products a distributor quotes (R1 MC250, R11 MiR Charge 48V) count as exact, although the robotics report says they have no catalog number. Lines without a number were sorted by their item and vendor text into drawn or custom parts, services (IDs starting with X) and missing, and the one dropped line (M13b) is left out. In (b), a part is one part number (a library folder, or a part a report tabulates inside another folder, such as the HeatWave stage parts and SM1A10Z), classed from the CAD-source column of the 11 fidelity reports (run tags r1 to r9 in the script) and the 18 reconstruction reports of PR 40 (pr40-r1 to pr40-r18, using each report's suggested registry line where it gave one), with pr40-int for the 19 parts the integration pass compared against the maker's STEP; `part.yaml` is used only where a row lumps parts together or the report text overrides its table. "Maker's own CAD" means the maker's STEP or mesh (McMaster's and Lesker's own 3-D viewer models count) was used in the model, or the reconstruction was measured on or checked against it within tolerance. A part counts under drawings when a maker's drawing or datasheet gives its overall size, even if photos or video supplied details (the MTI furnace, the HeatWave heater, the Alicat controllers, the ER-FLEX module, the MiR Charge 48V, and the MiR250, whose body is checked against a third-party mesh from DFKI). The main uncertainty is still this classification of mixed sources. 12 parts sit on a boundary: Macurco's two detectors (P or D), Lesker's two set-screw kits (S or D), the VZCUA38 gasket (D or C), the KASW025025 adapter (S or D), the convection gauge, the MTI furnace and the three robotics parts (D or P), and the MK2-M5 (P or S). If every one went the other way, the growth, in-situ and control shares would move by up to 2, 4 and 5 points, the mechanical shares not at all, and the 7-part robotics row by up to 43.
