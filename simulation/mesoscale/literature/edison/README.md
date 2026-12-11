# Edison queries (not run)

[`queries.md`](queries.md) holds four literature queries for Edison Scientific (forest mechanics models,
measured forest moduli, growth-termination models, in-situ discrimination). [`edison_tasks.py`](edison_tasks.py)
submits them and waits in one blocking loop, as the project's CLAUDE.md requires.

On 2026-12-11 at about 05:40 UTC the platform refused this run's key at login (HTTP 403), as it did for
runs 2, 4, 7 and 11 of the same wave, so no task ids exist and no trajectories were fetched. The
literature in [`../`](../) was done by manual search instead (OpenAlex, Crossref, Semantic Scholar,
arXiv, publisher pages through the lab Pi; Google Scholar showed a captcha on its first query and was
dropped). A later run with a working key, from the repository root:
`python -I simulation/mesoscale/literature/edison/edison_tasks.py submit --out simulation/mesoscale/literature/edison`,
then the same with `wait` and `fetch`, and commit every trajectory's artifacts here.
