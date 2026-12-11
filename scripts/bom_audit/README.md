# BOM audit readers (issue 51)

How the 2026-12-11 audit read every BOM line's vendor page. Nothing here orders, signs in, fills a form or
contacts a vendor; the raw page text stays in `/tmp` and only the facts read from it (price, pack, stock or
lead-time text, URL, date) are written back to the subsystem BOMs.

```bash
python scripts/bom_audit/worklist.py > /tmp/audit/worklist.tsv          # one row per line, with how to read it
python scripts/bom_audit/plain_loop.py /tmp/audit/worklist.tsv /tmp/audit/pages      # pages a plain fetch reads
python scripts/bom_audit/read_loop.py /tmp/audit/worklist.tsv browser-local :98 /tmp/audit/pages  # McMaster, Thorlabs
python scripts/bom_audit/read_loop.py /tmp/audit/worklist.tsv browser-pi :99 /tmp/audit/pages     # through the Pi
python scripts/bom_audit/parse_pages.py /tmp/audit/worklist.tsv /tmp/audit/pages > /tmp/audit/reads.csv
```

- **Which reader.** A plain fetch first (MTI, Accu-Glass, Alicat's store, Edmund, Swagelok's catalog, TRC and the
  rest). McMaster-Carr and Thorlabs render their prices with JavaScript, so a plain headed Chrome on the runner
  reads them. Lesker, DigiKey, AutomationDirect, Dwyer Omega, Agilent, Zoro, Kele, TA Instruments and
  laboratory-equipment.com refuse the runner (403, a timeout or a login redirect) and are read in a plain headed
  Chrome sent through the CubXL Pi (blocked-site-search skill; `scripts/lesker_vacucad/rig.sh start`).
- **How a page is read.** `grab.sh` types the URL into the address bar with `xdotool`, waits, clicks the page's
  left margin, selects all and copies; the clipboard is the page text. No Playwright, CDP or remote debugging.
  Pages are read one at a time, 3 to 6 s apart. A captcha or access-denied page is logged and skipped, and two
  in a row stop that host for the run.
- **What is recorded.** The list price at the BOM quantity (and the pack size and price breaks the page shows),
  the stock or lead-time text exactly as shown ("Delivers Monday", "In Stock", "908 Available", "Log in or
  Register to view price"), the URL and the date, in the BOM's `verified_url`, `verified_date`, `price_breaks`
  and `lead_time_basis` columns.
