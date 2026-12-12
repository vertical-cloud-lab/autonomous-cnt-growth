# Sample hotel sizing (2028, BYU calendar)

Runs between the 4:30 pm restock before an unstaffed stretch and the 8:30 am restock after it, plus the 2 carriers out at the growth tray and indenter. Cycle times: pick_100C 51.84 min, pick_60C 65.29 min, pick_50C 71.35 min; base case pick_60C.

| Unstaffed stretch | How many in the year | Longest (h) | Dates | Pockets needed at pick_100C / pick_60C / pick_50C |
|---|---|---|---|---|
| four-day break | 3 | 112.0 | 2028-11-22 to 2028-11-27 | 132 / 105 / 97 |
| three-day weekend | 6 | 88.0 | 2028-01-14 to 2028-01-18 | 104 / 83 / 77 |
| weekend | 44 | 64.0 | 2028-01-07 to 2028-01-10 | 77 / 61 / 56 |
| overnight | 196 | 16.0 | 2028-01-03 to 2028-01-04 | 21 / 17 / 16 |

| Hotel sized for | Pockets | Carriers (with a swap set) | Carrier cost | Footprint options (along the bench x toward the robot) |
|---|---|---|---|---|
| weekend | 61 | 124 | $4,960 to $14,880 | 3 copies of the 24-pocket plate side by side along the bench: 1330 x 334 mm; 2 x 2 copies of the 24-pocket plate (two rows, one behind the other): 880 x 688 mm; one plate of 4 x 16 pockets: 1090 x 334 mm |
| three-day weekend | 83 | 168 | $6,720 to $20,160 | 4 copies of the 24-pocket plate side by side along the bench: 1780 x 334 mm; 2 x 2 copies of the 24-pocket plate (two rows, one behind the other): 880 x 688 mm; one plate of 4 x 21 pockets: 1420 x 334 mm |
| four-day break | 105 | 212 | $8,480 to $25,440 | 5 copies of the 24-pocket plate side by side along the bench: 2230 x 334 mm; 3 x 2 copies of the 24-pocket plate (two rows, one behind the other): 1330 x 688 mm; one plate of 4 x 27 pockets: 1816 x 334 mm |

Today's hotel: 24 pockets on one plate, 430 mm along the bench x 334 mm toward the robot.

Longest unstaffed stretches:

- 2028-11-22 to 2028-11-27: 112.0 h, pick_100C 130 runs, pick_60C 103 runs, pick_50C 95 runs
- 2028-12-22 to 2028-12-27: 112.0 h, pick_100C 130 runs, pick_60C 103 runs, pick_50C 95 runs
- 2028-12-29 to 2029-01-03: 112.0 h, pick_100C 130 runs, pick_60C 103 runs, pick_50C 95 runs
- 2028-01-14 to 2028-01-18: 88.0 h, pick_100C 102 runs, pick_60C 81 runs, pick_50C 75 runs
- 2028-02-18 to 2028-02-22: 88.0 h, pick_100C 102 runs, pick_60C 81 runs, pick_50C 75 runs
- 2028-05-26 to 2028-05-30: 88.0 h, pick_100C 102 runs, pick_60C 81 runs, pick_50C 75 runs
- 2028-06-16 to 2028-06-20: 88.0 h, pick_100C 102 runs, pick_60C 81 runs, pick_50C 75 runs
- 2028-07-21 to 2028-07-25: 88.0 h, pick_100C 102 runs, pick_60C 81 runs, pick_50C 75 runs
