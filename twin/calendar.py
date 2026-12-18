"""BYU's staffed calendar for the twin: 8 am to 5 pm, Monday to Friday, minus BYU holidays, for any year.

The operations model (operations/model/staffing.py) reads a dated holiday table for 2027-2028
(operations/data/byu_holidays.csv). The twin runs five to ten years, so it generates the holidays from
BYU's Holidays Policy and checks the result against that table (``check_against_operations``).

Source (read 2026-12-12 22:42 UTC by twin child 1, plain fetch):
  BYU Holidays Policy, https://policy.byu.edu/view/holidays-policy (approved 14 Mar 2022): "New Year's Day
  (2 workdays) Martin Luther King Jr. Day (third Monday of January) Presidents' Day (third Monday of February)
  Memorial Day (last Monday of May) Juneteenth (June 19) Independence Day (July 4) Pioneer Day (July 24)
  Labor Day (first Monday of September) Thanksgiving (2 workdays - Thursday and Friday) Christmas Day
  (2 workdays)".

Observed days when a holiday falls on a weekend or needs two workdays: HR's Holiday Procedures
(https://hrs.byu.edu/holiday-procedures) and staff schedule (https://hrs.byu.edu/holiday-schedule) answer
403 to the runner; the rules below are inferred from the dates the operations run read from those pages and
the catalog (operations/sources.md rows 25 to 32):
  * a one-day holiday on a Saturday is observed the Friday before, on a Sunday the Monday after
    (2027: Juneteenth Fri Jun 18, Independence Mon Jul 5, Pioneer Fri Jul 23);
  * Christmas and New Year's take two workdays: Thursday and Friday when the day is a Friday or Saturday
    (2026 Christmas Dec 24-25; 2027 Christmas Dec 23-24 and New Year's Dec 30-31), Monday and Tuesday when it
    is a Sunday or Monday (HR: "when the holiday falls on a Monday, Monday and Tuesday are observed"; Sunday
    is an ASSUMPTION), and the day before plus the day when it is a Tuesday to Thursday (ASSUMPTION:
    Christmas Eve and Christmas Day, New Year's Eve and New Year's Day).
No campus closure between Christmas and New Year's (operations/sources.md).
"""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

H_DAY = 24.0
ROOT = Path(__file__).resolve().parents[1]
OPS_HOLIDAYS = ROOT / "operations" / "data" / "byu_holidays.csv"
SOURCE = ("BYU Holidays Policy, https://policy.byu.edu/view/holidays-policy (approved 14 Mar 2022), read "
          "2026-12-12 22:42 UTC; weekend and two-workday rules inferred from operations/sources.md rows 25-32 "
          "(HR's holiday schedule and procedures, BYU academic calendar 2027-2028)")


def _nth_weekday(year, month, weekday, n):
    d = dt.date(year, month, 1)
    d += dt.timedelta(days=(weekday - d.weekday()) % 7)
    return d + dt.timedelta(weeks=n - 1)


def _last_weekday(year, month, weekday):
    d = dt.date(year + (month == 12), month % 12 + 1, 1) - dt.timedelta(days=1)
    return d - dt.timedelta(days=(d.weekday() - weekday) % 7)


def _one_day(d: dt.date) -> dt.date:
    if d.weekday() == 5:
        return d - dt.timedelta(days=1)
    if d.weekday() == 6:
        return d + dt.timedelta(days=1)
    return d


def _two_days(d: dt.date) -> tuple[dt.date, dt.date]:
    wd = d.weekday()
    if wd == 4:                      # Friday: Thursday and Friday
        return d - dt.timedelta(days=1), d
    if wd == 5:                      # Saturday: Thursday and Friday before
        return d - dt.timedelta(days=2), d - dt.timedelta(days=1)
    if wd == 6:                      # Sunday: Monday and Tuesday after (assumption)
        return d + dt.timedelta(days=1), d + dt.timedelta(days=2)
    if wd == 0:                      # Monday: Monday and Tuesday (HR)
        return d, d + dt.timedelta(days=1)
    return d - dt.timedelta(days=1), d   # Tuesday to Thursday: the eve and the day (assumption)


def byu_holidays(year: int) -> dict[dt.date, str]:
    """BYU's observed staff holidays tied to `year` (New Year's of `year` may fall in late December of the year
    before; it is returned under `year`)."""
    out: dict[dt.date, str] = {}
    for d in _two_days(dt.date(year, 1, 1)):
        out[d] = "New Year's Day"
    out[_nth_weekday(year, 1, 0, 3)] = "Martin Luther King Jr. Day"
    out[_nth_weekday(year, 2, 0, 3)] = "Presidents' Day"
    out[_last_weekday(year, 5, 0)] = "Memorial Day"
    out[_one_day(dt.date(year, 6, 19))] = "Juneteenth"
    out[_one_day(dt.date(year, 7, 4))] = "Independence Day"
    out[_one_day(dt.date(year, 7, 24))] = "Pioneer Day"
    out[_nth_weekday(year, 9, 0, 1)] = "Labor Day"
    th = _nth_weekday(year, 11, 3, 4)
    out[th] = "Thanksgiving"
    out[th + dt.timedelta(days=1)] = "Thanksgiving (Friday)"
    for d in _two_days(dt.date(year, 12, 25)):
        out[d] = "Christmas"
    return out


def holidays_between(d0: dt.date, d1: dt.date) -> dict[dt.date, str]:
    out = {}
    for y in range(d0.year - 1, d1.year + 2):
        for d, n in byu_holidays(y).items():
            if d0 <= d <= d1:
                out[d] = n
    return out


def check_against_operations(path: Path = OPS_HOLIDAYS) -> dict:
    """Compare the generated holidays with the operations run's dated table (2027-11 to 2029-01)."""
    rows = list(csv.DictReader(open(path, newline="")))
    table = {dt.date.fromisoformat(r["date"]) for r in rows}
    d0, d1 = min(table), max(table)
    gen = set(holidays_between(d0, d1))
    return dict(table_days=len(table), generated_days=len(gen), missing=sorted(str(d) for d in table - gen),
                extra=sorted(str(d) for d in gen - table), span=(str(d0), str(d1)))


class Calendar:
    """Staffed hours on a clock in hours from day 0 at 00:00 (``start`` must be a Monday)."""

    def __init__(self, start: dt.date, n_days: int, start_h: float = 8.0, end_h: float = 17.0,
                 extra_days: int = 120):
        if start.weekday() != 0:
            raise ValueError("day 0 must be a Monday")
        self.start = start
        self.start_h, self.end_h = start_h, end_h
        n = n_days + extra_days
        self.holidays = holidays_between(start, start + dt.timedelta(days=n))
        self.staffed_day = [((start + dt.timedelta(days=i)).weekday() < 5
                             and (start + dt.timedelta(days=i)) not in self.holidays) for i in range(n)]
        self.n = n

    def date(self, t_h: float) -> dt.date:
        return self.start + dt.timedelta(days=int(t_h // H_DAY))

    def is_staffed(self, t_h: float) -> bool:
        d = int(t_h // H_DAY)
        m = t_h - d * H_DAY
        return 0 <= d < self.n and self.staffed_day[d] and self.start_h <= m < self.end_h

    def next_staffed(self, t_h: float) -> float:
        """Earliest time >= t_h at which a person is present."""
        d = int(t_h // H_DAY)
        m = t_h - d * H_DAY
        while d < self.n:
            if self.staffed_day[d]:
                if m < self.start_h:
                    return d * H_DAY + self.start_h
                if m < self.end_h:
                    return d * H_DAY + m
            d += 1
            m = 0.0
        return float(self.n * H_DAY)

    def window_end(self, t_h: float) -> float:
        """End of the staffed window containing t_h (t_h itself if not staffed)."""
        if not self.is_staffed(t_h):
            return t_h
        return int(t_h // H_DAY) * H_DAY + self.end_h

    def work(self, t_h: float, hours: float) -> tuple[float, float]:
        """A person's task of `hours` that starts at the first staffed time >= t_h, pauses at 5 pm and resumes
        the next staffed morning. Returns (start, finish)."""
        s = self.next_staffed(t_h)
        left, t = hours, s
        for _ in range(10000):
            e = self.window_end(t)
            if t + left <= e + 1e-12:
                return s, t + left
            left -= e - t
            t = self.next_staffed(e + 1e-9)
        return s, t

    def last_window_end(self, t_h: float) -> float:
        d = int(t_h // H_DAY)
        for dd in range(min(d, self.n - 1), -1, -1):
            if self.staffed_day[dd]:
                e = dd * H_DAY + self.end_h
                if e <= t_h:
                    return e
        return 0.0

    def staffed_hours(self, t0_h: float, t1_h: float) -> float:
        tot = 0.0
        for d in range(max(0, int(t0_h // H_DAY)), min(self.n, int(t1_h // H_DAY) + 1)):
            if not self.staffed_day[d]:
                continue
            a, b = d * H_DAY + self.start_h, d * H_DAY + self.end_h
            tot += max(0.0, min(b, t1_h) - max(a, t0_h))
        return tot


if __name__ == "__main__":
    import json
    print(json.dumps(check_against_operations(), indent=1))
    for y in (2028, 2029, 2030):
        print(y, sorted((str(d), n) for d, n in byu_holidays(y).items()))
