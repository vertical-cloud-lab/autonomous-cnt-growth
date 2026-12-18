# Run 8 literature: an Fe/C/H ReaxFF force field for ethylene on Fe catalyst particles

Searched 2026-12-11 by the first attempt of run 8 (its helper threads) and committed by the retry.

| File | What it holds |
|---|---|
| [`survey.md`](survey.md) | The survey: every Fe/C/H ReaxFF set, the ranking for this problem, the tests to run, how MD rates compare with experiment |
| [`reference_values.csv`](reference_values.csv) | 96 DFT and experimental reference values (quantity, system, value, unit, method, DOI, page or table, tag) |
| [`ffield_availability.md`](ffield_availability.md) | Where each parameter file can be obtained, header lines, checksums, what was blocked |
| [`references.md`](references.md) | One entry per source, with the access type and what was checked where |
| [`sources.md`](sources.md) | Every query (299) and download, in order |
| [`zou2012_printed_tables/`](zou2012_printed_tables/) | The Fe parameters Zou et al. 2012 print (Tables 1 to 4), to identify a file's lineage |
| [`edison/`](edison/) | The Edison queries; the key was refused (403), so no Edison output exists |
| [`scripts/`](scripts/) | The search scripts (OpenAlex, Semantic Scholar, Crossref, arXiv, OSTI, Europe PMC, PubMed) and their logs (`querylog.jsonl`, `downloads.jsonl`) |

Local paths in these files: `ffields/files/<name>` is where `../ffields/fetch_ffields.sh` puts the
parameter files (pinned commit, SHA-256 checked). Paths under `/tmp/run8-lit/dl/` were the runner's
copies of open-access full texts, read for the page numbers given; they are not committed (link the
DOI). Nothing here is Edison output.
