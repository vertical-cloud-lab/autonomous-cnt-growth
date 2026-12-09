# Design-for-X review: autonomy, control and data

Drafted by Claude for issue 24 on 2026-12-09, against the design-for-x skill's checklist (sections 1, 3
and 6 to 9). This layer has no custom machined parts, so manufacture and assembly appear only where
the control hardware touches them. **Nothing here has been reviewed by a person.** Level II and III
hazards need EHS's review, and the mains wiring needs a qualified electrician's, before anything is
built or powered.

## Safety (skill section 1)

| Hazard | BYU level (proposed) | What this layer does | Who closes it |
|---|---|---|---|
| Air into a hot tube holding hydrogen or ethylene | II | Flammable gas only in `reduce` and `grow`, and only when the purge count, exhaust, chain, furnace band and gas detector all pass (`flammable_requires`). The robot opens the tube only below 100 °C with flammable setpoints at zero (rules `open-hot` and `purge-out`; faults F13 and F18). Normally closed valves are powered only by the chain | EHS: the purge limit, from POC-A03 |
| Flammable leak into the room | II | The gas detector's relay opens the chain with the computer off (IO-04). The supervisor's safe stop closes the valves, opens the purge, drops heat and keeps recording. The gas-alarm example run and its animation show the order | EHS and the gas-handling task: detector, cabinet, excess-flow devices |
| Heater runaway | II | Independent over-temperature relay with its own thermocouple (E804, IO-05). Software limits sit below it (setpoint 850 °C against a 900 °C trip). The monitor thermocouple cross-checks the controller's (F07, F08) | Furnace task: trip value and heater rating |
| Software defect, crash or lost network | II | Software can drop requests but never arm the chain (REQ-801; property P3 in `interlocks.py`). The I/O node's watchdog drops heat and flammable after 5 s (REQ-802, P5). The envelope check comes before every recipe and every setpoint (REQ-803). No agent tool can arm, reset or acknowledge (REQ-804) | POC-A04 bench test |
| Single failure in the chain (welded contactor, stuck valve, shorted channel) | II | Two elements in series per hazard with monitored feedback. `check_single_faults` shows a single contactor is UNSAFE and two monitored ones are safe-detected. E-stops sit on separate inputs, so neither masks the other (ISO/TR 24119) | Electrician and EHS; daily proof test |
| Robot motion near people | II | Robot moves only inside recipe steps, at most 250 mm/s TCP (envelope). The animation's motion check found two collisions in the schematic layout before rendering. The robot's own safety configuration is the handling task's job | Handling task's risk assessment (ISO 10218, ISO/TS 15066) |
| Remote start of heat or gas with nobody present | II | Recipes that heat or flow flammable gas need `attended_by` until EHS approves unattended operation (REQ-805). Tailscale access never reaches the chain | EHS (RISK-801) |
| Mains wiring (heater contactors) | II | 24 V control side only in this layer. Contactors are sized from the furnace's current, still open | Qualified electrician |
| Lasers (in-situ sensor) | depends on class | None yet. A laser interlock would be one more trip input on the safety controller | BYU laser safety officer, if a class above 2 is chosen |

Every hazard above, with its controls, goes into `requirements/risks.csv` when PR 15 lands. The
proposed project risks are in [`risks-proposed.csv`](../requirements/risks.csv).

## Automation (skill section 3)

| Check | Status |
|---|---|
| Every action a recipe needs is software-addressable | In simulation, yes (`devices/base.py`). On hardware it depends on each device's interface, which POC-A01 tests first for the indenter and furnace controller |
| Every state that matters is measured, not assumed | Chain state, output status, end-cap closed, valve positions (feedback) and sample location are read (IO-17 to IO-19, IO-06, IO-09). Substrate presence on the carrier is **not** measured yet: a gap |
| Safe state on loss of power, network or the controlling process | Valves normally closed, heaters off, purge normally open. Watchdog after 5 s. The supervisor's safe stop is idempotent and each step is guarded |
| Robot-friendly parts | Belongs to the handling task: one carrier size, lead-ins, fiducials |
| One recipe format and one log format | One YAML recipe schema and one event-model record for every device and stream ([`data-format.md`](data-format.md)) |

## Test (skill section 6)

| Check | Status |
|---|---|
| Each subsystem testable alone, inert and cold first | The simulated instrument runs every recipe and fault in seconds. The hardware order is a cold inert dry run, then heated inert, a leak check, then the first flammable run with a person present and EHS's approval (instrument-control skill, section 7) |
| Start-up self-test | Specified (every sensor answers, every valve moves and reports, the chain's proof test, a pressure-decay leak check). Not yet written as `commission.py`: a gap |
| Test points | The I/O node reads every chain output back (IO-17 to IO-19), so a wired chain can be compared with `chain()` in POC-A04 |
| CI | `control/ci/control-tests.yml` runs the 80 tests. A person must copy it into `.github/workflows/`, because the bot cannot (REQ-807) |

## Service (skill section 7)

| Part that wears, drifts or gets swapped | How it comes out | How the instrument shows it is right |
|---|---|---|
| Thermocouples (monitor and over-temperature) | Plug-in connectors at the I/O node and the relay | F07 (open) and F08 (disagreement with the controller's thermocouple) |
| Mass flow controllers (calibration drift, maker change) | Driver swap with no recipe change. The same recipe gives the same streams with maker B's driver (`test_driver_swap.py`) | F09 (flow deviation), and the calibration date in every run's `devices` |
| E-stops, reset button, switches | Front-panel devices on connectors | Daily proof test: each trip device opened alone shows on the controller |
| Supervisor computer | Reinstall from the repo: a locked dependency list (`requirements-lock.txt`), with no state outside git and the run folders | The test suite, then one simulated run |
| Safety controller configuration | Exported file in the repo, reviewed like the envelope | The POC-A04 vector table, rerun after any change |

## Cost (skill section 8)

The control BOM ([`bom-control.csv`](bom-control.csv), checked with `bom_check.py`: 0 errors) is
**$2,658 to $4,098** for 15 lines: thirteen at DAL's fetched prices of 2026-11-22, plus agent
estimates for the supervisor computer and the reset button. A 16th line, the exhaust O2 analyzer (qty
0, POC-A03), is not in the total. Most lines
are DAL's own parts, so the two machines share spares and know-how. AutomationDirect is a third
vendor besides DigiKey and McMaster-Carr for that reason. TRC Electronics and Wolf Automation are
where DAL read the price; look for both parts on DigiKey before choosing. There is no cost target
for this layer yet: Sterling sets it from the budget.

The big control-related costs sit in other tasks' BOMs: the indenter or custom tester, the robot,
the gas detector, and the furnace controller.

## Not checked

- Any wired or powered hardware: nothing is built.
- Timing of the chain (relay and valve closing times), common-cause failures, a performance level
  under ISO 13849-1, and the mains side.
- Each real device's remote interface (POC-A01), the height signal at temperature (POC-A02), and the
  real tube's purge (POC-A03).
- Cybersecurity beyond the design: no penetration test, and no Tailscale ACL review by the tailnet
  admin.
- The animation's geometry is schematic. Its motion check covers only that schematic layout;
  the instrument's CAD has no motion check yet.
