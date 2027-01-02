# Trace summary

21 science questions, 147 requirements; 0 errors, 2 warnings.

| Question | Status | Requirements | Verified |
|---|---|---|---|
| SQ-01 | proposed | REQ-301, REQ-302, REQ-303, REQ-306, REQ-307, REQ-308, REQ-309, REQ-310, REQ-311, REQ-390, REQ-391, REQ-392, REQ-341, REQ-380, REQ-401, REQ-403, REQ-404, REQ-405, REQ-420, REQ-421, REQ-422, REQ-423, REQ-424, REQ-501, REQ-502, REQ-503, REQ-504, REQ-251 | 1 of 28 |
| SQ-02 | proposed | REQ-301, REQ-302, REQ-303, REQ-304, REQ-305, REQ-306, REQ-308, REQ-309, REQ-310, REQ-311, REQ-390, REQ-391, REQ-392, REQ-341, REQ-401, REQ-402, REQ-403, REQ-404, REQ-421, REQ-424, REQ-701, REQ-710, REQ-251, REQ-201, REQ-202, REQ-203, REQ-205, REQ-206, REQ-207, REQ-208, REQ-209, REQ-261, REQ-262, REQ-204, REQ-376 | 0 of 35 |
| SQ-03 | proposed | REQ-301, REQ-303, REQ-304, REQ-305, REQ-306, REQ-308, REQ-309, REQ-310, REQ-390, REQ-391, REQ-392, REQ-341, REQ-401, REQ-420, REQ-376, REQ-377 | 0 of 16 |
| SQ-04 | proposed | REQ-402, REQ-404, REQ-501, REQ-502, REQ-503, REQ-504, REQ-505, REQ-506, REQ-507, REQ-508, REQ-509, REQ-510, REQ-511, REQ-512, REQ-514, REQ-701, REQ-702, REQ-703, REQ-708, REQ-709, REQ-710, REQ-251, REQ-201, REQ-202, REQ-205, REQ-206 | 0 of 26 |
| SQ-05 | proposed | REQ-501, REQ-502, REQ-503, REQ-515 | 0 of 4 |
| SQ-06 | proposed | REQ-301, REQ-307, REQ-309, REQ-701, REQ-710 | 0 of 5 |
| SQ-07 | proposed | REQ-301, REQ-303, REQ-307, REQ-308, REQ-311, REQ-312, REQ-407, REQ-507, REQ-508, REQ-261, REQ-262, REQ-264, REQ-265, REQ-266, REQ-267, REQ-268, REQ-269, REQ-270 | 0 of 18 |
| SQ-08 | proposed | REQ-303, REQ-305, REQ-306, REQ-401, REQ-406, REQ-420, REQ-421, REQ-423, REQ-708, REQ-710, REQ-251, REQ-201, REQ-205, REQ-206, REQ-207, REQ-208, REQ-209, REQ-210, REQ-261, REQ-262, REQ-263, REQ-264, REQ-265, REQ-266, REQ-267, REQ-268, REQ-269, REQ-270, REQ-204, REQ-376 | 1 of 30 |
| SQ-31 | proposed | REQ-301, REQ-302, REQ-303, REQ-306, REQ-308, REQ-309, REQ-310, REQ-311, REQ-314, REQ-341, REQ-344, REQ-380, REQ-421 | 0 of 13 |
| SQ-32 | proposed | REQ-301, REQ-303, REQ-304, REQ-305, REQ-306, REQ-308, REQ-309, REQ-310, REQ-344, REQ-420, REQ-376, REQ-377 | 0 of 12 |
| SQ-33 | proposed | REQ-301, REQ-307, REQ-309 | 0 of 3 |
| SQ-34 | proposed | REQ-301, REQ-303, REQ-307, REQ-308, REQ-311, REQ-312, REQ-314, REQ-407 | 0 of 8 |
| SQ-35 | proposed | REQ-303, REQ-305, REQ-376, REQ-377 | 0 of 4 |
| SQ-51 | proposed | REQ-501, REQ-502, REQ-503 | 0 of 3 |
| SQ-52 | proposed | REQ-501, REQ-502, REQ-503, REQ-504 | 0 of 4 |
| SQ-53 | proposed | REQ-504, REQ-505, REQ-506, REQ-509, REQ-510, REQ-511, REQ-512, REQ-514, REQ-202 | 0 of 9 |
| SQ-54 | proposed | REQ-507, REQ-508 | 0 of 2 |
| SQ-55 | proposed | REQ-507, REQ-508 | 0 of 2 |
| SQ-71 | proposed | REQ-701, REQ-702, REQ-703, REQ-708, REQ-709, REQ-710 | 0 of 6 |
| SQ-72 | proposed | REQ-701, REQ-710, REQ-201, REQ-203, REQ-205, REQ-206 | 0 of 6 |
| SQ-73 | proposed | REQ-708, REQ-710 | 0 of 2 |

## Agent-proposed numbers waiting for a person

- REQ-101: Command and read every device in the instrument (heaters, mass flow controllers, valves, pressure and temperature sensors, in-situ sensors, the mechanical tester, the robot arm and its mobile base) through a documented interface that the project's own open-source control code calls directly. No command or measurement may be reachable only through a vendor's graphical program.
- REQ-102: Write each run's full record (recipe and operating-envelope version, set points, every sensor trace on one time base, in-situ and mechanical-test data, images, every operator and agent action, software versions and the outcome, including aborted and failed runs) in open, documented file formats, using a community standard format where one exists for that kind of data and a published schema otherwise, each quantity with its unit and, where calibrated, its uncertainty, readable without vendor software within 24 h of the run ending. Public release follows the Data Management and Sharing Plan.
- REQ-103: Replace any one commodity device (for example a mass flow controller, temperature controller, pressure gauge or camera) with an equivalent from another maker by changing only that device's driver and configuration, with no change to the recipe format, the supervisor or the data schema. For a major instrument (nanoindenter, spectrometer, robot), a change of maker needs only a new driver and an extension of the schema, with no change to the supervisor.
- REQ-104: Run campaigns in a closed loop with no person in it, inside an operating envelope a person approved: the agent proposes the next experiment with the hypothesis or expected result it tests, the instrument runs it, the agent interprets the measurements against that expectation and proposes the next one. At least 10 consecutive iterations per campaign; commands that act on a growing forest issued within 10 s of the measurement that prompts them; every decision logged with its inputs and stated reason. Hardware interlocks act regardless of the agent. Assumes substrates are loaded by the robot or from a preloaded magazine; otherwise a campaign is limited to the substrates loaded.
- REQ-105: Accept and run experiments from users outside the PIs' groups, including users outside BYU, through a documented route: a recipe file checked automatically against the operating envelope, then queued. Hold at least 25 % of scheduled instrument time for those users, with the allocation policy, expected usage and downtime stated in the Instrument Management Plan.
- REQ-106: For each device and instrument the control code commands (controllers, sensors, cameras, spectrometers, the mechanical tester, the robot and its base), record the country of manufacture when the maker or vendor states it, and "unknown" otherwise. Where two of them meet the same requirements and differ by less than 10 % in price and 4 weeks in lead time, choose the one made in the United States and record why. Fasteners, stock and consumables are exempt.
- REQ-301: Hold the substrate at any set point from 550 to 950 C in 1 atm of up to 60 % H2 in Ar with C2H4, within 5 C of set point at the substrate after calibration, ramping at 100 C/min or faster.
- REQ-302: Heat the incoming gas in a preheat zone whose temperature is set independently of the substrate, from off (room temperature) to 1000 C, with at least 1 s residence at the BYU flow of 1200 sccm.
- REQ-303: Meter C2H4 and H2 from 20 to 1000 sccm, Ar from 40 to 2000 sccm, He from 20 to 1000 sccm and the water source from 1 to 50 sccm, each to within 1 % of reading class accuracy, each through a documented digital interface the project's code calls directly (REQ-101, PR 15).
- REQ-304: Step the gas composition at the substrate from one recipe to another within 5 s (10 to 90 %) at a total flow of 600 sccm or more.
- REQ-305: Set the water concentration at the substrate from 5 to 2000 ppm and measure it continuously with a hygrometer (frost point -90 to 0 C or better); start no growth until the baseline measured after loading is below 10 ppm.
- REQ-306: Run the growth tube at the room's pressure (about 880 mbar in Provo) with argon flowing, and keep it tight: start no growth until the exhaust baseline shows water below 10 ppm (REQ-305) and, once a trace sensor is fitted, oxygen below 1 ppm; weekly, pass a pressure-decay check of the closed, cold tube at +20 mbar (below the supervisor's 2.5 kPa fault and PS-1's 4.5 kPa), a fall under 1 mbar in 10 min after 10 min to settle (about 4e-3 mbar L/s in 2.4 L). After any task that opens the tube side (a tube, seal or furnace change), pass the tube side's vacuum rate-of-rise instead (REQ-953). After every opening of the shared lock's lid, pump the lock to 4 mbar and backfill it with purified argon to 100 mbar three times (or until its vent-line oxygen reads below 20 ppm) before the bypass to the sputter chamber opens; before the sputter gate opens, isolate the lock at 0.05 mbar or below for 15 to 30 s and pass a rise below 5e-3 mbar L/s (about 7e-4 mbar/s in 7.5 L); fill the lock with purified argon to the room's pressure before the inner gate opens. If the cold-wall cell (DEC-301, still open) is built, its pump-and-backfill and rate-of-rise check stay as written before (760 Torr default, 10 to 800 Torr, below 10 ppm O2 within 3 min, below 4 mTorr/min at 1 Torr).
- REQ-307: Accept silicon coupons 10 x 10 to 20 x 20 mm (0.5 to 0.7 mm thick), stainless steel foil strips 12.5 to 50 um thick and 10 x 40 mm, and fused quartz coupons, all on one robot-handled carrier.
- REQ-308: Give the growing forest an unobstructed side view (a viewport whose axis passes through the forest's side face, clear aperture 20 mm or more) and an unobstructed top approach (a 2.75 in. CF port on the substrate normal with an 8 mm clear path to the forest top) during growth.
- REQ-309: Load and unload the carrier robotically through a port with at least 60 mm clear bore, with 3 mm clearance or more along the whole path, and no manual step between runs.
- REQ-310: Complete a standard growth run (load, purge, heat, anneal, grow 10 min, cool, unload) in 45 min or less with the preheater already hot, so 25 or more runs a day are possible.
- REQ-311: Reproduce BYU's baseline forest: on the same catalyst wafer and recipe, forest height within 25 % of a forest grown the same week in BYU's existing hot-wall tube furnace. If Rob asks for a check of crystal quality too, the Raman G/D ratio is within 20 %, read by hand on a Raman instrument elsewhere on campus (the base instrument has none, DEC-424).
- REQ-314: Sample the gas between the preheater and the substrate, or at the cell exhaust, at least once per recipe step, and report methane, ethane, acetylene, propene, propyne, 1-butene, n-butane, 1,3-butadiene, vinylacetylene and benzene from 10 ppm, plus H2O, and CO and CO2 whenever O2 or water is dosed. During infiltration, also report naphthalene and heavier PAH where the method reaches them, with the preheater on and off (SQ-34).
- REQ-390: The side view (camera and backlight) crosses the growth tube's wall only through flat, polished fused-quartz windows whose thickness, apart from a uniform wedge of 10 arcmin or less, varies by 2 um or less over the camera field (16 x 12 mm), with faces parallel to the tube's axis within 0.5 degree, so the wall adds no more than 2 um per mm of height to the scale error and 1 um to the front-to-back error of a forest's height.
- REQ-391: The window section holds one atmosphere outside-in (the load lock pumped to 10 Torr with the inner gate open) at the growth temperature with the slots' cold spots, at or below fused quartz's design tension of 6.8 MPa (1,000 psi) at every corner and joint, from heat-up through cool-down.
- REQ-392: When the side view uses a backlight narrower than the lens's acceptance, the backlight's axis is aimed parallel to the coupon's top, through the far window at the growth temperature, within 0.5 mrad (0.03 degree) in the vertical plane, so the aim adds less than 5 um to the front-to-back error of a forest's height.
- REQ-341: Keep the side view's optical path through any hot window at 80 % or more of its clean backlight transmission between cleanings, and restore it to 95 % or more with an automated cleaning step (for a hot-wall tube, an air burn-out with no sample inside) that needs no manual step.
- REQ-342: Present the carrier to the robot on a fixed seat outside the growth enclosure's face, at the robot's hand-off pose (carrier bottom 1059 mm above the floor, center 75 mm out of the face), with no part of the transfer mechanism touching the carrier or within 2 mm of it while the robot places or picks.
- REQ-343: Cool the carrier from growth temperature to REQ-705's 60 C pick limit in 20 min or less, out of the hot zone, so that REQ-310's run time holds.
- REQ-344: Calibrate the substrate's top-surface temperature against the controlling thermocouple on a dummy coupon (center and one corner) from 550 to 950 C, with the offset repeatable within 10 K over three runs, before REQ-301 is claimed.
- REQ-380: Keep the tar that leaves option C's growth zone out of the sled's transfer path: hold the tube's outlet end (from the growth furnace's body to the outlet seal) and the exhaust tee during growth at least 10 K above the heavy tar's dew point for the recipe in use (115 C at the starting recipe; 150 C covers every setting in the window), with the outlet seal at or below 150 C, and collect the tar in a removable trap on the exhaust branch.
- REQ-401: Measure the height of each forest during growth to 2 um or better (1 sigma) at 1 Hz or faster, at substrate temperatures up to 900 C.
- REQ-402: Follow at least 3 substrates at once in the same run (a catalyst or substrate library across the field of view).
- REQ-403: Cover forest heights from 0 to 6 mm on each substrate without moving the camera.
- REQ-404: Measure the mass deposited on a growing forest in situ with noise of 10 ug or less (1 sigma, 10 s average) at 750 C in the growth flow.
- REQ-405: Resolve 0.5 um of height or better over the first 5 um of growth (incubation and onset).
- REQ-406: Record every height frame's edge trace on the recipe log's time base, in open formats, with full frames at least every 10 s and at events, keeping failed runs.
- REQ-407: Measure the mass deposited on a forest in situ during carbon infiltration (substrate 800 to 900 C, REQ-312 gas, 30 to 120 min) over 0 to 60 mg on a 1 cm2 chip, and 0 to 200 mg for forests up to 1 mm tall, with noise of 100 ug or less (1 sigma, 10 s average) and drift of 100 ug or less over 30 min, with the hanging carrier and chip inside the balance's capacity.
- REQ-420: Only if the Raman option is bought (DEC-424): Option C, in situ, if the POC gate passes: read I(D)/I(G) of the forest's newest material (a line 2 mm long, 75 um above the coupon on the forest's side) during growth at 725 to 775 C, to +-10 % (1 sigma) in 60 s or less, with the Raman-weighted laser heating no more than 20 K above the forest around it.
- REQ-421: Only if the Raman option is bought (DEC-424): Option C, at-line: after every growth run, measure I(D)/I(G) at 10 or more heights up one side of the forest at room temperature, to +-5 % per point, within 10 min of unloading and without a person.
- REQ-422: Only if the Raman option is bought (DEC-424): Deliver the in-situ excitation through a single-mode fiber (or one with a core of 25 um or less) from a single-frequency 532 nm laser of 100 mW or more, so the head can form a 60 um line at 190 mm (a 105 um multimode fiber has about 9 times the etendue the line allows).
- REQ-423: Only if the Raman option is bought (DEC-424): Keep option C's backlight-side window flat and the slot it looks through clear for Raman: polished fused silica, 3 mm, the slot 24 x 16 mm, and nothing but the short-pass dichroic (which passes 470 nm) in the backlight's path; bake the flats when the backlight's transmission falls to half (the transient run's trigger).
- REQ-424: Weigh each growth carrier with its two pieces (5.0 g) on a bench balance the robot loads, before and after growth, with a repeatability of 3.5 ug or better (1 sigma, one weighing, carrier on the pan), so that the forest on one 6 x 13 mm window is known to 10 % or better from 0.05 mg up (a 50 um chromatography pattern); the balance's draft-shield door, zero and readings work on command (REQ-101), and a reading starts only once the robot's hand is out of the shield.
- REQ-501: In the growth zone, at up to 850 C in the growth gas, apply and hold a compressive force on a forest from 0.1 mN to 1 N with 0.05 mN resolution, for up to 60 min, and log it at 100 Hz or faster.
- REQ-502: Move the in-situ punch over at least 5 mm toward the forest at 0.1 to 100 um/s, positioning to 0.1 um, and read the punch position relative to the substrate to 1 um.
- REQ-503: Keep the drift of the in-situ position reading below 1 um/min after 10 min at a steady growth temperature.
- REQ-504: Use interchangeable tips: flat punches of 0.1, 0.25, 0.5, 1 and 2 mm diameter, square punches of 0.5 and 1 mm, a 60 degree wedge or 0.2 mm needle for penetration, and a 1 mm sphere; reach at least 4 separate test spots per substrate in situ.
- REQ-505: At the at-line station, compress forests 0.05 to 3 mm tall to 80 % strain: displacement range at least 5 mm with 0.2 um resolution, force 0.05 mN to 10 N in two ranges (1 N and 10 N), logged at 1 kHz.
- REQ-506: At the at-line station, superpose an oscillation of 0.1 to 15 um amplitude at 0.1 to 100 Hz on a static preload, and run at least 10^4 load cycles unattended.
- REQ-507: Bend 25 and 50 um stainless foil strips 3 to 5 mm wide in four-point (and three-point) bending over spans of 10 to 20 mm, touching only bare foil, with 0.05 mN force resolution and 1 um deflection resolution.
- REQ-508: In the hot zone, read the first resonance of a forest-carrying foil reed (about 50 to 5000 Hz) to 1e-4 relative at least every 10 s during growth and infiltration, alongside a reference reed without catalyst.
- REQ-509: Image the forest sidewall during at-line compression at 5 um per pixel or finer and 30 frames/s or faster, time-stamped to within 10 ms of the force data.
- REQ-510: Specimen carriers are placed on and removed from the at-line station by the robot arm, on a kinematic mount that repeats to 10 um, with no tool change and a carrier id the station reads.
- REQ-511: Every motion, force, displacement, camera and resonance channel of the module is commanded and read by the instrument's own control code through a documented interface, raw data included; nothing is reachable only through a vendor's program.
- REQ-512: Move a forest from the end of growth to the at-line test in dry inert gas (dew point -40 C or drier) within 10 min, and log the specimen's environment from growth to test.
- REQ-513: The in-situ probe keeps the reactor leak-tight to the growth system's helium leak specification (proposed 1e-8 mbar L/s) over 10^4 strokes, and a force above 1.5 times the load cell's range stops the actuator within 50 ms without the control computer.
- REQ-514: The at-line station's overload stop acts on force, measured or taken from the stiffness calibrated in place, at no more than 150 % of the installed load cell's rated output (1.47 N for the GSO-100, 14.7 N for the GSO-1K), and never on the datasheet's travel.
- REQ-515: The thermocouple plug and its mated SMPW-K-F jack inside the KF50 tee stay at or below 180 C in every growth recipe, in the thermal model and then in a measured run.
- REQ-701: Move a sample carrier between every station in the cell (hotel, balance, growth load-lock tray, optical, mechanical stage) with no person touching it; at least 200 consecutive transfers without a failed pick or place.
- REQ-702: Place the carrier at any station within 0.5 mm and 0.5 deg of its nominal pose, after docking (MiR: +/-3 mm, +/-0.5 deg to a VL-marker) and a camera correction from the station fiducial.
- REQ-703: Reach every hand-off (heights 850 to 1210 mm, up to 300 mm inside an enclosure door) with the gripper vertical, with the base anywhere within three times MiR's docking tolerance, without collision at a 1.5 mm threshold.
- REQ-704: No robot part crosses the growth enclosure's face plane (20 mm margin) or comes within 500 mm of the gas cabinet; hand-off only to a tray the growth system presents outside its face, with the face plane also set as a UR safety plane.
- REQ-705: Pick a carrier only when its surface is at or below 60 C (fingers with PEEK V-inserts, BOM R3b, rated 249 C), measured or inferred by the growth system before it presents the tray.
- REQ-706: Carriers with forests travel and wait only in lidded holders (hotel, transport pod); lids closed except while the arm picks or places; the arm opens and closes the pod lid, which is hinged on its long side.
- REQ-707: Keep the mobile cobot's center of mass inside the wheel polygon at every pose of every sample path with 0.3 g lateral acceleration; for payloads over 2 kg, limit speed or reach so the same holds.
- REQ-708: Run 8 h without a person, including automatic charging; one full sample path (hotel, balance, growth, balance, test, hotel) in at most 15 min of robot time excluding growth and test.
- REQ-709: Serve stations up to 7 m apart in one room on docking lanes with 100 mm side gap; turn only where 100 mm clearance remains around the 494 mm turning circle; no VL-marker stands in a lane, so a station partway along a lane docks facing its bench.
- REQ-710: Log every transfer: carrier code (read by the wrist camera), station, time, dock pose, fiducial correction, gripper width and force, into the run record (format owned by the autonomy task).
- REQ-711: Operate as a collaborative application under a written risk assessment: the arm stops or slows when a person enters the docked work zone (MiR scanners or an added scanner), and no hot, sharp or CNT-laden payload moves at speed near a person.
- REQ-712: Keep the robot, its charger and its route in unclassified (non-hazardous) locations; neither the UR arm nor the MiR base is rated for Class I locations.
- REQ-713: With the same arm, demonstrate assembly tier 0 (kitting, step photos for the build record, fixture swaps) and, if funded, tier 1 (screw fastening of non-safety parts, helium-leak survey with a held sniffer probe); safety-critical assembly stays with people.
- REQ-802: The I/O node drops heater enable, closes the flammable valves and opens the inert purge within 5 s of the supervisor's last heartbeat, with no software running on the supervisor.
- REQ-806: Accept commands that act on a growing forest only within the ranges the running recipe declares as adjustable, only when issued within 10 s of the measurement that prompted them, and log each with its reason, its latency and whether it was accepted.
- REQ-901: Keep the total flammable gas (hydrogen plus ethylene) stored and in use in the laboratory at or below 200 cu ft at NTP, so no IFC operational permit is needed, and never above the control area's maximum allowable quantity (1,000 cu ft at NTP before sprinkler and gas-cabinet increases).
- REQ-902: Hold every flammable cylinder in use in an exhausted gas cabinet (12-gauge steel, self-closing doors and access window, negative pressure, at least 300 cfm) fed through a restrictive flow orifice no larger than 0.004 in. for hydrogen and 0.006 in. for ethylene, so that a full-open release stays at or below 25 % of the lower flammable limit in the cabinet exhaust.
- REQ-903: Close a normally closed, spring-return shutoff valve at the source (gas cabinet) and another at the point of use on each flammable line within 1 s of any trip, on loss of power, and without the control computer.
- REQ-904: Trip the instrument (REQ-903 valves closed, heater power off, inert purge on, robot protective stop, alarm) on any of: flammable gas at 25 % LFL at any detector; loss of exhaust flow at the gas cabinet or the enclosure for more than 5 s; heater over-temperature; low flammable delivery pressure (a line break); loss of inert purge pressure; enclosure opened while flammable gas flows; any E-stop. Each trip latches and needs a manual reset by a person on site.
- REQ-905: Purge the reactor with inert gas before any flammable gas enters and after it stops: at least 5 reactor volumes, and an O2 reading at or below 1 % at the reactor exhaust before the flammable valves are enabled.
- REQ-906: Detect flammable gas with fixed catalytic-bead detectors at the gas cabinet exhaust, at the high point of the instrument enclosure and at the ceiling above the instrument; warn at 10 % LFL, trip at 25 % LFL; bump-test monthly and replace each sensor at its end of life (5 years for the candidate).
- REQ-907: Pass an automated pressure-decay leak test with inert gas on every flammable line after any gas-line change and before every unattended campaign: no more than 1 % pressure drop in 15 min at the delivery pressure; sniff-test new joints with a hydrogen-sensitive leak detector.
- REQ-908: Send the reactor effluent through a check valve or oil bubbler into non-recirculating exhaust that keeps the mixture at or below 25 % LFL with every flammable MFC failed fully open (at least 13 cfm; the enclosure exhaust gives 150 cfm).
- REQ-909: Prove exhaust flow continuously at the gas cabinet and the instrument enclosure (differential pressure switch on each duct); flow below its set point for more than 5 s trips the instrument (REQ-904) and blocks flammable gas from opening.
- REQ-911: Give every heater an independent high-temperature limit (its own thermocouple, latching, manual reset) that opens a contactor in the heater supply, separate from the process controller, set no more than 50 C above the highest recipe temperature.
- REQ-913: Guard or label every surface a person can touch that exceeds 60 C at the highest recipe temperature, and keep each elastomer seal below its rated temperature (200 C for FKM).
- REQ-915: Enclose and interlock any Class 3B or 4 in-situ laser so the instrument is Class 1 in operation (a panel opening closes the shutter within 0.1 s), and register it with BYU's Laser Safety Officer before first light; use Class 1, 2 and 3R sensors per the maker's instructions.
- REQ-916: Complete an application risk assessment for the arm and the mobile base before first motion; set safety-rated speed, force and zone limits; let the robot open or reach into the reactor only when the safety controller permits it (flammable valves closed, purge done, hot zone below the hand-off temperature or a load lock reviewed by EHS).
- REQ-917: Place E-stops at the instrument, the robot cell and the room exit; each removes heater power, closes the flammable valves and stops the robot (stop category 0 or 1), with a manual reset outside the hazard zone.
- REQ-920: Run unattended only inside a person-approved operating envelope, with every hardwired trip active, an automated interlock self-test passed within the previous 24 h, and alarms that reach an on-call person within 5 min.
- REQ-921: Reach the safe state (flammable valves closed, heaters off, flow-limited inert purge on, robot stopped) on loss of mains power, network or the controlling process, and stay there until a person resets it on site.
- REQ-922: Keep the room's O2 at or above 19.5 % after a full release of the largest inert-gas cylinder, or install a fixed O2 monitor that alarms at 19.5 %.
- REQ-923: After every opening of the inner gate, flush the shared lock with at least 3 lock volumes of argon to the lab exhaust, proved by a flow switch and a hardwired timer, before the lid or the lock pump's valve may open.
- REQ-924: Build the shared lock's interlocks in hardwired logic: flammable valves open only with the inner gate closed; the inner gate opens only after the tube's purge, with the sputter gate, lid, roughing and bypass valves closed and the lock at room pressure; the sputter gate opens only with the inner gate and lid closed, the lock at or below 0.05 mbar and the gun's supply off; the roughing and bypass valves never open together; the gun's supply runs only with the sputter gate closed and water flowing.
- REQ-925: Let the lock pump see flammable gas only below a quarter of its lower flammable limit (REQ-923's flush); if BYU EHS asks, rate the lock pump for flammable gas inside (ATEX category 2G, group IIC).
- REQ-930: Provide a laboratory of at least 40 m2 with 3 m ceiling, level floor without thresholds on the mobile base's path, automatic sprinklers, card access, and room for the gas cabinet against an outside or shaft wall.
- REQ-931: Provide at least 750 cfm of non-recirculating laboratory exhaust for the instrument (450 cfm gas cabinet, 150 cfm enclosure, 150 cfm HEPA or snorkel station) with fan status available to the interlocks, and make-up air that keeps the room negative to the corridor.
- REQ-932: Provide two dedicated 120 V 20 A circuits for the growth module (tube furnace G1 and stage-heater supply G84), four more 120 V 20 A dedicated circuits, a lockable disconnect at the instrument, and at least 30 min of UPS for the safety controller, detectors and alarms.
- REQ-933: Cool the sputter gun and the crystal sensor with water at or above the gun's minimum flow (about 3.8 L/min assumed, to confirm with Lesker) and the sensor's 150 to 200 cm3/min, at 15 to 25 C and at least 2 C above the room's dew point; keep the resistance from the gun's cathode to ground through the water at or above 1 megohm; trip the DC supply on low flow (SP06).
- REQ-940: Grant independent hands-on use only after BYU lab safety training, the instrument's SOP training and two supervised runs; remote users submit recipes only, each checked against the operating envelope and loaded by staff or the robot.
- REQ-941: Log every session's user, group, affiliation, recipe, hours and downtime automatically, so usage and downtime can be reported to NSF each year.
- REQ-951: The loaded growth bench has its first frame mode at 12 Hz or higher, deflects 0.25 mm or less at the gate face under a 150 N hand-off push in any horizontal direction, keeps the cell within 0.5 mm of the furnace bore's axis (the quartz tube's radial clearance) under a 500 N robot collision at the gate, and is anchored to the floor for ASCE 7-22 chapter 13 forces at SDS = 1.05 g.
- REQ-952: With the furnaces cold, one trained person swaps the option C quartz tube in 45 min of hands-on work or less, without removing the side camera and without breaking a seal on quartz on the instrument; the camera returns to its registered position on a kinematic stop.
- REQ-953: After any task that opens the tube side of the inner gate, the supervisor runs a vacuum rate-of-rise on the tube side (pumped through G39, read by a tube-side gauge) and admits flammable gas only after it passes: below 1 mbar within 5 min of pumping, and a steady leak at or below 1e-4 mbar L/s (about 1.2 mTorr/min in the 3.7 L tube side), told apart from outgassing by two holds.
- REQ-954: The supervisor has a maintenance state entered only by key. In it the hydrogen and ethylene valves are closed and proven closed, the robot is stopped, and F23's low-pressure trip is held off only during a leak check; the supervisor cannot leave the state while any tube-side sensor (PT-1, PS-1) is valved off.
- REQ-955: Every part on the tube side of the inner gate either withstands full vacuum (about -86 kPa gauge at BYU) or is valved off, with a position switch read by the supervisor, during a vacuum leak check.
- REQ-956: A broken-tube fault (F23 while gas flows, or the side camera's crack signal) latches: the inner gate stays shut, the robot parks outside the furnace zone, the heaters stay off, the on-call person is notified, and the procedure keeps the lids latched until the furnaces are cold; only a trained person clears it, after a cleanup to a written procedure that follows NIOSH CIB 65's controls for carbon nanotubes.
- REQ-957: The supervisor plans maintenance windows: tasks that stop growth and fall due within one tube-swap interval are done in the swap's window, and the window's tasks, parts and people are listed 48 h ahead.
- REQ-958: Routine maintenance takes no more than 6 person-hours a week at 40 runs a day, faults excluded, and no cylinder running out stops growth.
- REQ-251: Map the Al2O3 thickness of each cleanroom wafer lot before the wafers are diced (5 or more points a wafer, to +/-0.5 nm), and write the lot's values and id into the run record of every coupon cut from it; each coupon's own Al2O3 and Fe are read in the sputter chamber (REQ-205).
- REQ-201: Sputter an Fe film of 0.3 to 10 nm onto each coupon's Al2O3, which a cleanroom makes beforehand (blanket or patterned), with the Fe thickness chosen per coupon by the control software and the deposition stopped on the in-chamber ellipsometer's reading (REQ-205), so that the Fe is within 10 % or 0.1 nm of the requested thickness (whichever is larger).
- REQ-202: Without lithography, make a one-axis Fe thickness wedge across a coupon's 13 mm catalyst square (ratio up to 4, linear within 10 %) or up to three stripes of different Fe thickness, with macro shadow masks only.
- REQ-203: Coat coupons with Fe at least as fast as the growth tube uses them, one carrier at a time, at both ends of option C's 34 to 57 min cycle (about 40 runs a day at the fast end), with each coupon loaded face up in its growth carrier by the UR12e and Hand-E: no tool change, no deposition carrier and no flip, unattended except for restocking the hotel with cleanroom coupons.
- REQ-205: Measure the Fe by ellipsometry inside the deposition chamber, before it is exposed to air, on every blanket coupon and, for patterned samples, on the plain twin coated in the same exposure (REQ-206), with the Al2O3 measured at the same spot just before the Fe, for Fe of 0.3 to 10 nm (usual film 2 nm): (a) reproducibility, which comes first: the reading repeats from run to run to 0.02 nm or 1 % of the thickness, whichever is larger, and to 0.01 nm below 1 nm (1 sigma); (b) absolute accuracy against an independent method: within 10 % of the thickness below 1 nm, 0.1 nm from 1 to 4 nm and 0.2 nm above 4 nm (two standard errors); in 1 minute or less added per coupon.
- REQ-206: Take pairs of 7 x 15 mm pieces side by side, split along the gas flow: a sample with one lithographic pattern (3 to 10 um walls, 5 to 200 um openings) and a plain twin, neither with features added for measurement; deposit Fe that varies by 2 % or less across the 13 mm window; and keep the sample's average Fe within 1 % of the Fe read on its twin.
- REQ-207: Move each coated coupon from the sputter chamber to the tube sled without room air: open the sputter gate only with the lock at or below 0.05 mbar, after the lock's argon dilution and rate-of-rise check (REQ-306); hold the bypass flow into the sputter turbo at or below 1 hPa L/s; fill the lock with argon purified to 1 ppb or less of O2 and H2O at the lock.
- REQ-208: Record for every coupon, in the run's record: minutes from the end of its coating to the sputter gate opening; the lock's pressure when the bypass and the gate opened; the lock's rate of rise; the argon grade; minutes from the fill to the hydrogen step; and, for option A or a deliberate hold, minutes in room air.
- REQ-209: Return a coated coupon from the shared lock to the sputter position for a second ellipsometer reading at the same spot, after a hold of 0 to 60 min in the lock in vacuum, UHP argon, purified argon or room air, so the effect of the iron's dose before growth can be measured.
- REQ-210: Watch the sputter chamber for carbon from the lock: log the bare Al2O3 reading before each coating, the crystal monitor's mass gain over an idle hour and the chamber's rate of rise daily, the supply's arc count every run, and a particle count from wipes of the lock weekly; clean the lock at the interval these support (weekly to start).
- REQ-261: Read the pore structure of every run's plain twin without a person. Weigh the carrier with both pieces after growth (and after infiltration when the run has one); then lift the twin out, bring a needle of n-hexadecane into contact with its forest, film the drop from the side, hold the drop's foot about 1 mm wide with the pump, and log the volume fed until the 6 x 13 mm window is full (3.6 to 53 uL in 11 to 17 min on filled forests). Report the flow spacing (the tube spacing that the uptake rate implies, given the solid fraction from weighing) with a run-to-run random error of 10 % or less (one standard deviation), the porosity from the total uptake to 5 points or better, and the gap between tubes within 15 % once the reading is calibrated against SEM cross sections of the same forest type. Give the carrier back within 2 min of its arrival and finish the reading within 20 min.
- REQ-262: Make forests repeatable from run to run, beside REQ-206's catalyst limits: for repeat runs of one recipe, keep the coefficient of variation across runs, after the measurement's own noise is removed, at or below 5 % for forest height, 10 % for wall width, 5 % for opening width, 10 % for areal density (forest mass per area and height), 10 % for flow spacing (REQ-261) and 10 % for the carbon added by infiltration. Show each with a one-sided 95 % upper confidence bound from repeat runs: 20 repeat runs show every limit for a process whose true spread is half the limit (80 % power), except the density of 50 um forests, which needs about 50 because weighing noise is 9 % there.
- REQ-263: Keep the test liquid out of everything that goes back into vacuum or heat: the station lifts the twin out of the carrier before the drop and strips the oiled twin into a closed waste box; no piece that has met the liquid enters the carrier, the hotel, a load lock, the sputter chamber or a furnace tube; the station's box is exhausted, and a witness piece kept beside the hotel for a week gains under 0.001 mg.
- REQ-264: With the drawer open, the carrier's center sits 90 mm (+-5) past the upper tube's sealed end, outside the hood, with 10 mm or more between the gripper's body and the hood's wall.
- REQ-265: From one parking spot the robot places and picks at the upper tube and picks at the shared lock's lid with the arm at 95 % of its reach or less and 1.5 mm or more to every part, wrist camera and cables included.
- REQ-266: The upper stack leaves option C's side camera field, backlight field, growth furnace lid swing (0 to 104 deg, 25 mm or more) and the shared lock lid's corridor clear.
- REQ-267: The hood exhausts at least 100 cfm (estimate; BYU EHS sets the number; the upper furnace's 256 W warms it 4.5 K at 100 cfm), with a flow switch and a door switch that disable the upper tube's flammable valves.
- REQ-268: Before the upper tube's flammable valves are enabled: at least 5 tube volumes of argon and O2 at or below 1 % at its exhaust (REQ-905 applied to the upper tube, which takes in air every run).
- REQ-269: The upper tube's cycle is no longer than the growth tube's, so infiltration never sets the pace (compare.py: 15 to 36 min against 34 to 57 min).
- REQ-270: The loading-end coupling's O-ring stays at or below 150 C with the upper furnace at 900 C.
- REQ-204: Record for every coupon its minutes in air, from the sputter module's load-lock vent to the start of the growth load lock's pump-down, in the run's record; keep it under 120 min unless the run plan sets a longer exposure on purpose. This applies to option A (two load locks); with the shared lock (DEC-214 option B) the minutes in air are zero and REQ-208 sets what is recorded.
- REQ-371: Keep the growth tube between -1.0 and 2.5 kPa gauge at the exhaust cross in operation, read by a pressure transmitter (PT-1) that the supervisor checks: F10 above 2.5, F23 below -1.0 or under 0.5 kPa for 10 s while gas flows (a crack or an open joint). A pressure switch (PS-1) in the safety chain at 4.5 kPa closes flammable gas, heat and the purge stop. Every level sits below the quartz tube's 3 psig (20.7 kPa).
- REQ-372: Relieve the tube through a passive relief that needs no power or air, with no valve in its path, on its own line to an open end at the exhaust collar, sized to pass every MFC at full scale plus the purge (6.1 slpm) below the pressure switch's set, and each orifice-limited cylinder release below half the tube's rating.
- REQ-373: Discharge the process outlet, the relief line and the pump exhaust as open ends with an air gap inside the growth enclosure's exhaust collar, never sealed to the duct, so that duct suction cannot pull on the tube and a stopped fan cannot block it; count the dilution in standard liters at the site's 85.6 kPa.
- REQ-374: Keep air and bubbler oil out of the hot tube with two passive one-way barriers on the outlet (a spring check valve and the bubbler's float check) and an inert purge during every cool-down of at least 100 times the tube's thermal contraction; catch soot and tars ahead of them in a trap without copper, changed when the cross reads 0.3 kPa above its clean value.
- REQ-375: Put a hydrogen-rated flashback arrestor (stainless, without a built-in check valve) on the main outlet between the tube and the oil bubbler.
- REQ-376: Add water at the tube inlet, set per recipe step from 0 (line closed) and from 10 to 300 ppm by volume at 1,000 to 1,700 sccm, from a saturator on a split inert-gas line (no flammable gas in the liquid vessel), and reach at least 400 ppm at 1,700 sccm without new hardware.
- REQ-377: Know the delivered water within 3 % of the set point above 50 ppm (8 % at 10 ppm) from the saturator's temperature, held within 0.2 C, its pressure and the carrier flow; check it at the exhaust cross with the hygrometer, and stop growth if the two disagree by more than a factor of two (plus 20 ppm) after the walls settle, or the saturator is more than 1 C off (F25).
- REQ-378: Close the water line (two normally closed valves) whenever water_ppm is 0, on F25 and on any safe stop, and keep liquid water out of the tube: the saturator below the mixing tee, filled to 60 % at most, a 2 um droplet filter and a check valve after it, and the saturator at least 5 C below the room.

## Hazards at level II or III (need what-if, HAZOP or fault tree, and review)

- RISK-311 (level II): Hydrogen and ethylene flow through the MTI tube furnace and its FL25 flanges, which the maker does not rate for flammable gas
- RISK-313 (level II): The side viewport's glass cracks from radiant heating and thermal shock, letting air into the hot cell while it holds hydrogen or ethylene (a cause of RISK-903)
- RISK-501 (level II): Hydrogen or ethylene leaks out through the in-situ probe's bellows, flange seal or electrical feedthrough
- RISK-502 (level II): Air enters the hot tube through a failed probe bellows while hydrogen flows
- RISK-503 (level II): A spark or hot surface in the probe's load cell or wiring inside the gas envelope ignites a flammable mixture during a purge transition
- RISK-703 (level II): Robot is an ignition source where hydrogen or ethylene could accumulate
- RISK-901 (level II): Hydrogen or ethylene leaks from a cylinder, regulator or supply line and forms a flammable mixture in the room
- RISK-902 (level II): A flammable line breaks inside the instrument enclosure, upstream of the MFCs, near the hot zone
- RISK-903 (level II): Air enters the hot reactor while it holds hydrogen or ethylene
- RISK-905 (level II): A cylinder falls or its valve shears
- RISK-907 (level II): Inert gas (argon, helium, nitrogen) lowers the room's oxygen
- RISK-908 (level II): Airborne carbon nanotubes during unloading, harvesting, cutting for mechanical tests, or cleaning the tube and exhaust
- RISK-911 (level II): Burns from the furnace shell, end flanges, hot samples or tools
- RISK-913 (level II): Runaway heating
- RISK-914 (level II): Shock or arc flash from heater mains wiring (two 120 V 20 A circuits for the growth module's furnace and stage-heater supply after integration; the safety task assumed one 208/240 V 50 A circuit) and the control panel
- RISK-915 (level II): Eye injury from the Class 3B Raman laser (532 nm, 100 mW at the laser, 60 mW out of the single-mode fiber)
- RISK-917 (level II): The arm strikes or pinches a person during shared work near the instrument
- RISK-919 (level II): The robot hits the gas manifold, the quartz tube or the cabinet's lines
- RISK-920 (level II): A fault during an unattended run goes unnoticed
- RISK-921 (level II): The AI planner, a bug or a remote user submits an unsafe recipe
- RISK-924 (level II): Hydrogen and ethylene flow through a tube furnace and quartz tube whose maker excludes flammable gas and limits the tube's pressure
- RISK-926 (level II): The growth bench tips or walks in an earthquake or under a push at the gate
- RISK-201 (level II): E-beam source: 10 kV supply on the gun, its cable and feedthrough
- RISK-208 (level II): Sputter gun: DC supply of up to 1,000 V (PD500X2) on the gun, its HN cable and the target
- RISK-971 (level II): Cleanup after a broken tube exposes a person to nanotubes and refractory fiber
- RISK-984 (level II): The foreline convection gauge (G43, KJL275808) sees hydrogen and ethylene, which its maker says it must not measure
- RISK-345 (level II): Option C holds hydrogen and ethylene at growth temperature in about 0.6 L of heated tube inside two MTI furnaces whose maker does not rate them or their flanges for flammable gas (RISK-311, with about 9 times the preheater's 66 cm3)
- RISK-346 (level II): An air burn-out of option C's tube (REQ-341) brings air into a tube that also carries hydrogen and ethylene
- RISK-382 (level II): Benzene and PAHs from option C's growth step leave in the exhaust and collect in the trap, the bubbler oil and the outlet end
- RISK-371 (level II): Air or bubbler oil is drawn into the hot tube on cool-down or after a power or air loss
- RISK-322 (level II): Cooling water stops while the stage heater is on, and the cross's seals overheat

## BOM cost by science question

| Serves | Lines | Low (USD) | High (USD) | Unpriced lines |
|---|---|---|---|---|
| SQ-01 | 7 | 0 | 0 | 0 |
| SQ-08 | 5 | 593 | 993 | 0 |
| enabling: facility | 1 | 600 | 1,500 | 0 |
| enabling: facility, operation | 3 | 160 | 240 | 0 |
| enabling: operation | 10 | 697 | 749 | 0 |
| enabling: operation, regulatory | 1 | 43 | 43 | 0 |
| enabling: operation, safety | 7 | 4,285 | 4,285 | 0 |
| enabling: proposal | 2 | 0 | 0 | 0 |
| enabling: regulatory | 62 | 10,368 | 19,883 | 0 |
| enabling: safety | 152 | 53,176 | 80,568 | 0 |
| shared: SQ-01 + SQ-02 | 2 | 5,812 | 7,212 | 0 |
| shared: SQ-01 + SQ-02 + SQ-03 + SQ-04 + SQ-06 + SQ-31 + SQ-32 + SQ-33 + SQ-71 + SQ-72 | 3 | 0 | 0 | 0 |
| shared: SQ-01 + SQ-02 + SQ-03 + SQ-04 + SQ-08 | 3 | 2,625 | 2,735 | 0 |
| shared: SQ-01 + SQ-02 + SQ-03 + SQ-04 + SQ-08 + SQ-53 | 1 | 16 | 30 | 0 |
| shared: SQ-01 + SQ-02 + SQ-03 + SQ-06 + SQ-07 + SQ-08 + SQ-31 + SQ-32 + SQ-33 + SQ-34 | 2 | 1,767 | 1,767 | 0 |
| shared: SQ-01 + SQ-02 + SQ-03 + SQ-06 + SQ-07 + SQ-08 + SQ-31 + SQ-32 + SQ-33 + SQ-34 + SQ-35 | 1 | 760 | 760 | 0 |
| shared: SQ-01 + SQ-02 + SQ-03 + SQ-06 + SQ-07 + SQ-31 + SQ-32 + SQ-33 + SQ-34 | 46 | 7,902 | 12,510 | 0 |
| shared: SQ-01 + SQ-02 + SQ-03 + SQ-06 + SQ-08 + SQ-31 + SQ-32 + SQ-33 | 2 | 1,715 | 1,715 | 0 |
| shared: SQ-01 + SQ-02 + SQ-03 + SQ-06 + SQ-31 + SQ-32 + SQ-33 | 43 | 3,931 | 6,509 | 0 |
| shared: SQ-01 + SQ-02 + SQ-03 + SQ-07 + SQ-08 + SQ-31 + SQ-32 + SQ-34 | 1 | 0 | 0 | 0 |
| shared: SQ-01 + SQ-02 + SQ-03 + SQ-07 + SQ-08 + SQ-31 + SQ-32 + SQ-34 + SQ-35 | 25 | 11,224 | 12,713 | 0 |
| shared: SQ-01 + SQ-02 + SQ-03 + SQ-07 + SQ-31 + SQ-32 + SQ-34 | 5 | 852 | 852 | 0 |
| shared: SQ-01 + SQ-02 + SQ-03 + SQ-08 | 24 | 5,360 | 6,271 | 0 |
| shared: SQ-01 + SQ-02 + SQ-03 + SQ-08 + SQ-31 + SQ-32 | 60 | 10,168 | 11,307 | 0 |
| shared: SQ-01 + SQ-02 + SQ-04 | 1 | 0 | 0 | 0 |
| shared: SQ-01 + SQ-02 + SQ-04 + SQ-06 + SQ-08 + SQ-71 + SQ-72 + SQ-73 | 4 | 0 | 0 | 0 |
| shared: SQ-01 + SQ-02 + SQ-04 + SQ-06 + SQ-71 + SQ-72 | 5 | 36,500 | 36,750 | 0 |
| shared: SQ-01 + SQ-02 + SQ-04 + SQ-08 | 13 | 4,795 | 9,295 | 2 |
| shared: SQ-01 + SQ-02 + SQ-04 + SQ-08 + SQ-72 | 1 | 25,000 | 60,000 | 0 |
| shared: SQ-01 + SQ-02 + SQ-06 + SQ-07 + SQ-31 + SQ-33 + SQ-34 | 1 | 500 | 1,500 | 0 |
| shared: SQ-01 + SQ-02 + SQ-07 + SQ-31 + SQ-34 | 1 | 3,396 | 3,396 | 0 |
| shared: SQ-01 + SQ-02 + SQ-08 + SQ-31 | 5 | 0 | 0 | 0 |
| shared: SQ-01 + SQ-02 + SQ-31 | 13 | 1,214 | 1,362 | 0 |
| shared: SQ-01 + SQ-03 + SQ-08 + SQ-32 | 26 | 0 | 0 | 0 |
| shared: SQ-01 + SQ-04 + SQ-05 + SQ-07 + SQ-51 + SQ-52 + SQ-53 + SQ-54 + SQ-55 | 1 | 1,490 | 1,490 | 0 |
| shared: SQ-01 + SQ-04 + SQ-05 + SQ-07 + SQ-51 + SQ-52 + SQ-54 + SQ-55 | 1 | 60 | 200 | 0 |
| shared: SQ-01 + SQ-04 + SQ-05 + SQ-51 + SQ-52 | 14 | 3,511 | 5,446 | 1 |
| shared: SQ-01 + SQ-04 + SQ-05 + SQ-51 + SQ-52 + SQ-53 | 7 | 4,477 | 13,265 | 0 |
| shared: SQ-01 + SQ-04 + SQ-52 + SQ-53 | 3 | 55 | 165 | 0 |
| shared: SQ-01 + SQ-06 + SQ-07 + SQ-33 + SQ-34 | 2 | 40 | 140 | 0 |
| shared: SQ-02 + SQ-03 + SQ-08 + SQ-32 + SQ-35 | 13 | 5,720 | 7,168 | 0 |
| shared: SQ-02 + SQ-04 + SQ-06 + SQ-08 + SQ-71 + SQ-72 + SQ-73 | 9 | 111,814 | 172,229 | 0 |
| shared: SQ-02 + SQ-04 + SQ-06 + SQ-71 + SQ-72 | 9 | 10,983 | 15,207 | 0 |
| shared: SQ-02 + SQ-04 + SQ-08 + SQ-53 + SQ-72 | 2 | 6,750 | 10,500 | 0 |
| shared: SQ-02 + SQ-04 + SQ-08 + SQ-72 | 45 | 51,829 | 70,362 | 0 |
| shared: SQ-02 + SQ-04 + SQ-53 + SQ-72 | 1 | 1,500 | 3,000 | 0 |
| shared: SQ-02 + SQ-07 + SQ-08 | 56 | 10,839 | 14,769 | 0 |
| shared: SQ-02 + SQ-08 | 20 | 15,830 | 25,240 | 0 |
| shared: SQ-02 + SQ-08 + SQ-72 | 1 | 4,000 | 9,000 | 0 |
| shared: SQ-02 + SQ-72 | 9 | 17,051 | 28,501 | 0 |
| shared: SQ-03 + SQ-32 + SQ-35 | 4 | 1,129 | 1,249 | 0 |
| shared: SQ-04 + SQ-07 + SQ-53 + SQ-54 + SQ-55 | 2 | 2,491 | 2,491 | 0 |
| shared: SQ-04 + SQ-07 + SQ-54 + SQ-55 | 6 | 738 | 4,645 | 0 |
| shared: SQ-04 + SQ-08 + SQ-71 + SQ-73 | 3 | 3,825 | 8,060 | 0 |
| shared: SQ-04 + SQ-53 | 30 | 9,409 | 9,570 | 0 |
| shared: SQ-04 + SQ-71 | 14 | 2,837 | 4,702 | 1 |
