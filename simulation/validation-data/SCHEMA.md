# Dataset format

Every dataset is one CSV file. It opens in any spreadsheet and in pandas with
`pd.read_csv(path, comment="#")`. `check_datasets.py` checks every rule below.

## 1. Header block

Lines starting with `# ` before the column row, one `key: value` per line. Required keys:

| Key | What it holds |
|---|---|
| `dataset` | the id, same as the file name without `.csv` |
| `title` | one line: what the numbers are |
| `serves` | the runs it is for, e.g. `Run 6 (forest mechanics); Run 9 (mesoscale)` |
| `source` | full citation (authors, journal, volume, pages, year), or `multiple (per row)` for compiled tables |
| `doi` | the DOI (no `https://doi.org/`), or a stable URL for a datasheet, or `per row` |
| `location` | figure, table and page in the source (`Fig. 3b, p. 2341`), or `per row` |
| `access` | how the full text was read: `oa` (open copy, say which), `byu-network` (publisher page through the lab Pi), `vendor-page`, `abstract-only`, or `per row` |
| `extraction` | `table-transcribed`, `text-transcribed`, `vector-extracted` (points read from the PDF's vector paths), `digitized-raster` (points picked from a raster image, with the axis calibration stated), `computed` (from a correlation the source gives; say which equation), or `per row` |
| `uncertainty` | the reading uncertainty of the extraction, and any uncertainty the source states |
| `verified` | what was checked against the full text, by whom (run), and when |
| `units` | every column with its unit: `time=s; height=um; curve=-` |

Optional keys: `conditions` (temperature, pressure, gas, catalyst, density, height...), `notes`,
`use` (how a run should use it, and its limits).

## 2. Columns

- Every column appears in `units` (`-` for dimensionless or text).
- Curves: one row per point, with a `curve` column when a figure has several curves.
- Compiled tables (values from several sources): one row per value, with the columns
  `source_key`, `doi`, `location`, `access` and `extraction` on every row, and the header keys set to
  `per row`. `source_key` matches an entry in `references.md`.
- Numbers as plain decimals (no units, no ± inside a cell); uncertainty gets its own column.
- Empty cells mean "not reported", never zero.

## 3. Rules

- Every number is checked against the full text (or the maker's own page or datasheet); a number seen
  only in an abstract is marked `abstract-only` in `access` and is not used as validation without
  saying so.
- No copyrighted PDF and no image of a published figure is committed, unless its license allows it
  (CC BY, with attribution). Re-plots of our own digitized points are fine.
- Agent judgment (for example "density estimated from the stated volume fraction") is written in
  `notes` and marked `agent-derived`.

## 4. Examples

A digitized curve (one source):

```text
# dataset: example2010_compression_fig2a
# title: Engineering stress against strain, flat-punch compression of an as-grown MWCNT forest
# serves: Run 6 (forest mechanics); Run 9 (mesoscale)
# source: A. Author, B. Author, J. Example 12, 345-356 (2010)
# doi: 10.1234/example.2010.001
# location: Fig. 2a, p. 348
# access: oa (author manuscript, institutional repository)
# extraction: vector-extracted (PyMuPDF drawing paths, axes calibrated on the tick marks)
# uncertainty: reading +/-0.3 % of each axis span; the source gives no error bars
# verified: Run 10, 2026-12-11: full text read; plateau stress 0.12 MPa matches the text on p. 349
# conditions: height 860 um; density 0.018 g/cm3 (text p. 347); 25 C; strain rate 1e-3 /s
# units: curve=-; strain=-; stress=MPa
curve,strain,stress
loading,0.0012,0.0051
```

A compiled table (several sources) carries `source_key, doi, location, access, extraction` on every
row, with `source: multiple (per row)` and `doi`, `location`, `access`, `extraction` set to `per row`
in the header.
