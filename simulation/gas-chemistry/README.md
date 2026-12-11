# Gas-phase chemistry of the preheater (simulation wave, run 3)

**Status (2026-12-11, in progress):** scaffolding pushed; results follow in later commits on this branch.
Simulation, not validated against this instrument (it does not exist yet).

**Question:** what does the C2H4/H2 feed become between the MTI preheater (OTF-1200X-S, 200 mm heated
zone, 20.5 mm ID tube) and the catalyst 10 mm past the tube outlet, as a function of preheat temperature,
residence time (flow), H2 fraction and water fraction? **Decides:** REQ-302 (whether 1 s of residence at
1200 sccm matters, docs/overview.md section 7a, conflict 1), what SQ-31 and Q-S5 can expect from the
preheater, and which species the in-situ gas analysis should watch.

Layout:

- `scripts/mechanisms.py`: downloads the candidate mechanisms (CRECK C1-C3 HT, ABF, AramcoMech 3.0) from
  their authors, checks SHA-256 and converts them with ck2yaml into `mechanisms/cache/` (gitignored; the
  files are not redistributed). GRI-Mech 3.0 is kept as the hand calculation's reference only.
- `scripts/geometry.py`: the gas path from the committed CAD parameters (tube inlet to outlet, furnace,
  seal, cell).
- `scripts/profiles.py`: tube-wall temperature profiles, a bracketing set built on MTI's temperature
  distribution chart, until run 2's `simulation/cfd/out/profiles.csv` lands.
- `scripts/pfr.py`: plug flow along the tube with wall heat exchange (Cantera), then the substrate zone.
- `edison/`: the Edison queries (not run: the API key was refused with 403).
- `literature/`: manual searches (APIs and open theses; publisher full text and Google Scholar through
  the lab Pi), and the validation data extracted from them.
