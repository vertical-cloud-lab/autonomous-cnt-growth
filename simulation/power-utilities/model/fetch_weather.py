"""Download ten years of hourly weather for Provo, Utah (BYU campus) from the Open-Meteo historical
weather API (ERA5-based reanalysis; data CC BY 4.0, https://open-meteo.com/) and save it gzipped.

    python simulation/power-utilities/model/fetch_weather.py   # writes data/provo_hourly_2015-2024.csv.gz

Used by hvac.py for the make-up air load of the instrument's 750 cfm of exhaust (REQ-931).
"""
from __future__ import annotations

import csv
import gzip
import json
import time
import urllib.request
from pathlib import Path

LAT, LON = 40.2338, -111.6585   # BYU campus, Provo, Utah (Eyring Science Center area)
START, END = "2015-01-01", "2024-12-31"
OUT = Path(__file__).resolve().parents[1] / "data" / "provo_hourly_2015-2024.csv.gz"
URL = ("https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date={s}"
       "&end_date={e}&hourly=temperature_2m,dew_point_2m,relative_humidity_2m,surface_pressure"
       "&timezone=America%2FDenver")


def main() -> None:
    rows = []
    meta = {}
    for year in range(int(START[:4]), int(END[:4]) + 1):
        url = URL.format(lat=LAT, lon=LON, s=f"{year}-01-01", e=f"{year}-12-31")
        for attempt in range(6):
            try:
                with urllib.request.urlopen(url, timeout=120) as r:
                    d = json.load(r)
                break
            except Exception as e:  # noqa: BLE001  (transient TLS timeouts seen on the runner)
                print(year, "retry", attempt + 1, type(e).__name__)
                time.sleep(10 * (attempt + 1))
        else:
            raise SystemExit(f"could not fetch {year}")
        meta = {k: d[k] for k in ("latitude", "longitude", "elevation", "timezone")}
        h = d["hourly"]
        rows += list(zip(h["time"], h["temperature_2m"], h["dew_point_2m"], h["relative_humidity_2m"],
                         h["surface_pressure"]))
        print(year, len(h["time"]))
    with gzip.open(OUT, "wt", newline="") as f:
        f.write(f"# Open-Meteo historical weather API (ERA5 reanalysis), CC BY 4.0; grid point {json.dumps(meta)}\n")
        w = csv.writer(f)
        w.writerow(["time_local", "t_c", "td_c", "rh_pct", "p_hpa"])
        w.writerows(rows)
    print("wrote", OUT, len(rows), "rows")


if __name__ == "__main__":
    main()
