# Trace summary

8 science questions, 7 requirements; 0 errors, 16 warnings.

| Question | Status | Requirements | Verified |
|---|---|---|---|
| SQ-01 | proposed | none | 0 of 0 |
| SQ-02 | proposed | none | 0 of 0 |
| SQ-03 | proposed | none | 0 of 0 |
| SQ-04 | proposed | none | 0 of 0 |
| SQ-05 | proposed | none | 0 of 0 |
| SQ-06 | proposed | none | 0 of 0 |
| SQ-07 | proposed | none | 0 of 0 |
| SQ-08 | proposed | none | 0 of 0 |

## Agent-proposed numbers waiting for a person

- REQ-101: Command and read every device in the instrument (heaters, mass flow controllers, valves, pressure and temperature sensors, in-situ sensors, the mechanical tester, the robot arm and its mobile base) through a documented interface that the project's own open-source control code calls directly. No command or measurement may be reachable only through a vendor's graphical program.
- REQ-102: Write each run's full record (recipe and operating-envelope version, set points, every sensor trace on one time base, in-situ and mechanical-test data, images, every operator and agent action, software versions and the outcome, including aborted and failed runs) in open, documented file formats, using a community standard format where one exists for that kind of data and a published schema otherwise, each quantity with its unit and, where calibrated, its uncertainty, readable without vendor software within 24 h of the run ending. Public release follows the Data Management and Sharing Plan.
- REQ-103: Replace any one commodity device (for example a mass flow controller, temperature controller, pressure gauge or camera) with an equivalent from another maker by changing only that device's driver and configuration, with no change to the recipe format, the supervisor or the data schema. For a major instrument (nanoindenter, spectrometer, robot), a change of maker needs only a new driver and an extension of the schema, with no change to the supervisor.
- REQ-104: Run campaigns in a closed loop with no person in it, inside an operating envelope a person approved: the agent proposes the next experiment with the hypothesis or expected result it tests, the instrument runs it, the agent interprets the measurements against that expectation and proposes the next one. At least 10 consecutive iterations per campaign; commands that act on a growing forest issued within 10 s of the measurement that prompts them; every decision logged with its inputs and stated reason. Hardware interlocks act regardless of the agent. Assumes substrates are loaded by the robot or from a preloaded magazine; otherwise a campaign is limited to the substrates loaded.
- REQ-105: Accept and run experiments from users outside the PIs' groups, including users outside BYU, through a documented route: a recipe file checked automatically against the operating envelope, then queued. Hold at least 25 % of scheduled instrument time for those users, with the allocation policy, expected usage and downtime stated in the Instrument Management Plan.
- REQ-106: For each device and instrument the control code commands (controllers, sensors, cameras, spectrometers, the mechanical tester, the robot and its base), record the country of manufacture when the maker or vendor states it, and "unknown" otherwise. Where two of them meet the same requirements and differ by less than 10 % in price and 4 weeks in lead time, choose the one made in the United States and record why. Fasteners, stock and consumables are exempt.
