# Evaporator throughput and cost against buying

Written by `design/substrate/throughput.py`. Assumptions are marked in the script; the first build measures the batch steps.

**Demand:** 22.1 runs a day at 65.29 min a run, one coupon a run, so 154 coupons a week at most (8,028 a year).

**Batch:** 8 carriers (7 coupons and 1 witness), 71 min door to door:

| Step | Minutes |
|---|---|
| robot loads the carriers | 8.0 |
| rough the load lock | 3.0 |
| gate open, pump down | 12.0 |
| tray in | 1.0 |
| Al2O3 source to rate | 3.0 |
| Al2O3, 8 coupons | 10.0 |
| Fe source to rate | 3.0 |
| Fe, 8 coupons | 15.3 |
| source cools | 5.0 |
| tray out | 1.0 |
| vent the load lock | 2.0 |
| robot unloads the carriers | 8.0 |

**Supply:** 989 coupons a week if it ran around the clock, 6.4 times the demand. Meeting the demand takes 22 batches and 26 h of evaporator time a week, and 9.7 h of robot time (loading, unloading and flipping). It replaces about 4.6 person-hours a week of cleanroom work (operations' H05 at 15 mm coupons).

**Cost per coupon in house:** $1.20 to $3.99 (bare prime Si, cut by hand or at a shared dicing saw, source material and crystals), before the evaporator's capital.

| Route (15 x 15 mm coupon) | $ a coupon | $ a year at the demand | In-house saving a year | Payback (years) |
|---|---|---|---|---|
| A. Self-run e-beam at a university nanofab (Utah), scribe and cleave in own lab | $2.80 to $4.00 | $22,479 to $32,113 | -$9,542 to $22,517 | BOM not written |
| B. Self-run e-beam and dicing saw at Utah | $4.30 to $6.40 | $34,521 to $51,380 | $2,500 to $41,785 | BOM not written |
| C. Mail-in (staff-run) e-beam and dicing at Utah | $9.00 to $12.00 | $72,254 to $96,338 | $40,233 to $86,743 | BOM not written |

Labor, travel and the evaporator's own upkeep are left out of both sides; the bought routes also fix each wafer's Fe thickness weeks ahead, which is the reason to build (README section 3).
