# Macurco OX-6: reconstruction

Used in `design/safety` as SF16 (oxygen monitor, alarm at 19.5 % O2). The OX-6 uses the 6-series housing of the
GD-6, so [`build.py`](build.py) loads [`../GD-6/build.py`](../GD-6/build.py) with the OX-6 variant (model text
"OX-6", display reading 20.9). The method, evidence, intrinsics, fit table and per-view validation are in
[`../GD-6/RECONSTRUCTION.md`](../GD-6/RECONSTRUCTION.md) and [`../GD-6/part.yaml`](../GD-6/part.yaml);
[`part.yaml`](part.yaml) here keeps the OX-6's vendor, price, sources and datums.

![OX-6 front three-quarter](../recon/renders/ox6_front_34.png)

- **Same housing:** the OX-6 manual gives the same size line (4 1/2 x 4 x 2 1/8 in.; metric 11.4 x 10.2 x 5.4 cm)
  and the same rear connectors; Macurco's OX-6 front photo shows the same window, LED, grille and slots (LED at
  (-24.2, 44.9) dia 3.5 and window 57 x 56, within 0.5 mm of the bench GD-6), and its side photo, with the camera
  fitted and depth left free, gives 54.0 mm total (38.75 housing + 15.25 raise; GD-6 side photo 53.2) on the same
  104 mm plate.
- **Validated on the OX-6's own photos** (shape fixed, camera fitted; [`../recon/validation/photos.json`](../recon/validation/photos.json)):
  front IoU 0.984, keypoint RMS 0.46 mm, held-out LED and cover screw 0.67 mm; three-quarter IoU 0.980, 1.08 mm,
  held-out 0.75 mm; left side IoU 0.973. The front photo is the GD-6 front photo retouched, so it is not an
  independent view of a second unit.
- **Model:** 77.4 x 109.7 mm front face tapering to 82.0 x 114.3 mm at the back, on a 104 mm square 4S raised
  cover with a 5/8 in. raise; 53.975 mm total depth (published).
- **Guessed for the OX-6 only:** the electrochemical O2 sensor and its holder are drawn as the GD-6's; no OX-6
  was seen with the cover off. The OX-6's printed side text is too faint in its side photo to transcribe, so unlike
  the GD-6 the model has none.
- **Hand-off:** the manual mounts the OX-6 "at breathing level, about 5 feet (1.5 meters) above the floor" and
  gives about 900 sq. ft. of coverage per unit (p. 7); the safety model's 1450 mm agrees. Keep the grille and slots
  unobstructed and leave about 40 mm in front for pulling the cover.
