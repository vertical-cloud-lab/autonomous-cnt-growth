# Edison literature tasks: Run 4 (structural FEA and modal analysis)

**Status (2026-12-11, 05:50 UTC): not run.** Edison refused the repository's API key at login
(`403 {"detail":"Forbidden"}` from `POST /auth/login`, edison-client 0.19.0 on Python 3.12.16), as it did for
Run 11 the same morning and on 2026-12-09. No task was created; nothing in this folder is Edison output.
The key was read from the environment and never printed.

The four queries are in [`edison_submit.py`](edison_submit.py) (`QUERIES`): vibration criteria for sensitive
equipment, T-slot joint stiffness and frame damping, cobot collision and hand-off forces with ISO/TS 15066, and
measured floor vibration in laboratory buildings. Once the key is renewed:

    EDISON_PLATFORM_API_KEY=... python simulation/structural/literature/edison/edison_submit.py submit
    EDISON_PLATFORM_API_KEY=... python simulation/structural/literature/edison/edison_submit.py wait

`wait` is one blocking foreground loop (`get_task` and `time.sleep(240)`) and writes every task's full record,
trajectory included, to `results/`. Until then the manual searches in `../` carry the literature.
