# Edison: one minimal login test (integration pass, 2026-12-11)

Runs 1 to 11 of the simulation wave all got HTTP 403 from Edison. This pass tested it once, at
10:36:55 UTC, with [`probe_login.py`](probe_login.py) (run as `python -I probe_login.py`; it prints
status codes and response text only, never the key). Result: [`login_test_2026-12-11.json`](login_test_2026-12-11.json).

| Request | Status | Body | Served by |
|---|---|---|---|
| `POST /auth/login` with the repository's `EDISON_PLATFORM_API_KEY` (`{"api_key": ...}`, as `edison-client` 0.19.0 sends it) | **403 Forbidden** | `{"detail":"Forbidden"}` (JSON) | Google Frontend |
| Control: the same request with a made-up key (`not-a-real-key`) | 403 Forbidden | `{"detail":"Forbidden"}` (JSON) | Google Frontend |
| Control: `GET /docs` | 404 | JSON | |

What this shows:

- The service is reachable from the runner and answers from the application (a JSON body, not a
  firewall or captcha page), at the address `edison-client` uses by default (`Stage.PROD`).
- The secret is set and has no stray whitespace or newline around it.
- **The repository's key gets exactly the same answer as a made-up key.** So Edison does not accept
  it as a key: it is expired, revoked, or issued for another account or environment. A network block
  is unlikely, since the server answers normally, but only a test from another network can rule it out.

**For Sterling:** check the key on the Edison platform (or create a new one), test it once from your
own machine, and update the `EDISON_PLATFORM_API_KEY` secret. Each run's queries are committed for a
follow-up run (for example `simulation/validation-data/edison/edison_tasks.py`,
`simulation/cfd/literature/edison/`, `simulation/gas-chemistry/edison/`).
