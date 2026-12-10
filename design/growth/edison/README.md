# Edison: not available to this run

The literature-search skill asks for an Edison literature job next to the manual searches. This run
could not start one:

| Time (UTC, 2026-12-09) | Attempt | Result |
|---|---|---|
| about 07:55 | `EdisonClient(api_key=EDISON_PLATFORM_API_KEY)`, `create_task` (`LITERATURE_HIGH`) | `POST /auth/login` returned HTTP 403 Forbidden |
| 08:44 | same | HTTP 403 Forbidden again |
| 08:45 | the same secret passed as a JWT (`auth_type=JWT`) | authenticated, but `create_task` returned "Permission denied for task job-futurehouse-paperqa3-high" |
| 08:46 | JWT, `LITERATURE` | "Permission denied for task job-futurehouse-paperqa3" |

No task ran, so there are no trajectories or artifacts to commit. The design rests on the manual searches
listed in [`../sources.md`](../sources.md) (Crossref, OpenAlex, BYU ScholarsArchive theses, publisher and
PubMed Central pages), with every claim tagged `verified-full-text` or `abstract-only`.

**For Sterling:** the key in this repo's secrets either lacks permission for the literature jobs or has
expired. Once it works, a follow-up `@claude` run can submit the two queries below:
`EdisonClient(api_key=...)`, `create_task({"name": JobNames.LITERATURE_HIGH, "query": ...})`,
then the blocking poll from CLAUDE.md, and commit every artifact here.

## Queries prepared for the follow-up run

### reactor-architecture

Job: `LITERATURE_HIGH` (or `LITERATURE`).

> For an autonomous instrument that grows vertically aligned carbon nanotube (VACNT) forests by thermal catalytic CVD (Fe/Al2O3 catalyst, ethylene and hydrogen, 650-900 C) with in-situ measurements and mechanical testing of the forest during or right after growth, compare reactor architectures, citing papers with DOIs: (1) hot-wall quartz tube furnaces versus cold-wall reactors with a resistively, radiatively or Joule-heated substrate, including designs that preheat the gas separately from the substrate (decoupled precursor and catalyst heating, e.g. Meshot, Plata and Hart 2009) - what differences in forest height, growth rate, density, alignment, quality and termination were reported between hot-wall and cold-wall growth, and why (gas-phase decomposition of ethylene, residence time, temperature gradients); (2) atmospheric versus low-pressure growth of VACNT forests; (3) water-assisted growth (super-growth, Hata and Futaba) and how the water vapor was metered and measured (bubbler, dilution, dew-point hygrometer, ppm levels), and the sensitivity of growth to water and oxygen impurities; (4) automated, robotic or high-throughput CVD systems for CNT growth (AFRL ARES, Robofurnace by Oliver and Hart, AIST, Noda's combinatorial methods and anything since 2016) and how they transferred samples and measured growth in situ (camera or laser height, time-resolved reflectivity, in-situ Raman, X-ray); (5) what these systems could not measure or control. Give typical recipes (temperature, gas flows in sccm, pressure, catalyst thicknesses) where reported.

### catalyst-substrates

Job: `LITERATURE_HIGH` (or `LITERATURE`).

> For growing vertically aligned carbon nanotube forests by thermal CVD, compare catalyst and support preparation methods, citing papers with DOIs: electron-beam or thermal evaporation versus sputtering versus atomic layer deposition (ALD) of the Al2O3 support layer and of the Fe or Fe-oxide catalyst; what is known about ALD Al2O3 supports and ALD iron oxide catalysts for CNT forest growth (forest height, density, catalyst lifetime, Ostwald ripening and subsurface diffusion), and about combinatorial catalyst thickness-gradient libraries (e.g. Noda's combinatorial masked deposition) used to map growth versus catalyst thickness. Also: growth of aligned CNT forests directly on thin stainless steel, Inconel or other metal foils (12-100 micrometers), with and without Al2O3 or other diffusion-barrier layers, the forest heights and densities obtained, and any mechanical testing (bending, indentation) of forests grown on foils. Also: carbon or other chemical vapor infiltration of CNT forests (carbon-nanotube-templated microfabrication, Davis, Jensen and colleagues at BYU) and how infiltration changes forest porosity and mechanics.
