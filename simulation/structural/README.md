# Structural FEA and modal analysis (Run 4 of the simulation wave)

**Status (2026-12-11): complete for this wave; simulation, not validated.** Nothing here has been checked against
the built bench, which does not exist yet. The tests that would validate it are listed under
[Validation](#validation). Every assumption without a source is marked agent-proposed in the scripts.

## Question and decision

Does the growth bench (McMaster 30 mm T-slot frame, 1/2 in. deck, 1/4 in. shelf, furnace platform, cell
stands, gas panel, controls enclosure, in-situ camera post) carry its dead load, the robot's hand-off and
collision loads, a person leaning on it and an earthquake with acceptable deflection and stress? Do its modes
sit clear of the pump, the fans and floor vibration, so that the in-situ imaging (REQ-401, REQ-405) and the
in-situ mechanical probe (REQ-501) are not disturbed?

It decides where the frame needs bracing, gussets or isolation, how the camera is mounted, and what the
building has to provide. It bears on RISK-402 (vibration limits height precision), RISK-912 and RISK-919 (the
robot breaks the quartz tube), REQ-703 (hand-off) and the seismic restraint that BYU's equipment rules ask for.
The decision belongs to Sterling with the growth, in-situ and mechanical tasks; [`HANDOFF.md`](HANDOFF.md) lists
the changes this run proposes outside its folder.

## Answer

All numbers are simulation. "As designed" is the growth model's bench today; "recommended" is the bench with
the changes in section 2. Ranges are the uncertainty sweep (joint stiffness 0.5 to 20 kN m/rad and rigid, pad,
bearing and mass bounds; [`out/study.md`](out/study.md)) or the damping bounds (0.5 % and 5 % around 2 %).

### 1. Stiffness and strength

| | As designed | Recommended |
|---|---|---|
| First mode | 4.0 Hz, front-to-back sway (2.8 to 6.1 Hz over the joint sweep) | 14.2 Hz, the gas panel (12.3 to 15.0); the bench sways above 20 Hz. The pump on soft mounts has its own modes at 4 to 10 Hz |
| Stiffness at the gate face along Y (the robot's hand-off push) | 72 N/mm (38 to 155) | 983 N/mm |
| Substrate under a 150 N hand-off push | 2.08 mm (0.96 to 3.98) | 0.15 mm |
| Cell against the furnace bore under a 500 N robot collision (tube clearance 0.5 mm radial) | 0.71 mm: the tube is pinched; 41 MPa if the seal holds its angle, 6 times quartz's 6.8 MPa design stress | 0.31 mm: no contact |
| Ringing after a 150 N hand-off push, down to 1 um at the substrate (one mode decaying at 2 % damping; 0.5 to 5 %; estimate) | 15 s at 4.0 Hz (6 to 61 s) | 2 s at 20.7 Hz (0.8 to 8 s) |
| One push that tips the free-standing bench backward (rigid body; [`out/checks.md`](out/checks.md)) | 432 N at the gate face along +Y, less than the 500 N collision case; 615 N at the deck's front edge (a person's push is 445 to 890 N) | anchored: does not tip |
| Free-standing tipping (ASCE 7-22 demand on a slab on grade: 0.32 to 0.62 g) | 0.28 g front to back: the bench tips | anchored: at most 437 N of uplift and 261 N of shear per foot on grade, 1085 N and 572 N on an upper floor |
| Bracket screw tension at the worst joint (one M6 and T-nut per gusset leg; joint moment over a 17.5 mm arm, 15 to 30 mm; [`out/bolt_loads.md`](out/bolt_loads.md)) against item's 1,750 N permissible groove pull-out | 1.69 kN in a 500 N collision (0.98 to 1.97); 1.51 kN leaning sideways; over 1.75 kN at 6 joints at 0.62 g and at 8 in a base bump | at most 0.41 kN (seismic 1.36 g), 1.5 kN in a base bump; brace screws (two per end) at most 0.26 kN in a collision and 0.71 kN at 1.36 g |
| SEFA 8-M (600 lb on the deck, 200 lb on the shelf) | 0.43 mm and 0.51 mm against 2.04 mm and 4.08 mm: pass | 0.35 mm and 0.49 mm: pass |
| Largest rail stress, dead load and service loads (leaning 890 N, hand-off 150 N) | 27 MPa, against a 6560-T6 yield of at least 110 MPa (low-confidence source) | 26 MPa (the same front rail under a person leaning on it) |
| Mobile base bump at 0.3 m/s (accident bound, B1) | 1268 N, 19 mm, 81 MPa in a rail | 6.6 kN, 3.1 mm, 83 MPa: the stiffer bench stops the base harder, so dock slowly and put a bumper or stop on the bench |

Strength is not the problem: dead load and people leave the rails and plates at a quarter of yield or less. The
bracket screws are the weak link of the bench as designed: they reach the slot's pull-out rating in a collision
and pass it in an earthquake or a bump. Once braced, the diagonals carry those loads and the worst joint screw
sees at most 0.41 kN outside the bump. The problems are stiffness at the robot's hand-off, the quartz tube's
clearance in a collision, tipping in an earthquake and, below, vibration at the camera. Statics tables: [`out/statics.md`](out/statics.md) and
[`out/statics_recommended.md`](out/statics_recommended.md); seismic, SEFA and tube: [`out/checks.md`](out/checks.md).

![First mode and gate stiffness per option (simulation)](out/fig_options.png)

### 2. Where the frame needs bracing, gussets or isolation

The sway comes from the corner brackets: a bolted T-slot bracket joint is a spring (3.5 kN m/rad nominal from
Kopets 2022 and Golewski 2019), not a weld, so even rigid joints only reach 6.1 Hz
([`out/fig_joint_sweep.png`](out/fig_joint_sweep.png)). Knee braces and bigger gussets help little; triangulation
and a fixed base do the work. The recommended set, in order of effect:

1. **Diagonal braces (set D1):** 30 mm rails from the shelf ring to the top ring in the back-right and front-left
   bays and at both ends (four members). Alone: 8.1 Hz and 328 N/mm. The back-left bay cannot take one (the
   controls enclosure's hanger rails are in the way), and the right-end diagonal passes within about 2 mm of the
   exhaust drop's KF hardware: put it on the outer face or check the clearance in CAD.
2. **Anchor the feet:** floor-mount base plates bolted to the slab instead of the rubber leveling mounts. Bracing
   on leveling mounts stops at about 9 Hz and 365 N/mm because the pads slide and rock. Anchoring is also what
   keeps the bench from tipping in an earthquake (0.28 g < 0.32 to 0.62 g) or when the robot pushes the gate
   away from itself with 432 N or more. With D1: 757 N/mm.
3. **Knee braces at the two gas panel posts:** the gas panel then becomes the first mode at 14.2 Hz instead of
   8.9 Hz. The right-hand one must be steep (60 mm forward, 150 mm down) to clear the furnace's back face.
4. **Two 30 x 60 class cross rails under the cell stands:** 983 N/mm at the gate, and the cell's motion against the
   furnace in a 500 N collision falls from 0.46 to 0.31 mm, inside the tube's 0.5 mm clearance.
5. **Pump mounts (secondary):** soft mounts at about 10 Hz (the pump's own isolation kit or equivalent). On its
   rubber feet on the 1/4 in. shelf the pump bounces at 27.6 Hz (27.1 Hz by hand), below its 53.3 Hz running
   speed, so the feet already pass only about a tenth of its 6.8 N (0.6 N vertical, 0.5 N sideways); its rocking
   modes reach 73 Hz. Soft mounts halve the vertical part and remove nearly all the sideways part: on the
   recommended bench the top port's worst 53 Hz shake falls from 6.9 to 0.9 mm/s². The bracing does more for the
   pump than the mounts do: it moves a deck mode away from 53 Hz, which takes the top port's vertical 53 Hz shake
   from 15 to 1.3 mm/s² with the rubber feet unchanged. The bellows to the exhaust drop is already in the design
   and must stay (it is not modeled as structure here).
6. **Camera post:** see section 3. This is the change that matters most for imaging.

The braced and anchored bench holds up over its own uncertain inputs (joint stiffness 0.5 to 20 kN m/rad and
rigid, the braces' bolted ends 5e6 to 1e8 N/m, the anchors' rotational stiffness, plate bearing, furnace mass;
[`out/study_recommended.md`](out/study_recommended.md)): first mode 12.3 to 15.0 Hz, 732 to 1359 N/mm at the
gate, 0.20 to 0.34 mm at the tube. The softest case is the braces' bolted ends, so tighten those screws well.
Knee braces under the top ring add a little more (1077 N/mm, tube 0.27 mm) and are optional. Without anchoring
(if the floor cannot be drilled), D1, the gas knees and the stand rails still give 9.2 Hz, 365 N/mm and 0.36 mm at
the tube: better than today, not as good as anchored.

### 3. Vibration at the camera (REQ-401: 2 um at 1 sigma; REQ-405: 0.5 um)

The camera's line of sight to the substrate moves when the camera and the cell move differently. Image motion is
computed as the camera's aim point minus the substrate (object space), along the height direction (Z) and the
other image axis (X), for five floors from published criteria (VC-A and VC-B upper floors, VC-D and NIST-A slabs
on grade, an ISO operating-theater floor), each applied along X, Y and Z ([`out/vib.md`](out/vib.md)).

| Configuration | VC-A upper floor, height axis (um RMS) | VC-D slab on grade, height axis (um RMS) |
|---|---|---|
| As designed: 1/2 in. TR6 in a 6 in. PH6 on the deck's edge | 9.6 (4.9 to 20.5) | 1.2 (0.6 to 2.6) |
| Braced and anchored, TR6 post kept | 15.0, and 50 in X | 1.9, and 6.3 in X |
| Recommended: braced, Ø1 in. pedestal post on the deck | 1.4 (0.6 to 5.7) | 0.18 (0.07 to 0.71) |
| As designed bench, Ø1 in. pedestal post carried by the cell | 0.27 (0.15 to 0.86); 1.2 in X | 0.034 (0.019 to 0.11) |
| Recommended bench, pedestal post carried by the cell | 0.58 (0.38 to 1.14); 1.0 in X | 0.073 (0.047 to 0.14) |

![Image motion against floor criteria (simulation)](out/fig_image_motion.png)

- The cause is vertical floor motion exciting the deck's vertical modes at 24 to 31 Hz, where the 33 kg cell
  bounces on the deck while the camera post rocks on the deck's edge (its own mode at 22.6 Hz). The steps in the
  figure below are those modes.

![Cumulative image motion against frequency (simulation)](out/fig_image_spectrum.png)

- **Bracing alone makes imaging worse:** it lifts the cell's sideways mode from 5.8 Hz to 22.7 Hz, onto the TR6
  post's 22.6 Hz rocking mode.
- **Carry the camera from the cell** (a stiff bracket from the cell stands to a Ø1 in. pedestal post), so camera
  and substrate move together. The bracket must be stiff: with the camera train on it, its first mode should be
  55 Hz or more (about 1e7 N/m and 3e4 N m/rad at the shelf). A soft bracket (camera mode near 28 Hz) is worse
  than today's post, 5 to 12 um on VC-A; a 44 Hz one gives 0.5 um on the bench as designed but 1.8 um on the
  braced bench ([`out/cam_bracket.md`](out/cam_bracket.md)). The numbers below are for a rigid bracket. In the height direction that meets REQ-401 with margin on the VC-A, VC-B, VC-D
  and NIST-A floors at any damping in the range (at most 1.1 um), and REQ-405 on a slab on grade. Only the poor
  ISO floor reaches 1.7 to 2.3 um at the lowest damping. Along the other image axis (X) the motion is larger,
  1.0 to 1.2 um on VC-A at 2 % damping and up to 3.5 um at 0.5 %, which blurs along the forest's edge rather than
  in height. On the deck, even the stiff pedestal meets REQ-401 on an upper floor only at nominal damping.
- **Put the bench on a slab on grade** (VC-D or better) if the room allows. An upper floor at the VC-A limit
  costs a factor of eight in every number above.
- An in-frame reference edge (a fixed mark on the cell seen by the camera) would remove what is left, because
  the height is then measured against the cell in the same image.

### 4. Vibration at the mechanical probe (REQ-501: 0.05 mN resolution)

The bench cannot reduce the vertical vibration of the cell's top port: it is the floor's own motion, raised about
1.7 times by the deck's vertical modes (88 mm/s² RMS on a VC-A floor, 11 mm/s² on VC-D; the recommended bench
gives the same within 20 %). A probe hung from the port reads its moving mass times that acceleration
([`out/probe_vibration.md`](out/probe_vibration.md)):

| Floor | Force RMS per 10 g of moving mass below the load cell, all content (mN) | Below 5 Hz (mN) |
|---|---|---|
| VC-A upper floor | 0.88 (1.55 at 0.5 % damping) | 0.070 |
| VC-D slab on grade | 0.11 (0.19) | 0.003 |
| NIST-A slab on grade | 0.054 (0.096) | 0.0003 |

So the raw 100 Hz force record carries floor vibration above REQ-501's 0.05 mN resolution on any floor, almost
all of it at the deck's 30 to 33 Hz modes. Low-pass filtering at 5 Hz (a quasi-static hold needs no more)
brings it below the resolution on a slab on grade, but not on an upper floor at the VC-A limit, where the floor's
own 4 to 8 Hz motion passes straight through. The probe's moving mass and its internal modes come from the
mechanical task; scale linearly. The at-line station sits on its own isolation table in the integrated design
and is not on this bench, so it was not modeled here.

### 5. Pump and fans

The dry scroll pump runs at 3200 rpm (53.3 Hz; maker's page, helper B), with a vibration rating of at most
1.5 mm/s at the inlet (ISO 10816-1), used as a 6.8 N amplitude force at its center of mass. As designed it shakes
the top port at 15 mm/s² and the image by 0.2 to 0.4 um at 53 Hz; on the recommended bench, 1.1 mm/s² and 0.04 to
0.12 um. Either way the pump moves the image far less than the floor does. Fan speeds of the furnace's cooling
fans and of the heater supply's temperature-controlled fan are not published. A small fan rotor (about 50 g, balanced to grade G6.3) at 25 to 67 Hz pushes with about 0.1 N, some
60 times less than the pump (agent-proposed estimate), and nothing on the bench is close to the fans except the
furnace's own shell. The bench has modes everywhere from 18 to 100 Hz, so no frequency plan can dodge every
motor speed; the margin comes from small forces and the isolation above.

## How it works

- [`geometry.py`](geometry.py): imports the growth model's `build()` and the frame's `layout()` (one geometry),
  writes every part's mass, center of mass and support ([`out/geometry.json`](out/geometry.json),
  [`out/masses.md`](out/masses.md)). Masses from the makers where helper B found them: furnace 35 kg (MTI's page;
  the repo has 18 kg), pump 9.5 kg, gate valve 5.0 kg, heater supply 1.9 kg. Total 183 kg.
- [`sections.py`](sections.py): section properties of the 5537T902 rail from the library's own profile with
  sectionproperties (A 282 mm², I 23,700 mm⁴, J 3,270 mm⁴), within 0.12 % of the maker's own CAD model of the
  rail (compared locally, never committed). The closest published maker data, Misumi's HFSL6-3030, lists
  A 280 mm² and I 26,800 mm⁴ (13 % stiffer in bending): small next to the joint uncertainty.
  [`out/section_5537T902.json`](out/section_5537T902.json).
- [`fe/core.py`](fe/core.py): a small FE code written for this run: Timoshenko beams, MITC4 shells with a drilling
  stiffness, 6-DOF springs (global or local axes), point masses, rigid links (u = T q), shift-invert eigen
  solution, modal participation, stress recovery. [`fe/validate.py`](fe/validate.py) checks every element against
  closed-form answers.
- [`bench_model.py`](bench_model.py): the bench as FE. Rails as beams at their centroids; deck, shelf, gas panel and
  camera shelf as shells; bracket joints as rotational springs (3.5 kN m/rad, swept); plates on rails through
  bearing and screw-shear springs; leveling mounts as pad springs (swivel pinned); furnace, cell, pump, supply,
  controls box and gas panel parts as rigid bodies on their feet or screws; the camera train (BA2, PH6, TR6,
  lens and camera, IF-20) as beams and masses. Options: diagonals, knee braces, anchored feet, stand rails,
  pedestal post, camera carried by the cell, pump mount stiffness.
- [`statics.py`](statics.py): dead load, hand-off (H1, H2), collisions (C1, C2), mobile base bump (B1), leaning
  (L1 to L3), 1 g lateral (S0, S1). [`modes.py`](modes.py): modes and mesh convergence.
  [`study.py`](study.py): uncertainty sweep and design options; [`study_recommended.py`](study_recommended.py):
  the same sweep on the braced bench. [`vib.py`](vib.py): floor and pump vibration.
  [`vib_convergence.py`](vib_convergence.py): modes and frequency grid. [`cam_bracket.py`](cam_bracket.py): the
  stiffness of a bracket carrying the camera from the cell.
  [`checks.py`](checks.py): seismic, SEFA, quartz tube. [`bolt_loads.py`](bolt_loads.py): bracket and brace
  screws. [`probe_vibration.py`](probe_vibration.py): force on the in-situ probe. [`handcalc.py`](handcalc.py): hand calculations against the model.
  [`crosscheck_opensees.py`](crosscheck_opensees.py): the same model in OpenSees.
- [`plots.py`](plots.py), [`fig_spectrum.py`](fig_spectrum.py), [`render_meshes.py`](render_meshes.py),
  [`animate_modes.py`](animate_modes.py): figures,
  mode-shape stills ([`out/mode_stills/`](out/mode_stills/)) and the video ([`out/videos.md`](out/videos.md)).
- [`literature/`](literature/): helper A (criteria, joint stiffness, damping, robot loads, seismic,
  [`findings_A.md`](literature/findings_A.md), [`sources_A.md`](literature/sources_A.md),
  [`references_A.bib`](literature/references_A.bib)) and helper B (makers' data,
  [`findings_B.md`](literature/findings_B.md), [`vendor_data_B.json`](literature/vendor_data_B.json)). The Edison
  key was refused (403); the queries are in [`literature/edison/`](literature/edison/). McMaster's pages and Google
  Scholar stopped the Pi's browser at a check, so the search stopped there.

## Validation

Nothing is validated against hardware. What the code and model were checked against:

| Check | Result |
|---|---|
| Elements against closed-form answers ([`out/validation.md`](out/validation.md)) | 49 of 49 rows pass: cantilever deflection and modes, torsion, simply supported beam modes, plates under uniform and central loads (simply supported and clamped), a plate mode, a column on a rotational spring, a rigid link under an offset load |
| Independent solver: the same bench in OpenSees ([`out/crosscheck_opensees.md`](out/crosscheck_opensees.md)) | first 12 modes within 0.9 % for both benches, gate push within 0.05 % (same 120 mm mesh in both codes; OpenSees' band eigen solver was too slow at 30 mm) |
| Hand calculations on the bench ([`out/handcalc.md`](out/handcalc.md)) | sway 3.6 to 4.0 Hz by hand, 3.96 FE; pump bounce 27.1 and 27.6 Hz; camera post 21.8 and 22.6 Hz; deck under 600 lb at most 0.71 mm by hand, 0.43 mm FE |
| Mesh convergence ([`out/modes.md`](out/modes.md)) | h = 60, 45, 30, 20, 15 mm: modes 1 to 12 at 30 mm within 1.2 % of 15 mm; the study runs at 30 mm |
| Modal truncation and frequency grid ([`out/vib_convergence.md`](out/vib_convergence.md)) | 40 to 120 modes (each with the static correction) change image and top-port results by 0.01 % or less; 3000 against 12000 frequency points by 0.5 % or less (0.5 % damping, the sharpest case) |
| Equilibrium | under dead load the feet carry 1781 N, the model's 181.5 kg times g |

The measurements that would validate it, cheapest first (for the proof-of-concept-tests skill):

1. A hammer tap test of the built bench with one accelerometer on the deck and one on the cell: first modes and
   damping. The joint stiffness and the damping are the two least certain inputs; the sweep shows what they move.
2. A push test at the gate face with a force gauge and a dial indicator: the 72 N/mm (as designed) or 983 N/mm.
3. An accelerometer on the floor where the bench will stand, for a day: the real floor spectrum to replace the VC
   curves.
4. The camera watching a fixed edge on the cell with the pump on and off: image motion directly.

## What was not modeled

- Gaps, slip and preload loss in the bracket joints (linear springs only); bolt fatigue; the screws' own stresses
  beyond the joint moment.
- The quartz tube, bellows, gas lines and cables as structure (their stiffness would couple cell and furnace a
  little; the tube check treats the tube as rigid between seal and bore).
- Thermal expansion and thermal drift of the camera post (heat from the furnace); see Run 1's thermal work.
- The robot's dynamics during a stop (the static 150 N and 500 N loads stand in for it; a load applied suddenly
  can give up to twice the static deflection, so the 500 N case also covers a sudden 250 N push); the robot's own
  stand (its maker asks for at least 45 Hz, which applies to the robot's base, not this bench).
- Footfall near the bench, doors, HVAC and acoustic excitation; the floor spectra are generic criteria.
- The in-situ probe's internal modes and its stepper push actuator (BOM M21) as a vibration source; the at-line
  station and its motorized stage (M01), which stand on their own isolation table. The BOMs list no other
  rotating machine on the bench than the pump; the fans are inside the furnace and the heater supply.
- Nonlinear tipping and sliding during an earthquake (the check is the ASCE 7-22 chapter 13 static method).

## Rerun

Python 3.12 (CadQuery needs it), from the repo root. Versions used: Python 3.12.16, numpy 2.5.5, scipy 1.18.1,
matplotlib 3.11.2, sectionproperties 3.10.2, CadQuery 2.8.0 (cadquery-ocp 7.9.3.1.1), pyvista 0.49.3 (VTK 9.6.2),
imageio 2.38.2, imageio-ffmpeg 0.8.2, gmsh 4.15.2, meshio 5.3.5, PyYAML 6.0.4, OpenSeesPy 3.8.0.0, ffmpeg 8.0.1;
CalculiX 2.21 was installed but not needed. On the 4-vCPU runner:

```bash
PY=/opt/hostedtoolcache/Python/3.12.*/x64/bin/python3   # any Python 3.12
$PY -m venv /tmp/sv
export PIP_TIMEOUT=600 PIP_RETRIES=2
/tmp/sv/bin/pip install cadquery==2.8.0 numpy scipy matplotlib pyyaml sectionproperties gmsh meshio \
    pyvista imageio imageio-ffmpeg openseespy
sudo apt-get install -y ffmpeg xvfb
cd simulation/structural
P=/tmp/sv/bin/python
$P geometry.py                 # out/geometry.json, out/masses.md                     (seconds)
$P sections.py                 # out/section_5537T902.json                            (about 1 min)
$P fe/validate.py              # out/validation.{json,md}: must print 49/49            (seconds)
$P modes.py                    # out/modes.{json,md}, mesh convergence                 (about 2 min)
$P statics.py                  # out/statics.{json,md}                                 (16 s)
$P statics.py --recommended    # out/statics_recommended.{json,md}                     (16 s)
$P study.py                    # out/study.{json,md}                                   (6 min)
$P study_recommended.py        # out/study_recommended.{json,md}                       (2 min)
$P vib.py                      # out/vib.{json,md}                                     (1 min)
$P checks.py                   # out/checks.{json,md}                                  (9 s)
$P bolt_loads.py               # out/bolt_loads.{json,md}                              (30 s)
$P probe_vibration.py          # out/probe_vibration.{json,md}                         (1 min)
$P handcalc.py                 # out/handcalc.{json,md}                                (seconds)
$P crosscheck_opensees.py      # out/crosscheck_opensees.{json,md}                     (4 min)
$P vib_convergence.py          # out/vib_convergence.{json,md}                        (25 s)
$P cam_bracket.py              # out/cam_bracket.{json,md}                             (2 min)
$P plots.py                    # out/fig_options.png, fig_joint_sweep.png, fig_image_motion.png
$P fig_spectrum.py             # out/fig_image_spectrum.{png,json}                     (1 min)
CNT_VENDOR_CAD=off $P render_meshes.py                                  # /tmp/run4_meshes.npz (2 min)
CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" $P animate_modes.py   # video and stills (20 min)
$P provenance.py               # out/provenance.json: output hashes, script and input hashes, versions, commit
```

The scripts import the growth model, so they need the repo's `design/growth` and `cad/library` at the same
commit. Renders use the library's own reconstructions with `CNT_VENDOR_CAD=off`, never vendor CAD. If the
growth geometry or a mass changes, rerun from `geometry.py` down; `study.py`, `vib.py` and `checks.py` are the
ones whose numbers feed the decisions.

## Self-check

`python .claude/skills/autonomous-prototyping/scripts/check_all.py` at commit 94fcefa (this folder has no check of
its own there; the scripts above are its checks): exit 0 with the runner's Python (36 pass, 7 skipped for want of
CadQuery and pytest). With `--cad-python /tmp/sv/bin/python`: 41 pass, and the robotics CAD check failed only
because the venv lacked `trimesh` and `python-fcl`; with them installed it passes (pod mount, clearance and route;
1367 motion frames, 919 s), and the control tests pass (82) once `pytest`, `jsonschema` and `event-model` are in
the venv.

## Video

Mode shapes of the bench as designed and as recommended, unlisted: `xIZ3ji1UkRA`
([out/videos.md](out/videos.md)). For the playlist "Autonomous CNT growth instrument: design progression".
