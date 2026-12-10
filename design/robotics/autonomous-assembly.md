# Autonomous assembly of the instrument itself: scope

Sterling, in the debrief: "We could also get into autonomous assembly for this. We would definitely
be adding a Universal Robots arm to it for this order, frankly a UR10e" (09:09). This file sets out
what the same arm and base can realistically do to help build and maintain the instrument, and what
stays with people.

## The principle

The arm's job in the instrument is moving samples. Assembly work has to fit that arm and add little
cost. It also mustn't pull the proposal toward robotics research, which the memo mapping says not to
claim. The claim is narrower: the instrument is designed, checked and documented by agents
(autonomous prototyping), and its own robot carries out the parts of the build that are repetitive
and checkable. Every assembly step the robot does is replayed in the model first (assembly-instructions
skill) and photographed for the build record (provenance skill).

## Tiers

| Tier | What the robot does | Extra hardware | Cost | Value |
|---|---|---|---|---|
| **0 (in the baseline)** | **Kitting:** fetches parts from a shelf to the build bench by BOM line. **Step photos:** photographs each assembly step from fixed viewpoints and files them in the build record. **Fixture swaps:** changes station fixtures (carrier pads, indenter tip holders, bend fixtures) between campaigns | none (gripper and wrist camera) | $0 | A build record with a photo of every step; fewer hand-carried parts; the robot's day-to-day reconfiguration of its own stations |
| **1 (option)** | **Fastening:** drives non-safety screws (brackets, covers, plates, fixtures; M3 to M6 into tapped holes, T-nuts with a jig). **Leak survey:** holds the growth task's helium-leak sniffer within 5 mm of each listed fitting, on a path from the CAD, and logs the reading per fitting | tool changer (R13) and screwdriver (R14) | $9,500 to $18,000 | Repeatable torque records; a leak survey with a log after every gas-line change |
| **2 (out of scope)** | Gas-line make-up (Swagelok fittings), electrical wiring, interlocks, anything EHS signs off | | | People do these and sign them off; a robot-made joint still needs a person's check, so it saves nothing |

POC-706 tests tier 1 before it is bought. The arm's payload (12.5 kg) covers tier 1 parts, but the
model's tip-over check limits heavy parts at full reach (REQ-707).

## How it ties to the design checks

- The assembly-instructions skill replays each step against the CAD (order, insertion path, tool
  access). A step marked `robot` also gets an IK and interference check from the same model as the
  sample path (`cad/model.py`).
- The leak survey path comes from the fitting positions in the growth task's CAD. The robot logs
  each fitting's reading, the same list the assembly instructions use.
- Every robot step writes a photo and its pose to the build record (`builds/B<nnn>/`).

## What it needs from other tasks

| From | What |
|---|---|
| Growth (issue 19) | Fitting positions in CAD for the leak survey; whether a helium leak detector is in its BOM |
| Assembly instructions (any subsystem) | Steps tagged `robot` or `person` |
| Autonomy (issue 24) | The driver layer and the build-record format; scheduling assembly work around experiments |

## Precedent

None found yet for a lab instrument assembled in part by its own robot; Edison could not be used in
this run (the key was refused). Robot screwdriving and kitting are standard industrial
applications (UR+ screwdriving products). Treat this as a demonstration, and report what share of the
steps the robot did and how long each took.
