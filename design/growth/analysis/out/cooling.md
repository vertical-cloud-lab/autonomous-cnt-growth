# Cooling water for the reaction cell

Made by `design/growth/analysis/cooling.py` (v4 note 2:15, issue 84). Hand calculations; inputs and sources are in the script's `INPUTS`.

## C1. Heat into the water

| Case | Heat (W) | Water rise at 1 L/min (K) |
|---|---|---|
| 750 C, coupled heat-flow model | 165 | 2.4 |
| 950 C, the model scaled by S5's 750-to-950 ratio | 235 | 3.4 |
| 750 C, S5 upper bound | 413 | 5.9 |
| 950 C, S5 upper bound | 628 | 9.0 |

The design load is the coupled heat-flow model scaled to 950 C: **235 W**. The S5 hand estimate is an upper bound (628 W at 950 C), because it puts every watt into the walls.

## C2. Pressure drop at 1 L/min

- Coil: 3.56 m of 1/4 in. copper (4.83 mm bore) from the model's route; velocity 0.91 m/s, Re 4385 (turbulent), coil correction x1.16: **0.137 bar**.
- Bends, compression adapters, barbs and couplings (sum of K = 11.4): 0.047 bar.
- Hoses, 3/8 in. ID, 4.5 m: 0.0037 bar.
- Flow switch: 0.03 to 0.14 bar (to confirm on the maker's chart).
- Total: **0.22 to 0.33 bar**, against the NRC400 pump's 0.88 bar at 1 L/min, so the flow will settle above 1 L/min.

## C3. Chiller

Laird Thermal Systems NRC400 (thermoelectric, 400 W at a 20 C set point and 20 C ambient, 1 L/min at 0.88 bar, 100 to 230 V, 4.85 A, RS-232; 413 x 274 x 400 mm, 24 kg). Air enters its front and leaves its back, and its manual asks for 0.4 m clear in front and behind and 0.25 m at the sides (section 9, fig. 6), so it stands on the floor beside the growth enclosure, not on the bench's shelf (groups/water.py; in Rob's lab plan the gap between the enclosure and the fume hood leaves 201 mm at each side, an open item). It covers the design load with a factor of 1.7. If the S5 bound were real, the loop would run warmer than its set point, not fail: the coil's job is to keep the CF seals, the viewport and the gate valve's O-ring cool. The flow switch cuts the heater in hardware (design/safety/interlocks.md); the chiller's temperature and alarms are read over its RS-232 port by the supervisor, which is logging, not a safety function. Trigger to change: POC-302 measures more than 300 W into the water (outlet minus inlet temperature times flow).

## C4. Flow switch

Gems FS-380, brass, 0.15 gpm actuation (0.57 L/min falling): trips at about half the normal flow, far enough below it not to chatter, and well above zero so a kinked hose trips it.

## Checks

| Check | Result | Detail |
|---|---|---|
| C2 the pump moves 1 L/min through the circuit with pressure to spare | pass | circuit 0.22 to 0.33 bar at 1 L/min; pump 0.88 bar; margin 0.55 to 0.66 bar |
| C3 the chiller covers the design load (950 C, coupled model) with a factor of 1.5 | pass | 235 W x 1.5 = 353 W against 400 W |
| C3 the S5 upper bound at 950 C exceeds the chiller (stated, not hidden) | pass | 628 W > 400 W: if POC-302 measures more than 300 W into the water, change to building water or a larger chiller (NRC1200: 1.2 kW) |

Hot-wall note: a hot-wall tube (child 1's option C) needs water only at its end flanges; the same chiller and flow switch serve it with two short coils instead of one on a cross.
