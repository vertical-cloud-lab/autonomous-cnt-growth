# Data format: recipes, run records and campaign records (`cntctl-run/0.1`)

Status on 2026-12-09: a draft spec, implemented by the simulated skeleton in this folder
([`cntctl/record.py`](cntctl/record.py), [`cntctl/dataio.py`](cntctl/dataio.py)) and checked by
[`tests/test_data_format.py`](tests/test_data_format.py). No real instrument has written a record yet.
This file is the reference for anyone who reads the instrument's data, whether or not they use this
code.

The aim is REQ-102 (proposed in PR 15): every run's full record, failed and aborted runs included,
in open, documented formats, "using a community standard format where one exists for that kind of
data and a published schema otherwise", with units and uncertainties, readable without vendor
software. That requirement comes from the FY 2028 R&D priorities memo, which asks agencies to drive
the redesign of instruments "with open interfaces, standardized data formats, and cross-vendor
interoperability, making it easier for researchers to connect instruments and use the software tools
best suited to their work" (M-26-16, p. 6). It also asks them to reward sharing of "experimental
records, negative results, and operational data from laboratory procedures" (M-26-16, p. 6).

## 1. Choices, and why

| Need | Choice | Why this and not something else |
|---|---|---|
| The record of a run (every setpoint, reading, state change, fault, decision) | **Bluesky event model**: `start`, `descriptor`, `event` and `stop` documents, one `[name, document]` pair per line in `documents.jsonl` (the layout suitcase-jsonl 0.2.2 writes) | A published, versioned JSON schema (`event-model` package, BSD-3), built for exactly this at NSLS-II and used elsewhere (APS's `apstools` is a set of tools for Bluesky at the APS). Readers already exist (Bluesky, databroker, Tiled), so this lab does not maintain a format of its own. A run is still one plain text file. Checked: every document of a simulated run validates against `event-model` 1.24.0's schemas |
| Units | **UCUM** codes in each data key's `units` (`Cel`, `cm3/min`, `um`, `mN`, `kPa`) | An open standard for machine-readable units, and the key names repeat the unit as a suffix so people can read them |
| Tables for people and spreadsheets | **CSV** per stream, with a **Frictionless Data Package** descriptor (`datapackage.json`) listing fields, types, units and SHA-256 hashes | Opens in anything. The descriptor is an open spec (Open Knowledge Foundation) that generic validators read |
| Bulk arrays (indentation curves today; images and spectra later) | **CSV** under `arrays/`, referenced from an event by relative path and SHA-256. Images and spectra will go in **HDF5**, following a NeXus application definition where one fits (open question 3) | Keeps `documents.jsonl` small. CSV for 1D curves keeps the reader generic |
| Recipes | **YAML** (`cntctl-recipe/0.1`) validated by a published **JSON Schema** ([`cntctl/schema/recipe.schema.json`](cntctl/schema/recipe.schema.json)) | Recipes are data, written by people, agents and outside users alike |
| Release packages | **RO-Crate** metadata around a set of run folders (planned; open question 4) | A packaging standard for research data that repositories and electronic lab notebooks read |

There is no community file format for CNT-growth recipes, in-situ forest height or forest
nanoindentation that we know of, so those streams use the published schemas here. ISO 14577
standardizes instrumented indentation as a test method, not as a file format. If someone finds a
standard that fits, switching to it is a schema extension (section 8).

## 2. Conventions

- **Names and units.** Key names are lower case and end in their unit: `furnace_T_C`, `c2h4_sccm`,
  `height_um`, `max_force_mN`, `tube_p_kPa`, `density_mg_per_cm3`, `porosity_fraction`. The data
  key's `units` field holds the UCUM code: `Cel`, `cm3/min`, `um`, `mN`, `kPa`, `mg/cm3`, `1`.
- **sccm means standard cm³/min at 0 °C and 101.325 kPa.** Makers use different reference
  conditions (some 0 °C, some 20 °C or 25 °C). A driver for a device with another reference converts
  to this one and records the device's own reference in its `DeviceInfo.extra` (example:
  [`cntctl/devices/sim_maker_b.py`](cntctl/devices/sim_maker_b.py), whose 25 °C standard is a factor
  273.15/298.15 = 0.916 off).
- **Uncertainty.** Every measured number (a data key whose `source` starts with `device:`) has a
  companion `<key>_sigma` in the same unit: one standard uncertainty, as calibrated or as the maker
  states. A setpoint has no sigma. Derived quantities carry a propagated sigma.
- **Lost signals are faults, never numbers.** A missing reading stops the run with a fault code. It is
  never written as 0, NaN or null. A 4-20 mA loop below 3.6 mA counts as a lost signal. The writer
  refuses non-finite numbers.
- **Time.** Each run has one clock: monotonic seconds since the run started, anchored to UTC when it
  started (`t0_utc` in the start document). Document `time` values are UNIX epoch seconds on that
  clock. Bulk arrays carry their own `t_s` on the same clock. A fast instrument with its own clock
  gets a hardware marker on the run's time base (instrument-control skill, section 6).
- **Identifiers.** A run ID is `<instrument>-<UTC stamp>-<counter>`, in lower case with digits and
  hyphens, never reused (`cnt01-20261209t080000z-001`). A substrate ID is `SUB-nnnn` from the
  substrate library. A device is named by its role (`mfc-c2h4`, `height-sensor`), and its maker, model
  and serial are in the start document. Agents are `agent:<name>`, people `person:<name>`, and outside
  users `user:<id>`. Document UIDs are UUIDv5 derived from the run ID, so a rerun of a simulation
  gives a byte-identical record.
- **Hashes.** SHA-256 throughout. A recipe's hash is taken over its canonical JSON (sorted keys, no
  whitespace), so YAML formatting does not change it. The envelope's hash is taken over the file's
  bytes, because the approved file itself is the artifact.

## 3. Recipes (`cntctl-recipe/0.1`)

| Field | Meaning |
|---|---|
| `recipe_format` | `cntctl-recipe/0.1` |
| `name`, `author` | Lower case and hyphens; `person:`, `agent:` or `user:` author |
| `hypothesis`, `expected` | What the run tests and the interval a result must fall in (for example `height_um: [150, 300]`). Required when an agent wrote the recipe (REQ-104) |
| `campaign` | `{id, iteration}` when the recipe is part of a closed loop |
| `sample` | `substrate_id`, `catalyst` (the library entry), `from_station`, `to_station` |
| `steps` | An ordered list, one `kind` each: `load`, `unload`, `transfer`, `store` (robot moves between named stations), `purge` (inert, until a number of tube volumes), `heat` (setpoint, ramp, until within a band for a time), `reduce` and `grow` (duration, gases, optional `adjustable` ranges for in-run steering, `record` rate), `cool` (until below a temperature and a number of purge volumes), `weigh`, `indent` (tip, depth, rate, sites, optional force limit) |

Every step that flows gas states **every** gas (`ar_sccm`, `h2_sccm`, `c2h4_sccm`), purges included.
Structure is checked by the JSON Schema; limits are checked against [`envelope.yaml`](envelope.yaml)
by `cntctl check` (the rules are in [`cntctl/envelope.py`](cntctl/envelope.py) and listed in
[`tests/test_envelope.py`](tests/test_envelope.py)). Adding a gas (water vapor, helium) or a step kind
is a minor version change (section 8).

## 4. The run record

```
runs/<run_id>/
  documents.jsonl        the record of truth: event-model documents, flushed line by line
  recipe.yaml            the recipe exactly as checked
  envelope.yaml          the envelope file exactly as checked
  arrays/indent-site01.csv ...   bulk arrays: t_s, depth_um, force_mN
  summary.json           one screen: status, exit code, hashes, violations, fault, results
  streams/<stream>.csv   CSV export (cntctl export), one file per stream
  datapackage.json       Frictionless descriptor of the CSVs and arrays, with units and hashes
```

A run that is refused, or that stops on a fault, still writes a folder. Its stop document says why
(`exit_status` `abort` or `fail`, `reason`, `fault`), and its streams hold everything up to that
point.

**Start document**, beyond the event model's `uid` and `time`: `data_format`, `run_id`, `t0_utc`,
`time_base`, `plan_name`, `instrument_id`, `mode` (`simulated` or `hardware`), `recipe` (in full),
`recipe_sha256`, `envelope_version`, `envelope_status`, `envelope_sha256`, `envelope_check` (passed,
violations, refusal), `author`, `attended_by`, `hypothesis`, `expected`, `campaign`, `sample`,
`software` (name, version, git commit, dirty flag), `devices` (one `DeviceInfo` per device: role,
class, maker, model, serial, firmware, interface, calibration date, country of manufacture
(REQ-106), simulated flag), and `units_note`.

**Streams** (one descriptor each; data keys with `dtype`, `shape`, `source` and `units`):

| Stream | When | Keys |
|---|---|---|
| `process` | Every 1 s in `REDUCE` and `GROW`, every 10 s otherwise | `state`; `furnace_T_C`, `furnace_monitor_T_C` (each with `_sigma`); `furnace_sp_C`; `ar_sccm`, `h2_sccm`, `c2h4_sccm` (each with `_sigma`) and their `_sp_sccm`; `tube_p_kPa` (with `_sigma`); `tube_purged_volumes`; the safety chain's inputs (`estop_ok`, `exhaust_ok`, `gas_ok`, `overtemp_ok`, `supply_ok`, `purge_supply_ok`, `tube_pressure_ok`, `endcap_closed`, `cooling_ok`, `doors_closed`, `watchdog_ok`) and outputs (`latched_next`, `heater_enable`, `flammable_enable`, `purge_open`); with a water line (issue 84), `water_sp_ppm`, `water_computed_ppm` and `water_hygro_ppm` (units `[ppm]`, each device value with `_sigma`) and `saturator_T_C` |
| `insitu` | At the recipe's `height_every_s` during `grow` | `height_um`, `height_um_sigma` (later: images by reference, spectra) |
| `states` | On every transition | `from_state`, `to_state`, `reason` |
| `commands` | Every command sent or refused | `device`, `command`, `value`, `unit`, `origin` (`recipe`, `supervisor`, `steer:<actor>`), `accepted`, `reason` |
| `faults` | On a fault and on any safe-stop step that fails | `code`, `name`, `message`, `detected_by`, `hardware_action` |
| `decisions` | Every in-run agent command, accepted or not | `kind`, `actor`, `key`, `value`, `reason`, `latency_s`, `accepted`, `verdict` |
| `robot` | Every move | `from_station`, `to_station`, `duration_s` |
| `balance` | Every weighing | `mass_mg`, `mass_mg_sigma` |
| `indentation` | One event per site | `tip`, `site`, `curve_file`, `curve_sha256`, `max_force_mN` (with `_sigma`), `stopped_on_force` |

**Stop document:** `exit_status` (`success`, `abort`, `fail`), `reason`, `num_events` per stream,
`final_state`, `exit_code` (0 completed, 1 fault, 2 refused, 3 runner error), and either `results`
(derived quantities with sigmas, for example `final_height_um`, `beta_um_per_min`, `tau_min`,
`areal_mass_mg_per_cm2`, `density_mg_per_cm3`, `porosity_fraction`, `stiffness_mN_per_um`) or `fault`.
Derived values are recomputed from the raw streams by anyone who wants to; the raw streams are the
record.

Records are never edited. A correction is a new file or a new run that cites the old one.

## 5. What `cntctl validate` checks

1. Every line parses as a `[name, document]` pair. The first is `start` and the last is `stop`; a
   record without a stop document was interrupted.
2. Every document validates against the `event-model` JSON schemas (when the package is installed;
   otherwise the check says it was skipped, never that it passed).
3. The start document has the fields in section 4. `recipe_sha256` matches the recipe, and
   `envelope.yaml` matches `envelope_sha256`.
4. Times never go backward. Each event follows its descriptor, and `seq_num` counts up by one per
   stream.
5. Every number has units (or a `unit` field in its stream), and every measured number has a
   `_sigma` companion.
6. Every bulk-array file exists, and its SHA-256 matches the event that cites it.

The tests plant faults to show these checks bite: a truncated record and a tampered array.

## 6. Reading a run without this code

```python
import csv, json
docs = [json.loads(line) for line in open("runs/<run_id>/documents.jsonl")]
start = docs[0][1]; stop = docs[-1][1]
descriptors = {d["uid"]: d for n, d in docs if n == "descriptor"}
height = [(e["time"] - start["time"], e["data"]["height_um"]) for n, e in docs
          if n == "event" and descriptors[e["descriptor"]]["name"] == "insitu"]
rows = list(csv.DictReader(open("runs/<run_id>/streams/process.csv")))    # after `cntctl export`
```

Bluesky users can replay the documents into their own tools: each line is a `(name, document)` pair
in the order a run engine would emit them.

## 7. Campaign records

A closed-loop campaign writes `runs/campaign-<id>/decisions.jsonl`, one line per iteration:
`iteration`, `actor`, `params`, `hypothesis`, `expected`, `reason`, `envelope_violations`, `run_id`
(null if the proposal never ran), `exit_code`, `measured`, `verdict` (`consistent`, `refuted`,
`mapped` or `no result`), `results` and `fault`. A rejected proposal is recorded too.

## 8. Versions and changes

`data_format` and `recipe_format` carry a version. Adding a stream, a data key, a gas or a step kind is
a minor change (0.1 to 0.2), and readers ignore what they do not know. Renaming or removing a key, or
changing a unit or a meaning, is a major change: write a converter and keep the old reader. Every
change needs a pull request that updates this file and the tests together, plus a DEC row.

## 9. What is public

Simulated records may be published at any time. Real records from Rob Davis's group stay out of this
public repository until he says otherwise. Public release follows the Data Management and Sharing
Plan. The proposed license for released data is CC BY 4.0, to be set by the plan and BYU.

## Raman stream

Proposed for option C's Raman (issue 84; [`design/in-situ/raman-c/`](../design/in-situ/raman-c/README.md)), not yet
written by the supervisor. Both heads (the in-situ head on the backlight-side flat, the at-line probe) write the
`raman` stream: one event per spectrum, on the run's time base. Spectra go to `arrays/` as HDF5 following
[NXraman](https://manual.nexusformat.org/classes/applications/NXraman.html), one dataset per run and head; the
event points to them. `cntctl/raman.py` lists the fields (`FIELDS`), simulates the in-situ spectra and fits them;
`tests/test_raman.py` checks that every field below is documented here.

| Field | Unit | Meaning |
|---|---|---|
| `t_s` | s | time on the run's time base (middle of the exposure) |
| `head` | - | `insitu` or `atline` |
| `exposure_s` | s | total exposure (the sum of `frames` frames) |
| `frames` | - | frames summed; each at most 2 s in situ, so the detector stays below full well under the glow |
| `laser_mW_set` | mW | power asked of the laser, after the head's limit (envelope `raman.laser_mW_at_forest`) |
| `laser_mW_monitor` | mW | the head's pick-off photodiode, converted at the forest |
| `stage_x_mm` | mm | focus stage (in situ) or probe stage (at-line) position |
| `stage_z_mm` | mm | in situ: the line's height above the coupon top; at-line: height up the forest's side |
| `T_set_C` | °C | growth furnace set point |
| `T_coupon_C` | °C | coupon thermocouple, if fitted |
| `spectrum_ref` | - | `arrays/raman_<head>.h5#/entry/data/<index>` (counts against Raman shift, dark-subtracted) |
| `ID_IG` | - | I(D)/I(G), band areas from the fit (`fit_bands`) |
| `ID_IG_sigma` | - | its 1-sigma error from the fit's covariance |
| `G_pos_cm1` | cm⁻¹ | G band center |
| `G_pos_sigma_cm1` | cm⁻¹ | its 1-sigma error |
| `G_fwhm_cm1` | cm⁻¹ | G band width (instrument width removed) |
| `T_forest_C` | °C | forest temperature from the G shift, through the calibration named in `calib_id` |
| `glow_e_per_px` | e | mean glow counts per pixel under the bands (watch for saturation and fouling) |
| `saturated` | bool | any pixel above 90 % of full well in any frame |
| `gas_c2h4_area` | e | C2H4 line area near 1342 cm⁻¹ (on the D band) |
| `gas_h2_q_area` | e | H2 Q-branch area near 4155 cm⁻¹ (gas reference) |
| `calib_id` | - | wavenumber calibration (neon lamp, coupon Si line) and G-shift calibration (the hold step before growth) |

At about 2 kB per in-situ spectrum every 2 s, a 20 min growth adds about 1.2 MB.

## Open questions

1. Does Rob's group already use a format or an electronic lab notebook (for example one that exports
   `.eln`, the RO-Crate-based exchange format) that runs should land in?
2. Which in-situ measurements beyond height (images, Raman, reflectance, mass) are in scope? Each
   adds a stream and an `arrays/` or HDF5 layout.
3. For images and spectra: HDF5 with NeXus (NXdata, and an application definition where one fits,
   for example [NXraman](https://manual.nexusformat.org/classes/applications/NXraman.html) for Raman
   spectra), or plain TIFF and CSV with external-resource documents?
4. Where do released runs go (Zenodo, Materials Data Facility, NOMAD), and how often?
5. Which reference conditions do the chosen MFCs use? This matters only for the driver; the record is
   always at 0 °C.
