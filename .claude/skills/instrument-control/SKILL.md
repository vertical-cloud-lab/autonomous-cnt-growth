---
name: instrument-control
description: How to build the CNT growth instrument's control software and safety logic - hardware interlocks that act without software, fail-safe defaults, a machine-readable operating envelope checked before every recipe, a supervisor with explicit states and fault codes, one log on one time base, drivers with simulated devices so the whole workflow runs on the runner, dry runs and commissioning, naming, and handing device work to a lab machine. Use when writing or reviewing code that commands a heater, valve, mass flow controller, pump, stage, laser, camera, load cell or robot, when defining the recipe format, when changing an interlock, and before the first power-up.
---

# Instrument control

Software asks; hardware permits. The instrument heats flammable gas above its autoignition
temperature, so no software bug, crash, lost network or wrong recipe may be able to make it unsafe.
The control software is also the experiment's record: what it logs is all the science can later
claim.

People review every safety function: EHS the gas system, a qualified electrician the mains wiring,
BYU's laser safety officer any laser. Until they have, the documents say "not reviewed, untested".
Agents propose; nothing is wired or powered on an agent's say-so.

## 1. Safety lives in hardware

1. **A hard-wired safety chain** powers the flammable-gas shutoff valves (normally closed) and the
   heater contactors: E-stop, exhaust-flow switch, the gas detector's alarm relay, a latching
   over-temperature relay with its own thermocouple on each heater, and any enclosure or laser
   interlock. Software can open the chain, never close it; re-arming takes a person pressing reset.
2. **Every hazard has a path that works with the computer off.** The gas detector's relay closes the
   flammable valves; the limit relay drops the heaters; loss of exhaust flow does both. DAL's room
   oxygen monitor closes its argon valves the same way.
3. **Choose each output's de-energized state on purpose** and record it with the reason in the I/O
   list: flammable valves closed; heaters off; the inert purge possibly open so the tube keeps purging
   on power loss (decide with EHS). A 4-20 mA signal below 3.6 mA is a lost signal and a fault (DAL).
4. **Watchdogs:** the I/O node drops heater enable and closes the flammable valves when the
   supervisor goes quiet (DAL: supervisor fault after 2 s, the node's own watchdog after 5 s). A
   software watchdog is a second layer, never the safety function.
5. **Software limits sit below the hardware trips,** and the simulated instrument shows software
   acting first. DAL set a software fault at 80 °C above a 70 °C hardware switch, so the hardware
   tripped first; it became warn at 55, stop at 65, switch at 75.
6. **Check the safety logic exhaustively before wiring.** Write it as one function of every input,
   each safety function an implication (`not a or b`), and enumerate every input combination (24
   inputs take under a second with numpy). Check that every output can switch, so nothing passes by
   never acting. Then model single faults (stuck contact, welded relay, shorted channel) and require
   a safe state or a detected fault. Pin it in pytest. Expect the first run to fail: DAL's showed one
   contactor was not enough, a welded limit relay went unnoticed, and two lid switches hid each
   other's stuck contacts.
7. **Switches in series mask each other's faults** (ISO/TR 24119): a stuck contact shows only when its
   own device opens alone. A proof test before each day's work opens each device in turn.

## 2. The operating envelope

`control/envelope.yaml` holds every limit with units, source and approver. The recipe checker rejects
any recipe outside it, and the supervisor refuses any setpoint outside it during the run; nothing is
silently clipped. Changing it takes a reviewed pull request, a named approver and a decision record
(provenance skill). Its hash goes into every run log.

```yaml
# Placeholder values: every number needs a source and an approver before use.
furnace:  {max_setpoint_C: 850, max_ramp_C_per_min: 20, source: "furnace manual + EHS review"}
end_caps: {max_C: 150, source: "O-ring compound rating, with margin"}
gases:
  argon:    {max_sccm: 2000}
  hydrogen: {max_sccm: 500, flammable: true}
  ethylene: {max_sccm: 200, flammable: true}
flammable_requires: [purge_done, exhaust_ok, chain_closed, furnace_in_band, no_gas_alarm]
purge: {min_tube_volumes: 5, source: "well-mixed estimate; confirm with an exhaust O2 reading"}
pressure: {max_kPa_gauge: 5, source: "quartz tube near atmospheric"}
```

A well-mixed purge leaves e^(−n) of the starting gas after n tube volumes. Dead ends purge more
slowly, so measure the real tube once (proof-of-concept-tests skill).

## 3. Recipes

1. Recipes are data (YAML or JSON): steps with setpoints in explicit units, durations, end conditions
   ("until within 3 °C of setpoint for 60 s") and the gas state of every step, purges included.
2. Each run records the recipe, its hash, the envelope hash and the software commit.
3. The optimizer (simulation skill, model F) proposes only recipes that pass the envelope check.

## 4. The supervisor

1. **Explicit states, allowed transitions only:** for example IDLE, PURGE, HEAT, STABILIZE, GROW,
   MEASURE, COOL_PURGE, SAFE_TO_OPEN, and SAFE_STOP from anywhere. Flammable gas flows only in GROW,
   with every condition in `flammable_requires` true.
2. **A fault table:** code, how it is detected, what the supervisor does, what the hardware does on
   its own. Each fault has a test that injects it into the simulated instrument and ends in a safe
   stop (DAL: 21 codes, each tested).
3. **A written safe-stop order:** flammable valves closed, inert purge on, heaters off, stages
   stopped where they are (a person may be near), exhaust kept running, everything logged.
4. Commands are idempotent. After a fault nothing resumes until a person acknowledges it.

## 5. Drivers and simulated devices

1. **Small interfaces per device class** (`MassFlowController`, `Valve`, `HeaterZone`,
   `TemperatureSensor`, `PressureGauge`, `GasDetector`, `Stage`, `LoadCell`, `HeightSensor`, `Camera`,
   `Robot`), each with a real and a simulated backend.
2. **The simulated instrument** models furnace lag, purge dilution, flow-controller response, sensor
   noise, growth from the kinetics model (simulation skill, model A) and injected faults
   (`--fault gas_alarm@step3`). A full run (recipe check, purge, heat, grow, measure, cool) takes
   seconds on the runner; CI runs it on every pull request.
3. **Check each real backend against a fake that follows its manual:** a fake serial port answering
   with the manual's examples, a fake Modbus instrument with the documented registers, gpiozero's
   `MockFactory` pins, with units and scaling checked against the manual (DAL did all three).
4. **Read what a device allows remotely before designing around it.** A Bambu printer's firmware
   refuses LAN commands while bound to the cloud; DAL's scan card needed a converter to drive its scan
   head. Prefer documented protocols (serial, Modbus, Ethernet with published commands). A device with
   only a vendor GUI can at best be read by a camera, as DAL reads its atomizer's HMI with a Pi.
5. **Lab-built devices** follow Kelvin Chow's convention: serial at 230400 baud 8N1, one JSON message
   per line, every command answered ACK on receipt, BEGIN when the action starts, END when it
   finishes, or an error; the host sends nothing new before END. Check CRCs where the sensor has them.

## 6. One log, one time base

1. Every command, setpoint, reading, state change, fault and operator action is a record on one
   monotonic clock anchored to UTC at the start, with the run ID, recipe and envelope hashes, software
   commit, firmware versions, device serial numbers and calibration dates.
2. Events stream as JSON lines while running, so a crash keeps them. Bulk data (images, force curves,
   spectra) go to HDF5 or similar on the same time base. A hardware marker ties in fast instruments;
   slow readings are stamped on arrival (DAL).
3. Logs are never edited; a correction is a new record. Raw data from Rob's group stay out of this
   public repo until he says otherwise.

## 7. Dry runs, commissioning, daily checks

1. In order: simulated run on the runner; hardware dry run with inert gas and a cold furnace; heated
   with inert gas; leak check; the first flammable run with a person present and EHS's approval.
2. **Daily self-test:** every sensor answers and reads plausibly, every valve moves and reports its
   position, the interlock proof test (section 1, rule 7), the gas detector's check at its maker's
   interval, a pressure-decay leak check.
3. Commissioning is a script whose results go into the test record (DAL's `commission.py`).

## 8. Names and the I/O list

1. **Names** (Kelvin Chow's naming skill): one name, one thing, never reused; fixed fields from
   general to specific; lower-case letters, digits and hyphens; a built unit's hostnames and data
   folders carry its serial number; equipment is named by role; hostnames at most 63 characters;
   record each name with its thing; a rename changes every place the name is held.
2. **One I/O list,** `control/io-list.csv`: signal, device, type, level, connector and pin, from, to,
   owner (safety chain, I/O node or standalone), de-energized state, status, source. Generate it and
   the power budget from one source with a script that checks the totals, and draw the ladder diagram
   from its pins (DAL's `make_tables.py` and `draw.py`).

## 9. Lab computers, Pis and remote access

This repo's workflow has no Tailscale, Pi or device access. For device work, commit the code, write
`control/HANDOFF-<device>.md` (the commit, what to run, expected results, how to stop it, what to
bring back) and tell Sterling it is ready. He decides whether to run it from a lab machine or a
byu-vcl run on the lab tailnet. Never post outside this repo. For whoever runs it:

1. **Never start heat or gas remotely without a person at the instrument.** Remote access never
   bypasses the hardware chain, and a lost link ends in the safe state through the watchdog.
2. **Treat a Pi as live equipment:** inspect read-only first (`systemctl status`, `journalctl`,
   `crontab -l`), since existing timers and watchdogs may explain an apparent outage; restart only when
   needed; record every change made on the Pi in the repo.
3. Bind services to `127.0.0.1` and reach them over SSH. For sudo over SSH, feed the password on
   stdin with `-k` (`sudo -S -k -p ''`); otherwise a cached sudo passes the password to the next
   command (DAL).
4. Public repo and logs: never print a hostname, username, IP or MAC address, or a password. If
   tailnet SSH is refused, only the tailnet admin can fix it: report it and stop.
5. Rate-limit large transfers; a Pi may be on constrained Wi-Fi.
6. An SD card image holding network credentials is a secret: keep it off git and synced folders, with
   a README listing its source, SHA-256 and the keys inside (Kelvin Chow).

## Sources

- DAL PR 294 (fast-track machine), control README,
  [digital-alloy-lab@555a01d](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/fast-track/control/README.md):
  hard-wired chain, supervisor states, fault table, safe stop, simulated backends checked against
  fakes, one time base, I/O list, watchdog, software limits below hardware trips.
- DAL PR 312 (open), `machine-design-visuals/interlock-check.md`,
  [digital-alloy-lab@8c6f035](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8c6f035/.claude/skills/machine-design-visuals/interlock-check.md):
  exhaustive logic checks, single faults, series masking (ISO/TR 24119), daily proof test.
- DAL `CLAUDE.md`, [digital-alloy-lab@f0b86da](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/f0b86da/CLAUDE.md):
  Bambu firmware, the atomizer camera Pis, Tailscale policy, `sudo -S -k`.
- byu-vcl `CLAUDE.md`, "Tailscale → Raspberry Pi connection",
  [byu-vcl@4549479](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/CLAUDE.md): Pis as live
  devices, read-only first, changes recorded in the repo, rate-limited transfers.
- Kelvin Chow, skills `lab-drivers`, `naming`, `raspberry-pi`,
  [minimal-qms-playbook@2a4288b](https://github.com/kelvinchow23/minimal-qms-playbook/tree/2a4288b/skills).
- All three repositories are MIT licensed; see [`../NOTICE.md`](../NOTICE.md). ISO/TR 24119 and
  ISO 13849-1 are cited by name only.
