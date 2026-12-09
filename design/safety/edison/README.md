# Edison queries for the safety and shared-use work

Two literature queries were written for this task (issue 25) and **not run**: on 2026-12-09 at
07:51 UTC the Edison API answered `403 Forbidden` at `/auth/login` (edison-client
from PyPI in a Python 3.12 venv; the key was present in the environment, checked by length only).
The manual searches in [`../sources.md`](../sources.md) stand in for them.

| Folder | Query |
|---|---|
| [`gas-safety/`](gas-safety/query.txt) | hydrogen and ethylene CVD safety, gas detection, exhaust, CNT exposure, autonomous-lab safety |
| [`shared-use/`](shared-use/query.txt) | remote and shared access models for instruments and self-driving labs |

To run them later (a follow-up run with a working key): submit each `query.txt` as a
`JobNames.LITERATURE` task, poll in one foreground call (CLAUDE.md, "Edison Scientific"), and
commit every artifact next to its query.
