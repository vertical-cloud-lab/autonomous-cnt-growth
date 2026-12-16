# Sources of the figures

Every figure here is **Simulation** (one also plots published, **Real** heights): made by
[`figures.py`](../../figures.py) from this folder's model outputs, never a photo. Each PNG's JSON lists its
input files and every number it shows; `MANIFEST.json` holds the hashes and versions.

| File | Tag | What it shows | Made by (HEAD when run) |
|---|---|---|---|
| `sweepc_closeup.png` | Simulation (OpenFOAM v2412, coarse mesh, section through the coupon) | In option C the coupon rides a quartz sled mid-tube, 12 K below the 750 °C furnace | `figures.py` at 1663b48 |
| `sweepc_height_map.png` | Simulation (OpenFOAM v2412, Cantera CRECK, twin growth truth) | Without preheat, the tallest forests grow at high flow: 518 µm at 2,000 sccm, 800 °C | `figures.py` at 1663b48 |
| `sweepc_rate_tar.png` | Simulation (OpenFOAM v2412, Cantera CRECK, twin growth truth) | Growth rate climbs 5 times from 700 to 800 °C; tar builds where the gas lingers hot | `figures.py` at 1663b48 |
| `sweepc_preheat.png` | Simulation (OpenFOAM v2412, Cantera CRECK, twin growth truth) | A 750 °C preheat holds the gas above 700 °C 4 times longer, cutting predicted height 42 % | `figures.py` at 1663b48 |
| `sweepc_species.png` | Simulation (1D tube model, Cantera 3.2 CRECK C1-C3) | A 750 °C preheat breaks down 36 % of the ethylene, 71 % of it into ethane and methane | `figures.py` at 1663b48 |
| `sweepc_operating_window.png` | Simulation (OpenFOAM v2412, Cantera CRECK, twin growth truth) | Without preheat, the minimum flow rises from 300 sccm at 700 °C to 1,200 at 800 °C | `figures.py` at 1663b48 |
| `sweepc_coupon.png` | Simulation (OpenFOAM v2412 coarse mesh, CalculiX) | In 12 runs the coupon sits 11 to 18 K below the furnace and stays uniform within 2.8 K | `figures.py` at 1663b48 |
| `sweepc_window.png` | Simulation (OpenFOAM v2412 coarse mesh, CalculiX) | The window's peak tension stays at 3.2 MPa or less, under half of fused quartz's 7 MPa | `figures.py` at 1663b48 |
| `sweepc_literature.png` | Simulation: blue, dashed; Real: published heights, gray | At BYU's recipe, option C should grow 174 µm in 5.5 min; BYU measured 224 to 633 µm | `figures.py` at 1663b48 |
