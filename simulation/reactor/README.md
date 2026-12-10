# Reactor gas flow: hand calculations

**Status (2026-12-09):** hand calculation, not validated. No reactor has been chosen; the growth
system task ([issue 19](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/19))
picks it, and these numbers are rerun for its tube, hot zone and flows.

**Question:** in a lab-size hot-wall tube reactor (1- or 2-inch quartz tube, 30 cm hot zone,
750 to 800 °C, 1 atm, 500 to 2,000 sccm of ethylene, hydrogen and argon), is the flow laminar,
does buoyancy stir it, how long is the gas hot before it reaches the substrate, and how much
ethylene reacts on the way?

**Decides:** whether reactor CFD (model D in [`../plan.md`](../plan.md)) and a separate gas
preheater (question Q-S5) belong in the instrument and the simulation plan, and how long the
flammable-gas purge must be until CFD runs (plan, section 8).

| Quantity | Range over the six cases | Reading |
|---|---|---|
| Residence time in the hot zone | 1.7 to 16 s | seconds: long enough for gas-phase reactions to matter |
| Reynolds number | 6 to 26 | laminar |
| Thermal entrance length | 5 to 35 mm | gas reaches wall temperature within a few cm |
| Gr/Re² at the inlet | 27 to 5,500 | buoyancy dominates: expect recirculation cells |
| Ethylene converted (GRI-Mech 3.0) | 15 to 34 % | **qualitative only**: a combustion mechanism, not a pyrolysis one |

All six cases, inputs and the property values are in
[`out/reactor_handcalc.json`](out/reactor_handcalc.json). Five cases (flows, tube sizes) are
agent-proposed; the sixth is BYU's published growth recipe (24 mm tube, 750 °C, 338 sccm ethylene
and 311 sccm hydrogen; S. D. Sypherd, BYU MS thesis, 2019, [etd/7733](https://scholarsarchive.byu.edu/etd/7733),
PDF pp. 12 and 13): residence time 3.4 s, Re = 14, Gr/Re² = 130, ethylene conversion 21 %
(qualitative). Its hot-zone length is not stated there, so it uses the same 30 cm. The script checks Cantera's argon density at 1,023 K against P M / (R T)
(agreement within 0.1 % required; found 5 × 10⁻⁵).

**Not modeled:** the real temperature profile (the hot zone is taken as uniform at the setpoint),
cold ends and end caps, the substrate holder, surface reactions on the tube and the catalyst, and
radiation. A validated ethylene pyrolysis mechanism must replace GRI-Mech 3.0 before any
conversion number is used.

**Validation (planned):** a thermocouple traverse of the empty tube at the chosen flows; exhaust
composition if an analyzer is added.

```bash
python simulation/reactor/reactor_handcalc.py     # about 3 s; Cantera 3.2.0, numpy 2.5.5
```

[`out/MANIFEST.json`](out/MANIFEST.json) records the commit, command, versions and file hashes.
