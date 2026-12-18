# Work log: power, heat and utilities (run 5)

Newest at the top. Kept in this folder while ten runs work in parallel; merge into
[`../worklog.md`](../worklog.md) at integration (see [`HANDOFF.md`](HANDOFF.md)).

## 2026-12-11: agent run ([Actions run 48719922406](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48719922406))

- **Asked for:** run 5 of the simulation wave on [PR 42](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/42)
  ([`../WAVE.md`](../WAVE.md)): every powered device with its nameplate, duty cycles over a run, peak and
  mean power, circuits, breakers and plugs, cooling water, exhaust and room heat with the HVAC load,
  UPS for safe shutdown, a time-resolved plot of one run, the facilities BYU must provide, and a check
  of the totals against an independent estimate.
- **Changed:** `simulation/power-utilities/` only, in commits 7f90b02 (folder, BOM scan, Edison
  queries), fc17091 (stage heater and furnace models, weather), 21a8fce (device table, literature),
  6fc12a8 (run and day model, options), ef99dc9 (figures, animation), 5210804 (cell volume from IF-12),
  32b2ada (README, report), b812712 (facilities table, hand-offs), e405c65 (full rerun, grid check,
  video), bae025e (Z+ datasheet, Edison retry), 0cffa46 (pinned requirements, figure sources, this log,
  `check_outputs.py`), 9fb644f (manifests), and the sensitivity commit after it.
- **Found:**
  - The BOM's stage supply (G84, Z20-10-U, 10 A) cannot hold 750 C in the growth gas: the model needs
    12.9 A (124 W DC); on the REQ-310 recipe the supply stalls at 480 C. A 400 W Z+ fixes it.
  - The REQ-310 cycle takes 41.9 min (Monte Carlo P95 45.9; 10.5 % of samples over 45 min). Purging
    6 cell volumes of IF-12's 2.92 L at 1000 sccm (14.1 min) sets the cool step, not the stage's
    cooling (13.5 min to 50 C). Growth sizing S8's 35 min leaves both out.
  - 28.8 kWh a day and 1.2 kW mean for a running campaign (Monte Carlo 26.2 to 33.3 kWh); every
    120 V 20 A circuit under 16 A; 51 W mean and 105 W peak into the cooling water; 0.9 kW mean to
    the room.
  - The 750 cfm of make-up air (13.4 kW heating and 8.0 kW cooling design loads; $1,650 to $3,000 a
    year) is the largest facility load the instrument creates.
  - The UPS holds the safety loads 3.6 h at end of life; adding the supervisor and switch, 1.9 h.
  - The model's stage penalty for Ar/H2 over Ar agrees with Hart 2006 (+18 % against +15 %); for
    He/H2 it does not (+58 % against +25 %).
  - Rank correlations over the Monte Carlo: the stage's heat capacity (agent-proposed 20 to 35 J/K)
    decides whether a run exceeds 45 min (+0.80); the chiller (+0.73), the furnace's holding power
    (+0.44) and the robot's draw (+0.40) decide the daily energy.
  - ERA5 runs 1.8 C colder than NOAA's normal at Provo (24 % more heating degree days); results are
    given both ways.
  - The control envelope's open-below check reads the furnace, which REQ-310 keeps hot, and its cell
    volume is the old 1.66 L hot-wall tube.
- **Decided (working):** cell volume 2.92 L (IF-12; 4.31 L as a sensitivity); a 20 V 20 A stage supply
  for every result except the stated BOM-supply case; the S8 steps with the recipe's 6-volume
  purge-out and 50 C unload as the REQ-310 cycle; opportunity charging of the robot at half power on
  120 V; a small air-cooled chiller (150 W base, COP 1.5) until IF-13 is settled; ERA5 hours shifted to
  NOAA's annual mean for the cost. All agent-proposed; the decisions for people are in
  [`HANDOFF.md`](HANDOFF.md).
- **Unsure / blocked:** Edison refused the API key at login (05:35 and 06:52 UTC); no Edison output
  exists. The lab-browser route through the Pi was not used; the blocked pages are listed in
  `literature/search-log.csv`. Estimates that a measurement should replace: the preheat furnace's
  holding power, the stage's loss in gas (POC-302), the chiller's draw, the robot's duty, the 400 W
  Z+'s input current (5.0 A derived from its datasheet; 5.5 A budgeted).
- **Next:** the hand-offs H1 to H15; Sterling: a new Edison key, the playlist entry for nUaNSfll3oI,
  and sending the HeatWave and Matheson questions if he agrees with them.
- **Time:** agent about 2 h of wall clock (05:21 to about 07:20 UTC), mostly literature and
  nameplates (with helper agents), modeling and checks; person hands-on 0 h.
