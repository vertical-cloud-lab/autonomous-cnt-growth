# Run 7 hand-offs: changes outside `simulation/infiltration/` for the integration pass

Run 7 edited only this folder. Each item below names the target file, the exact change and the reason. The numbers are
simulation and come from the files cited in [`README.md`](README.md). Ids are the next free ones on 2026-12-11; renumber
them if another run takes them first.

## H1. A requirement for weighing during infiltration

**Target:** `requirements/requirements.yaml`, after REQ-406.

```yaml
- id: REQ-407
  statement: >-
    Measure the mass deposited on a forest in situ during carbon infiltration (substrate 800 to 900 C,
    REQ-312 gas, 30 to 120 min) over 0 to 60 mg on a 1 cm2 chip, and 0 to 200 mg for forests up to
    1 mm tall, with noise of 100 ug or less (1 sigma, 10 s average) and drift of 100 ug or less over
    30 min, with the hanging carrier and chip inside the balance's capacity.
  traces_to: [SQ-07, SQ-34]
  enabling: null
  subsystem: in-situ
  source: >-
    agent-proposed (simulation wave Run 7): simulation/infiltration/out/signals.json (about 50 mg
    when a 300 um forest seals on 1 cm2, 155 mg for 1 mm) and out/balance_inference.md (a 100 ug
    balance still pins the forest's tortuosity to 11 % from one run). Not measured.
  standard: null
  verification: test
  verified_by: POC-IS-02
  result: null
  result_note: null
  evidence: null
```

**Why:** REQ-404 sets the balance at 750 C for growth only. Nothing covers infiltration at 800 to 900 C, where the mass
is a thousand times larger and the noise ten times less critical, but the range, the heat and the drift over a long run
are what matter.

## H2. The balance's capacity and range against the infiltrated mass

**Targets:**
- `design/in-situ/bom.csv`, line C20 (CI Precision MK2-M5), `notes` column;
- `docs/interfaces.md`, IF-07.

**Change, C20 notes:** append "Infiltration (REQ-407) adds up to 50 mg (300 um forest) to 155 mg (1 mm) on 1 cm2: choose
the +/-500 mg range, and keep the hanging carrier, hook and chip under the 5 g capacity less the infiltrated mass (the
44 x 32 x 1.6 mm quartz growth carrier alone is about 5 g); the head's movement is rated to 80 C, so the hang-down needs
a standoff from the 900 C chip (simulation/infiltration/README.md, item 6)."

**Change, IF-07:** add a line under the balance with the same mass range and the 4 to 5 g budget for the hanging parts.

**Why:** `cad/library/ci-precision/MK2-M5/part.yaml` gives 5 g capacity and a +/-100 or +/-500 mg range. A 1 mm forest's
infiltration exceeds +/-100 mg, and the carrier already uses the capacity.

## H3. What SQ-07 can measure that a furnace can't

**Target:** `requirements/questions.yaml`, SQ-07, `only_this_instrument`.

**Change:** append "One infiltration's mass record, with the preheater off, identifies the forest's gas tortuosity, on
which BYU's own measurements disagree by a factor of 5 to 50 as published (Kane 2018 against Song 2011; an assumed site
density in Kane's fit may explain it). The same chip pair run with
the preheater off and on tests where the cap that stops BYU's furnace infiltrations comes from. A species made in the
hot gas predicts a lower fill with the preheater on. A surface or deposit effect predicts no difference. No gas-phase
species in Run 3's three mechanisms matches the fitted cap precursor; PAH that react about once per 40,000 collisions
come closest, so the question is open (simulation/infiltration/README.md, items 1, 3, 4 and 6)."

**Change, `measurements`:** replace "deposited mass during infiltration: resolution as SQ-01, range up to tens of
milligrams on 1 cm2" with "deposited mass during infiltration: 100 ug or better per 10 s, 0 to 200 mg on 1 cm2 (REQ-407)".

**Why:** the Cramer-Rao analysis shows that infiltration needs range, not SQ-01's 10 ug resolution. A hot-wall furnace
can't run the paired experiment on one chip history, and it can't weigh the forest as it seals.

## H4. Q-S3's status in the simulation plan

**Target:** `simulation/plan.md`, the Q-S3 row (line 75) and model I (line 95).

**Change:** add to model I's "decides" cell: "first pass done (Run 7, simulation/infiltration/): uniform fill (0.9 or
more of full) with the preheater off up to about 880 C for forests up to 2 mm (+/-50 C over the tortuosity range);
if the cap comes from a species made in the hot zone, it limits fill above about 850 C with the preheater on and in
hot-wall furnaces, but no gas-phase species matches the fitted precursor (slowly reacting PAH come closest), and the
paired preheater experiment decides; the forest's tortuosity is the largest open input".

**Why:** keeps the plan current with the model's state.

## H5. Question 5 for Rob

**Target:** `docs/overview.md`, section 8, question 5.

**Change:** append "The infiltration model (simulation/infiltration/) gives the case for 'in': two things only the cell
can do. First, the cell weighs the forest as it fills and seals. Second, it can switch the gas preheater on and off on
sister chips, which tests where the cap that stops BYU's furnace infiltrations at 730 to 1250 kg/m3 comes from. If a
species made in the hot gas makes the cap, the off-minus-on difference in fill at 900 C exceeds 0.05 in 85 % of the
Monte Carlo samples. A surface or deposit effect gives no difference. No gas-phase species in Run 3's mechanisms
matches the fit (slowly reacting PAH come closest), so either outcome is new information."

**Why:** Rob decides scope. This gives him the simulation's evidence in one sentence.

## H6. Run 2 (CFD): the gas over the chip

**Target:** `simulation/cfd/` (Run 2), the cell case.

**Change:** report, over a 10 to 20 mm chip at 850 and 900 C with REQ-312's flows, the concentration boundary-layer
thickness (or the Sherwood number) and the gas temperature 1 mm above the forest top.

**Why:** the boundary layer is the second-largest input to the fill with the preheater on (`DELTA_BL`, 1 to 10 mm,
rank correlation +0.42 to +0.48). The gas temperature sets the top's cooling in the cold-wall model.

## H7. Run 3 (gas chemistry): the capping precursor and what to watch

**Target:** `simulation/gas-chemistry/` (Run 3); `requirements/requirements.yaml`, REQ-302 notes.

**Change:**
- In Run 3's notes, record that the fitted capping precursor (7.3e-5 at 900 C, 389 +/- 33 kJ/mol, reaction probability
  1e-3) matches no species or group in CRECK C1-C3 HT, CRECK's soot mechanism or the Norinaga-Deutschmann mechanism at
  BYU's conditions ([`out/precursor_chem.md`](out/precursor_chem.md)).
  - The abundant products are 100 to 1000 times the level and much flatter in temperature (CRECK: acetylene 115 kJ/mol,
    aromatics 193).
  - The radical pool is near the level but falls with temperature (CRECK) or rises too slowly (Norinaga-Deutschmann).
  - Phenyl matches the temperature dependence at 1/1800 to 1/3700 of the level.
  - With the reaction probability at 2.5e-5, the beams still fit (RMS 97 kg/m3) at 6.9e-4 and 403 +/- 44 kJ/mol. The PAH
    with two or more rings in the Norinaga-Deutschmann mechanism are 2.4 to 4.3 times that level at 291 to 321 kJ/mol
    ([`out/alt_precursor.md`](out/alt_precursor.md)). They are the nearest candidate, so Run 3's PAH predictions at
    BYU's conditions (and their temperature dependence, which both mechanisms overstate for benzene at 8 kPa) matter
    here.
- Have the in-situ gas analysis watch C2H2, C6H6, C10H8 and heavier PAH if it reaches them, at the cell exit during
  infiltration, with the preheater on and off. They are the abundant candidates. If the fill difference follows the PAH,
  the cap comes from them.
- Note under REQ-302 that the residence it asks for also sets the aromatics: about 0.78 times BYU's level in REQ-312's
  H2-free Ar recipe at 900 C and 1.5 s.
- Infiltration recipes should state whether the preheater is on.

**Why:** the model's preheater-on prediction rests on the lumped species, and the gas analysis can tell which
hypothesis the paired experiment supports. A sectional soot model could test a third candidate, particles that deposit
on the outer surface. Sypherd 2019 dropped its 950 C, 70 min runs because carbon flashed onto the substrate
(literature/data-extract.csv X148, from Table 2.2, p. 13).

## H8. Run 10 (validation data): the forest diffusivity conflict

**Target:** `simulation/validation-data/infiltration/needs-full-text.md` (Run 10).

**Status:** Run 10 answered the three requests during the wave. Kane 2018's fit assumed 600 active sites per um2, 17
times fewer than the 10^4 um^-2 the thesis counted, and the fitted diffusivity scales with that assumption.
`diffusivity_check.py` now reads both: with the counted density, Kane's data imply a tortuosity of 0.26 (0.15 to 1.1),
in line with Song 2011's 0.08 to 0.9.

**Change:** keep these two items open on the list:
- a measured tube count for Song 2011's forest (2 nm Fe), against Noyce 2019's FIB counts;
- Becker and Huttinger 1998 for the temperature range of Li 2008's C2H4 fit.
- Stano et al. 2014's supporting information (DOI 10.1021/am505107s; the Knudsen analysis and any EDS depth
  profile in numbers), which an ACS captcha blocked. With the TMA exposure it would turn `stano_check.py`'s
  order-of-magnitude agreement into a tortuosity estimate for a third forest.

**Why:** the tortuosity is still the largest input to the fill (`out/uncertainty.md`), and the Monte Carlo keeps 0.54 to
4.4 until a measurement narrows it.

## H9. Proposed decisions

**Target:** `decisions/decisions.csv`.

```csv
DEC-410,2026-12-11,growth,Gas preheater during carbon infiltration,"preheater on (REQ-302 residence); preheater off; both, on sister chips","off by default; on only in the paired capping experiment (agent-proposed, awaiting Rob)","simulation: fill when the top seals at 900 C is 0.92 (0.78-0.99) off against 0.75 (0.35-0.93) on if the cap comes from a hot-gas species; uniform fill up to about 880 C needs it off; the on/off pair tests the cap's origin (simulation/infiltration/README.md)",REQ-312; SQ-07; SQ-34,agent-proposed,,simulation/infiltration/out/uncertainty.md,
DEC-411,2026-12-11,in-situ,Balance range for infiltration,"+/-100 mg; +/-500 mg (MK2-M5 options)","+/-500 mg if REQ-407 is accepted (agent-proposed)","a 1 mm forest adds 155 mg on 1 cm2 (simulation/infiltration/out/signals.json)",REQ-407; REQ-404,agent-proposed,,simulation/infiltration/README.md,
```

**Why:** both are choices that would otherwise be made by default.

## H10. Run 5 (power and utilities): infiltration durations

**Target:** `simulation/power-utilities/` (Run 5), the run profile.

**Change:** use the seal times from `out/uncertainty.md` for the infiltration step: 14 min (7 to 26) at 900 C and
36 min (16 to 68) at 850 C with the preheater off (300 um forest). The 30 to 120 min in REQ-312 is longer than the time
to seal, so the tail deposits only on the sealed top.

**Why:** heater and gas use during infiltration depend on when the forest seals.

## H11. The run record

**Target:** `docs/interfaces.md`, IF-11.

**Change:** besides the missing `mass_ug`, add `infiltration_preheater_on` (bool) and the derived `t_seal_s` and
`fill_fraction_at_seal`.

**Why:** the paired experiment and the balance analysis need these keys.

## H13. Overview section 7a, item 1: the preheat residence

**Target:** `docs/overview.md`, section 7a, item 1 (REQ-302 against the MTI furnace), after the options.

**Change:** append "For carbon infiltration the shortfall doesn't matter: if the cap that limits BYU's
infiltrations forms in the hot gas, a shorter residence fills better (simulation, 300 um forest, 900 C: fill 0.97
with the preheater off, 0.86 to 0.89 at 0.71 to 0.99 s, 0.81 at 1.5 s; simulation/infiltration/out/preheat_residence.md).
The choice should rest on growth (SQ-31); infiltration only needs a way to run with the preheater off (DEC-410)."

**Why:** section 7a's options are costed for growth; this tells Rob and Sterling that infiltration does not pull
the decision either way.

## H12. The work log entry

**Target:** `worklog.md` (repository root), at the top.

**Change:** add

```markdown
## 2026-12-11: agent run, simulation wave Run 7 (carbon infiltration), retry ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48719927874))

- **Asked for:** Run 7 of the simulation and analysis wave on PR 42: a CVI model of CNT forests (Thiele modulus,
  Knudsen diffusion), fill against temperature, pressure and time, the in-situ balance signal, validation, and which
  conditions fill uniformly. Retry after the first attempt ran out of allowance.
- **Changed:** `simulation/infiltration/` only (model, calibration, Monte Carlo, checks, figures, video 6Y7mZ1Fr5BY
  unlisted, `README.md`, `HANDOFF.md`, `out/MANIFEST.json`).
- **Found:** uniform fill (0.9 or more) with the gas preheater off up to about 880 C for forests up to 2 mm, +/-50 C over
  the tortuosity range; the cap that limits BYU's furnace infiltrations matches no gas species in three mechanisms at
  the fitted reaction probability (slow-reacting PAH are the nearest candidate); the balance resolves the deposition
  rate to 3 % in 1 min and, with the preheater off, the forest's tortuosity to 1 % from one run. All simulation.
- **Decided (working):** tortuosity sampled 0.54 to 4.4 until measured; DEC-410 and DEC-411 proposed, not accepted.
- **Unsure / blocked:** the capping precursor's identity; the forest's tortuosity (BYU's data lean to 1 or below);
  Edison returned 403 on every call (the key needs regenerating).
- **Next:** hand-offs H1 to H11 at integration; the preheater on/off experiment on sister chips.
- **Time:** agent about 4 h (this retry) on literature, modeling, checks and write-up; person hands-on 0 h.
```

**Why:** the provenance skill asks for one work log entry per agent run, and this run edits only its own folder.
