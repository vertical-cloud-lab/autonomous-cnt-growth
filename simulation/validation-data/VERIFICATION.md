# Spot-checks by Run 10's main thread

The topic folders were gathered by five helper threads of Run 10 working in parallel. Each recorded
its own verification in every file's `verified` line. This log is the second check: values re-read
by the main thread from the full text, independently of the helper, before each push.

| Time (UTC) | Dataset | What was re-read | Access | Result |
|---|---|---|---|---|
| 05:44 | `infiltration/sypherd2019_infiltration_matrix.csv` | 13 of 47 rows of Table 2.1 (thesis p. 12, PDF p. 19), every column: the four printed rows of 850 C / 311 sccm, the 900 C / 396.5 sccm / 45 min row, 800 and 950 C at 492.4 sccm, the 492.4 sccm rows at 45 and 70 min, and the 150 min row | byu-network (ScholarsArchive PDF through the lab Pi's browser; SHA-256 begins cb0c83ca) | all printed values match. The helper's transposition of the printed temperature and time labels is kept in separate columns; its evidence (the thesis's Fig. 2.7, the text on pp. 13 and 23, and Snow 2020's table of the same beams) was not re-checked here |
| 05:41 | `vibration/amick2005_vibration_criteria.csv` | all rows (Tables 1 to 3) | oa (reprint through the lab Pi's browser) | written by the main thread from the PDF text and a render of Table 2 |
