"""Staffed hours for the operations model: 8 am to 5 pm, Monday to Friday, minus BYU's holidays.

Times are minutes from 00:00 on 1 January of the model year. A person can start or continue work only
inside a staffed window; `work()` returns when a task of a given length finishes if it pauses at 5 pm and
resumes at the next staffed 8 am. The holiday list is `operations/data/byu_holidays.csv` (dates with the
BYU page each came from).
"""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

DAY = 1440.0
HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"


def load_holidays(year: int, path: Path = DATA / "byu_holidays.csv") -> dict[dt.date, str]:
    """BYU holidays (no staff) in `year` and the first weeks of the next one, from the data table."""
    out = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            d = dt.date.fromisoformat(r["date"])
            if d.year in (year, year + 1):
                out[d] = r["name"]
    return out


class Staffing:
    def __init__(self, year: int, holidays: dict[dt.date, str] | None = None, start_h: float = 8.0,
                 end_h: float = 17.0, extra_days: int = 60):
        self.year = year
        self.d0 = dt.date(year, 1, 1)
        self.ndays = (dt.date(year + 1, 1, 1) - self.d0).days
        self.holidays = load_holidays(year) if holidays is None else holidays
        self.start = start_h * 60.0
        self.end = end_h * 60.0
        n = self.ndays + extra_days
        self.staffed_day = []
        for i in range(n):
            d = self.d0 + dt.timedelta(days=i)
            self.staffed_day.append(d.weekday() < 5 and d not in self.holidays)

    # --- queries ---------------------------------------------------------------------------------
    def date(self, t: float) -> dt.date:
        return self.d0 + dt.timedelta(days=int(t // DAY))

    def is_staffed(self, t: float) -> bool:
        d = int(t // DAY)
        m = t - d * DAY
        return 0 <= d < len(self.staffed_day) and self.staffed_day[d] and self.start <= m < self.end

    def next_staffed(self, t: float) -> float:
        """Earliest time >= t at which a person is present."""
        d = int(t // DAY)
        m = t - d * DAY
        while d < len(self.staffed_day):
            if self.staffed_day[d]:
                if m < self.start:
                    return d * DAY + self.start
                if m < self.end:
                    return d * DAY + m
            d += 1
            m = 0.0
        return float("inf")

    def window_end(self, t: float) -> float:
        """End of the staffed window containing t (t must be staffed)."""
        d = int(t // DAY)
        return d * DAY + self.end

    def work(self, t: float, minutes: float) -> tuple[float, float]:
        """(start, finish) of `minutes` of person work requested at t, done only in staffed hours."""
        s = self.next_staffed(t)
        left = minutes
        cur = s
        while left > 1e-9:
            cur = self.next_staffed(cur)
            if cur == float("inf"):
                return s, cur
            avail = self.window_end(cur) - cur
            if avail >= left:
                return s, cur + left
            left -= avail
            cur = self.window_end(cur)
        return s, cur

    def staffed_minutes_between(self, a: float, b: float) -> float:
        tot = 0.0
        cur = a
        while cur < b:
            cur = self.next_staffed(cur)
            if cur >= b:
                break
            e = min(self.window_end(cur), b)
            tot += e - cur
            cur = e
        return tot

    def staffed_days(self) -> list[int]:
        return [i for i in range(self.ndays) if self.staffed_day[i]]

    def gaps(self) -> list[tuple[float, float]]:
        """Every unstaffed stretch in the year: (start, end) minutes, from one window's end to the next start."""
        out = []
        days = [i for i in range(len(self.staffed_day)) if self.staffed_day[i]]
        for a, b in zip(days, days[1:]):
            if a >= self.ndays:
                break
            out.append((a * DAY + self.end, b * DAY + self.start))
        return out
