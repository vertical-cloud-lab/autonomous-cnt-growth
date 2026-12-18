# Imaging path and window fouling: options C and B

Issue 84, child 1. Everything here is agent-proposed and unmeasured. POC-IS-01 (imaging in Rob's tube furnace,
[`design/in-situ/poc/POC-IS-01-side-view-height/README.md`](../../in-situ/poc/POC-IS-01-side-view-height/README.md))
tests the option C path before anything is bought. The side camera, lens and backlight are the in-situ task's
(C1 Edmund 62-932 telecentric lens, 173 mm working distance; C2 camera; C3 backlight).

## Option C: through a furnace slot and a flat quartz wall

**Path.** The coupon sits in the 50 x 50 mm square section of the quartz tube, at the center of the growth
furnace. The furnace has a 24 x 16 mm slot on each side where its two halves meet (GC02). The camera looks in
through the rear slot and one flat 3 mm quartz wall. The backlight shines in through the front slot and the
opposite wall, so the forest shows as a shadow against a bright field. Today's cell has no window opposite its
viewport, so this also closes IF-04. Checks in [`cad/out/report_c.md`](cad/out/report_c.md):
- Both the camera's and the backlight's beams reach the forest band (from the coupon top to 9.6 mm above it) and
  are not blocked.
- The lens front sits 48 mm outside the furnace's rear face. Focus moves 2.5 mm because of the flat wall, which
  the working distance already includes.

**Heat at the lens.** A 24 x 16 mm opening at 750 C radiates about 24 W into the half-space in front of it.
Seen from the slot, a 40 mm lens front 158 mm away subtends a view factor of about 0.016, so it receives about
0.4 W (a blackbody estimate). A hot mirror or a plain IR-blocking window in front of the lens takes most of that.
The hot air from the slot rises past the lens rather than into it, because the slot faces sideways.

**Glow.** At 750 to 950 C the coupon, sled and tube walls glow red and near infrared. A blue backlight with a
matching band-pass filter on the lens keeps the shadow edge sharp. Check the C3 backlight's color before POC-IS-01;
if it is white, add the filter.

**Fouling.** A hot wall gets coated. Ethylene and its breakdown products leave amorphous carbon on quartz at
growth temperature, and the window flats sit right next to the coupon. This is the main imaging risk of option C
(RISK-341). The plan:
1. **Watch the window every run.** Record the backlight's mean gray level, seen through the empty section,
   before each insert. A 10 % drop from the clean value is the trigger. The camera does this with no extra parts.
2. **Burn it off.** With no sample in the tube, the tube is held at 800 C, purged with argon, flushed with dry air
   for 10 min, then purged with argon again before any hydrogen flows. Carbon oxidizes fast above about 600 C, and
   a 10 min burn-out at 800 C is the usual cleaning step for quartz CVD tubes (agent estimate of the time; POC-301
   measures how often it is needed). The sled waits in the load lock, behind the inner gate, during the burn-out.
3. **Interlocks before the first burn-out.** Air must never meet hydrogen or ethylene. Air needs its own normally
   closed valve, wired into the safety chain (REQ-313). The supervisor allows air only after an argon purge of six
   tube volumes with hydrogen and ethylene shut, and allows those gases again only after a second argon purge.
   Air is not in today's gas set, so the safety task has to add it (IF-14), along with a dew-point limit so that
   the burn-out does not add water to the next run.
4. **Spare tube.** The custom tube (GC03) is bought two at a time, because hot quartz devitrifies and the flats can
   pit. A second tube and the burn-out logs show whether the flats keep their optical quality over months.

**What it costs in time.** If the window needs a burn-out every 10 runs, about 20 min each time (heat from 750 to
800 C, purge, air, purge), that adds 2 min a run on average. `cycle_time.py` leaves this out until POC-301 gives
the interval.

## Option B: today's viewport, with a second heater in the field

**Path.** As today: the camera looks through the cross's 4.5 in. viewport (G17) with an argon purge (C11, C12),
and there is no window opposite (IF-04 stays open), so the forest is lit from the front, not shown as a shadow.
`cad/out/report_b.md` checks that the camera still sees the forest band from the coupon top to 4 mm above it.

**Glare.** The top heater's face sits 8 mm above the coupon, and the camera's field is 10.6 mm tall. Its glowing
face (850 to 950 C) therefore sits at the top of every frame, with the coupon and the bottom heater's glow at the
bottom. A blue filter helps. Even so, a front-lit black forest between two glowing surfaces is a much weaker edge
than option C's shadow. REQ-401's 2 um height resolution has not been shown in this geometry.

**Room for the forest.** REQ-403 asks for forests up to 6 mm tall. An 8 mm gap leaves 2 mm before a tall forest
touches the top heater. The gap could be raised to 10 to 12 mm, at the cost of some of the gas heating that is the
point of option B (de Villoria 2009 used 8 mm).

**Fouling.** The viewport is cold, so condensable products of ethylene breakdown (tars) settle on it. With a second
hot surface over the coupon, the gas there gets hotter, so more of those products form. The purge flow (C12) keeps
the viewport clean in the meantime. Kodial glass cannot be baked hot, so cleaning it is a manual maintenance step
(the operations model's viewport task). How often it is needed has to be measured, as for option C.

## Sources

- Guzman de Villoria et al. 2009 (the 8 mm top heater) and In et al. 2011 (the slot and square section), as read
  in [`research/edison/2026-12-15-cold-vs-hot-wall/README.md`](../../../research/edison/2026-12-15-cold-vs-hot-wall/README.md).
- Geometry: [`cad/model_c.py`](cad/model_c.py), [`cad/model_b.py`](cad/model_b.py) and their reports.
