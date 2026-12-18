# Interlocks: cause and effect (hardwired)

Status (2026-12-09, round 3): **agent-proposed.** This is the wiring the safety controller (BOM SF1 to
SF3) must implement. No part of it is approved; BYU EHS, the Fire Marshal and the Laser Safety
Officer review it with the hazard register (`risks.csv`) before anything is wired.

**Rules.**

- Every row below works with the control computer off. Software can drop a permit (open the
  chain) and can read every input, but it can never close the chain, bypass an input or reset a trip.
- A trip latches. Re-arming takes a person at the instrument pressing the reset button (SF1's
  monitored manual reset), and only after every trip input is healthy again.
- Every final element fails safe on loss of power: the flammable valves are normally closed and
  spring-return, the heater contactors (SF9) open, the laser shutter closes, and the purge valve
  is normally open through a fixed flow limit.
- Two contactors in series switch each high-energy output (heater, valve power). The controller
  monitors their mirror contacts and refuses to reset if one is welded.

These rules are REQ-903, REQ-904, REQ-911, REQ-912, REQ-915 to REQ-917, REQ-920 and REQ-921 in
[`requirements.yaml`](../../requirements/requirements.yaml).

## Signal names

Names follow the chain model in the control task's branch (`control/cntctl/interlocks.py`, issue 24),
so the software model, its tests and this wiring describe one thing. Inputs read true when healthy.

| Input | Device (BOM) | Kind | Control task's fault code |
|---|---|---|---|
| `estop_ok` | 3 E-stops, dual channel (SF4, SF5) | latching trip | F01 ESTOP |
| `exhaust_ok` | cabinet, enclosure and process-exhaust flow switches (SF19); 5 s filter in SF1 | latching trip | F02 EXHAUST_LOST |
| `gas_ok` | trip relays of the 3 combustible gas detectors at 25 % LFL (SF13) | latching trip | F03 GAS_ALARM |
| `overtemp_ok` | independent limit relay and its own thermocouple (SF7, SF8) | latching trip | F04 OVERTEMP_TRIP |
| `endcap_closed` | tube end-cap clamp switch (growth task's hardware) | permissive, non-latching | F05 ENDCAP_OPEN |
| `watchdog_ok` | I/O node heartbeat from the supervisor | permissive | F06 WATCHDOG |
| `supply_ok` *(new)* | low-pressure switches on hydrogen and ethylene delivery (SF17) | latching trip | none yet |
| `purge_supply_ok` *(new)* | low-pressure switch on the inert purge supply (SF17) | latching trip | none yet |
| `tube_pressure_ok` *(new, issue 84)* | pressure switch PS-1 on the exhaust cross, 4.5 kPa gauge (Dwyer 1950-20-2F, gas ends GE15): both tube outlets blocked | latching trip; also closes the purge stop valve V6 while tripped (note 7) | F24 TUBE_PRESSURE_TRIP |
| `doors_closed` *(new)* | enclosure door switches (SF20) | trip while flammable gas flows; permissive otherwise | none yet |
| `cooling_ok` *(new)* | water flow switch on the cell coil's return, under the deck (growth G51, Gems FS-380, 0.15 gpm; issue 84) | latching trip (heat only) | F22 COOLING_LOST |
| `o2_room_ok` *(new)* | room O2 monitor at 19.5 % (SF16) | alarm and trip | none yet |
| `laser_cover_ok` *(new)* | cover switch on the laser enclosure, if a Class 3B laser is kept | laser only: modeled with the rest of the laser loop (lid, camera shield, sled position, at-line lid) in `control/cntctl/raman.py` (issue 84) | none: the laser drops and growth goes on, so it is not a safe-stop fault |
| `robot_clear` *(new)* | the robot's safety-rated "outside the reactor zone" output | permissive for the end cap and the laser | F15 ROBOT_STOP (related) |
| `reset` | reset button at the instrument (blue, beside the stack light) | person only | — |

The inputs marked *new* are not yet in the control task's model. Adding them is an open question
for that task (listed at the end).

## Matrix

X: the input's loss forces that output to its safe state. P: the input is a permissive (the output
needs it, but losing it does not latch a trip). Blank: no effect.

| Input lost | Flammable valves (source and point of use) | Heater contactors | Inert purge | Laser shutter | Robot | Alarm | Latch |
|---|---|---|---|---|---|---|---|
| `estop_ok` | X close | X open | opens | X close | X stop (category 0 or 1) | red + horn | yes |
| `exhaust_ok` (over 5 s) | X close | X open | opens | | protective stop | red + horn | yes |
| `gas_ok` (25 % LFL) | X close | X open | opens | X close | protective stop | red + horn; leave the room | yes |
| gas warning (10 % LFL, not a trip) | | | | | | yellow + software page | no |
| `overtemp_ok` | X close | X open | opens | | | red | yes |
| `supply_ok` | X close | X open | opens | | | red | yes |
| `purge_supply_ok` | X close | X open | (lost) | | | red | yes |
| `tube_pressure_ok` (PS-1, 4.5 kPa) | X close | X open | X close through V6 while tripped (note 7) | | | red | yes |
| `doors_closed` | X close if open while flammable gas flows | P | | X close | P | yellow | yes, while flammable gas flows |
| `cooling_ok` | | X open | | | | red | yes |
| `o2_room_ok` | X close | X open | X close (stop adding inert gas) | | protective stop | horn at the door | yes |
| `laser_cover_ok` | | | | X close within 0.1 s | | yellow | no |
| `endcap_closed` | P | P | | | | | no |
| `robot_clear` | | | | P | P for the end cap | | no |
| `watchdog_ok` | P (drops) | P (drops) | opens | X close | protective stop | yellow | no |
| mains power | close (no power) | open (no power) | opens (no power) | close | stop | UPS (SF12) keeps detectors, SF1 and horn alive 30 min | yes |

Notes on the matrix:

1. **Inert purge on loss of everything.** The purge valve is normally open and fed through a fixed
   orifice or needle valve that bypasses the MFC. An unpowered MFC normally closes, so a purge
   through it would stop at the moment it is needed. The control task's model already treats the
   purge as normally open (`purge_open = not (live and purge_close_req)`); the fixed flow limit is a
   requirement on the growth task's gas train (REQ-921, "flow-limited inert purge").
2. **The O2 row is the exception.** On an O2 alarm the purge must also stop, or the instrument
   keeps adding argon to a room that is already short of oxygen. SF1 therefore closes the purge
   valve on `o2_room_ok` lost; that needs a second, normally closed valve in series with the normally
   open one. This is a choice for EHS: purge-on-failure protects the hot tube, purge-off protects
   people, and the O2 alarm means people may be at risk.
3. **Door switches.** Opening an enclosure door with no flammable gas flowing is normal (loading,
   service) and only removes permissives. Opening it while flammable gas flows is a trip, because
   the enclosure exhaust no longer captures a leak.
4. **Robot.** The robot's own safety I/O does the stopping. SF1 sends it one safety output (stop)
   and reads one safety input (`robot_clear`). The robot opens the tube or reaches into the reactor
   only when SF1 permits it: flammable valves closed, purge complete (software confirms the O2
   reading and volume count), hot zone below the hand-off temperature (REQ-916).
5. **Unattended runs.** All of the above, plus the 24 h self-test (REQ-920): software drops each
   permit in turn and confirms that each output and each contactor's mirror contact responds. It also
   reads each detector's 4-20 mA signal to confirm the detector is alive. A failed self-test blocks
   the next flammable step and pages the on-call person.
6. **Response time.** From any trip input to the flammable valves closed in 1 s or less (REQ-903).
   SF1's response time and the valves' closing time are both datasheet values to confirm on the
   bench (POC-902).
7. **Tube pressure switch (issue 84).** PS-1 trips only when the bubbler path and the relief RV-1 (two valves) are
   both blocked: with one outlet blocked, the purge vents through the other below PS-1's set
   (design/growth/gas-ends/out/sizing.md S2 to S4). It is the second exception to purge-on-failure,
   through the same V6 as the O2 row, because feeding a tube whose outlets are both blocked takes it
   toward its 3 psig rating. It is not latched for the purge: when the pressure falls below the
   switch's reset the purge opens again, so a still-blocked tube is held near 4.5 kPa while it cools.
   The chain itself stays latched until a person resets it. EHS to confirm.

## Not in the hardwired chain (software only, by design)

These checks live in the supervisor (control task's F07 to F18). They add protection but never
replace a row above:
- MFC deviation;
- thermocouple disagreement;
- recipe envelope;
- the flammable precondition;
- the O2 reading at the reactor exhaust;
- the purge volume count;
- step time-outs;
- the too-hot-to-open check.

## Open questions for the control task (issue 24)

1. Add `supply_ok`, `purge_supply_ok`, `doors_closed`, `cooling_ok`, `o2_room_ok` and
   `laser_cover_ok` to `TRIP_INPUTS` or `PERMISSIVES` in `interlocks.py`, with fault codes, so the
   exhaustive property check covers them.
2. Model the O2 exception: a second, normally closed purge valve that closes on `o2_room_ok` lost.
3. Confirm the reset is SF1's monitored manual reset (a person at the instrument), so the
   supervisor never re-arms the chain.
