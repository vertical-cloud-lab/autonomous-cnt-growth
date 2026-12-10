# MiR250 reconstruction (Reconstruction 16 of 18, BOM R1)

The mobile base under the MC250 package. MiR's CAD needs a support-portal sign-in, so it was not used. The
model is built from three sources:

- MiR's own to-scale drawings in the MiR250 User Guide 2.1: side, front and top views on a 100 mm grid
  (Figs 19.1 to 19.5) and the top-module holes (Fig 15.1);
- sections of DFKI's BSD-3 mesh, fetched at run time and not committed;
- the SICK nanoScan3 data sheet and MiR's product video.

Every feature's source and confidence, the fitted numbers and the per-view scores are in
[`part.yaml`](part.yaml). The scripts are in [`../recon/`](../recon/). Third-party renders and video frames
stay in `/tmp` and are cited in [`../recon/SOURCES.md`](../recon/SOURCES.md).

## Method

1. **Sections.** DFKI's mesh, cut every 3 mm in z, gives the band heights and outlines: the lower hull, the
   lower band, the scanner slot, the upper band, the bumper lip and the top cover. The largest |x| + |y| on
   the outline gives the corner radius (52 mm).
2. **Drawings.** The user guide's three views were read at 3 to 4x zoom against their 100 mm grid (2.76 to
   2.78 mm per pixel as published). They locate the lights, ports, 3D-camera windows, control panel, foot
   guards, skirts, wheel centers and the 4 x M8 holes. Where the drawing and DFKI disagree, the drawing wins
   (the skirt's bottom edge is 168 mm from center, against DFKI's 189).
3. **CAD** ([`build.py`](build.py), CadQuery). The body is a stack of bands joined by ruled lofts. It has
   corner bumpers, the 45 deg control-panel corner, and nanoScan3 scanners at DFKI's xacro positions, sized
   from SICK's data sheet.
4. **Validation** ([`../recon/validation.json`](../recon/validation.json)):
   - *Orthographic.* The CAD's silhouette, registered by the drawings' 0 mm marks, scores IoU 0.934 on the
     side view and 0.869 on the front view (DFKI's mesh scores 0.937 and 0.891). Most of the front-view loss
     is at the wheels and foot guards.
   - *Perspective.* The views are five calibrated ER-FLEX renders, MiR's docked render and one real video
     frame (masked with SAM 2.1), with the camera refit for each. IoU is 0.930 to 0.969.
5. **Payload envelopes.** The polygons in UG Fig 19.1 were digitized for 100 to 250 kg (±8 mm). They go
   into `part.yaml` for the tip-over and payload checks.

## What the evidence pins down

- **Size:** footprint 800 x 580 and height 300 (MiR's spec; DFKI's mesh agrees within 0.3 mm).
- **Top-module interface:** 4 x M8 at (±235, ±145), 18 Nm, 23 to 33 mm thread engagement.
- **Body and fittings:**
  - band heights to ±3 mm;
  - scanner positions (DFKI's, consistent with the drawings);
  - lights and ports to ±5 mm;
  - caster wheel centers within 5.5 mm of the drawing.
- **Payload:** the center-of-mass envelopes at 1.2 m/s.

## What is still guessed

- The charging pads under the nose (position and size).
- The antenna height, the status-light band height and the foot-guard outline (±5 mm).
- The lower hull between the casters.
- The robot's own center of mass, taken as (0, 0, 150) in the tip-over check.

Render: [`render.png`](render.png); turntable: [`turntable.gif`](turntable.gif). Clip (unlisted, with the
charger and the ER-FLEX module): https://www.youtube.com/watch?v=A6H0J-ENZhU (replaces the first cut,
https://www.youtube.com/watch?v=v2lVWOY2Ejg, which shows the charger before its silhouette check).
