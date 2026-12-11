# Query log: md-mesoscale (Run 10 helper, 2026-12-11)

All requests by plain `curl` with a generic user agent, no sign-in, no email, no Google Scholar, no proxy.
Downloads went to `/tmp/run10/dl/md-mesoscale/` (outside the repo) and were read with `pdftotext`
and PyMuPDF. Times UTC.

| Time | Engine / API | Query | Hits | Kept |
|---|---|---|---|---|
| 05:32 | OSTI API | `records/1081572` | 1 | Zou 2012 record; full-text link `servlets/purl/1081572` |
| 05:33 | OSTI | `servlets/purl/1081572` (PDF) | 1 | published 11-page PDF; read in full; Figs. 3-5 are vector graphics, extracted with `digitize_zou2012.py` |
