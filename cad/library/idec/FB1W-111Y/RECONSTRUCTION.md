# FB1W-111Y (IDEC FB one-hole control box, 76 type, yellow): reconstruction notes

Reconstruction 15, 2026-12-10. Sources, numbers and uncertainties are in `part.yaml`; this note says how they
were found and what is still a guess. FB1W-111Z (beige) is the same molding and reuses this build.

**What changed.** The earlier model was a 76 x 76 x 59.5 block with R6 corners. The vector drawing shows a
box that is widest (76) at the cover/base split, 22.1 below the cover face, with about 1.6 deg of draft both
ways, 45 deg chamfers (3.3) on the four edges along Z, an R3 round on the cover face, and 0.5 mm pads on the
back. Reading the back view's circles also corrected the holes: the four corner circles are the cover-screw
bosses, not the M4 rear-mounting holes, and the front-mounting holes were mirrored. The back view is seen
from behind (the internal plan view, seen from the front, shows the same two ø4.6 holes mirrored).

**Method.**
1. PyMuPDF on page 2. Each view at its own scale: front 0.6556 pt/mm (outer outline 76), top 0.658 (the 59.5
   arrow tips), back 0.81886 (hole centers 62, 41, 21 and 15.5 apart, which all agree).
2. Holes, screws, bosses and knockouts read as closed Bezier paths: a single ø4.6 circle is a through hole,
   a ø4.6 circle with a ø3.6 inside is a tapped hole (the leaders confirm both).
3. Draft, split line, edge rounds, pads, knockout rings and the small windows read from the top view's
   outline on a millimeter grid.
4. CadQuery: lofted chamfered squares for the base and cover, shelled with columns, bosses, holes, knockout
   lands and screws as features. `recon/fit.py` measures every printed dimension on the solid, compares
   every read feature with the model, and computes the silhouette IoU against the front, top and back views.
5. `recon/photo.py` checks the box in perspective on a video frame: FA Laboratory,
   https://www.youtube.com/watch?v=vUJhnj1kBBk at 16:57.0 (frame 60959). The box is a yellow FB1W-XW1E-BV4 (the
   one-hole FB1W box with an XW E-stop) on a display cube, nearly face on. A SAM 2.1 mask with the E-stop
   filled in; a 6-DoF pose fitted by silhouette IoU at each focal length of a profile; and the four cover-screw
   heads held out as an independent check.

**What the evidence pins down.** The outside (76 x 76 x 59.5), split line, draft, chamfers and rounds, the
operator hole with its notches, the cover screws, the six rear holes (two ø4.6 through, four M4 10 deep), the
ø14 rear knockout and the two ø21.3 side knockouts with their center 18 off the wall.

**What is still guessed or uncertain.**
- Side-wall thickness (2.5), boss diameters, the corner pads' outline, the knockout lands' height and groove
  depth, and the windows' depth.
- The internal section prints 55 with walls of 3 and 2, which does not close with the 59.5 overall; the
  model keeps 59.5, 3 and 2, giving 54 mm inside.
- The side knockout is drawn ø21.1; the model uses the printed 21.3.
- The video frame sees the box nearly face on, so it checks the outline and the cover screws, not the depth,
  pads or knockouts.

**Validation.** Front 0.994 IoU (boundary mean 0.10 mm, 95th percentile 0.25), top 0.995 (0.08, 0.42), back
0.992 (0.14, 0.29). All 16 read features within 0.22 mm of the model (the knockout's drawn diameter). The
earlier model scored 0.992, 0.898 (its knockouts were open holes) and 0.990, with its M4 holes 9 to 19 mm off
and its front-mounting holes mirrored. Video frame: IoU 0.993, boundary mean 0.28 px (0.07 mm), 95th
percentile 1.0 px (0.26 mm); cover screws 4.4 px RMS (1.2 mm), 6.1 px worst; focal 2500 px (1500 to 2500,
weakly held by a nearly face-on view). The observed screw pattern is 1 to 2 % wider than the model's relative
to the outline, which the focal-distance ambiguity covers (3.8 px RMS at f 1500), so the drawing's ±29.5
stays. The earlier model scored 0.991 and 8.0 px RMS.

**Integration.** Datum changes: `front_mount_holes` now (31, 20.5) and (-31, -20.5); `rear_m4_tapped` now
(31, 10.5), (-31, -10.5), (31, -20.5), (-31, 20.5); new `rear_knockout` (-15.5, 21) and `cover_screws`
(±29.5, ±29.5 on the cover face). `wall_face` is the plane of the pads. The depth stays 59.5, so the XW and
HW placements at z 59.5 in `design/safety/cad/model.py` are unchanged; the operators clear the floor by 8.3
(XW) and 7.6 mm (HW). Wall-anchor drawings should use the corrected hole pattern.
