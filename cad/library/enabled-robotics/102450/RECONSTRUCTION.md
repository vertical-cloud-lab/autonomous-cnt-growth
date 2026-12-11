# Enabled Robotics ER-FLEX 250 (102450) reconstruction (Reconstruction 16 of 18, BOM R1)

The top module of MiR's MC250: a load deck over the whole MiR250 and a tower that carries the UR12e, its
controller, two emergency stops, a status light and the teach pendant. Enabled Robotics' download center is
a members area and was not used. The sources are:

- the spec sheet (Wayback copy), the 2024 brochure and MiR's MC250 page;
- Enabled Robotics' unboxing video.

Every number below, with its uncertainty and source, is in [`part.yaml`](part.yaml). The scripts and results
are in [`../../mobile-industrial-robots/recon/`](../../mobile-industrial-robots/recon/).

## Method

1. **Joint silhouette fit** (`jointfit.py`) of five alpha-masked renders:
   - one pinhole camera per render;
   - shared module parameters: tower length, width, rear face and front bevel; deck length, width and
     underside;
   - the MiR250 from DFKI's mesh, and the arm excluded by a region of interest;
   - deck top (357) and tower top (836) held at the spec drawing's values.

   IoU per view is 0.944 to 0.986.
2. **Deck holes** (`holes.py`, `holes_ef.py`). Blobs in two renders were back-projected onto the deck plane.
   Pairwise differences give the pitch: 101.5 and 105 mm in one render, 95 and 97 in the other, so 100 mm.
3. **UR base.** The flange's center, triangulated from two views, is at (-247.4, 8.5, 834.1); the two rays
   pass within 16 mm of each other.
4. **Real footage.** Unboxing video, 0:29 to 0:35: the deck comes down the ramp first and the tower follows.
   - The 0:33 frame, masked with SAM 2.1, fits the final CAD with IoU 0.954.
   - VGGT-1B estimates the focal length at 1503 px (median of 8 frames).
5. **Mass.** The spec sheet gives the whole robot's weight for each arm option. Subtracting the MiR250 and
   the arm leaves 95 ± 3 kg for the module. How that mass splits between tower and deck is a Monte Carlo
   estimate (`mass_budget()` in [`build.py`](build.py)).

## What the evidence pins down

- **Layout:** the tower is at the MiR250's rear (five renders and the video).
- **Tower:** 297.5 ± 3 long and 520.7 ± 5 wide, flush with the deck's rear edge.
- **Deck:** 780 x 552, with its underside on the MiR250's cover (z 303).
- **UR base:** x = -247 ± 6, on the centerline (the tower's center is at -241).
- **Fixing holes:** M6 (MiR's page) on a 100 mm grid; their absolute position is known to ±15 mm.
- **Mass:** 95 ± 3 kg.

## What is still guessed

- **Mass split:** the tower carries 60 ± 15 % of the mass, which puts the center of mass at (-145 ± 36,
  0 ± 9, 486 ± 43).
- **Load length:** 482 measured against 516 on the spec sheet. The spec drawing's 516 arrow, back-projected through
  the calibrated camera, runs from the tower's front face to the deck's front edge, the two features measured
  482 apart ([`erspec_arrows.json`](../../mobile-industrial-robots/recon/erspec_arrows.json)). Its other arrows are
  drawn 5 to 12 % short of their labels, so the arrows can't settle it; a recess in the tower's front at the deck
  could, and no view shows one.
- **Smaller features:** the pendant position, the light band's height, and the details on the tower's faces.

Render: [`render.png`](render.png); turntable: [`turntable.gif`](turntable.gif). Clip (unlisted, with the
MiR250 and the charger): https://www.youtube.com/watch?v=A6H0J-ENZhU (replaces the first cut,
https://www.youtube.com/watch?v=v2lVWOY2Ejg, which shows the charger before its silhouette check).
