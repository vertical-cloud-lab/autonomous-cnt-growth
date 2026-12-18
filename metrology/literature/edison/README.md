# Edison: not available to this run

The literature-search skill asks for an Edison literature job next to the manual searches. This run
(PR 70, ping F-metrology, 2026-12-12) could not start one:

| Time (UTC, 2026-12-12) | Attempt | Result |
|---|---|---|
| about 21:00 | `python -I edison_tasks.py submit --out metrology/literature/edison` (`EdisonClient(api_key=EDISON_PLATFORM_API_KEY)`, `JobNames.LITERATURE`) | `POST /auth/login` returned HTTP 403 Forbidden, as on 2026-12-09 (`design/growth/edison/README.md`) |

No task ran, so there are no trajectories or artifacts to commit. The metrology survey rests on the
manual searches listed in [`../../research/`](../../research/) (maker pages, application notes, papers
read through OpenAlex, Crossref, arXiv and the publishers, BYU pages read through the lab Pi), each
claim with its source.

**For Sterling:** the key in this repo's secrets is refused at login; it needs regenerating on the Edison
platform. A follow-up run can then submit the two queries in [`queries.md`](queries.md) with
`python -I edison_tasks.py submit --out metrology/literature/edison` and `wait`, and commit the artifacts here.
