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
  only (logged in [`../sources.md`](../sources.md)). Retried later in the session; see the work log.
- `edison-client` 0.11.1 does not import on the runner's Python 3.14 (`ldp` needs `lmi.config`, which the
  resolvable `fhlmi` lacks). It works in a Python 3.12 environment:

```bash
pip install uv && uv venv -p 3.12 /tmp/ed312 && VIRTUAL_ENV=/tmp/ed312 uv pip install edison-client
cd science/literature/edison && /tmp/ed312/bin/python run_edison.py submit
/tmp/ed312/bin/python run_edison.py wait    # one foreground call, timeout 3600000 ms
/tmp/ed312/bin/python run_edison.py fetch   # then commit every <slug>/ folder
```
