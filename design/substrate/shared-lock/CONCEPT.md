# Shared load lock (option B): the concept every script here works from

Working note for issue 119 (2027-01-01). Rob and Sterling agreed on the shared load lock (DEC-214, option B):
Sterling, 2027-01-01: "we both agreed on the shared load lock design that allows us to perform growth without
exposing the iron to air." Everything below that is not quoted from Rob or Sterling is **agent-proposed**. Rob's
proposals from his comment of 2027-01-01 04:28 UTC (issue 119) are marked **proposed (Rob)** until Rob or Sterling
confirms them.

## Frame

Option C's growth frame (design/growth/options/cad/model_c.py): x along the gas flow, x = 0 at the growth zone's
center; y from the front (robot side, -y) to the rear (+y); z up, z = 0 on the tube axis, 1,066.6 mm above the floor.
Millimeters.

## Hardware

| Where | What | BOM |
|---|---|---|
| Lock | option C's 6 in. CF six-way cross, center at x = 856.2, y = 0, z = 0 | GC10 |
| Lock -x | option C's stack to the tube, unchanged: CF-to-ISO100 adapter, 4 in. inner gate, reducer, exhaust tee, coupling | GC09, GC08, GC07, GC06, GC04 |
| Lock +x | the **tube arm**: option C's 36 in. magnetically coupled linear-rotary arm, unchanged | GC12, GC13, GC14 |
| Lock +y (rear) | the **sputter gate** (4 in., 6 in. CF, actuator turned toward +x), spool, 10-to-6 in. reducer, then the sputter module's 10 in. process cross, centered at y = +468.3 | SB33, SB07, SB05, SB01 |
| Sputter cross | gun on top in the 6 in. nipple; ellipsometer heads on its +-x ports (70 degrees); pump on its bottom port | SP01, SP07, SP12, SP13, SP18 |
| Sputter cross, far (+y) port | 10 in. CF multiport: the **sputter arm** (about 24 in. stroke), shutter drive, crystal monitor feed, argon, gauges | SB03, SB32, SP17, SB30, SP08, SP05 |
| Lock -y (front) | viewport (a camera can watch the exchange) | new |
| Lock +z | O-ring top flange and a **powered hinged lid** (pneumatic, opens 100 degrees toward +y): the robot's way in | new (in place of option C's robot-door gate valve, second GC08) |
| Lock -z | 6 to 4.5 in. CF reducer, then a 4.5 in. CF four-way cross: KF40 port to a soft-start roughing valve and the **lock pump**; a tee with the full-range gauge, the argon vent and the **bypass valve** to the sputter chamber; the **lift** (bellows linear feedthrough, about 200 mm stroke) on its bottom port | new |
| Sputter pump | proposed (Rob): HiCube 300 Neo (HiPace 300, air cooled, MVP 030-3 diaphragm backing pump) in place of SB34 to SB39 | new |
| Lock pump | proposed (Rob): a small oil-free pump for the lock only, in place of G40 | new |
| Cooling | proposed (Rob): building chilled water for the gun and the crystal monitor, no SB45 chiller; no growth chiller (G57) because the hot-wall tube has no water-cooled cell | |

**Two sleds.** The tube's quartz sled (GC17, with its alumina post and the finger reliefs under the carrier's
notches) never leaves the tube side. The **sputter sled** (6061, as SB49: 200 x 56 x 8 mm, its pocket 40 mm from
its -y end, two 5 mm slots for the lift's prongs open at that end) never leaves the sputter side. It runs on rails
from y = +20 mm in the lock to the sputter cross, with its underside at z = +11 and the coupon face at z = +20: above
the tube sled's post (top at z = +4) and the tube arm's rod (top at z = +8). So the tube's carbon-coated sled never
enters the sputter chamber, and the two sleds can stand over each other in the lock.

**The lift's fork.** Four prongs, 3 x 3 mm and about 50 mm tall, at x = +-5.5 and y = +-13.7 mm from the carrier's
center. They rise through the tube sled's finger reliefs and the sputter sled's slots. The lift moves the carrier
from one sled to the other and raises it to the lid, where the robot takes or leaves it in open air.

**Two arms** (Rob's side found that one arm through both chambers would keep the tube's gate from closing): the
tube arm (+x, unchanged) and the sputter arm on the sputter cross's far port. The sputter sled's pocket travels
468 mm from the lock's center to the sputter position, so the 18 in. (457 mm) arm is too short; about 24 in. is
proposed. Option C's y arm (GC22), one drive (GC13) and its robot-door gate valve go.

**Where it stands.** The lock, the tube arm and the sputter module sit outside the growth enclosure, whose east
wall runs between the inner gate and the lock. The gun and its 1 kV lead are not inside the flammable-gas enclosure.

**Volumes (first estimate, the CAD confirms):** lock about 7.5 L (cross 4.4 L, lower cross 1.0 L, adapter and gate
cavities about 2 L); sputter chamber about 27 L.

## One run, step by step (steady state)

Coupon N grows in the tube on the tube sled; coupon N+1, already coated, waits on the sputter sled in the sputter
chamber, under vacuum, with the sputter gate closed.

1. **Forest out of the tube.** Growth N ends; the tube is purged with argon. The lock is filled with argon to
   1 atm. The inner gate opens, the tube arm pulls the tube sled into the lock, the inner gate closes.
2. **Forest out of the lock.** The lock is flushed with argon. The lid opens (room air comes in). The lift raises
   forest N clear of the tube sled, the tube arm moves the empty sled 45 mm toward +x (the CAD's spot 2; 75 mm overruns the tube arm, planted fault F4), the lift raises forest N to
   the lid, and the robot takes it. The lid closes and the tube arm brings the sled back under the lift.
3. **Coated coupon onto the tube sled.** The lock is flushed and pumped (lock pump), then pumped through the bypass
   valve into the sputter chamber's turbo to transfer pressure. The sputter gate opens. The sputter arm brings N+1
   over the tube sled. The lift takes N+1 off the sputter sled, the sputter sled goes back, the sputter gate closes,
   and the lift sets N+1 on the tube sled.
4. **Into the tube.** The lock is filled with purified argon to 1 atm. The inner gate opens, the tube arm pushes
   N+1 into the growth zone and lets go, the inner gate closes. Growth N+1 starts.
5. **Next coupon in, during growth N+1.** The lid opens, the robot sets bare N+2 on the raised lift, and the lid
   closes. The lock is flushed and pumped, then pumped through the bypass. The sputter gate opens, the sputter sled
   comes under N+2, the lift sets N+2 in its pocket, and the sputter arm takes it to the sputter position. The gate
   closes. N+2 is sputtered and read by the ellipsometer, then waits in vacuum.

Steps 1 to 4 keep the tube idle; step 5 overlaps growth. Two lid openings, two pump-downs and two fills a run.
