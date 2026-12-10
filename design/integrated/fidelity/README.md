# Fidelity of the integrated model, by subsystem

How much of the instrument is real parts after the eleven fidelity runs of 2026-12-10 and their integration
pass (PR 38): (a) the share of BOM lines with an exact part number, and (b) where the geometry of each modeled
bought part comes from. Recomputed by:

```bash
python design/integrated/fidelity/bom_exact.py        # (a), from design/growth/bom.csv and bom/bom.csv
python design/integrated/fidelity/geometry_sources.py # (b), from the class table inside the script
```

(b) rests on a hand classification: each library part is classed from the CAD-source column of the fidelity
run that made it, and the table in `geometry_sources.py` records the class and the reason per part. Review
that table, not the totals, when a part's CAD changes.

**Exact part numbers in the BOM.** These are lines with qty > 0. Growth lines come from `design/growth/bom.csv`, which is newer than the roll-up. All other lines come from `bom/bom.csv`.

| Subsystem | Lines | Exact part number | Drawn or custom part, no catalog no. | Service line | Missing a catalog no. it should have | Exact, of lines that need one |
|---|---|---|---|---|---|---|
| Growth | 141 | 118 (84 %) | 7 | 3 | 13 | 90 % |
| In-situ characterization | 27 | 24 (89 %) | 3 | 0 | 0 | 100 % |
| Mechanical testing (all `mechanical/*`) | 61 | 51 (84 %) | 1 | 1 | 8 | 86 % |
| Robotics | 28 | 20 (71 %) | 7 | 1 | 0 | 100 % |
| Control and safety (with all `safety*`) | 62 | 57 (92 %) | 1 | 2 | 2 | 97 % |
| **All** | **319** | **270 (85 %)** | **19** | **7** | **23** | **92 %** |

- Missing a catalog number (23):
  - growth: G3, G31, G50, G51, G62, G76, and the gas-panel screws and nuts G58, G59, G79 and G96 to G99;
  - mechanical: M12, M29, M31 (raw stock), M33, M34, M36, M37, M42;
  - safety: SF23 (807435065-XXX; the gas filler sets the XXX burst code) and SF35.
- Drawn or custom (19): G30, G61, G61a, G77, G93, G93b, G94, C7, C11, C24, M30, R3, R5 to R10, E828.
- Services (7): X1 to X3, XM1, XR1, XS1, XS2.

**Where the geometry of modeled bought parts comes from.** Each part is counted once per subsystem. The last row counts the five parts shared between subsystems once.

| Subsystem | Modeled parts | Maker's own CAD | Dimensioned drawing or datasheet | Photos or video | Standard, estimate or envelope |
|---|---|---|---|---|---|
| Growth | 91 | 21 (23 %) | 59 (65 %) | 5 (5 %) | 6 (7 %) |
| In-situ characterization | 26 | 13 (50 %) | 4 (15 %) | 0 (0 %) | 9 (35 %) |
| Mechanical testing | 41 | 14 (34 %) | 11 (27 %) | 2 (5 %) | 14 (34 %) |
| Robotics | 7 | 4 (57 %) | 3 (43 %) | 0 (0 %) | 0 (0 %) |
| Control and safety | 43 | 22 (51 %) | 19 (44 %) | 0 (0 %) | 2 (5 %) |
| **All, distinct parts** | **202** | **73 (36 %)** | **94 (47 %)** | **7 (3 %)** | **28 (14 %)** |

- **Photos or video (7):**
  - Lesker's ISO63 claw, KF25 and KF16 clamps, pilot solenoid and convection gauge. Their bodies come from photos; their flange seats, where they have them, come from the KF or ISO standard.
  - The KLA G200X and the TA DMA 850. Both come from camera fits to the makers' renders, images and video frames, with only a few documented overall sizes.
- **Standard, estimate or envelope (28):**
  - 21 screws, nuts, studs, gaskets and DIN rails drawn to ISO, ASME, ConFlat or EN 60715.
  - 7 estimates or envelopes: the QF63-SAVR ring, the KASW025025 body, Edmund's 66-855 supply, CI Precision's MK2-M5, Accu-Glass's 101040 cable, McMaster's 1986K22 spring and IDEC's HW1B button.
- **Included:** 11 modeled options with qty 0 (the MKS manometer and valve, the in-situ options, the Accu-Glass 100791 feedthrough, the KLA G200X and the TA DMA 850).
- **Left out:**
  - the project's own drawn parts, raw stock, and cables and tools that aren't modeled;
  - stand-ins that no report tabulates and that have no library folder, such as the gas-panel M5 screws;
  - SS-400-9 and MB3030/M (unused), SS-CHS8-1/3 (SF25 merged into G112) and the Netzsch TMA folder, which has no geometry.

**Method.** In (a), a line counts as exact when `vendor_pn` or `manufacturer_pn` is filled in and isn't a placeholder (TBD, quote only, an XXX dash number), so model names of products a distributor quotes (R1 MC250, R11 MiR Charge 48V) count as exact, although the robotics report says they have no catalog number. Lines without a number were sorted by their item and vendor text into drawn or custom parts, services (IDs starting with X) and missing, and the one dropped line (M13b) is left out. In (b), a part is one part number (a library folder, or a part a report tabulates inside another folder, such as the HeatWave stage parts and SM1A10Z), classed from the CAD-source column of the 11 fidelity reports; `part.yaml` is used only where a row lumps parts together or the report text overrides its table (QF63-SAVR's dimensions are agent-proposed). "Maker's own CAD" means the maker's STEP or mesh (or McMaster's own 3-D model, for four T-slot parts) was used in the model or the reconstruction was checked against it within tolerance, and a part counts under drawings when a maker's drawing or datasheet gives its overall size, even if photos supplied details (MTI furnace, Macurco detectors, MiR Charge 48V, and the MiR250, whose body is a third-party mesh from DFKI). The main uncertainty is this keyword classification of mixed sources: about 18 parts sit on a boundary between classes, and if every one went the other way the growth and mechanical shares would move by up to 9 and 12 points and the 7-part robotics row by up to 29.
