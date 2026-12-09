# Sources log: robotics precedent (2026-12-09)

| Time (UTC) | Engine | Query | Result |
|---|---|---|---|
| 07:54 | Edison (LITERATURE job) | the query below | refused at login: HTTP 403 Forbidden, four tries; no task created |
| 08:24 | OpenAlex `works/doi:` | six DOIs known from earlier reading (Burger 2020, Dai 2024, Szymanski 2023, Nikolaev 2016, Lunt 2024, MacLeod 2020) | all six found and open access (green, hybrid or gold) |
| 08:25 | Direct download of the OA copies to `/tmp` (not committed) | Strathprints (Burger), nature.com (Dai, Szymanski) | read; RSC (Lunt) returned 403 |
| earlier | web search | "MiR250 specifications", "UR12e", "MC250 mobile cobot", "ISO 10218-2:2025", "ANSI/A3 R15.08" | vendor and standards pages cited in the README and BOM |

Edison query to repeat in a follow-up run:

> For an autonomous carbon nanotube (CNT) forest growth instrument (thermal CVD with ethylene and
> hydrogen at about 700-800 C, in-situ characterization, nanoindentation and three-point bending of
> forests grown on thin foil), what published precedents exist for: (1) robot arms or mobile
> manipulators (for example a Universal Robots arm on a MiR base, or a KUKA KMR) moving samples
> between furnaces or CVD reactors, balances, and characterization or mechanical-testing instruments
> in self-driving or autonomous laboratories, and what positioning accuracy they achieved after the
> mobile base docked and how (fiducial markers, touch-based calibration, cameras); (2) robots loading
> tube furnaces, box furnaces or CVD reactors (hot zones, load locks, waiting for cool-down before
> handling); (3) robotic handling of fragile as-grown CNT forests or other delicate films without
> touching the deposit, and evidence that manual handling, or the delay and atmosphere between growth
> and testing, changes measured CNT forest mechanics, height or mass; (4) safety practice for
> collaborative or mobile robots near flammable gases (hydrogen, ethylene) and hot equipment in
> research labs. Cite primary papers with DOIs and give quantitative numbers (accuracy, success rate,
> throughput, uptime).

Not done in this run, and needed: Google Scholar through the lab Pi, forward citations of Burger
2020 (OpenAlex `cites:`), and question (3) on post-growth changes in forests (SQ-73 depends on it).
