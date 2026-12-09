---
name: assembly-instructions
description: Write IKEA-style, picture-led assembly instructions for a subsystem of the CNT growth instrument from its BOM and CAD model, then prove them buildable by replaying every step against the model (order, insertion paths, tool access, gas leak checks) and reconciling every BOM line. Use before a subsystem's first build, when its BOM, CAD or build order changes, or when a builder reports a step that could not be done.
---

# Assembly instructions

Kelvin Chow found that instructions an agent wrote without these rules had physically impossible
steps, and with them came out buildable (issue 5). The difference is the check: the steps are data,
and a script replays them against the CAD model and the BOM before anyone builds from them.

## 1. Style: pictures first, little text

1. **Callouts.** Every BOM line used gets a short callout, a class letter and a number in order of
   first use: **A** custom parts and sub-assemblies, **B** bought parts, **H** hardware, **W** wires
   and cables, **G** gas and vacuum lines and fittings. The steps use callouts; the BOM keeps the
   part numbers.
2. **Labels say what it is:** `M5 x 12 socket head`, `1/4 in. tube, 316, 150 mm`, `KF-40 clamp`.
   Never just "screw" or "fitting".
3. **Cover page** with a large picture of the finished subsystem, then a **parts gallery**: one card
   per callout with a picture, label and quantity. Hardware is drawn at one shared scale.
4. **Wires and gas lines first.** Anything cut, bent, crimped or fitted before assembly gets its own
   cards (length, both ends, how to make it) before the assembly steps.
5. **Each step:** a large number and a short title; a parts box (thumbnail, callout, quantity, with
   a part's fasteners on the same line: `B3 x1 + H2 x4`); a tools box; one CAD render with a callout
   bubble and leader to every place a part goes and every cable or tube route drawn; a legend of a
   few words per callout ("press flush"); at most two short notes for what the picture cannot show.
   A part that closes or covers gets a before and after.
6. **Repeated sub-assemblies are built once** with a large `xN` badge; later steps fit the group as
   one part.
7. One font, a few sizes, and one color per class throughout.

## 2. Writing it

1. Start from the subsystem's BOM lines. Every line is used, and the quantities in the steps add up
   to the BOM (a repeated group counts xN).
2. Order the steps as a person builds: sub-assemblies first, then whatever blocks access to earlier
   work last. Connect a cable or tube before the part that covers its port.
3. One action per step, in the imperative ("Slide the tube in until centered.").
4. Put a **setting** wherever one matters: torque, tightening turns, temperature, orientation,
   cure time. Each setting has a source. Example: Swagelok's installation instructions give 1-1/4
   turns past finger-tight for 1/4 to 1 in. tube fittings and 3/4 turn for 1/16 to 3/16 in.; check
   the current manual and gap-gauge every fitting.
5. Put a **check** wherever a mistake is likely or hard to undo: orientation, thermocouple polarity,
   which gas goes to which port, a part that cannot be reached later. Every subsystem that carries
   gas ends with a **leak check** (pressure decay with inert gas, or helium) and its limit from the
   lab SOP. Heaters, mains wiring and interlocks end with an electrical check by a qualified person.
6. **Before you start** lists tools, consumables, safety notes (gas off at the cylinder, furnace
   cold, robot in protective stop) and set-up items (a laptop, a calibration weight).
7. Leave the time estimate blank until a build has been timed. Do not guess it.

Keep everything in one data file, `build/<subsystem>/steps.json`, and generate the document and its
pictures from it, so a change is made once. Format: [`examples/starter_steps.json`](examples/starter_steps.json).
Each part entry can carry `insert` (the direction it travels into place) and `cad_parts`; each step
can carry `tools_at` (a tool envelope: position, axis, diameter, length) and `checks`.

## 3. Prove it buildable

```bash
python .claude/skills/assembly-instructions/scripts/check_assembly.py build/<subsystem>/steps.json \
    --bom bom/bom.csv --model design/<subsystem>/cad/model.py
```

Without `--model` it needs only the standard library. With `--model` it imports the subsystem's
`build()` (cad-and-visualization skill) and replays the steps with only the parts fitted so far:

1. **Order:** every CAD part is fitted exactly once, and only after the parts it rests on.
2. **Insertion path:** each part slides in along its `insert` direction from 400 mm away and must
   not hit anything already fitted.
3. **Tool access:** each tool envelope must not hit fitted parts. Use the real tool's measured size;
   an assumed size is reported as unconfirmed.
4. **BOM:** every line of the subsystem is used and the quantities add up.
5. **Structure:** every step has a title, action, parts and a render; every callout has a label;
   gas parts are followed by a leak check.

The example shows what it catches: [`starter_steps_wrong_order.json`](examples/starter_steps_wrong_order.json)
fits the right end cap before the boat is loaded, and the replay reports
`boat inserted along [-1, 0, 0] hits cap_right ... before seating`.

What the replay cannot see: hands, cable and tube stiffness, awkward angles, forces (a lever that
clears its path can still bend a tube), and parts whose models are not the maker's. Say so in the
review, and treat the first build as the final check.

## 4. Pictures

Render every step from the same replay: show only the parts fitted so far, highlight the parts added
in this step, use an exploded view where many parts go in at once (cad-and-visualization skill).
After the first build, a photo replaces a render where it is clearer.

## 5. Review and change

1. Someone who did not write it walks through it against the CAD, or builds from it. Fix every step
   they asked about, and note what the build found in the build record.
2. The instructions carry the subsystem's revision; any change to its BOM or build order updates
   the steps, callouts and pictures in the same pull request.

## Sources

- Kelvin Chow, assembly-instructions skill,
  [minimal-qms-playbook@2a4288b](https://github.com/kelvinchow23/minimal-qms-playbook/blob/2a4288b/skills/assembly-instructions/SKILL.md)
  (MIT, see [`../NOTICE.md`](../NOTICE.md)): the flat-pack style, callout classes, parts gallery,
  wires first, the buildability checks in the CAD model and the review. Adapted here with gas and
  vacuum lines, leak checks and a scripted replay.
- Kelvin Chow's pilot, [minimal-qms-hello-pilot-lab-sensor-node@cd3f36c](https://github.com/kelvinchow23/minimal-qms-hello-pilot-lab-sensor-node/tree/cd3f36c/02_design/build_document)
  (no license, so only described here): the build document is generated from `steps.json` and stops if
  the steps do not use every BOM line.
- DAL PR 312, `machine-design-visuals` (motion replay before rendering) and byu-vcl PR 491,
  `cad-renders` (pairwise checks that exit non-zero), linked in the cad-and-visualization skill.
