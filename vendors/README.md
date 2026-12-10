# Vendors: landscape, vendor table and inquiry drafts

**Status (2026-12-09):** first pass done for CVD systems and hot zones, nanoindentation, in-situ
optics, robots, and gas handling and safety. 57 inquiry drafts are waiting for Sterling to review
and send; none has been sent, and no quote has come back.

| File | What it is |
|---|---|
| [`landscape.md`](landscape.md) | The answer to issue 26: what each vendor sells, price bands, lead times, precedent, origin, interfaces, where vendors stop, and the send order |
| [`vendors.csv`](vendors.csv) | One row per vendor (85), each price and lead time with its basis and date; the source for the tables in `landscape.md` |
| [`lookups/`](lookups/) | The research notes behind every row, with dated sources |
| [`decisions.csv`](../decisions/decisions.csv) | DEC-901 to DEC-909: format, what the drafts ask, prices, reply dates, which vendors get drafts, send order, generated tables |
| [`worklog.md`](worklog.md) | What each session did, found and left open |
| [`check_vendors.py`](check_vendors.py) | The checker for all of the above |
| [`../outreach/vendors/`](../outreach/vendors/) | The drafts, `<NN>-<vendor>.txt`, numbered by category (CVD 01 to 11, nanoindentation 12 to 24, in-situ optics 25 to 44, robots 45 to 47, gas 48 to 57) |

## How to change things

- Edit `vendors.csv` and the drafts directly; they are the sources. A new draft takes the next free
  number and a row in `vendors.csv` with that number and path.
- When a quote comes back, record it in `bom/quotes/` (bom-and-sourcing skill), change the row's
  `price_basis` to `quote`, and keep any price marked confidential out of the repo.
- Then regenerate the landscape's tables (never edit them by hand):

  ```bash
  python vendors/check_vendors.py --write-tables
  ```

## Checks that must pass

```bash
python vendors/check_vendors.py             # table, drafts and landscape agree; exits 1 on any error
python vendors/check_vendors.py --selftest  # every planted fault is caught
cringe-filter lint --context email outreach/vendors/*.txt   # no errors (length warnings are expected)
```
