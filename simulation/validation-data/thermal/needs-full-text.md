# Needs full text or a browser fetch: thermal

Pages and papers the runner could not read, with the exact number needed. Priority: high (Run 1 needs it
for a limit), medium (a property where another source exists), low (cross-check only).

## Parent thread (part ratings)

- **high** Omega (Dwyer Omega) SMPW-K-F product page, https://www.dwyeromega.com/en-us/miniature-thermocouple-connectors/SMPW-SMP-HMP-HMPW/p/SMPW-K-F
  (curl 403 on dwyeromega.com, omega.com and omega.co.uk, 2026-12-11). Needed for REQ-515: the "Operating Temperature, Max" and
  "Min" values in the specification table, and any note about discoloration between 150 and 180 C; also, on the family page
  https://www.dwyeromega.com/en-us/miniature-thermocouple-connectors/p/SMPW-SMP-HMP-HMPW , the SMPW (glass-filled nylon)
  temperature range and whether the 220 C figure is an "ambient" or a short-term rating.
- **medium** Chemours Viton technical information (viton.com returns 403 to curl): the Viton selection guide or technical
  bulletin that gives the continuous service temperature of standard Viton A/B/GF compounds and the service life in hours
  at elevated temperature (e.g. at 204, 232, 260, 288 and 316 C), with its page. Start from https://www.viton.com/en/products
  and its "Technical Information" downloads. Parker ORD 5700 (read in full) already gives 204 C for FKM; this is a cross-check.
- RESOLVED 05:44 UTC by Run 10's main thread (lab-browser-values.md): the Omega SMPW-K-F item above; cited as Omega_SMPWKF_page in part_ratings_compiled.csv.
