# Autonomy, control and data layer

How the instrument is run by software and by an AI agent, and what neither can override. This
covers Claude's SSH access over Tailscale, the device drivers and their interfaces, the closed loop
(propose, run, interpret, iterate), the simulated devices used for testing, the guardrails and
interlocks, and the data model. The code is in [`control/`](../control/README.md) and the record
format in [`control/data-format.md`](../control/data-format.md).

## Where it stands

| Date | Round | What changed |
|---|---|---|
| 2026-12-09 | 1 | First design and skeleton (issue 24, task 8 of the issue 9 kickoff). One recipe runs end to end on simulated devices, with the envelope checked before every recipe and every setpoint. 21 fault codes are each injected and each ends in a safe stop. The hard-wired chain's logic is checked over every input combination and for single faults. The run record validates against the Bluesky event-model schemas. A 10-iteration closed loop runs, and a driver swap to a second MFC maker works. 80 tests pass. **No hardware, no approved numbers, no safety review.** |

## 1. Short answers

1. **What "AI native" means here.** Sterling's words were "give Claude SSH access over Tailscale and
   let it run wild, with some [prods] on our side" (debrief, 08:31). In this design Claude reaches the
   instrument computer over Tailscale SSH as an unprivileged user. It can read every record, run
   analyses, write recipes, check and submit them, run closed-loop campaigns, and steer a growing
   forest inside ranges the recipe declared in advance. It cannot widen the operating envelope, arm
   or reset the safety chain, acknowledge a fault, clear a HOLD, or reach a device port. It runs wild
   inside the envelope. The prods are the envelope, HOLD, the attended-operation rule and the review
   gates.
2. **Safety lives in hardware.** A safety relay passes power to two normally closed flammable-gas
   valves in series and two heater contactors in series. The relay's inputs are the E-stop, an
   exhaust-flow switch, the gas detector's relay and an independent over-temperature relay, and it
   reads feedback from the valves and contactors. Software can drop its requests but can never arm
   the relay; a person presses reset. The I/O node drops heat and gas, and opens the inert purge, if
   the supervisor is silent for 5 s. That logic is checked over all 2,048 input combinations and with
   each valve or contactor stuck on, and the simulated instrument runs on the same function.
3. **One supervisor owns the hardware and one queue.** Every recipe is checked against the envelope
   before it runs, and every setpoint again as it is sent; nothing is silently clipped. byu-vcl
   learned this the hard way: "Two agent sessions once drove the CubXL a few minutes apart."
4. **Data are open and standard where a standard exists.** Each run is a stream of Bluesky
   event-model documents (start, descriptor, event, stop) in JSON lines, with UCUM units, an
   uncertainty for every measurement, and refused and failed runs recorded too. CSV and a
   Frictionless `datapackage.json` come out of it for anyone. Tests validate the records against
   `event-model`'s own schemas.
5. **The closed loop** has three rules. Every proposal states a hypothesis and an expected interval.
   Every proposal passes the envelope check before it can run. Every result is judged against its
   expectation and logged. Decisions about a forest that is still growing are made by a local policy
   within a second of the measurement, never by waiting on the network or a language model.
6. **Cross-vendor.** Each device class has a small interface. Swapping one MFC maker for another,
   with a different protocol, units and standard conditions, changes only the driver (tested).
7. **Still open** (section 11 and the [POC plan](../control/poc-plan.md)): every real driver, and
   above all whether the indenter and the furnace controller have documented interfaces. Also
   whether the in-situ height signal survives growth conditions, whether EHS will allow unattended
   runs with flammable gas, and every number in the envelope.

## 2. What this layer is for: Rob's central question

Rob asked which scientific questions can *only* be answered by this custom instrument, not by a
commercial CVD system (debrief, 04:08). None is accepted yet (`requirements/questions.yaml` on PR 15
is empty on purpose; the science-case task proposes candidates). This layer answers no question by
itself. It makes three kinds of "only here" claims possible, and each candidate question
should say which it needs:

| Capability | Why a person or a recipe-driven system cannot do it | What in this layer provides it |
|---|---|---|
| **A. Decide inside a run** from in-situ signals: end growth at termination, change the gas ratio when the growth rate falls, act within seconds | Growth changes within one run. Forests can stop abruptly (Meshot and Hart, *APL* 92, 113107 (2008)), and a fixed recipe cannot react | In-run steering inside ranges the recipe declares (`adjustable`), with the latency checked against the envelope's limit, every command logged with its reason ([`steering.py`](../control/cntctl/steering.py)) |
| **B. Link growth to mechanics on the same forest**, with no person handling it between growth, weighing and indentation | Handling changes and damages forests; manual logs drift | Robot moves between named stations inside one recipe; one run record holds growth, in-situ, mass and indentation data on one clock ([`data-format.md`](../control/data-format.md)) |
| **C. Enough complete records**, failures included, to fit and test models of growth | A person logging by hand records the runs that worked | Every run, refused and faulted runs included, is a validated record; closed-loop campaigns log every proposal, hypothesis and verdict ([`campaign.py`](../control/cntctl/campaign.py)) |

The memo asks for exactly this justification: agencies "should seek out proposals that thoughtfully
integrate AI into scientific workflows, rather than projects that apply AI for incremental gains or
without clear justification for why the problem requires AI-specific methods" (M-26-16, p. 5).
Capability A is the strongest answer, because the decision has to be made during a run. Capability C
is the weakest on its own, because a careful person can do it more slowly.

## 3. What already exists

| What | What it shows | Used here |
|---|---|---|
| ARES, AFRL's autonomous research robot (Nikolaev et al., *npj Comput. Mater.* 2, 16031 (2016), [DOI](https://doi.org/10.1038/npjcompumats.2016.31)) | Closed-loop CVD growth of carbon nanotubes with in-situ Raman | Precedent for the loop. What this instrument adds (forests, in-situ height and mass, mechanics in the same loop) is the science-case task's comparison |
| Bluesky, Ophyd and `event-model` (NSLS-II; also at the APS through `apstools`) | Open experiment orchestration with a published document model | The run record's format |
| SiLA 2 (gRPC-based lab-device standard, v1.0 2019) and OPC UA LADS (OPC 30500) | Maker-independent device interfaces for lab equipment | Our device interfaces should map onto them. An adapter is a later step (section 7) |
| byu-vcl (read at `9c49a13`) | How the lab already gives agents hardware access: Tailscale SSH under tailnet ACLs, Pis treated as live equipment, CLI tools with exit codes and one-screen summaries, a HOLD lock, the twin's `propose(view)` policy interface | Copied (sections 4 and 5) |
| digital-alloy-lab FT-1 control (read at `555a01d`, PR 294) | Supervisor states, fault table, safe-stop order, watchdog numbers, simulated world with fault injection, exhaustive interlock check | Copied. DAL kept limits in config dataclasses with no recipe check, so the envelope check is new here |
| Commercial CVD systems | Recipe-driven tools run from the maker's software | Whether any offers an open, documented interface (REQ-101) is a question for the vendor drafts. byu-vcl's rePowder draft shows the questions to ask: "Any API (REST, OPC UA, Modbus)?", what format the process data are in, and whether they can be pulled programmatically |

## 4. Architecture

| Layer | What | Can | Cannot | If it fails |
|---|---|---|---|---|
| L0 hard-wired chain | Safety relay; E-stop, exhaust-flow switch, gas-detector relay, independent over-temperature relay; end-cap switch in series with the outputs; two flammable valves and two heater contactors in series, with feedback | Cut heat and flammable gas, open the inert purge, with every computer off | Be armed by software | Fails safe: de-energized means valves closed, heaters off, purge open |
| L1 I/O node and drivers | PLC or Pi I/O node on a direct link to the supervisor computer; device drivers | Pass requests to the chain, read every signal, run its own 5 s watchdog | Close the chain; accept connections from anything but the supervisor | Watchdog drops heat and gas |
| L2 supervisor | One process that owns every device port and the queue ([`supervisor.py`](../control/cntctl/supervisor.py)) | Check recipes and setpoints against the envelope, run steps, detect faults, safe-stop, write the record | Run anything the envelope refuses; resume after a fault without a person | The I/O node's watchdog; the record so far is on disk |
| L3 tool surface | `cntctl` CLI (later also as MCP tools), the same functions for people, agents and outside users ([`tools.py`](../control/cntctl/tools.py)) | Read, check, submit, read runs, run campaigns | Edit the envelope, arm or reset the chain, acknowledge faults, clear HOLD, raw writes: these do not exist as tools (tested) | Nothing moves; runs in progress continue |
| L4 agents and people | Claude over SSH; optimizers; students; outside users | Propose, analyze, decide inside the envelope (agents); approve, acknowledge, reset, change the envelope by reviewed pull request (people) | An agent cannot do a person's actions | A lost agent link does not stop a run |

The 10 s decisions (capability A) run in L2 with a local policy the recipe names. Claude chooses that
policy and its parameters before the run, and reads the result after.

## 5. Claude over SSH and Tailscale

Copied from how byu-vcl and digital-alloy-lab already do it (their `CLAUDE.md` files and workflows):

1. **Network.** The instrument computer joins the lab tailnet with its own device tag. Access is
   Tailscale SSH under the ACLs in the lab's policy repository; a CI runner joins as an ephemeral
   tagged node and reaches the instrument on `tcp:22` only. The supervisor's own API listens on
   `127.0.0.1` and a local socket, reached over SSH, and the I/O node listens only on its direct link
   to the supervisor computer. DAL's warning applies: "whoever can connect can switch the heater
   contactor and the gas valves". No hostname, tag name, IP or MAC address goes into this public repo.
2. **Accounts.** The supervisor runs as its own user, the only one in the group that owns the device
   ports (`/dev/serial/by-id/...`, the I/O node link). Agents log in as an unprivileged account that
   can run any analysis it likes but can reach the hardware only through `cntctl`. People who
   acknowledge faults, clear HOLD and deploy envelope changes use a separate operator account. The
   supervisor tells the two apart by the socket's peer credentials. The skeleton runs in-process; the
   daemon and socket are the next step.
3. **Before acting.** Read-only first: `cntctl status`, `cntctl list-runs`, the HOLD flag, the
   thread. This is the rule byu-vcl wrote after an E-stop event, where a session retried with an
   outdated deck file. A refused or faulted run is reported, never retried around.
4. **Stopping it.** A person can always stop the instrument without the agent's cooperation: the
   E-stop (hardware), `cntctl` HOLD or stop from the operator account, or cutting the network (the
   run then finishes or safe-stops locally). byu-vcl found that neither cancelling the GitHub run
   nor the Tailscale client stopped a session that was driving hardware; a lock the hardware side
   honors did.
5. **Attended operation.** Until BYU EHS approves unattended operation, a recipe that heats the
   furnace or flows a flammable gas names the person present at the instrument (`attended_by`), and
   the envelope check refuses it otherwise. The instrument-control skill's rule is "Never start heat
   or gas remotely without a person at the instrument". So in year one, campaigns run while a
   trained student is in the lab, and the agent plans, analyzes and queues around that.

## 6. The closed loop

```
propose (with hypothesis and expected interval) -> envelope check -> run -> interpret -> log -> propose ...
```

- **Proposer interface:** anything with `propose(view) -> Proposal`, where the view holds only
  measured results, never the simulator's truth (byu-vcl's twin rule). The skeleton's `GPProposer` is
  a small Gaussian-process optimizer in pure Python, standing in for the agent.
- **Claude's role:** it sets the outer loop. It chooses the objective, the search space (inside the
  envelope) and the in-run policy, writes recipes with hypotheses, reads every result, decides what a
  refuted prediction means, stops a campaign, and writes the summary for people. A fast optimizer can
  run the inner loop under it. Each decision is logged with its actor (`agent:<name>`).
- **Interpretation:** a result inside the predicted interval is "consistent"; outside, it is
  "refuted", which is a finding about the model in that region. In the simulated
  10-iteration campaign ([`decisions.jsonl`](../control/examples/campaign-cmp01-decisions.jsonl)), the
  first three runs mapped the space. Of the seven that made predictions, five were consistent and two
  were refuted (both at the edges: 820 °C with little ethylene, and 690 °C). The best forest, 234 µm,
  beat the baseline recipe's 206 µm.
- **In-run steering:** the policy sees each in-situ reading. It may end the grow step early, or move
  a flow inside the recipe's declared range. The supervisor refuses anything undeclared, out of
  range, above the flammable total, or older than the envelope's latency limit (10 s, REQ-104). In
  the simulation at 820 °C, the termination watcher ended a 30 min grow step once growth had stopped,
  and the decision record shows its reason and latency.
- **Throughput sets what the loop can learn.** A simulated baseline run takes 2 h, most of it heating
  and cooling a tube furnace. The growth task's furnace choice (sliding or split furnace, fast heating
  by moving the sample) decides how many forests a day the loop gets; that number belongs in the
  proposal.

## 7. Drivers and interfaces

Every device class has a small interface ([`devices/base.py`](../control/cntctl/devices/base.py)),
a simulated backend, and later a real driver checked first against a fake that answers as its
manual says (instrument-control skill, section 5).

| Device | Interface to look for (confirm per model) | Status | Risk |
|---|---|---|---|
| Furnace controller | Industrial PID controllers commonly offer Modbus RTU or TCP | simulated | low if the furnace's own controller can be bypassed or read |
| Mass flow controllers | Digital (RS-485 or Modbus, EtherCAT and others) or analog through the I/O node; record each maker's standard conditions | simulated; second maker's driver and fake port tested | low |
| Pressure gauge, gas detector, exhaust switch | 4-20 mA and relay contacts into the I/O node and the chain | simulated | low |
| In-situ height sensor | Lab-built: Kelvin Chow's line protocol (230400 baud, one JSON message per line, ACK, BEGIN, END) | simulated | **high: signal at growth temperature** (POC-A02) |
| Balance | Serial command sets are documented by the makers (for example Mettler Toledo's MT-SICS) | simulated | low |
| Indenter | Commercial instruments may expose only the maker's software. A custom tester on a stage and load cell (the debrief's custom tip shapes) would be open by construction | simulated | **high: RISK-103** (POC-A01) |
| Robot arm | Universal Robots: RTDE, Dashboard Server, URScript; an official ROS 2 driver | simulated (stations only) | medium: reach and the end-cap transfer (POC-A05) |
| Mobile base | MiR: REST API | not simulated yet | medium |
| Safety I/O | PLC over Modbus TCP (DAL's choice) or a Pi I/O node with a watchdog | simulated | low |

A device that is reachable only through a maker's graphical program fails REQ-101. At best a camera
can read its screen, as DAL does with its atomizer's control panel. Its exception needs a DEC row from
Rob and Sterling.

**Open standards.** The interfaces here are deliberately close to what SiLA 2 features and OPC UA
LADS functional units express. Exposing the supervisor as a SiLA 2 server or a LADS device would let
other labs' schedulers drive it without our code. That is a stretch goal; no requirement asks for it.

## 8. Guardrails that software never overrides

| Hazard | Hardware path, with the computer off | Supervisor (software) | Test |
|---|---|---|---|
| Flammable gas leak | Gas detector relay opens the chain; flammable valves close; heaters drop; purge opens | GAS_ALARM, then safe stop | `test_fault[GAS_ALARM]`; `test_hardware_acts_when_software_does_not` |
| Exhaust lost | Flow switch opens the chain | EXHAUST_LOST | `test_fault[EXHAUST_LOST]` |
| Over-temperature | Independent thermocouple and latching limit relay (trip above the envelope maximum: 900 °C over 850 °C, placeholders) | OVERTEMP_TRIP; TC_FAULT; TC_DISAGREE | `test_fault[...]` |
| Air and hydrogen in a hot tube | End-cap switch in series with the flammable valves; inert purge valve normally open | Purge-before-flammable (envelope rule and runtime check); `flammable_requires` | `test_envelope`; `test_fault[FLAMMABLE_PRECONDITION]` |
| Opening a hot tube; picking a hot sample | End-cap switch drops heaters | Envelope rules; TOO_HOT_TO_OPEN with a fresh reading before every move | `test_fault[TOO_HOT_TO_OPEN]` |
| Overpressure | Relief valve or bubbler | OVERPRESSURE | `test_fault[OVERPRESSURE]` |
| Supervisor crash or hang | I/O node watchdog (5 s) | WATCHDOG; INTERNAL_ERROR | `test_fault[WATCHDOG]`, `test_fault[INTERNAL_ERROR]` |
| An agent asks for something unsafe | none needed | Envelope check per recipe and per setpoint; tool surface without unsafe tools; bounded, latency-checked steering; attended rule | `test_envelope`, `test_tools`, `test_fault[ENVELOPE_SETPOINT]`, `test_campaign::test_out_of_envelope_proposals_never_run` |
| Two sessions driving at once | none needed | One supervisor, one queue, HOLD | `test_hold_refuses` |
| Robot near a person | The arm's own safety configuration; the base's safety scanners | ROBOT_STOP | `test_fault[ROBOT_STOP]` |
| Indenter overload | The indenter's own limit | INDENTER_OVERLOAD | `test_fault[INDENTER_OVERLOAD]` |
| A fault "resolved" by software | Chain needs a physical reset | Nothing resumes until a named person (never an agent) acknowledges | `test_nothing_resumes_until_a_person_acknowledges` |

**Interlock logic check** ([`interlocks.py`](../control/cntctl/interlocks.py),
[`test_interlocks.py`](../control/tests/test_interlocks.py)). There are seven safety properties, each
an implication, enumerated over all 2,048 combinations of the 11 inputs. Each output must be able to
switch, so no property passes by never acting. Each check is shown failing on a planted fault: a
forgotten exhaust input, and an output that never switches. Single faults: one contactor or valve
welded is safe and detected, because the other element in series cuts the hazard and the welded
element's feedback blocks the next reset. A single element is **UNSAFE**. An element without
feedback is flagged as "safe-undetected", meaning fault accumulation. Not checked: real timing,
common-cause faults, the performance level, the wired cabinet. Switches in series mask each other's
stuck contacts (ISO/TR 24119), so the daily proof test opens each trip device on its own.

**Safe stop order**, each step wrapped so a failure is logged and the rest still run (DAL): drop
heater and flammable requests and open the purge; set the hydrogen and ethylene setpoints to zero;
argon purge on; furnace setpoint to ambient; robot stops where it is (a person may be near); indenter
retracts; exhaust keeps running; 30 s more of recording; then STOPPED until a person acknowledges.

## 9. Data model

[`control/data-format.md`](../control/data-format.md) has the full spec. In short: one folder per
run holding `documents.jsonl` (event-model start, descriptors, events, stop), the recipe and envelope
exactly as checked, bulk arrays as CSV with SHA-256, a one-screen `summary.json`, and a CSV and
Frictionless export. The streams are `process`, `insitu`, `states`, `commands`, `faults`,
`decisions`, `robot`, `balance` and `indentation`. Closed-loop campaigns add a `decisions.jsonl`
with every proposal, hypothesis, verdict and rejected proposal.

## 10. Simulated devices and what they leave out

The simulated instrument ([`devices/sim.py`](../control/cntctl/devices/sim.py)) models furnace ramp
and lag, passive cooling, MFC response, purge dilution, the hard-wired chain and watchdog, growth from
hidden kinetics with an onset temperature and Arrhenius growth and deactivation, sensor noise, a
microbalance, flat-punch indentation of a forest, robot stations, and 16 injectable faults. A run of
about 2 h of simulated time takes about 1 s.

It leaves out gas flow and mixing beyond a well-mixed tube, real growth physics (the kinetic
parameters are invented to give an interior optimum; nobody's data were fitted), robot kinematics,
timing jitter, network faults between supervisor and agent, and every real device protocol except
the hypothetical second MFC maker's.

The [3D animation](#3d-animations) is drawn from a simulated run's record; its geometry is schematic.

## 11. Proof-of-concept tests, design-for-X review, BOM

- [`control/poc-plan.md`](../control/poc-plan.md): the riskiest parts of this layer, each with pass
  criteria written before any data.
- [`control/dfx-review.md`](../control/dfx-review.md): safety, testability, serviceability,
  automation, cost.
- [`control/io-list.csv`](../control/io-list.csv): the signals of the chain and the I/O node.
- [`control/bom-control.csv`](../control/bom-control.csv): control and safety hardware in the LPBF BOM
  format. It goes into `bom/bom.csv` when the subsystems are joined.
- [`control/requirements-proposed.yaml`](../control/requirements-proposed.yaml): requirements this
  layer proposes (REQ-801 to REQ-808, a block chosen so that parallel branches do not collide), to go
  into `requirements/requirements.yaml` once PR 15 lands.

## 12. The memo, used carefully

| Passage (M-26-16) | Page | How this layer meets it |
|---|---|---|
| "robotics, automated laboratories" | 6 | Robot transfers inside a recipe; closed loop inside an approved envelope (sections 4 and 6) |
| "drive the redesign of these instruments with open interfaces, standardized data formats, and cross-vendor interoperability, making it easier for researchers to connect instruments and use the software tools best suited to their work" | 6 | Device interfaces and a tested driver swap (REQ-101, REQ-103); event-model records, UCUM units and Frictionless exports (REQ-102) |
| "thoughtfully integrate AI into scientific workflows, rather than projects that apply AI for incremental gains or without clear justification for why the problem requires AI-specific methods" | 5 | Capability A (decisions inside a run) is the justification; section 2 |
| "experimental records, negative results, and operational data from laboratory procedures" | 6 | Refused and faulted runs are records; refuted predictions are logged as findings |

Do not claim more ([`proposal/national-priorities.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/claude/issue-11-20261209-0703/proposal/national-priorities.md),
section 4, on PR 15's branch). The memo's closed-loop wording describes user facilities and
"large-scale experiments" (p. 6), so describe the loop in our own words. The instrument is not
"fully autonomous": people approve the envelope, change cylinders, load substrates until the robot
does, reset the chain and acknowledge faults. The project does no foundational research in AI,
robotics or control.

## 13. Requirements and risks this layer proposes

Numbers are agent-proposed; Rob and Sterling set them.

| Id | Requirement | Verified by |
|---|---|---|
| REQ-801 | Flammable valves and heater contactors are powered only through a latching safety relay (E-stop, exhaust flow, gas detector, independent over-temperature), with manual reset, two elements in series per hazard and feedback from each | `cntctl interlocks` now; wiring test and proof test at commissioning |
| REQ-802 | The I/O node drops heat and flammable gas and opens the purge within 5 s of the supervisor's last heartbeat | `test_fault[WATCHDOG]`; bench test (POC-A04) |
| REQ-803 | Every recipe is checked against the envelope before it runs and every setpoint as it is sent; the envelope changes only by reviewed pull request with a named approver and a DEC row | `test_envelope`; review |
| REQ-804 | No agent-reachable tool can edit the envelope, arm or reset the chain, acknowledge a fault, clear HOLD or write to a device directly; agent accounts have no access to device ports | `test_tools`; account audit at commissioning |
| REQ-805 | Until EHS approves unattended operation, recipes that heat or flow flammable gas need a named person present | `test_envelope::test_attended_rule` |
| REQ-806 | In-run commands only within ranges the recipe declares, issued within 10 s of the measurement, each logged with its reason | `test_steering_ends_growth_when_it_stops` |
| REQ-807 | Every recipe and every fault code runs against the simulated instrument on every pull request | `control/ci/control-tests.yml` once a person installs it |
| REQ-808 | One process owns the hardware; a second session's recipe queues or is refused, never interleaved | design; daemon test to come |
| RISK-801 | EHS does not approve unattended flammable operation, which limits campaigns to attended hours | ask early (open question 6) |
| RISK-802 | The in-situ height signal is unusable at growth temperature (glow, deposits on the tube, refraction), so capability A is lost | POC-A02 |
| RISK-803 | Someone takes over an agent's credentials or the tailnet | L0 and L1 do not depend on software; tool surface; accounts; ACLs |
| RISK-804 | The software outlives its authors (students graduate) | small stack, tests, this document, CI |

## 3D animations

Two animations, both drawn from the example run records and tagged Simulation:

- [Baseline run, end to end](https://www.youtube.com/watch?v=xdmFOJ1sN0M) (32 s). The furnace heats
  and the gases flow. The forest grows as the in-situ sensor reads it. The arm takes the sample to the
  balance and the indenter, and the indenter tip follows each site's recorded depth.
- [Gas alarm two minutes into growth](https://www.youtube.com/watch?v=h4rANk_6Wh8) (14 s). The detector's relay opens the chain,
  which closes the flammable lines and drops the heater. The supervisor's safe stop follows and waits
  for a person.

![Still from the baseline animation during growth (simulation)](../control/viz/out/baseline-still.png)

The script is [`control/viz/animate_run.py`](../control/viz/animate_run.py). Its geometry is
schematic: the furnace, handling and indenter designs belong to other tasks. Before rendering, it
replays every robot move every 0.1 s and checks clearances against 1.5 mm. In the first layout that
check caught two collisions: the arm's elbow swept through the exhaust line, and a link hit the arm's
pedestal. It also fails on a planted 12 mm boat offset. The clearance table is
[`baseline-motion-check.csv`](../control/viz/out/baseline-motion-check.csv), and each output file is
listed in [`SOURCES.md`](../control/viz/out/SOURCES.md).

## Open questions for Rob

1. Which decisions *inside* a run matter scientifically? Ending growth at termination, changing the
   ethylene or hydrogen fraction when the rate falls, pulsing water or another additive? The answer
   sets the adjustable keys and the 10 s number.
2. What should a campaign optimize: height, density or porosity, stiffness, uniformity, or a
   trade-off between them?
3. How many grown and tested forests does the growth-to-mechanics question need, and over what time?
   That sets the magazine size, how much the robot must do, and whether unattended runs matter.
4. Which in-situ measurements beyond height (Raman, reflectance, mass) are worth a stream?
5. Does your group already use a data format or an electronic lab notebook that runs should land in,
   and can past runs (as private data) seed the first models?
6. Who would be the person present in attended mode, and should we ask EHS about unattended
   operation now?
7. Should the proposal name Claude, or describe the agent generically? The design works with any
   agent that can use a command line.
8. Which outside groups might submit recipes remotely (REQ-105)?

## Sources

- Debrief, [`meetings/2026-12-08-davis-jensen-debrief/corrected.md`](../meetings/2026-12-08-davis-jensen-debrief/corrected.md) (08:31 to 09:41, 04:08); Kelvin Chow's notes, issue 5.
- OSTP and OMB, M-26-16, pp. 5 and 6 ([`reference/policy/`](../reference/policy/README.md)); quotes checked against the memo's text by page.
- PR 15 (branch `claude/issue-11-20261209-0703`, read only): `proposal/national-priorities.md`, REQ-101 to REQ-107, RISK-101 to RISK-103.
- byu-vcl at `9c49a13` (read only): `CLAUDE.md` (Tailscale and Pi rules), `.github/workflows/claude.yml`, `cubos/tools/cubxl_run.py` (exit codes, gates, HOLD), `cubos/results/pipette_test_20261002/README.md` (the E-stop event), `docs/meetings/2026-09-17-repowder-install/posts/new-software-control.md`; branch `claude/twin-round6` at `1876687` (`propose(view, n_free)`).
- digital-alloy-lab: FT-1 control at [`555a01d`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/555a01d/desktop-lpbf/fast-track/control) (states, fault table, safe stop, watchdog, simulated world, tests); the interlock check at [`8c6f035`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8c6f035/.claude/skills/machine-design-visuals/interlock-check.md); the electrical BOM at [`811d3c6`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/811d3c6/desktop-lpbf/electrical-bom.csv).
- `event-model` 1.24.0 (BSD-3) schemas; suitcase-jsonl 0.2.2's line layout; [NeXus NXraman](https://manual.nexusformat.org/classes/applications/NXraman.html); [OPC UA LADS](https://reference.opcfoundation.org/specs/OPC-30500-1/4); [SiLA 2](https://en.wikipedia.org/wiki/Standardization_in_Lab_Automation); [apstools](https://pypi.org/project/apstools/1.6.17).
- Meshot and Hart, *Appl. Phys. Lett.* 92, 113107 (2008) and Futaba et al., *Phys. Rev. Lett.* 95, 056104 (2005), as cited by the simulation skill's growth-kinetics script.
