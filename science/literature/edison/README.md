# Edison literature jobs for the science case (issue 17)

| File | What |
|---|---|
| [`queries.json`](queries.json) | The four queries: open questions in forest growth (LITERATURE_HIGH), precedent autonomous CNT systems (LITERATURE_HIGH), mechanics and porosity (LITERATURE_HIGH), and integrated growth plus mechanical testing (PRECEDENT) |
| [`run_edison.py`](run_edison.py) | `submit`, `wait` (one blocking foreground call) and `fetch` (writes `<slug>/task.json` and `<slug>/answer.md`) |

## Status

- **2026-12-09 07:47 to 07:51 UTC:** not submitted. `POST /auth/login` on
  `https://api.platform.edisonscientific.com` returned `403 {"detail":"Forbidden"}` for
  `EDISON_PLATFORM_API_KEY` on five tries over four minutes (the key is set; its value was never printed).
  The literature in [`../../bibliography.md`](../../bibliography.md) therefore comes from manual searches
  only (logged in [`../sources.md`](../sources.md)).
- **2026-12-09 08:44 to 08:47 UTC:** retried; still not submitted. Constructing `EdisonClient` sends no
  request, so an early "login ok" was a false positive; the first real call (`create_task`, then
  `check_credentials`) returned 403 Forbidden on `POST /auth/login` four more times. `run_edison.py`
  now checks the credentials before submitting. The key may lack access to the platform, or the
  endpoint may refuse this runner; whoever holds the Edison account should check it, then a later run
  submits the queries and compares Edison's answers with [`../../questions.md`](../../questions.md).
- `edison-client` 0.11.1 does not import on the runner's Python 3.14 (`ldp` needs `lmi.config`, which the
  resolvable `fhlmi` lacks). It works in a Python 3.12 environment:

```bash
pip install uv && uv venv -p 3.12 /tmp/ed312 && VIRTUAL_ENV=/tmp/ed312 uv pip install edison-client
cd science/literature/edison && /tmp/ed312/bin/python run_edison.py submit
/tmp/ed312/bin/python run_edison.py wait    # one foreground call, timeout 3600000 ms
/tmp/ed312/bin/python run_edison.py fetch   # then commit every <slug>/ folder
```
