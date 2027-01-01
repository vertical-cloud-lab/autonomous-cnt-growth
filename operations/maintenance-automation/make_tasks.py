"""Writes tasks.csv: every recurring maintenance task of the instrument as it stands on 2027-01-01 (option C tube and
furnaces, the shared load lock, the sputter module, the robot, the balance, the safety sensors), with the five
automation levels for each. Maintenance study for Sterling's idea on issue 119 (exploratory, agent-proposed).

The rows live here as Python dicts so that defaults and repeated texts stay consistent; edit them here and rerun:
    python3 operations/maintenance-automation/make_tasks.py
downtime.py reads tasks.csv.

Units of interval_unit (downtime.py converts them to events a year):
  runs, days, weeks, months, years   calendar or run counts
  process_h    hours of growth gas in the tube (heat, reduce and grow steps, 21.5 min a run: design/growth/options/
               cycle-time.md's C column, with DEC-342's 6.5 min heat step)
  pump_h       pump running hours (the pumps run all year)
  cycles       gate or lid cycles (two a run: CONCEPT.md's steps 1 to 5)
  strokes      lift strokes (five a run, estimate from CONCEPT.md's steps)
  h2_cyl, ar_cyl, c2h4_cyl   cylinders used (downtime.py scales them from the operations model)
  per_year     a fixed count of events a year
  with:<id>    rides with another task (same number of events)
leak_check: tube (vacuum rate-of-rise on the tube side), lock (lock pump-down and rise), gas (REQ-907's automated
pressure-decay test on the gas lines), or empty. cold_tube 1: the furnaces must cool before the work and heat and
bake after it. Minutes in person_min and downtime_min exclude the leak check and the cool, heat and bake, which
downtime.py adds. rec_* and auto_* are the recommended case and the fully automated case; empty means as drawn.
*_batch 1: the task's downtime can go into a maintenance window (a tube swap) in that case. *_leak_check
"same" (the default) keeps leak_check; "none" drops it in that case.
"""
from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent

COLS = ["id", "group", "task", "component", "bom_refs", "interval", "interval_n", "interval_unit", "interval_basis",
        "skill", "person_min", "downtime_min", "leak_check", "cold_tube", "stops", "parts", "parts_usd_low",
        "parts_usd_high",
        "L1_design_away", "L1_cost", "L2_rarer", "L2_cost", "L3_cartridge", "L3_cost", "L4_robot_assisted", "L4_cost",
        "L5_automated", "L5_cost",
        "rec_items", "rec_interval_factor", "rec_person_min", "rec_downtime_min", "rec_leak_check", "rec_batch",
        "auto_items", "auto_interval_factor", "auto_person_min", "auto_downtime_min", "auto_leak_check", "auto_batch",
        "carries_over", "notes"]

NO_ROBOT_ENCL = "no: the part is inside the growth enclosure, behind the lock's east wall, out of the robot's door"
NO_ROBOT_SPUT = "no: CF bolts, a 2.1 m gun lift or a 10 in. flange; not a task for a UR12e on a MiR250"
PERSON_ONLY = "no: a person's inspection or a safety check by a qualified person (EHS)"
NA = "n/a"

ROWS: list[dict] = []


def T(**k):
    ROWS.append(k)


# =============================================================== growth tube and furnaces (option C)
T(id="MA-01", group="growth tube and furnaces", task="Swap the quartz tube for the baked spare (planned)",
  component="custom 50/44 mm fused-quartz tube with two polished window flats, through two MTI OTF-1200X-S split furnaces",
  bom_refs="GC03 (qty 2), GC04, GC29, GC01",
  interval="on condition: a flat that a full bake no longer clears (devitrified, pitted, a burned-on flake), a chip or a crack; planning figure every 1,000 runs (range 300 to 3,000)",
  interval_n=1000, interval_unit="runs",
  interval_basis="estimate. DEC-343's in-place bake removes carbon, so swaps are for damage a bake does not fix; MT-13's 50 runs was the cold-wall cell's preheat tube, which had no bake. POC-301 and POC-IS-01 set the real interval",
  skill="trained operator (gas)", person_min=90, downtime_min=90, leak_check="tube", cold_tube=1, stops="growth",
  parts="two coupling O-rings, two KF50 centering rings, gloves and wipes; half of removed tubes assumed scrap (GC03 at $1,000 to $3,000)",
  parts_usd_low=540, parts_usd_high=1560,
  L1_design_away="no: the tube is the reactor. End-on imaging (DEC-390 option 6) would take the flats, the usual swap driver, off the tube, but loses the sharp edge",
  L1_cost="$0 hardware; a science cost",
  L2_rarer="yes, partly: bake before a flake burns on (the camera trigger exists), ramp cold gas in (RISK-376), hold the furnaces hot all day (as designed), gloves only (devitrification starts where skin oils touch). Whether swaps get rarer is an experiment",
  L2_cost="$0 (software and procedure)",
  L3_cartridge="yes: the spare tube lives in its own pair of KF50 couplings, indexed to the flats and leak-tested at a bench fixture; the swap breaks two KF50 clamps, not two O-ring seals on quartz. Needs a camera slide-back mount (the lid hits the lens at 69 deg) and a short flexible inlet line",
  L3_cost="$1,478 to $2,828 (items B01, B02 and B03; B04 adds $598 to $1,500 for the automated leak check)",
  L4_robot_assisted="not now: the UR12e would need the enclosure opened for it, a tube-cradle tool, lid actuators and robot-operable clamps; saves about 30 person-minutes a swap",
  L4_cost="$5,000 to $15,000 plus a safety review",
  L5_automated="possible, not worth it: lid actuators, motorized camera slide, toggle clamps, a cartridge magazine in the enclosure, the robot's tube cradle; a person still inspects and refills the magazine",
  L5_cost="$15,000 to $40,000 plus a safety case for a robot handling glass beside hydrogen",
  rec_items="B01;B02;B03;B04", rec_person_min=45, rec_downtime_min=45, rec_batch=0,
  auto_items="A01", auto_person_min=10, auto_downtime_min=30, auto_batch=0,
  carries_over="MT-13 (different tube and method)",
  notes="As drawn the person removes the camera and re-registers it (the lid sweeps the lens), releases two O-ring compression seals on quartz, lifts the tube out with both lids up, fits the spare and remakes both seals with the flats aligned to the camera. The cool, heat and bake (352 min) and the leak check dominate the downtime")

T(id="MA-02", group="growth tube and furnaces", task="Air bake of the tube and its window flats in place (DEC-343)",
  component="tube, window flats, and in the recommended case the tube sled", bom_refs="GC03, GC17",
  interval="when the backlight through the flats falls to half of clean: every 3 runs at the middle deposition rate (every 1 to 8 runs)",
  interval_n=3, interval_unit="runs", interval_basis="DEC-343 (deposition model, unmeasured; POC-IS-01 measures it)",
  skill="none (supervisor)", person_min=0, downtime_min=36.5, leak_check="", cold_tube=0, stops="growth",
  parts="argon for two six-volume purges and a few liters of dry air", parts_usd_low=0.1, parts_usd_high=0.3,
  L1_design_away="no: pyrolytic carbon on hot quartz comes with a hot-wall tube",
  L1_cost=NA,
  L2_rarer="yes, if the edge finder works below half the backlight (a neutral-density filter test, DEC-343); and shorter if the bake overlaps the tube's idle steps 1 to 4 of each run",
  L2_cost="$0 to $300 (software, backlight drive)",
  L3_cartridge=NA, L3_cost=NA, L4_robot_assisted=NA, L4_cost=NA,
  L5_automated="already automated: the camera triggers it and the supervisor runs it",
  L5_cost="$0",
  rec_items="B09", rec_person_min=0, rec_downtime_min=29, rec_batch=0,
  auto_items="B09", auto_person_min=0, auto_downtime_min=29, auto_batch=0,
  carries_over="", notes="Reported apart from the person tasks: it is automated already and its rate is a model. Rec: seven bakes in eight run while the lock exchanges the forest and the next coupon (steps 2 and 3, tube empty, inner gate shut), saving about 8.5 min each (estimate); the eighth, about one a day, holds the sled in the growth zone so its carbon burns too (MA-11). Average 29 min")

T(id="MA-03", group="growth tube and furnaces", task="Wipe soot and tar from the tube's outlet end, the exhaust tee, the reducer and the inlet cap",
  component="KF50 tee, KF50 to ISO100 reducer, inlet cap and the cooler tube ends outside the furnaces", bom_refs="GC06, GC07, GC05",
  interval="at each tube swap (the bake does not reach the cool ends)", interval_n=1, interval_unit="with:MA-01",
  interval_basis="estimate: outside the heated zones the bake does not burn deposits off; tars condense there",
  skill="trained operator (gas)", person_min=20, downtime_min=15, leak_check="", cold_tube=0, stops="growth",
  parts="wipes, IPA (MC17, MC18)", parts_usd_low=2, parts_usd_high=5,
  L1_design_away="no: heating the ends would cook the couplings' O-rings (FKM, 204 C), and the sled passes the tee with 3.3 mm to spare, so no liner fits",
  L1_cost=NA,
  L2_rarer="partly: keep the preheat at or below 750 C (RISK-349, DEC-341), which limits tar",
  L2_cost="$0",
  L3_cartridge="possible: a spare tee and reducer swapped at each swap and cleaned off line",
  L3_cost="$570 (GC06 $225.55 plus GC07 $344.05)",
  L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA, L5_automated=NO_ROBOT_ENCL, L5_cost=NA,
  rec_items="", rec_batch=0, auto_items="", auto_batch=0, carries_over="",
  notes="Soot here is CNT-like nanomaterial: wet wipe, bag as CNT waste (REQ-919)")

T(id="MA-04", group="growth tube and furnaces", task="Replace the couplings' O-rings on the quartz",
  component="two MTI FL50KF50 O-ring compression couplings", bom_refs="GC04",
  interval="at every tube swap (new O-rings each time a seal on quartz is made)", interval_n=1, interval_unit="with:MA-01",
  interval_basis="estimate; the O-rings sit at 22 to 44 C (options README), so heat does not age them",
  skill="trained operator (gas)", person_min=0, downtime_min=0, leak_check="", cold_tube=0, stops="growth",
  parts="two O-rings for the 50 mm tube seal (size from MTI's drawing, not read)", parts_usd_low=10, parts_usd_high=30,
  L1_design_away="no: an elastomer seal on quartz is how the tube meets metal without a graded seal (tube-section README)",
  L1_cost=NA, L2_rarer="yes with the cartridge: the seal on quartz is made once per tube at the bench, not in the instrument",
  L2_cost="in B01", L3_cartridge="yes: part of the tube cartridge (B01)", L3_cost="in B01",
  L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA, L5_automated=NO_ROBOT_ENCL, L5_cost=NA,
  rec_items="B01", rec_person_min=10, rec_downtime_min=0, rec_batch=0, auto_items="B01", auto_person_min=10,
  auto_downtime_min=0, auto_batch=0, carries_over="MC9 (cold-wall size)",
  notes="Person time as drawn is inside MA-01. With the cartridge the O-rings go on the removed tube at the bench, off line")

T(id="MA-05", group="growth tube and furnaces", task="Clean the growth furnace's slot covers",
  component="1 mm fused silica covers on the furnace shell at both viewing slots", bom_refs="GC02",
  interval="monthly", interval_n=1, interval_unit="months", interval_basis="estimate (insulation dust, no process gas)",
  skill="operator", person_min=30, downtime_min=30, leak_check="", cold_tube=0, stops="growth",
  parts="lens tissue, IPA", parts_usd_low=1, parts_usd_high=2,
  L1_design_away="no", L1_cost=NA,
  L2_rarer="partly: a small dust cap over the rear cover when the camera is slid back",
  L2_cost="$0 to $50",
  L3_cartridge="yes: the camera's slide-back mount (B02) makes the rear cover reachable in a minute without re-registering the camera",
  L3_cost="in B02", L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="B02", rec_person_min=10, rec_downtime_min=10, rec_batch=1, auto_items="B02", auto_person_min=10,
  auto_downtime_min=10, auto_batch=1, carries_over="",
  notes="As drawn the camera bracket has to come off to reach the rear cover, and the camera is re-registered afterwards")

T(id="MA-06", group="growth tube and furnaces", task="Clean the side camera's lens, filter and the backlight outside the furnace",
  component="Edmund 62-932 lens, 470 nm filter, backlight", bom_refs="C1, C5, C6, C3",
  interval="monthly", interval_n=1, interval_unit="months", interval_basis="tools/maintenance.csv MT-17 (agent estimate)",
  skill="operator", person_min=30, downtime_min=30, leak_check="", cold_tube=0, stops="growth",
  parts="lens tissue, IPA (MC17, MC23)", parts_usd_low=1, parts_usd_high=2,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge="no", L3_cost=NA,
  L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA,
  L5_automated="the inspection is automatic already: the backlight level is logged before every insert (imaging-and-fouling.md)",
  L5_cost="$0",
  rec_items="", rec_person_min=30, rec_downtime_min=10, rec_batch=1, auto_items="", auto_downtime_min=10, auto_batch=1,
  carries_over="MT-17", notes="Rec: done while the sled is out between runs or in a window")

T(id="MA-07", group="growth tube and furnaces", task="Thermocouple drift check of both furnaces (aluminum point, 660.3 C)",
  component="MTI furnace control thermocouples, over-temperature limit thermocouple", bom_refs="GC01, SF8, MC16",
  interval="every 3 months", interval_n=3, interval_unit="months", interval_basis="tools/maintenance.csv MT-11 (agent estimate)",
  skill="technician", person_min=120, downtime_min=120, leak_check="", cold_tube=0, stops="growth",
  parts="a 1 mm piece of 99.999 % aluminum wire (MC16)", parts_usd_low=0.5, parts_usd_high=1,
  L1_design_away="no", L1_cost=NA, L2_rarer="no (drift in H2 and C2H4 is unknown, F09)", L2_cost=NA, L3_cartridge=NA, L3_cost=NA,
  L4_robot_assisted="yes: a carrier with a wire piece is loaded by the robot like any coupon",
  L4_cost="$0",
  L5_automated="yes: the supervisor ramps the growth furnace slowly through 660 C while the side camera watches the wire melt and logs the furnace's reading at that moment",
  L5_cost="$0 (software)",
  rec_items="B09", rec_person_min=10, rec_downtime_min=45, rec_batch=0, auto_items="B09", auto_person_min=10,
  auto_downtime_min=45, auto_batch=0, carries_over="MT-11",
  notes="A person only prepares the wire carrier. The preheat furnace has no camera: its check stays manual or is compared against the growth zone at a common set point (open)")

T(id="MA-08", group="growth tube and furnaces", task="Replace a drifted furnace thermocouple",
  component="furnace control and limit thermocouples", bom_refs="GC01, MC12, MC14",
  interval="one per 2,500 runs", interval_n=2500, interval_unit="runs",
  interval_basis="operations/data/maintenance_ops.csv MT-12 (one a year at 2,500 runs, scaled by runs)",
  skill="technician", person_min=90, downtime_min=150, leak_check="", cold_tube=1, stops="growth",
  parts="thermocouple (MTI spare or MC14)", parts_usd_low=78, parts_usd_high=400,
  L1_design_away="no", L1_cost=NA, L2_rarer="partly: Type N or a larger sheath (RISK-964)", L2_cost="$50 to $200 a probe",
  L3_cartridge="no", L3_cost=NA, L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="MT-12",
  notes="The probe is in the furnace chamber, so the furnace has to be cold; a drifting probe can wait for the next tube window")

T(id="MA-09", group="growth tube and furnaces", task="Inspect furnace lids, hinges, latches and insulation; vacuum loose fiber",
  component="two MTI OTF-1200X-S", bom_refs="GC01, GC02", interval="at each tube swap", interval_n=1, interval_unit="with:MA-01",
  interval_basis="estimate", skill="trained operator (gas)", person_min=10, downtime_min=10, leak_check="", cold_tube=0,
  stops="growth", parts="none", parts_usd_low=0, parts_usd_high=0,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge=NA, L3_cost=NA,
  L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA, L5_automated=PERSON_ONLY, L5_cost=NA,
  rec_items="", rec_batch=0, auto_items="", auto_batch=0, carries_over="",
  notes="Refractory fiber dust: HEPA vacuum, no compressed air")

T(id="MA-10", group="growth tube and furnaces", task="Clean the tube arm's rod and alumina key; inspect the tube sled",
  component="36 in. magnetically coupled arm, key, quartz sled", bom_refs="GC12, GC15, GC17",
  interval="at each tube swap", interval_n=1, interval_unit="with:MA-01", interval_basis="estimate: the key enters the hot zone twice a run",
  skill="trained operator (gas)", person_min=10, downtime_min=10, leak_check="", cold_tube=0, stops="growth",
  parts="wipes", parts_usd_low=1, parts_usd_high=2,
  L1_design_away="no", L1_cost=NA, L2_rarer="yes: the key sits in the growth zone during each bake (B09)", L2_cost="$0",
  L3_cartridge=NA, L3_cost=NA, L4_robot_assisted="no", L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="", rec_batch=0, auto_items="", auto_batch=0, carries_over="", notes="")

T(id="MA-11", group="growth tube and furnaces", task="Swap the carbon-coated tube sled for the baked spare",
  component="quartz sled with alumina post", bom_refs="GC17 (qty 2)",
  interval="weekly", interval_n=1, interval_unit="weeks",
  interval_basis="estimate: DEC-343 parks the sled in the lock during bakes, so its carbon is never burned off",
  skill="operator", person_min=20, downtime_min=20, leak_check="lock", cold_tube=0, stops="growth",
  parts="none (the sled is baked off line with the carriers)", parts_usd_low=0, parts_usd_high=0,
  L1_design_away="yes: leave the sled in the growth zone during each bake, tube arm withdrawn and inner gate closed, as in a run, so its carbon burns with the tube's",
  L1_cost="$0 (software; the sled is quartz and alumina, fine in air at 850 C)",
  L2_rarer="yes, by L1", L2_cost="$0", L3_cartridge="not needed after L1", L3_cost=NA,
  L4_robot_assisted="possible: the sled is carrier-sized and could be lifted out through the lid", L4_cost="$0 to $300",
  L5_automated="yes by L1", L5_cost="$0",
  rec_items="B09", rec_interval_factor=52, rec_person_min=5, rec_downtime_min=0, rec_batch=1,
  auto_items="B09", auto_interval_factor=52, auto_person_min=5, auto_downtime_min=0, auto_batch=1, carries_over="",
  notes="Recommended case: inspected at the tube window instead (interval factor 52: about yearly)")

T(id="MA-12", group="growth tube and furnaces", task="Bake the used carriers as a batch off line",
  component="fused quartz carriers", bom_refs="G30, R8", interval="weekly", interval_n=1, interval_unit="weeks",
  interval_basis="tools/maintenance.csv MT-14 (agent estimate)", skill="operator", person_min=30, downtime_min=0,
  leak_check="", cold_tube=0, stops="none", parts="none", parts_usd_low=0, parts_usd_high=0,
  L1_design_away="no (each run's carrier leaves with its forest)", L1_cost=NA, L2_rarer="no", L2_cost=NA,
  L3_cartridge=NA, L3_cost=NA, L4_robot_assisted="possible: the robot loads a bake rack", L4_cost="$300 to $800",
  L5_automated="not worth it: the bench carrier prep (H04) is manual anyway", L5_cost=NA,
  rec_items="", rec_batch=0, auto_items="", auto_batch=0, carries_over="MT-14", notes="")

# =============================================================== exhaust, gas ends and gas supply
T(id="MA-13", group="exhaust and gas", task="Change the soot and tar trap element and clean its screen",
  component="KF40 soot and tar trap and screen ring on the exhaust cross (the exhaust's particle filter)", bom_refs="GE03, GE02",
  interval="when the clean pressure at PT-1 rises 0.3 kPa: the element lasts 150 to 1,500 h of growth gas (474 h, the geometric mean, used here)",
  interval_n=474, interval_unit="process_h", interval_basis="design/growth/gas-ends/README.md and out/sizing.md S7 (0.03 to 0.33 g/h)",
  skill="trained operator (gas)", person_min=25, downtime_min=30, leak_check="tube", cold_tube=0, stops="growth",
  parts="trap element (price not read) and gloves; the soot goes out as CNT waste", parts_usd_low=60, parts_usd_high=150,
  L1_design_away="no: the soot has to be caught before the check valve, arrestor and oil", L1_cost=NA,
  L2_rarer="yes: a larger trap or element area; and keeping the preheat at or below 750 C",
  L2_cost="$200 to $600",
  L3_cartridge="yes: two traps in parallel behind a three-way L-port valve that cannot close both paths; the idle trap's element is changed while growth runs",
  L3_cost="$700 to $1,300 (B05)",
  L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA,
  L5_automated="partly: an actuated diverter switches traps on PT-1's trend; a person still changes the element",
  L5_cost="$1,000 to $2,000 more",
  rec_items="B05", rec_person_min=25, rec_downtime_min=0, rec_leak_check="none", rec_batch=0,
  auto_items="B05;A04", auto_person_min=25, auto_downtime_min=0, auto_leak_check="none", auto_batch=0, carries_over="",
  notes="As drawn the joints are on the tube side, so a tube-side leak check follows. With two traps the new element's joints are checked at the next window; F23 and PT-1 watch every run")

T(id="MA-14", group="exhaust and gas", task="Replace the bubbler's oil", component="oil bubbler with float check", bom_refs="GE07, GE08",
  interval="every 3 months", interval_n=3, interval_unit="months",
  interval_basis="estimate (tar that passes the trap and slow loss; 40 mL a charge from GE08's note)",
  skill="trained operator (gas)", person_min=15, downtime_min=20, leak_check="", cold_tube=0, stops="growth",
  parts="40 mL silicone oil (GE08, $147 for 250 mL)", parts_usd_low=24, parts_usd_high=24,
  L1_design_away="possible: a second spring check valve instead of the bubbler, at the cost of the visible flow and the oil's back pressure (DEC-370's choice)",
  L1_cost="-$300 (saves the bubbler); a safety-task decision",
  L2_rarer="yes, on condition: a camera or an optical sensor at the bubbler sees flow, oil level and color",
  L2_cost="$50 to $300 (B13)", L3_cartridge="no", L3_cost=NA, L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA,
  L5_automated="no", L5_cost=NA,
  rec_items="B13", rec_interval_factor=2, rec_batch=1, auto_items="B13", auto_interval_factor=2, auto_batch=1,
  carries_over="", notes="The bubbler camera also gives a flow signal for a broken tube or a blocked outlet")

T(id="MA-15", group="exhaust and gas", task="Check the flashback arrestor (flow resistance and integrity)", component="WITT FA-1",
  bom_refs="GE05", interval="yearly", interval_n=1, interval_unit="years",
  interval_basis="estimate (WITT's data sheet interval not read)", skill="trained operator (gas)", person_min=30,
  downtime_min=45, leak_check="tube", cold_tube=0, stops="growth", parts="none", parts_usd_low=0, parts_usd_high=0,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge="a spare arrestor swapped, the used one tested off line", L3_cost="$300 to $700",
  L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA, L5_automated=PERSON_ONLY, L5_cost=NA,
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="")

T(id="MA-16", group="exhaust and gas", task="Function-test the exhaust check valve and the two 0.5 psig reliefs",
  component="CV-E1, RV-1a, RV-1b", bom_refs="G112, GE10", interval="yearly", interval_n=1, interval_unit="years",
  interval_basis="estimate", skill="trained operator (gas)", person_min=45, downtime_min=45, leak_check="tube",
  cold_tube=0, stops="growth", parts="none (reliefs replaced every few years, $100 to $140)", parts_usd_low=0, parts_usd_high=0,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge="no", L3_cost=NA,
  L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA,
  L5_automated="partly: PT-1 logs the pressure at which flow starts through CV-E1 at each start-up; the reliefs need a test rig",
  L5_cost="$0 (software) for CV-E1",
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="")

T(id="MA-17", group="exhaust and gas", task="Zero-check the tube pressure transmitter and trip-test the pressure switch",
  component="PT-1 and PS-1 on the exhaust cross", bom_refs="GE17, GE18", interval="every 6 months", interval_n=6,
  interval_unit="months", interval_basis="estimate, with the safety controller checkout (MT-27)", skill="technician",
  person_min=30, downtime_min=30, leak_check="", cold_tube=0, stops="growth", parts="none", parts_usd_low=0, parts_usd_high=0,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge=NA, L3_cost=NA,
  L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA, L5_automated=PERSON_ONLY, L5_cost=NA,
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="PS-1 is a safety-chain input")

T(id="MA-18", group="exhaust and gas", task="Send the exhaust hygrometer for calibration", component="Vaisala DMT153",
  bom_refs="G44", interval="every 2 years", interval_n=2, interval_unit="years",
  interval_basis="tools/maintenance.csv MT-08 (agent choice, Vaisala DMT152 guide)", skill="technician", person_min=60,
  downtime_min=120, leak_check="tube", cold_tube=0, stops="growth", parts="calibration service", parts_usd_low=300,
  parts_usd_high=600, L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA,
  L3_cartridge="yes: a blank flange (or a spare unit) goes in while it is away", L3_cost="$115 to $150 (a second NW40 flange, G119)",
  L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="MT-08", notes="")

T(id="MA-19", group="exhaust and gas", task="Refill the water saturator and change its droplet filter",
  component="150 mL saturator, 2 um filter", bom_refs="GW03, GW11", interval="every 6 months", interval_n=6,
  interval_unit="months", interval_basis="estimate: at the line's full scale the water use empties 90 mL in about 230 days (14,097 ppm in 24 sccm)",
  skill="operator", person_min=20, downtime_min=0, leak_check="", cold_tube=0, stops="none (dry runs go on)",
  parts="DI water; filter yearly ($100 to $200)", parts_usd_low=50, parts_usd_high=100,
  L1_design_away="no", L1_cost=NA, L2_rarer="yes: a larger saturator", L2_cost="$200 to $400",
  L3_cartridge="no", L3_cost=NA, L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="", rec_batch=0, auto_items="", auto_batch=0, carries_over="", notes="VW1 and VW2 isolate it")

T(id="MA-20", group="exhaust and gas", task="Replace the inline gas filters F1 to F5", component="Swagelok SS-4FW-7",
  bom_refs="G56, MC10", interval="yearly", interval_n=1, interval_unit="years",
  interval_basis="tools/maintenance.csv MT-03 (design/growth/dfx-review.md section 7)", skill="technician",
  person_min=150, downtime_min=210, leak_check="gas", cold_tube=0, stops="growth", parts="five filters (MC10)",
  parts_usd_low=750, parts_usd_high=1300, L1_design_away="no", L1_cost=NA,
  L2_rarer="yes: change on the MFCs' inlet pressure drop, not yearly", L2_cost="$0 (software)",
  L3_cartridge="no", L3_cost=NA, L4_robot_assisted="no", L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="MT-03", notes="")

T(id="MA-21", group="exhaust and gas", task="Re-make gas fittings broken outside scheduled tasks", component="gas lines",
  bom_refs="G33, G52, MC20", interval="two a year", interval_n=2, interval_unit="per_year",
  interval_basis="tools/maintenance.csv MT-04 (agent estimate)", skill="trained operator (gas)", person_min=60,
  downtime_min=90, leak_check="gas", cold_tube=0, stops="growth", parts="ferrules", parts_usd_low=0, parts_usd_high=20,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge="no", L3_cost=NA, L4_robot_assisted="no",
  L4_cost=NA, L5_automated="no", L5_cost=NA, rec_items="", rec_batch=1, auto_items="", auto_batch=1,
  carries_over="MT-04", notes="")

T(id="MA-22", group="exhaust and gas", task="Recalibrate the eight mass flow controllers at Alicat",
  component="growth MFCs, the water line's MFC-W and the sputter argon MFC", bom_refs="G24 to G28, GW01, SP04",
  interval="yearly", interval_n=1, interval_unit="years", interval_basis="tools/maintenance.csv MT-07 (Alicat recalibration FAQ)",
  skill="technician", person_min=420, downtime_min=480, leak_check="gas", cold_tube=0, stops="growth",
  parts="recalibration service, eight units (MT-07 prices six at $1,500 to $2,400)", parts_usd_low=2000, parts_usd_high=3200,
  L1_design_away="no", L1_cost=NA,
  L2_rarer="partly: check each MFC against a reference flow meter in place and send only drifted units (open: Alicat's view)",
  L2_cost="$1,000 to $2,500 for a reference meter", L3_cartridge="yes: loaner or spare MFCs swapped in (the operations model assumes loaners)",
  L3_cost="loaners, if Alicat lends them (RISK-965)", L4_robot_assisted="no", L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="MT-07",
  notes="A window of about 8 h takes it only if two people work")

T(id="MA-23", group="exhaust and gas", task="Change a hydrogen cylinder", component="small H2 cylinder (safety option B), gas cabinet",
  bom_refs="SF22, K02", interval="when it runs low: 0.0060 cylinders a run", interval_n=1, interval_unit="h2_cyl",
  interval_basis="operations/out/summary.json (34.5 cylinders at 5,752 runs), scaled by runs; option C's flows are higher, so this is a floor",
  skill="trained operator (gas)", person_min=75, downtime_min=75, leak_check="", cold_tube=0, stops="growth",
  parts="cylinder and Chemistry Stores fee (K02, K06)", parts_usd_low=72, parts_usd_high=120,
  L1_design_away="yes: a hydrogen generator (the safety design's option C) ends cylinder changes",
  L1_cost="$10,000 to $20,000 (estimate, not priced here)",
  L2_rarer="yes: a larger cylinder, if the hydrogen inventory allows (safety option A)", L2_cost="$0; a permit question",
  L3_cartridge="yes: an automatic changeover between two cylinders; the empty one is swapped at a convenient staffed hour without stopping growth",
  L3_cost="$1,500 to $4,000 (B06; needs a second H2 position and the safety task's inventory check)",
  L4_robot_assisted="no: cylinders and CGA fittings are a person's job", L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="B06", rec_person_min=75, rec_downtime_min=0, rec_leak_check="none", rec_batch=0, auto_items="B06",
  auto_person_min=75, auto_downtime_min=0, auto_leak_check="none", auto_batch=0, carries_over="MT-40, MT-31",
  notes="Person time: 60 min for the change plus MT-31's 15 (operations/data/maintenance_ops.csv, MT-40); MT-40's leak test of the new connection is inside the 60 min, so no separate leak check is counted. With a changeover the new pigtail is leak-tested on its own isolation valve while the other cylinder feeds")

T(id="MA-24", group="exhaust and gas", task="Change an ethylene cylinder", component="quarter-size C2H4 cylinder", bom_refs="SF22, K03",
  interval="when it runs low: 0.00043 cylinders a run", interval_n=1, interval_unit="c2h4_cyl",
  interval_basis="operations/out/summary.json (2.5 cylinders at 5,752 runs), scaled by runs",
  skill="trained operator (gas)", person_min=75, downtime_min=75, leak_check="", cold_tube=0, stops="growth",
  parts="cylinder and fee (K03, K06)", parts_usd_low=312, parts_usd_high=660, L1_design_away="no", L1_cost=NA,
  L2_rarer="yes: a larger cylinder if allowed", L2_cost="$0", L3_cartridge="yes: automatic changeover", L3_cost="$1,500 to $4,000",
  L4_robot_assisted="no", L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="", rec_batch=0, auto_items="A03", auto_person_min=75, auto_downtime_min=0, auto_leak_check="none",
  auto_batch=0,
  carries_over="MT-40, MT-31", notes="Person time: 60 min plus MT-31's 15 (operations/data/maintenance_ops.csv, MT-40), the leak test included. Few a year: not worth a changeover in the recommended case")

T(id="MA-25", group="exhaust and gas", task="Change an argon cylinder",
  component="size 300 argon cylinders, two in parallel (tube, lock fills, sputter)", bom_refs="K04, SP08",
  interval="when one empties: about 100 L a run (tube 63 L, lock about 28 L, bakes about 11 L) in 9,038 usable L a cylinder",
  interval_n=1, interval_unit="ar_cyl",
  interval_basis="estimate: the operations model's 63 L a run for the tube plus this study's estimate for the lock's two argon fills and flushes a run (CONCEPT.md steps 1 to 5) and DEC-343's bake purges",
  skill="trained operator (gas)", person_min=45, downtime_min=0, leak_check="", cold_tube=0, stops="none (the other cylinder feeds)",
  parts="cylinder and fee (K04, K06)", parts_usd_low=66, parts_usd_high=100,
  L1_design_away="yes, mostly: a liquid argon dewar on an economizer regulator, with the cylinders as standby; about 8 dewar changes a year instead of about 120 cylinders",
  L1_cost="$500 to $1,500 for the regulator and standby manifold (B14); dewar rented",
  L2_rarer="yes, by L1", L2_cost="in B14", L3_cartridge="already: two cylinders in parallel", L3_cost="$0",
  L4_robot_assisted="no", L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="B14", rec_interval_factor=15, rec_person_min=30, rec_downtime_min=0, rec_batch=0,
  auto_items="B14", auto_interval_factor=15, auto_person_min=30, auto_downtime_min=0, auto_batch=0,
  carries_over="MT-40", notes="Person time: 30 min plus MT-31's 15 (operations/data/maintenance_ops.csv, MT-40). The lock's argon use is this study's estimate; the shared lock's CAD or twin should confirm it")

T(id="MA-26", group="exhaust and gas", task="Change the argon purifier cartridge (lock and sputter argon)",
  component="oxygen and moisture trap with bypass valves", bom_refs="SP20", interval="yearly", interval_n=1,
  interval_unit="years", interval_basis="estimate: about 2 to 4 L of O2 and water a year in UHP argon at the lock's use; the trap's capacity not read",
  skill="operator", person_min=45, downtime_min=30, leak_check="", cold_tube=0, stops="lock fills and sputtering",
  parts="cartridge", parts_usd_low=300, parts_usd_high=800, L1_design_away="no (the iron must not see oxygen)", L1_cost=NA,
  L2_rarer="yes: an indicating cartridge changed on color, not the calendar", L2_cost="$0 to $100",
  L3_cartridge="already: bypass valves", L3_cost="$0", L4_robot_assisted="no", L4_cost=NA,
  L5_automated="possible: a ppm O2 sensor after the trap", L5_cost="$1,500 to $5,000",
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="")

T(id="MA-27", group="exhaust and gas", task="Change the purifier cartridges on the tube's hydrogen and argon lines (if fitted)",
  component="point-of-use purifiers (load_lock_options.md's line)", bom_refs="not in the BOM yet",
  interval="yearly", interval_n=1, interval_unit="years", interval_basis="estimate", skill="trained operator (gas)",
  person_min=60, downtime_min=60, leak_check="gas", cold_tube=0, stops="growth", parts="two cartridges",
  parts_usd_low=500, parts_usd_high=1500, L1_design_away="no", L1_cost=NA, L2_rarer="indicating cartridges", L2_cost="$0",
  L3_cartridge="bypass valves", L3_cost="$300 to $700", L4_robot_assisted="no", L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="",
  notes="Only if the tube's lines get purifiers (load_lock_options.md lists $2,000 to $8,000 for them)")

# =============================================================== shared load lock
T(id="MA-28", group="shared load lock", task="Wipe the lock lid's O-ring and sealing face",
  component="O-ring top flange and powered hinged lid (the robot's way in; forests and the sooted sled pass it)", bom_refs="new (CONCEPT.md)",
  interval="weekly", interval_n=1, interval_unit="weeks", interval_basis="estimate: about 29,000 openings a year beside shedding forests",
  skill="operator", person_min=5, downtime_min=5, leak_check="", cold_tube=0, stops="instrument (lock)",
  parts="wipes", parts_usd_low=0.5, parts_usd_high=1,
  L1_design_away="partly: put the O-ring on the lid, facing down, so debris does not settle on it", L1_cost="$0 to $200 at design time (B08)",
  L2_rarer="yes: wipe on condition, from the lock's pump-down time and base pressure trended every cycle, and the wrist camera's picture of the flange at each opening",
  L2_cost="$0 (software, B09)", L3_cartridge=NA, L3_cost=NA,
  L4_robot_assisted="yes: the robot wipes the flange with a lint-free pad tool at each restock", L4_cost="$100 to $300",
  L5_automated="yes, as L4 on a schedule", L5_cost="$100 to $300 (A05)",
  rec_items="B08;B09", rec_interval_factor=4, rec_batch=1, auto_items="A05", auto_person_min=0, auto_downtime_min=2,
  auto_batch=0, carries_over="", notes="")

T(id="MA-29", group="shared load lock", task="Replace the lock lid's O-ring",
  component="lid O-ring (Viton)", bom_refs="new", interval="every 3 months", interval_n=3, interval_unit="months",
  interval_basis="estimate (about 7,000 closures a quarter; no maker interval for a custom lid)",
  skill="operator", person_min=20, downtime_min=20, leak_check="lock", cold_tube=0, stops="instrument (lock)",
  parts="molded Viton O-ring", parts_usd_low=10, parts_usd_high=40,
  L1_design_away="no", L1_cost=NA, L2_rarer="yes: on condition from the pump-down trend (B09)", L2_cost="$0",
  L3_cartridge="yes: the O-ring in a dovetail groove on a lid insert ring, a spare ring pre-fitted and swapped in minutes", L3_cost="$200 to $500 (B08)",
  L4_robot_assisted="no", L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="B08;B09", rec_interval_factor=1.5, rec_person_min=10, rec_downtime_min=10, rec_batch=1,
  auto_items="B08;B09", auto_interval_factor=1.5, auto_person_min=10, auto_downtime_min=10, auto_batch=1, carries_over="SB48 (e-beam lock's lid)",
  notes="")

T(id="MA-30", group="shared load lock", task="Inspect the lid's hinge, air cylinder and closed switches",
  component="powered hinged lid", bom_refs="new", interval="every 3 months", interval_n=3, interval_unit="months",
  interval_basis="estimate", skill="technician", person_min=20, downtime_min=20, leak_check="", cold_tube=0,
  stops="instrument (lock)", parts="cylinder every about 3 years ($100 to $300)", parts_usd_low=0, parts_usd_high=25,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge=NA, L3_cost=NA, L4_robot_assisted="no", L4_cost=NA,
  L5_automated="partly: the supervisor logs each opening's time and the switches' agreement", L5_cost="$0",
  rec_items="B09", rec_batch=1, auto_items="B09", auto_batch=1, carries_over="", notes="")

T(id="MA-31", group="shared load lock", task="Clean soot from the lift's four prongs",
  component="lift fork (prongs rise through the tube sled's finger reliefs)", bom_refs="new",
  interval="weekly", interval_n=1, interval_unit="weeks", interval_basis="estimate",
  skill="operator", person_min=10, downtime_min=10, leak_check="", cold_tube=0, stops="instrument (lock)",
  parts="wipes", parts_usd_low=0.5, parts_usd_high=1,
  L1_design_away="partly: a cleaner sled (baked with the tube, MA-11) brings less soot", L1_cost="$0",
  L2_rarer="yes, by L1", L2_cost="$0", L3_cartridge="possible: a fork that lifts off its rod", L3_cost="$100 to $300",
  L4_robot_assisted="yes: the robot wipes the raised prongs with a pad tool", L4_cost="in A05",
  L5_automated="yes, as L4", L5_cost="in A05",
  rec_items="B09", rec_interval_factor=4, rec_batch=1, auto_items="A05", auto_person_min=0, auto_downtime_min=3,
  auto_batch=0, carries_over="", notes="")

T(id="MA-32", group="shared load lock", task="Replace the lift's bellows linear feedthrough",
  component="bellows linear feedthrough, about 200 mm stroke, on the lower cross", bom_refs="new",
  interval="every 2 years", interval_n=2, interval_unit="years",
  interval_basis="estimate: about 5 strokes a run, some 70,000 a year; the maker's rated cycles at this stroke not read",
  skill="technician", person_min=120, downtime_min=120, leak_check="lock", cold_tube=0, stops="instrument (lock)",
  parts="feedthrough, 4.5 in. CF gasket (MC1)", parts_usd_low=1500, parts_usd_high=4000,
  L1_design_away="no", L1_cost=NA, L2_rarer="yes: a debris skirt over the bellows and a short stroke", L2_cost="$50 to $200 (in B07)",
  L3_cartridge="a spare feedthrough on the shelf", L3_cost="$1,500 to $4,000",
  L4_robot_assisted="no", L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="B07", rec_interval_factor=1.5, rec_batch=1, auto_items="B07", auto_interval_factor=1.5, auto_batch=1,
  carries_over="", notes="Ask the maker for the rated life at the real stroke before the BOM line is priced")

T(id="MA-33", group="shared load lock", task="Vacuum CNT debris and quartz chips from the lock floor, the lower cross and the pump-port screen",
  component="6 in. cross floor, 4.5 in. lower cross", bom_refs="GC10, new", interval="weekly", interval_n=1,
  interval_unit="weeks", interval_basis="estimate: nobody has measured how much a forest sheds (load_lock_options.md)",
  skill="operator", person_min=15, downtime_min=20, leak_check="", cold_tube=0, stops="instrument (lock)",
  parts="HEPA vacuum filter share, wipes, CNT waste bag", parts_usd_low=1, parts_usd_high=3,
  L1_design_away="partly: a removable catch tray under the sleds and a screen on the lock's pump port (as GE02)",
  L1_cost="$210 to $560 (B07)", L2_rarer="yes, by L1 and a cleaner sled", L2_cost="in B07",
  L3_cartridge="yes: the tray lifts out through the lid and is emptied in the nanomaterial enclosure", L3_cost="in B07",
  L4_robot_assisted="yes: the robot lifts the tray out by a handle and empties it at the enclosure", L4_cost="$100 to $300",
  L5_automated="yes, as L4; a person empties the enclosure's bin monthly", L5_cost="in A05",
  rec_items="B07", rec_person_min=8, rec_downtime_min=5, rec_batch=0, auto_items="B07;A05", auto_person_min=0,
  auto_downtime_min=5, auto_batch=0, carries_over="", notes="Debris in the lift's bellows or the pump is the failure this prevents")

T(id="MA-34", group="shared load lock", task="Wipe the inside of the lock's front viewport",
  component="front (-y) viewport the exchange camera looks through", bom_refs="new", interval="every 3 months",
  interval_n=3, interval_unit="months", interval_basis="estimate", skill="operator", person_min=15, downtime_min=15,
  leak_check="", cold_tube=0, stops="instrument (lock)", parts="lens tissue", parts_usd_low=0.5, parts_usd_high=1,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge=NA, L3_cost=NA,
  L4_robot_assisted="possible with the pad tool", L4_cost="in A05", L5_automated="no", L5_cost=NA,
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="")

T(id="MA-35", group="shared load lock", task="Check the lock gauge's zero and atmosphere point",
  component="full-range gauge on the lower cross", bom_refs="new", interval="yearly", interval_n=1, interval_unit="years",
  interval_basis="tools/maintenance.csv MT-09 (agent estimate)", skill="technician", person_min=30, downtime_min=30,
  leak_check="", cold_tube=0, stops="instrument (lock)", parts="none", parts_usd_low=0, parts_usd_high=0,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge=NA, L3_cost=NA, L4_robot_assisted="no", L4_cost=NA,
  L5_automated="yes: the supervisor reads the gauge at every argon fill to 1 atm and at base pressure and flags drift",
  L5_cost="$0 (software)", rec_items="B09", rec_person_min=0, rec_downtime_min=0, rec_batch=0,
  auto_items="B09", auto_person_min=0, auto_downtime_min=0, auto_batch=0, carries_over="MT-09", notes="")

T(id="MA-36", group="shared load lock", task="Rebuild the lock's pneumatic valves (soft-start roughing, vent, bypass)",
  component="three angle valves", bom_refs="new", interval="every 3 years", interval_n=3, interval_unit="years",
  interval_basis="estimate: about 29,000 cycles a year each; rated life not read", skill="technician", person_min=90,
  downtime_min=90, leak_check="lock", cold_tube=0, stops="instrument (lock)", parts="seal kits", parts_usd_low=200,
  parts_usd_high=600, L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge="spare valves on the shelf",
  L3_cost="$600 to $1,800", L4_robot_assisted="no", L4_cost=NA,
  L5_automated="partly: valve open and close times logged each cycle", L5_cost="$0", rec_items="B09", rec_batch=1,
  auto_items="B09", auto_batch=1, carries_over="", notes="")

T(id="MA-37", group="shared load lock", task="Inspect and wipe the inner gate's seal and bore",
  component="4 in. pneumatic gate valve between the tube and the lock (the sooted sled passes it twice a run)", bom_refs="GC08",
  interval="yearly", interval_n=1, interval_unit="years", interval_basis="tools/maintenance.csv MT-10 (agent estimate)",
  skill="technician", person_min=60, downtime_min=60, leak_check="tube", cold_tube=0, stops="growth",
  parts="wipes", parts_usd_low=1, parts_usd_high=2, L1_design_away="no", L1_cost=NA,
  L2_rarer="partly: a cleaner sled (MA-11)", L2_cost="$0", L3_cartridge=NA, L3_cost=NA, L4_robot_assisted=NO_ROBOT_ENCL, L4_cost=NA,
  L5_automated="partly: the lock camera watches the gate plate; the leak check trends its seal", L5_cost="$0",
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="MT-10", notes="")

T(id="MA-38", group="shared load lock", task="Replace the inner gate's seal kit", component="GC08 gate seal",
  bom_refs="GC08", interval="every 100,000 cycles (about 50,000 runs)", interval_n=100000, interval_unit="cycles",
  interval_basis="estimate (Lesker's rated life not read; tools/maintenance.csv MT-10 note)", skill="technician",
  person_min=120, downtime_min=120, leak_check="tube", cold_tube=0, stops="growth", parts="seal kit",
  parts_usd_low=150, parts_usd_high=500, L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA,
  L3_cartridge="a spare valve, exchanged and rebuilt off line", L3_cost="$2,015", L4_robot_assisted="no", L4_cost=NA,
  L5_automated="no", L5_cost=NA, rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="")

T(id="MA-39", group="shared load lock", task="Inspect the sputter gate from the lock side",
  component="4 in. bellows gate valve between the lock and the sputter chamber", bom_refs="SB33",
  interval="yearly", interval_n=1, interval_unit="years", interval_basis="estimate (MT-10's interval)", skill="technician",
  person_min=15, downtime_min=15, leak_check="lock", cold_tube=0, stops="instrument (lock)", parts="wipes",
  parts_usd_low=1, parts_usd_high=2, L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge=NA,
  L3_cost=NA, L4_robot_assisted="no", L4_cost=NA, L5_automated="partly: the bypass pump-down and the gate's rate-of-rise before it opens (load_lock_options.md) trend its seal", L5_cost="$0",
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="")

T(id="MA-40", group="shared load lock", task="Replace the sputter gate's seal and bellows", component="SB33",
  bom_refs="SB33", interval="every 100,000 cycles", interval_n=100000, interval_unit="cycles",
  interval_basis="estimate (design/substrate/sputter-module/dfx-review.md: about 29,000 cycles a year; rated life not checked)",
  skill="technician (vendor service)", person_min=120, downtime_min=120, leak_check="lock", cold_tube=0,
  stops="instrument (lock and sputter)", parts="maker's service", parts_usd_low=500, parts_usd_high=1500,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge="a spare valve", L3_cost="$2,985",
  L4_robot_assisted="no", L4_cost=NA, L5_automated="no", L5_cost=NA, rec_items="", rec_batch=1, auto_items="",
  auto_batch=1, carries_over="", notes="The sputter side vents too: do it with a target change")

T(id="MA-41", group="shared load lock", task="Service the lock pump (tip seals or diaphragms)",
  component="small oil-free lock pump (Rob's proposal, in place of G40)", bom_refs="new (G40 as the proxy), MC11",
  interval="every 10,000 pump hours", interval_n=10000, interval_unit="pump_h",
  interval_basis="tools/maintenance.csv MT-05 planning figure (Agilent IDP brochure: about every 2 to 3 years); this pump also cycles from atmosphere about 29,000 times a year",
  skill="technician", person_min=120, downtime_min=240, leak_check="lock", cold_tube=0, stops="instrument (lock)",
  parts="tip seal kit (MC11)", parts_usd_low=300, parts_usd_high=450, L1_design_away="no", L1_cost=NA,
  L2_rarer="no", L2_cost=NA,
  L3_cartridge="yes: a spare pump on quick KF40 hose ends, swapped in 20 min and serviced off line; it also covers a pump failure (operations model F11: 146 h a year with no spare)",
  L3_cost="$3,600 to $3,700 (B10, G40's price as the proxy)", L4_robot_assisted="no", L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="", rec_batch=1, auto_items="B10", auto_person_min=140, auto_downtime_min=20, auto_batch=0, carries_over="MT-05",
  notes="A single pump for the lock stops both modules when it is down")

T(id="MA-42", group="shared load lock", task="Function-test the shared lock's gate and lid interlocks",
  component="inner gate only with the sputter gate shut and the lock full of argon; sputter gate only with the inner gate shut and the lock pumped after a purge; lid only with both gates shut",
  bom_refs="SB54, SF1", interval="every 6 months", interval_n=6, interval_unit="months",
  interval_basis="estimate, with the safety controller checkout (MT-27; Banner manual section 14.1)", skill="technician",
  person_min=60, downtime_min=60, leak_check="", cold_tube=0, stops="instrument", parts="none", parts_usd_low=0, parts_usd_high=0,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge=NA, L3_cost=NA, L4_robot_assisted="no", L4_cost=NA,
  L5_automated=PERSON_ONLY, L5_cost=NA, rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="",
  notes="New with the shared lock (load_lock_options.md's interlock)")

# =============================================================== sputter module
T(id="MA-43", group="sputter module", task="Change the iron target",
  component="3 in. TORUS gun, 0.090 in. iron target", bom_refs="SP01, SP03, SB09",
  interval="about every 1,800 runs at 4 nm (45 days at 40 runs a day); twice as often at 8 nm",
  interval_n=1800, interval_unit="runs", interval_basis="design/substrate/sputter-module/README.md section 2 and dfx-review.md section 4 (20 % of the target used, estimate)",
  skill="technician", person_min=120, downtime_min=375, leak_check="", cold_tube=0, stops="sputtering",
  parts="target ($135), 6 in. CF gasket", parts_usd_low=143, parts_usd_high=150,
  L1_design_away="no: targets erode", L1_cost=NA,
  L2_rarer="partly: the 0.100 in. target the gun takes (+11 %); thinner films where the science allows",
  L2_cost="$0",
  L3_cartridge="yes: a second gun pre-loaded with a new target and a clean chimney, swapped as a unit; the bench work leaves the downtime",
  L3_cost="$3,800 to $4,300 (a second TMK3 and chimney)", L4_robot_assisted=NO_ROBOT_SPUT, L4_cost=NA,
  L5_automated="no", L5_cost=NA, rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="",
  notes="Downtime: vent 15, work 120, pump to base about 180, burn-in 30, tooling check on a blanket coupon 30 (estimate). Lockout for the 1 kV supply (RISK-208) and non-magnetic tools (RISK-214). With the shared lock, sputter downtime stops in-vacuum iron: the tube can run only on air-exposed stock coupons")

T(id="MA-44", group="sputter module", task="Clean the chimney and the shutter disk",
  component="chimney shield and 50 mm shutter disk", bom_refs="SP09", interval="at each target change", interval_n=1,
  interval_unit="with:MA-43", interval_basis="design/substrate/sputter-module/dfx-review.md section 4 (iron builds up and can flake onto the coupon)",
  skill="technician", person_min=20, downtime_min=20, leak_check="", cold_tube=0, stops="sputtering",
  parts="bead blast in house", parts_usd_low=0, parts_usd_high=10, L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA,
  L3_cartridge="yes: a spare chimney and disk swapped, the used set cleaned off line", L3_cost="$300 to $600 (SP09's price)",
  L4_robot_assisted=NO_ROBOT_SPUT, L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="")

T(id="MA-45", group="sputter module", task="Swap the border mask", component="0.1 mm mask under the aperture plate",
  bom_refs="SP10, SB08", interval="at each target change (about 7 um of iron per 1,800 runs at 4 nm)", interval_n=1,
  interval_unit="with:MA-43", interval_basis="design/substrate/sputter-module/dfx-review.md section 4",
  skill="technician", person_min=60, downtime_min=60, leak_check="", cold_tube=0, stops="sputtering",
  parts="one mask (a 24th of SP10's set) and a 10 in. CF gasket", parts_usd_low=34, parts_usd_high=64,
  L1_design_away="possible: carry the mask on the sputter sled, so the robot swaps it through the lock's lid with no vent",
  L1_cost="$0 to $500 at design time (B17)", L2_rarer="no", L2_cost=NA, L3_cartridge="with L1", L3_cost="in B17",
  L4_robot_assisted="yes with L1", L4_cost="in B17", L5_automated="yes with L1 and a mask rack", L5_cost="$200 to $500 more",
  rec_items="B17", rec_person_min=10, rec_downtime_min=0, rec_batch=1, auto_items="B17", auto_person_min=0,
  auto_downtime_min=0, auto_batch=1, carries_over="",
  notes="As drawn the path is through the -x 10 in. multiport, not checked; the mask must still hold 0.3 mm over the coupon (RISK-212) on the sled")

T(id="MA-46", group="sputter module", task="Clean the aperture plate", component="1 mm aperture plate", bom_refs="SP15",
  interval="every other target change", interval_n=3600, interval_unit="runs", interval_basis="estimate",
  skill="technician", person_min=20, downtime_min=20, leak_check="", cold_tube=0, stops="sputtering",
  parts="none", parts_usd_low=0, parts_usd_high=0, L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA,
  L3_cartridge="a spare plate", L3_cost="$500 to $1,500 (SP15)", L4_robot_assisted=NO_ROBOT_SPUT, L4_cost=NA,
  L5_automated="no", L5_cost=NA, rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="")

T(id="MA-47", group="sputter module", task="Change the crystal monitor's crystal", component="front-load QCM sensor",
  bom_refs="SB30, SB31", interval="at the monitor's end-of-life signal: about one target's iron (estimate)", interval_n=1,
  interval_unit="with:MA-43", interval_basis="design/substrate/sputter-module/dfx-review.md section 4; life per crystal is an estimate",
  skill="technician", person_min=10, downtime_min=10, leak_check="", cold_tube=0, stops="sputtering",
  parts="crystal ($5.50)", parts_usd_low=5.5, parts_usd_high=5.5,
  L1_design_away="possible: let the ellipsometer, which reads every film, set the dose and keep the crystal as a rate check", L1_cost="$0",
  L2_rarer="no", L2_cost=NA, L3_cartridge="a multi-crystal sensor that rotates to a fresh crystal", L3_cost="$3,000 to $6,000 (A06)",
  L4_robot_assisted=NO_ROBOT_SPUT, L4_cost=NA, L5_automated="yes with the multi-crystal sensor", L5_cost="in A06",
  rec_items="", rec_batch=1, auto_items="A06", auto_interval_factor=6, auto_batch=1, carries_over="", notes="")

T(id="MA-48", group="sputter module", task="Clean or replace the ellipsometer windows; check the snouts; re-read the standards",
  component="low-strain windows and head adapters, snouts, FS-8 heads at 70 deg", bom_refs="SP13, SP14, MTR1, MTR14",
  interval="when the FS-8's reading of bare alumina drifts: yearly as a planning figure", interval_n=1, interval_unit="years",
  interval_basis="estimate; trigger from design/substrate/sputter-module/dfx-review.md section 4", skill="technician",
  person_min=90, downtime_min=150, leak_check="", cold_tube=0, stops="sputtering",
  parts="two 2.75 in. CF gaskets; a window set every few years ($1,000 to $3,000)", parts_usd_low=7, parts_usd_high=10,
  L1_design_away="done in the design: the snouts keep the windows out of the target's sight (checked)", L1_cost="$0",
  L2_rarer="yes: shutters over the snouts, shut except during a reading (SP14 allows shields or shutters)", L2_cost="in SP14 ($500 to $1,500)",
  L3_cartridge="no: the heads need re-alignment", L3_cost=NA, L4_robot_assisted=NO_ROBOT_SPUT, L4_cost=NA,
  L5_automated="the trigger is automatic: every coupon's bare alumina is read before the iron", L5_cost="$0",
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="")

T(id="MA-49", group="sputter module", task="Replace a clouded sputter viewport", component="2.75 in. Kodial viewports",
  bom_refs="SB14, SB10", interval="every 2 years", interval_n=2, interval_unit="years", interval_basis="estimate (the chimney keeps the target out of their sight)",
  skill="technician", person_min=30, downtime_min=30, leak_check="", cold_tube=0, stops="sputtering",
  parts="one viewport and a gasket", parts_usd_low=158, parts_usd_high=158, L1_design_away="no", L1_cost=NA,
  L2_rarer="no", L2_cost=NA, L3_cartridge=NA, L3_cost=NA, L4_robot_assisted=NO_ROBOT_SPUT, L4_cost=NA, L5_automated="no",
  L5_cost=NA, rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="")

T(id="MA-50", group="sputter module", task="Inspect the sputter sled, its PEEK pads and rails; replace the pads",
  component="6061 sputter sled on rails", bom_refs="SB49", interval="yearly (inspect at each target change)", interval_n=1,
  interval_unit="years", interval_basis="estimate; design/substrate/sputter-module/dfx-review.md sections 1 and 4 (about 29,000 passes a year)",
  skill="technician", person_min=60, downtime_min=60, leak_check="lock", cold_tube=0, stops="instrument (lock and sputter)",
  parts="PEEK pads", parts_usd_low=20, parts_usd_high=80, L1_design_away="partly: hard-anodized rails or pressed-in 304 strips in the lock", L1_cost="$100 to $300 at design time",
  L2_rarer="yes, by L1", L2_cost="in L1", L3_cartridge="a spare sled", L3_cost="$500 to $1,000", L4_robot_assisted="no", L4_cost=NA,
  L5_automated="partly: the sputter arm's motor current trended for drag", L5_cost="$0", rec_items="", rec_batch=1,
  auto_items="", auto_batch=1, carries_over="", notes="")

T(id="MA-51", group="sputter module", task="Inspect the transfer arms and the shutter drive; replace the shutter drive's bellows",
  component="tube arm (36 in.), sputter arm (about 24 in.), pneumatic shutter feedthrough", bom_refs="GC12, GC13, SB32, SP17",
  interval="yearly inspection", interval_n=1, interval_unit="years", interval_basis="estimate (makers' intervals not read)",
  skill="technician", person_min=90, downtime_min=90, leak_check="", cold_tube=0, stops="instrument",
  parts="shutter drive every about 3 years ($1,500 to $3,000), shown as a yearly share", parts_usd_low=500, parts_usd_high=1000,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge="spare shutter drive", L3_cost="$1,500 to $3,000",
  L4_robot_assisted="no", L4_cost=NA, L5_automated="partly: stall and position-error counts from the drives", L5_cost="$0",
  rec_items="B09", rec_batch=1, auto_items="B09", auto_batch=1, carries_over="", notes="")

T(id="MA-52", group="sputter module", task="Check the gun's cooling water and test its flow switch",
  component="building chilled water to the gun and the crystal monitor; flow switch", bom_refs="SP06",
  interval="every 6 months", interval_n=6, interval_unit="months", interval_basis="estimate (MT-30's interval, moved from the growth cell, which has no cooling water in option C)",
  skill="technician", person_min=20, downtime_min=20, leak_check="", cold_tube=0, stops="sputtering",
  parts="strainer screen", parts_usd_low=0, parts_usd_high=20, L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA,
  L3_cartridge=NA, L3_cost=NA, L4_robot_assisted="no", L4_cost=NA, L5_automated=PERSON_ONLY, L5_cost=NA,
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="MT-30 (moved)", notes="")

T(id="MA-53", group="sputter module", task="Function-test the sputter interlock chain",
  component="process pressure, gun water flow, connector cover, gun in its lowered stop", bom_refs="SB54",
  interval="every 6 months", interval_n=6, interval_unit="months", interval_basis="estimate (as MT-27)", skill="technician",
  person_min=60, downtime_min=60, leak_check="", cold_tube=0, stops="sputtering", parts="none", parts_usd_low=0,
  parts_usd_high=0, L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge=NA, L3_cost=NA,
  L4_robot_assisted="no", L4_cost=NA, L5_automated=PERSON_ONLY, L5_cost=NA, rec_items="", rec_batch=1,
  auto_items="", auto_batch=1, carries_over="", notes="1 kV supply (RISK-208): EHS review before power-up")

T(id="MA-54", group="sputter module", task="Service the HiCube's diaphragm backing pump",
  component="MVP 030-3 in the HiCube 300 Neo (Rob's proposal)", bom_refs="new (replaces SB34 to SB39)",
  interval="every 15,000 pump hours", interval_n=15000, interval_unit="pump_h", interval_basis="estimate (Pfeiffer's interval not read)",
  skill="technician", person_min=60, downtime_min=60, leak_check="", cold_tube=0, stops="sputtering",
  parts="diaphragm and valve kit", parts_usd_low=200, parts_usd_high=500, L1_design_away="no", L1_cost=NA,
  L2_rarer="no", L2_cost=NA, L3_cartridge=NA, L3_cost=NA, L4_robot_assisted="no", L4_cost=NA, L5_automated="no", L5_cost=NA,
  rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="Do it with a target change")

T(id="MA-55", group="sputter module", task="Replace the turbo's operating fluid reservoir",
  component="HiPace 300", bom_refs="new", interval="every 4 years", interval_n=4, interval_unit="years",
  interval_basis="estimate (Pfeiffer's interval not read)", skill="technician", person_min=60, downtime_min=60,
  leak_check="", cold_tube=0, stops="sputtering", parts="reservoir", parts_usd_low=200, parts_usd_high=500,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge=NA, L3_cost=NA, L4_robot_assisted="no", L4_cost=NA,
  L5_automated="no", L5_cost=NA, rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="")

T(id="MA-56", group="sputter module", task="Turbo bearing service at the maker (a loaner fitted meanwhile)",
  component="HiPace 300", bom_refs="new", interval="every 40,000 pump hours", interval_n=40000, interval_unit="pump_h",
  interval_basis="estimate (not read)", skill="technician (vendor service)", person_min=120, downtime_min=240, leak_check="",
  cold_tube=0, stops="sputtering", parts="maker's service", parts_usd_low=2000, parts_usd_high=5000, L1_design_away="no",
  L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge="a loaner from the maker", L3_cost="quote", L4_robot_assisted="no",
  L4_cost=NA, L5_automated="no", L5_cost=NA, rec_items="", rec_batch=1, auto_items="", auto_batch=1, carries_over="", notes="")

T(id="MA-57", group="sputter module", task="Clean the cold-cathode gauges; check the capacitance manometer's zero",
  component="PKR 361 pair, 0.1 Torr manometer", bom_refs="SB40, SP05", interval="every 2 years (gauges); manometer zero yearly",
  interval_n=2, interval_unit="years", interval_basis="estimate (iron and argon plasma foul cold-cathode cells)",
  skill="technician", person_min=45, downtime_min=45, leak_check="", cold_tube=0, stops="sputtering",
  parts="cathode kit", parts_usd_low=300, parts_usd_high=600, L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA,
  L3_cartridge=NA, L3_cost=NA, L4_robot_assisted="no", L4_cost=NA,
  L5_automated="partly: the manometer's zero is read at base pressure automatically", L5_cost="$0", rec_items="", rec_batch=1,
  auto_items="", auto_batch=1, carries_over="", notes="")

# =============================================================== robot and gripper (carried over from ping E's list)
ROBOT = [
    ("MA-58", "UR12e monthly: bolt torques, pendant E-stop, backdrive, safety inputs", "UR12e", "R1", 1, "months", "MT-41", "operator", 45, 45),
    ("MA-59", "UR12e every 6 months: lids, cable, joint screws, freedrive", "UR12e", "R1", 6, "months", "MT-42", "technician", 90, 90),
    ("MA-60", "UR12e control box yearly: grounding, mains", "UR12e control box", "R1", 1, "years", "MT-43", "technician", 30, 30),
    ("MA-61", "Clean the Hand-E gripper, pads and coupling", "Robotiq Hand-E", "R2", 1, "weeks", "MT-44", "operator", 15, 15),
    ("MA-62", "Inspect the Hand-E fingers and fingertips", "Robotiq Hand-E", "R2", 1, "months", "MT-45", "operator", 15, 15),
    ("MA-63", "MiR250 weekly: scanners and covers", "MiR250", "R1", 1, "weeks", "MT-47", "operator", 6, 6),
    ("MA-64", "MiR250 monthly: 3D cameras, lights, hardware health, charging pads", "MiR250", "R1", 1, "months", "MT-48", "operator", 30, 30),
    ("MA-65", "MiR250 quarterly: every stop and control button", "MiR250", "R1", 3, "months", "MT-49", "operator", 15, 15),
    ("MA-66", "MiR250 every 6 months: battery connections, wheel diameters", "MiR250", "R1", 6, "months", "MT-50", "technician", 90, 90),
    ("MA-67", "MiR250 yearly wheel replacement and IMU calibration", "MiR250", "R1, MC29", 1, "years", "MT-51", "technician", 120, 120),
    ("MA-68", "MiR charger: clean connectors, check vents", "MiR Charge 48V", "R11", 1, "months", "MT-52", "operator", 6, 6),
    ("MA-69", "Wipe the robot's and stations' camera lenses", "wrist, overview and station cameras", "R4, R15, R16", 1, "months", "MT-18", "operator", 30, 30),
]
for rid, task, comp, bom, n, unit, mt, skill, pmin, dmin in ROBOT:
    parts = (800, 2000) if mt == "MT-51" else (0, 0)
    short = dmin <= 20
    T(id=rid, group="robot and gripper", task=task, component=comp, bom_refs=bom,
      interval={"weeks": "weekly", "months": "monthly" if n == 1 else f"every {n} months", "years": "yearly"}[unit],
      interval_n=n, interval_unit=unit,
      interval_basis=f"tools/maintenance.csv {mt} (maker's list); downtime from operations/data/maintenance_ops.csv",
      skill=skill, person_min=pmin, downtime_min=dmin, leak_check="", cold_tube=0, stops="instrument (robot)",
      parts="wheel set (MC29)" if mt == "MT-51" else "wipes", parts_usd_low=parts[0], parts_usd_high=parts[1],
      L1_design_away="no", L1_cost=NA,
      L2_rarer=("yes: a brush and vacuum pad the robot wipes its fingers on after each forest (B11)" if mt == "MT-44" else "no"),
      L2_cost=("$200 to $600 (B11)" if mt == "MT-44" else NA),
      L3_cartridge=("quick-change fingertip pads" if mt in ("MT-44", "MT-45") else NA), L3_cost=("$50 to $200" if mt in ("MT-44", "MT-45") else NA),
      L4_robot_assisted="no: a robot does not inspect itself reliably", L4_cost=NA,
      L5_automated="partly: UR's and MiR's own health logs are read by the supervisor; the maker's checks stay with a person",
      L5_cost="$0",
      rec_items=("B11;B09" if mt == "MT-44" else "B09"), rec_interval_factor=(4 if mt == "MT-44" else 1),
      rec_downtime_min=(0 if short else None), rec_batch=(0 if short else 1),
      auto_items=("B11;B09" if mt == "MT-44" else "B09"), auto_interval_factor=(4 if mt == "MT-44" else 1),
      auto_downtime_min=(0 if short else None), auto_batch=(0 if short else 1), carries_over=mt,
      notes=("Rec: a task of 20 min or less fits the robot's idle time during a growth run (about 20 min a run), scheduled by the supervisor" if short else "Rec: done in a maintenance window"))

# =============================================================== balance
T(id="MA-70", group="balance", task="Routine test of the balance with an external check weight",
  component="Mettler Toledo XPR106DUH (internal adjustment is automatic)", bom_refs="C72", interval="weekly",
  interval_n=1, interval_unit="weeks", interval_basis="estimate (risk-based test interval not read)", skill="operator",
  person_min=15, downtime_min=0, leak_check="", cold_tube=0, stops="none (weighing queues)", parts="none",
  parts_usd_low=0, parts_usd_high=0, L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge=NA, L3_cost=NA,
  L4_robot_assisted="yes: the robot places a check weight held in a carrier-format holder", L4_cost="$200 to $600 (B12)",
  L5_automated="yes: as L4 on a schedule, logged with each day's weighings", L5_cost="in B12",
  rec_items="B12", rec_person_min=0, rec_downtime_min=0, rec_batch=0, auto_items="B12", auto_person_min=0,
  auto_downtime_min=0, auto_batch=0, carries_over="", notes="")

T(id="MA-71", group="balance", task="Clean the balance pan, draft shield and ionizer tips of CNT debris",
  component="XPR106DUH, ionizer, carrier nest", bom_refs="C72, C76, C78", interval="weekly", interval_n=1,
  interval_unit="weeks", interval_basis="estimate", skill="operator", person_min=10, downtime_min=0, leak_check="",
  cold_tube=0, stops="none (weighing queues)", parts="wipes", parts_usd_low=0.5, parts_usd_high=1,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge="a spare carrier nest swapped and cleaned off line",
  L3_cost="$150 to $400 (C78)", L4_robot_assisted="no: a microbalance's draft shield is a person's job", L4_cost=NA,
  L5_automated="no", L5_cost=NA, rec_items="", rec_batch=0, auto_items="", auto_batch=0, carries_over="", notes="")

T(id="MA-72", group="balance", task="Balance service calibration by the maker", component="XPR106DUH", bom_refs="C72",
  interval="yearly", interval_n=1, interval_unit="years", interval_basis="estimate", skill="operator", person_min=60,
  downtime_min=0, leak_check="", cold_tube=0, stops="none (weighing queues)", parts="service", parts_usd_low=300,
  parts_usd_high=600, L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge=NA, L3_cost=NA,
  L4_robot_assisted="no", L4_cost=NA, L5_automated="no", L5_cost=NA, rec_items="", rec_batch=0, auto_items="",
  auto_batch=0, carries_over="", notes="")

# =============================================================== safety sensors and checks (carried over)
SAFETY = [
    ("MA-73", "Bump-test the combustible gas detectors", "GD-6 detectors", "SF13, MC24, MC25", 1, "months", "MT-20", "trained operator (gas)", 60, 60, (0, 0)),
    ("MA-74", "Bump-test the room O2 monitor", "OX-6 monitor", "SF16, MC28", 1, "months", "MT-23", "trained operator (gas)", 15, 15, (0, 0)),
    ("MA-75", "Calibrate the combustible gas detectors", "GD-6 detectors", "SF13, K08", 1, "years", "MT-21", "technician", 90, 90, (0, 0)),
    ("MA-76", "Replace the combustible gas sensors at end of life", "GD-6 sensors", "SF13", 5, "years", "MT-22", "technician", 90, 90, (500, 1640)),
    ("MA-77", "Replace the room O2 sensor", "OX-6 sensor", "SF16", 2, "years", "MT-24", "technician", 45, 45, (0, 0)),
    ("MA-78", "Test the safety UPS on battery", "DC UPS", "SF31, SF12", 1, "years", "MT-25", "technician", 60, 60, (0, 0)),
    ("MA-79", "Replace the UPS batteries", "DC UPS", "SF31", 4, "years", "MT-26", "technician", 30, 30, (0, 0)),
    ("MA-80", "Re-commission the safety controller (every input and output)", "Banner XS/SC26", "SF1, SF4, SF5, SF20", 6, "months", "MT-27", "technician", 90, 90, (0, 0)),
    ("MA-81", "Trip-test the exhaust flow switches", "differential pressure switches", "SF19", 6, "months", "MT-28", "technician", 60, 60, (0, 0)),
    ("MA-82", "Trip-test the over-temperature limits", "limit controllers", "G83, SF8", 6, "months", "MT-29", "technician", 45, 45, (0, 0)),
    ("MA-83", "E-stops and door switches by hand", "E-stops, door switches", "SF4, SF5, SF20", 1, "months", "MT-33", "technician", 30, 30, (0, 0)),
    ("MA-84", "Time the flammable gas valves' closing", "V3, V6, V8", "G32, SF24", 1, "years", "MT-34", "trained operator (gas)", 120, 120, (0, 0)),
    ("MA-85", "Inspect the exhausted gas cabinet", "gas cabinet", "SF22", 1, "years", "MT-35", "operator", 30, 0, (0, 0)),
    ("MA-86", "Face velocity of the gas cabinet and the nanomaterial enclosure (EHS)", "cabinet, enclosure", "SF22, SF28", 1, "years", "MT-36", "technician", 30, 0, (0, 0)),
    ("MA-87", "Look over the control and safety enclosures, locked out", "enclosures", "E818", 1, "years", "MT-58", "technician", 60, 60, (0, 0)),
]
for rid, task, comp, bom, n, unit, mt, skill, pmin, dmin, parts in SAFETY:
    T(id=rid, group="safety sensors and checks", task=task, component=comp, bom_refs=bom,
      interval={"months": "monthly" if n == 1 else f"every {n} months", "years": "yearly" if n == 1 else f"every {n} years"}[unit],
      interval_n=n, interval_unit=unit,
      interval_basis=f"tools/maintenance.csv {mt}; downtime from operations/data/maintenance_ops.csv",
      skill=skill, person_min=pmin, downtime_min=dmin, leak_check="", cold_tube=0,
      stops=("instrument (safety chain)" if dmin else "none"), parts="sensor" if parts[1] else "test gas in the yearly supplies",
      parts_usd_low=parts[0], parts_usd_high=parts[1], L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA,
      L3_cartridge=NA, L3_cost=NA, L4_robot_assisted="no", L4_cost=NA,
      L5_automated=("possible: remote bump stations (a test-gas line and valve at each detector head), if EHS accepts them" if mt in ("MT-20", "MT-23") else PERSON_ONLY),
      L5_cost=("$1,500 to $4,500 (A02)" if mt in ("MT-20", "MT-23") else NA),
      rec_items="", rec_batch=(1 if dmin else 0),
      auto_items=("A02" if mt in ("MT-20", "MT-23") else ""), auto_person_min=(5 if mt in ("MT-20", "MT-23") else None),
      auto_downtime_min=(5 if mt in ("MT-20", "MT-23") else None), auto_batch=(0 if mt in ("MT-20", "MT-23") else (1 if dmin else 0)),
      carries_over=mt, notes=("Rec: the monthly safety checks done in one session in a maintenance window" if dmin else ""))

T(id="MA-88", group="safety sensors and checks", task="Replace the nanomaterial enclosure's ULPA filter",
  component="ventilated nanomaterial enclosure", bom_refs="SF28", interval="on the airflow monitor's alarm: every 3 years as a planning figure",
  interval_n=3, interval_unit="years", interval_basis="estimate", skill="technician", person_min=90, downtime_min=0,
  leak_check="", cold_tube=0, stops="none (forest handling pauses)", parts="ULPA filter", parts_usd_low=500, parts_usd_high=1500,
  L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA, L3_cartridge=NA, L3_cost=NA, L4_robot_assisted="no", L4_cost=NA,
  L5_automated=PERSON_ONLY, L5_cost=NA, rec_items="", rec_batch=0, auto_items="", auto_batch=0, carries_over="",
  notes="Bag-out of a CNT-loaded filter: EHS procedure")

# =============================================================== automated tests already in the design
T(id="MA-89", group="automated checks", task="24 h interlock self-test (REQ-920)", component="supervisor and safety chain",
  bom_refs="SF1", interval="daily", interval_n=1, interval_unit="days", interval_basis="REQ-920; 10 min from operations/data/params.yaml",
  skill="none (supervisor)", person_min=0, downtime_min=10, leak_check="", cold_tube=0, stops="instrument",
  parts="none", parts_usd_low=0, parts_usd_high=0, L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA,
  L3_cartridge=NA, L3_cost=NA, L4_robot_assisted=NA, L4_cost=NA, L5_automated="already automated", L5_cost="$0",
  rec_items="", rec_batch=0, auto_items="", auto_batch=0, carries_over="operations model", notes="Reported with the automated items")

T(id="MA-90", group="automated checks", task="Pressure-decay test of the flammable lines before each unattended stretch (REQ-907)",
  component="gas lines", bom_refs="G32", interval="before each unattended stretch: about 240 a year", interval_n=240,
  interval_unit="per_year", interval_basis="REQ-907; 15 min from operations/data/params.yaml; 196 nights and 44 weekends in operations/README.md's hotel table",
  skill="none (supervisor)", person_min=0, downtime_min=15, leak_check="", cold_tube=0, stops="instrument",
  parts="none", parts_usd_low=0, parts_usd_high=0, L1_design_away="no", L1_cost=NA, L2_rarer="no", L2_cost=NA,
  L3_cartridge=NA, L3_cost=NA, L4_robot_assisted=NA, L4_cost=NA, L5_automated="already automated", L5_cost="$0",
  rec_items="", rec_batch=0, auto_items="", auto_batch=0, carries_over="operations model", notes="Reported with the automated items")

# =============================================================== unplanned, maintenance-like
T(id="MA-91", group="unplanned", task="Broken tube: safe stop, cleanup of quartz and nanotube debris, swap, leak check",
  component="quartz tube", bom_refs="GC03", interval="once per 5,000 runs (range 2,000 to 20,000)", interval_n=5000,
  interval_unit="runs", interval_basis="estimate: thermal shock at 1,000 to 1,700 sccm (RISK-376), the sled on the floor, and handling at swaps",
  skill="technician", person_min=180, downtime_min=180, leak_check="tube", cold_tube=1, stops="growth",
  parts="the tube ($1,000 to $3,000), O-rings, HEPA filter share, CNT waste", parts_usd_low=1050, parts_usd_high=3100,
  L1_design_away="no", L1_cost=NA, L2_rarer="yes: cold gas enters through the preheat zone; flow ramps (software); a sled that cannot chip the floor",
  L2_cost="$0", L3_cartridge="the pre-tested cartridge shortens the swap part", L3_cost="in B01",
  L4_robot_assisted="no: broken glass, loose nanotubes and refractory fiber in a furnace are a trained person's job",
  L4_cost=NA, L5_automated="detection and the safe stop only (F23, PT-1, detectors, bubbler camera); the cleanup stays with a person",
  L5_cost="$0 to $300 (B13)", rec_items="B01;B02;B04;B13", rec_person_min=150, rec_downtime_min=150, rec_batch=0,
  auto_items="B01;B02;B04;B13", auto_person_min=150, auto_downtime_min=150, auto_batch=0, carries_over="",
  notes="Downtime adds the wait for a person (14.5 h mean on the staffed calendar, out/swap_checks.md) in every case")


def main() -> None:
    with (HERE / "tasks.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        for r in ROWS:
            row = {c: r.get(c, "") for c in COLS}
            for c in ("rec_interval_factor", "auto_interval_factor"):
                if row[c] in ("", None):
                    row[c] = 1
            for c in ("rec_leak_check", "auto_leak_check"):
                if row[c] in ("", None):
                    row[c] = "same"
            for c in COLS:
                if row[c] is None:
                    row[c] = ""
            w.writerow(row)
    ids = [r["id"] for r in ROWS]
    assert len(ids) == len(set(ids)), "duplicate ids"
    print(f"tasks.csv: {len(ROWS)} tasks")


if __name__ == "__main__":
    main()
