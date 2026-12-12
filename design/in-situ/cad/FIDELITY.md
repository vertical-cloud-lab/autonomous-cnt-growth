# In-situ optics: how faithful the CAD is

Every bought part in the in-situ model comes from `cad/library/` and every drawn part from
[`parts/`](parts/). This page records how each one was checked against its maker's own CAD or drawing
(fidelity task 4, 2026-12-10). Units are millimeters.

Rerun (vendor files go to the ignored `cad/vendor-cache/`; nothing from them is committed):

```bash
python cad/library/fetch_vendor_cad.py edmund-optics/62-932 thorlabs/PH6 ...
python cad/library/check_fidelity.py edmund-optics/62-932 thorlabs/PH6 ... --out /tmp/fidelity.md
xvfb-run -a -s "-screen 0 1920x1080x24" python cad/library/render_library.py edmund-optics/62-932 ... --vendor /tmp/cmp
```

## 1. Reconstruction against the maker's STEP (13 parts)

The model builds from the committed reconstructions (`--source drawing`), so these numbers say how far
the model can be from the maker's own file. All 13 are within 2 % on every bounding-box length and box
face; TR6 is the one documented exception.

> **Superseded gates (issue 48, 2026-12-11).** The 2 % box check below is the 2026-12-10 record. The library
> now gates every part at hundredths of a millimeter (mating features 0.025 mm, envelope 0.1 mm or 0.1 %,
> surface 0.1 mm on mating faces and 0.25 mm elsewhere, volume 0.5 %), and the Thorlabs parts here were
> re-measured from their STEP files to meet them (BA2's counterbore is 6.858 deep, not 6.4). Each part's
> current reading is in [`design/integrated/fidelity/vendor_vs_reconstruction.md`](../../integrated/fidelity/vendor_vs_reconstruction.md).

| Part | Status | Vendor box X x Y x Z (mm) | Drawn box (mm) | Length diff X / Y / Z (%) | Largest face shift (mm, % of size) | Worst section outline diff (mm, at z) | Volume vendor / drawn (cm3, diff %) |
|---|---|---|---|---|---|---|---|
| Edmund Optics 62-932 | pass | 50.0 x 50.0 x 178.9 | 50.0 x 50.0 x 178.9 | -0.0 / -0.0 / -0.0 | 0.00 (0.0 %) | 0.35 (z 137.6) | 188.3 / 189.9 (+1 %) |
| Edmund Optics 14-871 | pass | 29.4 x 29.4 x 38.2 | 29.4 x 29.4 x 38.2 | -0.0 / -0.0 / -0.1 | 0.02 (0.1 %) | 0.70 (z -14.3) | 7.2 / 23.6 (+229 %) |
| Edmund Optics 63-442 | pass | 54.0 x 70.1 x 69.9 | 54.0 x 70.1 x 69.8 | +0.0 / -0.0 / -0.0 | 0.00 (0.0 %) | 0.00 (z -20.4) | 54.9 / 55.5 (+1 %) |
| Edmund Optics 19-346 | pass | 50.0 x 50.0 x 2.0 | 50.0 x 50.0 x 2.0 | +0.0 / +0.0 / +0.0 | 0.00 (0.0 %) | 0.00 | 3.9 / 3.9 (-0 %) |
| Edmund Optics 65-205 | pass | 50.0 x 50.0 x 5.0 | 50.0 x 50.0 x 5.0 | -0.0 / -0.0 / -0.1 | 0.00 (0.0 %) | 0.00 (z 0.2) | 7.1 / 7.4 (+5 %) |
| Thorlabs TR6 | explained: Thorlabs' STEP shows the 8-32 setscrew 1.6 mm proud; Thorlabs' drawing TR6 rev F gives 4.6 to 5.3 mm, which the reconstruction follows (5.0) so the backlight bracket's 8-32 tap gets 5 mm of thread. The post body matches the STEP to 0.1 %. | 12.7 x 12.7 x 154.0 | 12.7 x 12.7 x 157.4 | +0.2 / +0.2 / +2.2 | 3.41 (2.2 %) | 0.01 (z 6.4) | 18.9 / 19.1 (+1 %) |
| Thorlabs PH6 | pass | 35.4 x 25.0 x 152.4 | 35.4 x 25.0 x 152.4 | -0.0 / -0.0 / +0.0 | 0.00 (0.0 %) | 0.00 (z 133.4) | 56.2 / 57.3 (+2 %) |
| Thorlabs BA2 | pass | 76.2 x 50.8 x 9.5 | 76.2 x 50.8 x 9.5 | -0.0 / -0.0 / -0.3 | 0.01 (0.0 %) | 0.00 (z 1.2) | 29.7 / 29.9 (+1 %) |
| Thorlabs SS25S050 | pass | 6.4 x 6.4 x 12.7 | 6.3 x 6.3 x 12.7 | -0.0 / -0.0 / -0.0 | 0.00 (0.0 %) | 0.81 (z 12.2) | 0.3 / 0.4 (+34 %) |
| Thorlabs SM2RR | pass | 51.7 x 51.7 x 2.5 | 51.7 x 51.7 x 2.5 | +0.0 / +0.0 / -0.0 | 0.00 (0.0 %) | 0.05 (z 2.4) | 0.7 / 0.7 (+3 %) |
| Thorlabs KAD11F | pass | 31.8 x 31.8 x 21.3 | 31.8 x 31.8 x 21.3 | +0.2 / +0.2 / -0.0 | 0.03 (0.1 %) | 8.25 (z -12.5) | 6.8 / 7.2 (+5 %) |
| Thorlabs PDA100A2 | pass | 52.5 x 70.9 x 22.5 | 52.5 x 70.9 x 22.5 | -0.0 / +0.0 / +0.1 | 0.02 (0.0 %) | 23.95 (z -8.1) | 27.0 / 62.8 (+132 %) |
| Wasatch Photonics WP-532X-F13-C-IC | pass | 249.0 x 172.0 x 61.7 | 249.0 x 172.0 x 61.7 | +0.0 / -0.0 / -0.0 | 0.05 (0.0 %) | 109.63 (z 36.8) | 435.3 / 2511.1 (+477 %) |

Section outline: the part is cut into 12 thin slabs along its own Z and each slab's outline box is compared (reported, not gated; it catches a step or waist drawn in the wrong place).

Pass: every bounding-box length within 2 % of the vendor file's and no box face moved more than 2 % of the part's largest size. Volume is not gated. "Explained" means the part misses that limit for the reason its part.yaml gives (fidelity_note).

Reading the section column:

- **KAD11F, 8.25 mm at z -12.5:** between the front ring and the back plate the maker's file has the
  kinematic adjuster bracket on one side only; the reconstruction fills a 20 mm square neck there (more
  material than the part, so it can only over-report a clash).
- **PDA100A2 and Wasatch WP-532X:** both STEP housings are partly surfaces, not solids (the PDA100A2
  file also carries 36 unbounded construction planes saved as solids, which the check drops), so their
  mid-height sections hold only internal solids. Their outer boxes agree within 0.1 %.
- **SS25S050, 0.81 mm:** the maker models the thread and cup point; the reconstruction is a cylinder.
- **14-871, 0.70 mm:** the housing's 1 degree drafts are not modeled.

## 2. What the comparison changed

| Part | Was | Now (source) |
|---|---|---|
| Edmund 14-871 camera | round 28.6 mm C-Mount boss, 27.8 mm band on two sides, centered fins at the back | square 29.35 mm front, 27.6 mm square waist from z -13.25 to -21.8 on all four sides, square cover to z -29.75 and an off-center USB Micro-B housing to -38.2 (Allied Vision STEP, sectioned) |
| Edmund 62-932 lens | iris locking screw at the iris ring's middle (z 76.9) | z 75.6, tip at r 21.9 (Edmund STEP) |
| Thorlabs PH6 | vendor transform put Thorlabs' file 10.4 mm off the bore axis with the thumbscrew mirrored | fixed (only affects `build("vendor")`; the reconstruction was right) |
| Wasatch WP-532X | box without feet or rear connector | four 8.8 mm feet 1.73 mm below the base and the +X connector (Wasatch STEP) |
| Thorlabs TR6 | (no change) | Thorlabs' STEP shows the 8-32 setscrew 1.6 mm proud, its drawing 4.6 to 5.3 mm; the reconstruction keeps 5.0 so the backlight bracket's tap gets 5 mm of thread (`fidelity_note` in its part.yaml) |

Same-view renders of each maker's file beside the reconstruction were compared by eye in `/tmp` (not
committed, since they are renders of the makers' CAD). Left out on purpose: the 63-442's extra base
holes and ring cap-screw counterbores, the 62-932's focus-ring knurl, rounded housing edges (PDA100A2,
BA2, KAD11F) and screw threads.

## 3. Parts without the maker's CAD

These are drawn from the maker's dimensioned drawing, a standard or, where nothing is published, an
envelope. Each feature's source and confidence is in the part's `part.yaml`; the ones that matter here:

| Part | Drawn from | Not confirmed |
|---|---|---|
| Edmund 73-830 backlight | Edmund drawing: 106.7 x 106.7 x 19.1 body, 49.3 window, mounting tabs and slots | the M6 nut channel profile (6.6 opening, 10.5 x 7.0 inside, open at both ends) that the bracket uses; corner blocks and fins (low) |
| Edmund 66-855 supply | nothing published | 60 x 45 x 35 envelope (low); off the optical table, so it touches no check |
| Thorlabs SH25S050, SH25S075, SH6MS10 | ASME B18.3 / ISO 4762 sizes | no STEP link on the item pages |
| Thorlabs CPS635R (option C21) | Thorlabs drawing, 11 x 58 housing | its STEP includes the cable, so it is not used; aperture recess and strain relief (low) |
| Lesker VPZL-275Q viewport | reconstruction 11 (Lesker's own tessellated model as a check reference, its shaded drawing and spec table, ISO/TS 3669-2): its own knife face (vertical inner flank, 48.311 recess), 36.068 view bore, fused-silica window 44.323 x 3.175 at 8.915 to 12.090 above the seal face | the glass-to-metal seal fillets (not modeled); a delivered flange's OD |
| Lesker VZCUA38, HBS25028138, HCUU2528-175S4 | reconstruction 11: VZCUA38 from Lesker's drawing (48.133 x 39.192 x 2.032), drawn as installed (both knives pressed in, faces meet, copper volume kept); HBS25028138 from Lesker's model (bolt, nut, 0.813 washers); HCUU2528-175S4 as an ASME B18.3 set screw | HCUU2528-175S4's socket depth and cup point (Lesker has no model); threads drawn at the major diameter |
| McMaster-Carr 91828A251 | ISO 4032 | McMaster's own CAD needs browser interaction; not fetched |
| Ocean Optics ORP-532-B (option C22b) | reconstruction 9: Ocean drawings CD_ORP-XXX and CD_ORP-LWD-47 plus calibrated photo fits: body 54.0 x 23.24 x 14.74 with a 9.5 x 4.5 boss, LWD-47 barrel; origin on the boss's front face, `focus` datum 145.37 from it | the fibers' bend radius (5.0 mm armor; not published) |
| CI Precision MK2-M5 (option C20) | reconstruction 10: calibrated maker photos, scaled by the published 80 mm hang-down spacing: covered head 181.7 x 125.8 x 146.8, two S35 sockets, NW10 purge port and the two -X connectors as datums | the NW10 port's position (+-17 mm along one camera ray), the connector plugs (allow 80 mm on -X), the movement block's depth; no drawing published |
| Purge spacer, filter cell, backlight bracket | our own drawings; the purge spacer's two knife faces are Lesker's fixed DN40 knife and recess (`kurt-j-lesker/_cf.py`) | their mating features are checked by the model (interference, gasket crush, thread engagement, wrench room) and the assembly replay |
