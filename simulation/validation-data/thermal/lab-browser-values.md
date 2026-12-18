# Values read through the lab Pi's browser (Run 10 main thread)

Pages that return 403 to the runner, opened in the headed browser on BYU's network (no sign-in).
Cite these as access `vendor-page`.

## Omega (DwyerOmega) SMPW-K-F, read 2026-12-11 05:44 UTC

- Product page https://www.dwyeromega.com/en-us/miniature-thermocouple-connectors/SMPW-SMP-HMP-HMPW/p/SMPW-K-F,
  "Product Specs" table: Materials "Glass-Filled Nylon"; Operating Temperature, Max "180 °C";
  Operating Temperature, Min "-29 °C"; lead time 8 weeks, $5.63 each (page as shown).
- Spec sheet linked from that page, `SMPW_SMP_HMP_HMPW.pdf` (2 pages, PDF created 2023-01-04), p. 1:
  "Connectors Type SMPW Glass Filled Nylon -29 to 180°C (-20 to 356°F) Service Temperature";
  "Type HMPW Liquid Crystal Polymer -29 to 260°C (-20 to 500°F) Service Temperature";
  "Note: SMPW only. Minor discoloration of connector may occur between 150°C (302°F) and 180°C (356°F).
  Electrical properties are not affected." No 220 C figure appears on either page.
- For the integration pass (REQ-515): the same family's HMPW-K-F (liquid crystal polymer) is rated to
  260 C, 80 C above the SMPW, if Run 1 finds the plug near its 180 C limit (agent-proposed).

## Chemours Viton service-life table: not found on the maker's site (2026-12-11 05:50 UTC)

viton.com opened in the lab browser, but the selection guide with the hours-at-temperature table was
not reachable from the products page within the time box. The copies a web search finds are
third-party re-uploads (SlideShare, Scribd), not used here. Parker's O-ring Handbook (ORD 5700)
stays the source for FKM limits.
