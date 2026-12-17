# In-situ Raman for option C, the hot-wall baseline (issue 84)

**Status (2026-12-17, in progress):** plan and skeleton only. Everything here is agent-proposed and
simulated or estimated by hand; nothing is measured.

## The question

Sterling (issue 84): design in-situ Raman into option C (the hot-wall tube with PR 92's fused flat
windows), and say whether it is worth the money against Raman after growth. Today Raman is only
option OPT-5 in the in-situ BOM at quantity 0:

- C22, Wasatch Photonics WP-532X-F13-C-IC spectrometer ($15k to $35k, estimate);
- C22a, WP-532-SOL-50 laser, 532 nm, 50 mW ($8k to $15k, estimate);
- C22b, Ocean Optics ORP-532-B probe with the ORP-LWD-47 barrel ($3k to $8k, estimate).

Related records: overview question 10 (is in-situ G/D worth a stream?), RISK-915 and REQ-915 (Class 3B
laser), IF-07 (the cold-wall cell's top port, which option C does not have).

## Plan

1. Where it looks: through PR 92's window flats (shared with the camera and backlight, or a third
   window), through a slot, or end-on along the tube's axis; access, collisions and the beam path
   against option C's CAD and the load-lock sled.
2. Signal-to-noise at 725 to 775 °C: the forest's Raman bands against its own blackbody glow (457,
   532, 633 and 785 nm), the quartz window's Raman and fluorescence, window fouling over runs and
   bakes, laser heating of the forest, and the G band's temperature shift. Integration time per
   spectrum, and what can be tracked during a run.
3. Precedents: ARES, in-situ CNT growth Raman, forests, commercial heated cells.
4. Value against Raman after growth, for the science questions and the twin's campaigns.
5. If recommended: probe mount and fiber CAD, light-tight enclosure and interlocks, RISK-915, BOM
   delta, control and data stream, a short clip.
