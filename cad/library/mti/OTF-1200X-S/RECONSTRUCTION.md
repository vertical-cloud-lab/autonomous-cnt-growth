# OTF-1200X-S and TQ25D1000: ultra-high-fidelity reconstruction (run log)

Reconstruction 1 of 10 on PR 40, following [`cad/library/RECONSTRUCTION.md`](../../RECONSTRUCTION.md).
Started 2026-12-10 14:03 UTC from the earlier one-photo fit in this folder. This file is the run log;
the final method, fit table and what is still guessed are added at the end of the run.

## Sources (stage S1, 14:05 to 14:35 UTC)

Read through the lab Pi's tunnel (mtixtl.com and YouTube block the runner); every image and video kept
in `/tmp` only. Nothing third-party is committed.

| Source | What it gives | Confidence |
|---|---|---|
| [MTI product page](https://mtixtl.com/products/otf-1200x-s) (product JSON, read 2026-12-10) | closed 350 x 390 x 400 mm, open 350 x 440 x 560 mm (dimension photos), heated zone 200 mm, uniform zone 60 mm at 600 C, 1.2 kW, Type K thermocouple TCK8S3B, DB9 port, "1\" flange only comes with 1/4\" barbed fittings as gas inlet and outlet", "A pair of fibrous ceramic thermal blocks ... is included" | high |
| Product photo `OTF1200XS25_*.png`, 5712 x 3808 (sha256 124dfd76...) | current 1 in. version, front three-quarter: chamber, base, panel, terminal box, E-stop, flanges | high (one view) |
| Dimension photos `OTF-1200X-S_dim_close_1.jpg`, `..._dim_open_1_*.jpg`, 2400 x 1600 | another production version (thermocouple connector on the -X end cap, DB9 on the panel); lid open to about 90 deg | high for overall size |
| [FL25 flange set page](https://mtixtl.com/products/fl-25), drawings `25fl-dimensions.jpg` and `25fl-dimension2.jpg` | 1 in. flanges: outer flange OD 59.5, inner flange (sleeve) OD 40, sleeve bore 27.5, tube 25.5, 3 x M6 x 20 hex screws, 2 silicone O-rings per side; KF25 side 158 long overall (127 + 28.5, side port 40 from the KF end); barb side: barb 47 long, bore 6, hub 14, sleeve 23.5 | high |
| [Heating-module page](https://mtixtl.com/products/otf-1200x-s-module) photo `KSL1100XSfinal_dimen.jpg` | liner halves 280 long, 190 wide, 95 tall each, end-notch 50 (2 in.), cavity 85 wide, coil grooves | high |
| Module drawing `OTF-1200X--S-dimension1.jpg` | 1 in. module: tube channel 25 mm, liner 280 x 190, cavity 85 | high |
| `Temp._Distribution_OTF-1200X-S.jpg` | temperature along the 20 cm zone at 445 and 595 C set points | high |
| MTI manual OTF-1200X-S50-LVT (UCR copy, sha256 50ae6e51...) | net weight 18 kg; tube, block and flange installation | medium |
| `howto-tube.pdf` (MTI) | refractory tube blocks always inserted at both ends of the chamber | high |

Videos (watched and decoded in `/tmp`; cited by URL and timestamp):

| Video | What it shows | Use |
|---|---|---|
| [XrDaBlwhtCU](https://www.youtube.com/watch?v=XrDaBlwhtCU) (WSU lab, 1920 x 1080, 456 s) | a real OTF-1200X-S with a 2 in. tube: handheld views around the front (0:00 to 4:00), lid open (0:19 to 1:00), panel close-ups (4:07 to 6:40), flange and gauge (7:17) | main SfM and panel source |
| [Uo0_dhBIlvo](https://www.youtube.com/watch?v=Uo0_dhBIlvo) (MTI, 600 x 480, 57 s) | MTI's operation video of the OTF-1200X-S: lid opening (0:13 to 0:17), panel (0:30 to 0:50) | lid swing, panel |
| [5dPC63Se7fQ](https://www.youtube.com/watch?v=5dPC63Se7fQ) (MTI, 1280 x 720, 15 s) | OTF-1200X-S-HPCVD: moving camera along the +X end cap and flange (0:00 to 0:12), chamber (0:12 to 0:15) | end cap, flange |
| [r3pVeXJMQyE](https://www.youtube.com/watch?v=r3pVeXJMQyE) (MTI, 640 x 480, 88 s) | OTF-1200X-S-HPCVD: open split chamber, liner, tube and blocks (0:55 to 1:15) | liner, blocks |
| [FY7RXo9pbNg](https://www.youtube.com/watch?v=FY7RXo9pbNg) (MTI, 1280 x 720, 64 s) | CAD animation of thermal-block placement in MTI tube furnaces (0:32 to 0:51) | block positions |
| [0cgj1_bho5E](https://www.youtube.com/watch?v=0cgj1_bho5E) (SurfACE Lab, 1920 x 950, 590 s) | a larger OTF-1200X (not the S): same controller family and keys (7:22 to 8:36) | controller keys only |
| [i4-1SptBIHM](https://www.youtube.com/watch?v=i4-1SptBIHM) (MTI, 1920 x 1080, 26 s) | OTF-1200X-S-VTQ (vertical); not used beyond the base | none |
