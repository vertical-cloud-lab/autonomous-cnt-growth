# Gas ends on option C: CAD model, stills and clip

Agent-proposed geometry, not built. [`../../cad/model_ends.py`](../../cad/model_ends.py) imports option C
([`design/growth/options/cad/model_c.py`](../../../options/cad/model_c.py), run configuration) and adds both gas
ends, each part named and labeled with its line in [`design/growth/bom.csv`](../../../bom.csv).
[`../../cad/render_ends.py`](../../cad/render_ends.py) makes the stills and the clip from it.

**Clip (preliminary, unlisted):** [youtube.com/watch?v=1rGPJ8oXWwk](https://www.youtube.com/watch?v=1rGPJ8oXWwk) (21 s, 1920 x 1080, 30 fps): the overview, then the exhaust
end with its labels, then the water end. The clip's RENDER tag reads e8634af because it was rendered before the model was committed (98c7a25, the same geometry); the stills were re-rendered after that commit and carry it.

## Files

| File | Size | What |
|---|---|---|
| [`gas_ends_exhaust.png`](gas_ends_exhaust.png) | 0.65 MB | still: the exhaust end below the outlet tee |
| [`gas_ends_water.png`](gas_ends_water.png) | 0.37 MB | still: the water line at the gas inlet |
| [`gas_ends_overview.png`](gas_ends_overview.png) | 0.29 MB | still: where both ends sit on option C (the clip's first view) |
| [`gas_ends_clip.mp4`](gas_ends_clip.mp4) | 3.6 MB | the clip, H.264, 630 frames (the uploaded file) |
| [`gas_ends_new_parts.glb`](gas_ends_new_parts.glb) | 3.5 MB | the 56 added parts only, colored, one node per part (meshed at 0.25 mm) |
| [`checks.md`](checks.md) | 6 kB | the model's checks and the list of added parts with their BOM lines and fidelity |
| [`points.json`](points.json) | 1 kB | the named points the labels and checks use (mm, option C's frame) |

A STEP of the added parts is about 7 MB, over the 5 MB these outputs keep to, so it is not kept here;
`model_ends.py --step` writes one.

## Rebuild

```
/tmp/cadvenv/bin/python design/growth/gas-ends/cad/model_ends.py            # checks.md, points.json, the GLB (20 s)
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/growth/gas-ends/cad/render_ends.py --what stills   # 30 s
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/growth/gas-ends/cad/render_ends.py --what clip     # 5 min
python media/narrated/2026-12-13-v4/check_flicker.py design/growth/gas-ends/out/cad/gas_ends_clip.mp4
```

`/tmp/cadvenv` is the Python 3.12 CadQuery environment from the cad-and-visualization skill (CadQuery 2.8,
PyVista). The renders use the library's reconstructions (`build("drawing")`), not vendor CAD, so they can be
published.

## What the model shows

**Exhaust end.** The KF50 tee's branch (GC06) points down; the GE01 reducer brings it to the G22 KF40 six-way
cross. Its ports:

| Port | Parts |
|---|---|
| +y (toward the rear) | main outlet: GE02 soot screen ring, GE03 particle trap, G112 check valve CV-E1 (7 mbar), GE04 KF40 to 1/2 in. adapter, the GE09 line up to z = -90 mm and along +x through GE05 flashback arrestor FA-1 between the two GE06 connectors, down into GE07, the oil bubbler on the deck, and from its outlet up to the exhaust collar, ending open inside it |
| +x | relief: GE11 KF40 to 1/4 in. adapter, GE12 1/4 in. union tee, then RV-1a and RV-1b (GE10, 0.5 psig) side by side, each between a GE13 inlet and a GE14 outlet connector; the GE15 3/8 in. tee joins the outlets and the GE16 3/8 in. line runs back and up to the same collar, ending open. Nothing in this path can close |
| -x | G44 hygrometer (Vaisala DMT153) on a KF40 to G1/2 adapter |
| -y (toward the front) | GE11 adapter, GE12 tee, GE17 PT-1 and GE18 PS-1 on 1/4 in. tube |
| -z | G39 pump valve (leak checks only), through a cutout in the deck plate to the pump line |

The cross's bottom face is 49 mm above the deck, too little for the trap, check valve and bubbler straight
down, so in the model the main outlet takes the rear port (+y) and the pump valve the bottom one, through a
cutout in the deck plate (the model replaces option C's deck with a cut copy). The parts list in flow order in
[`../../README.md`](../../README.md) puts the main outlet on -Z and G39 on +Y; one of the two needs to change.

The collar is a stand-in: a 150 mm duct whose bottom face is at z = 480 mm, 780 mm above the deck, until the
enclosure (PR 86) sets it. Both lines end inside it, 77 mm apart and at least 25 mm from its wall, as an
air gap, never sealed to the duct.

**Water end.** The saturator stands behind the process line, 150 mm behind the tube's axis. MFC-W (GW01,
normally closed, so it also shuts the saturator's inlet) stands on the deck in front; its argon line rises,
runs over the saturator and enters the GW06 bored-through connector to the dip tube. GW03, the 150 mL
double-ended cylinder (GW07 plug in its bottom port), sits in the GW16 cold block with the GW08 cold plate on
its +x face. From the GW05 head tee the wet line runs toward the front under the process line: GW11 2 um
filter, GW12 check valve CV-W, GW02 VW1 and VW2 in series (a double block toward the tube), then a riser into
the GW13 mixing tee, about 150 mm of line upstream of the inlet cap's stub.

With the catalog cylinder (OD 48.2 mm, 203 mm long) on the deck, the saturator's outlet is 37 mm below the
mixing tee and the water at the 60 % fill limit (REQ-378) 169 mm below it, so condensate drains back into the
saturator. The dry argon line (at z = 17 mm) and the top of GW06 rise above the process line; the wet side stays
below z = -22 mm.

**Fidelity.** Library parts (with the lab's reconstructions): the reducer, the cross, the centering rings, the
check valve CV-E1, the pump valve, the DMT153 and the MFC (the 100 SCCM body, the same as the 50 SCCM).
Everything else is an envelope from catalog sizes (agent-read, not measured) or drawn: [`checks.md`](checks.md)
lists each part's fidelity. Not modeled: GE08 bubbler oil, GW09 controller (off the deck), GW10 thermistor
(inside the block), GW14 connectors (inside the line envelopes). The bubbler's clamp base is drawn and is not
a BOM line. The 1/4 in. tube from the GE11 relief adapter through the GE12 tee to the GE13 connectors (under
0.2 m) is labeled GW15, whose BOM note lists only the dip tube, water and sensing lines.

## Checks

All 17 model checks pass ([`checks.md`](checks.md)):

- **Interference:** none between the 56 added parts and all 97 parts (declared joints excluded, 1 mm3
  tolerance).
- **Clearance to the furnaces' shells:** bubbler GE07 437 mm, relief valves RV-1a 374 mm and RV-1b 360 mm,
  the relief outlets' tee GE15 466 mm, relief line GE16 452 mm, trap 169 mm, PT-1 43 mm, PS-1 226 mm, G44
  36 mm, saturator 195 mm, cold plate 110 mm.
- **Heights:** the exhaust hardware stays below z = -74 mm (the tube's bottom is at -25 mm); the water checks
  above.

The stills and the clip pass the render checks in `render_ends.py`: every label inside the frame and clear of
the title band and the tag; no two labels overlap; no leader crosses another label's text, another leader or
another label's anchor; every anchor in plain view (a ray cast from the camera); every part of the subject
whole in the frame and less than 2 % covered by a label. In the overview the deck plate and the transfer
arms are context and run off the right edge; in the exhaust view the two lines to the collar are cut at
z = 40 mm and the load lock is drawn faint. `check_flicker.py` finds no failing event in the clip.
`check_frames.py` needs a narrated video's timeline, which this clip does not have.

Doumont rules ([`.claude/skills/doumont-figures/SKILL.md`](../../../../../.claude/skills/doumont-figures/SKILL.md)):
one full-sentence title per view at 64 px, direct labels with leaders at 48 px, the gray RENDER tag at the
bottom left at 48 px, option C's own parts in gray and the added parts colored by function (exhaust orange,
relief vermilion, sensing blue, water green, the leak-check valve sky blue).

The tag carries the commit the renders were made on (e8634af); `model_ends.py` and `render_ends.py` were
not yet committed then.
