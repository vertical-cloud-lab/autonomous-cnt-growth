"""Pull recent NSF MRI awards from NSF's public award API and summarize them by managing unit.

Writes data/nsf_mri_awards.csv (one row per MRI award since 2022-01-01), data/analog_awards.csv (the
awards divisions.md compares this instrument with) and out/unit_stats.json (per-unit counts, medians and
program officers). Only public fields are requested: no PI names, e-mail addresses or phone numbers.

    python proposal/strategy/fetch_nsf_awards.py            # fetch, write, summarize
    python proposal/strategy/fetch_nsf_awards.py --offline  # re-summarize the committed CSV

The API's keyword search is fuzzy, so the counts are lower bounds: an award whose title and abstract
never say "MRI" or "Major Research Instrumentation" can be missed.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
API = "https://api.nsf.gov/services/v1/awards"
FIELDS = ("id,title,awardeeName,awardeeStateCode,date,startDate,estimatedTotalAmt,fundsObligatedAmt,poName,"
          "dirAbbr,divAbbr,orgLongName2,progEleCode,fundProgramName")
SINCE = "01/01/2022"
RECENT = "2024-07-01"  # "recent" = awarded since NSF 23-519's first window closed
REQUEST = (735_097, 1_074_612)  # proposal request range, docs/overview.md question 33
# NSF's 2026 reorganization renamed units in the award records; count a renamed unit once.
ALIASES = {"DMR": "MRS"}  # Division of Materials Research -> Materials Research Section (MPS)

# Awards divisions.md cites as precedents, with why each one is relevant.
ANALOGS = {
    "2510512": "development, closed-loop control with in-situ characterization (metal AM)",
    "2509047": "development, machine learning steering a deposition process",
    "2216298": "development, multi-modal in-situ sensing on a deposition tool",
    "2509529": "MEMS-based multimodal nanoindenter (the measurement this instrument builds in)",
    "2214855": "nanoindenter acquisition in CMMI",
    "2018008": "development, a materials synthesis facility",
    "1726395": "development, a custom CVD system",
    "1743343": "development, a nanomechanical testing laboratory",
    "2320276": "acquisition of an automated high-throughput synthesis system",
    "2116265": "high-throughput characterization for data-driven materials design",
    "2215267": "in-situ micromechanical testing (plasma FIB)",
    "2117616": "development, machine-learning instrument (co-funded by CHE programs)",
    "2026847": "not MRI: CMMI research award that used an autonomous research robot on CNT forests",
    "1828355": "development, additive manufacturing with robotic assembly",
}


def _get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except Exception:  # noqa: BLE001 - the API drops connections now and then
            time.sleep(3 * (attempt + 1))
    raise SystemExit(f"failed: {url}")


def search(keyword: str, maxpages: int = 80) -> list[dict]:
    out, offset = [], 1
    for _ in range(maxpages):
        q = dict(keyword=keyword, startDateStart=SINCE, printFields=FIELDS, rpp=25, offset=offset)
        aw = _get(f"{API}.json?" + urllib.parse.urlencode(q)).get("response", {}).get("award", [])
        out += aw
        if len(aw) < 25:
            break
        offset += 25
        time.sleep(0.4)
    return out


def by_id(award_id: str) -> dict:
    d = _get(f"{API}/{award_id}.json?" + urllib.parse.urlencode(dict(printFields=FIELDS)))
    aw = d.get("response", {}).get("award", [])
    return aw[0] if aw else {}


def is_mri(a: dict) -> bool:
    pec = str(a.get("progEleCode", ""))
    return ("1189" in pec or "Major Research Instrumentation" in str(a.get("fundProgramName", ""))
            or re.match(r"\s*(Equipment:\s*)?MRI\b", str(a.get("title", ""))) is not None)


DEV = re.compile(r"^\s*(Equipment:\s*)?MRI[\s:]*(Consortium[\s:]*)?(Track[^A-Za-z]*(\d|I{1,3}\b)[\s:#\-\u2013]*)?"
                 r"Development", re.I)


def iso(d: str) -> str:
    m, dd, y = d.split("/")
    return f"{y}-{m}-{dd}"


def row(a: dict, note: str = "") -> dict:
    amt = a.get("estimatedTotalAmt") or a.get("fundsObligatedAmt") or "0"
    r = dict(id=a.get("id", ""), award_date=iso(a["date"]) if a.get("date") else "",
             start_date=iso(a["startDate"]) if a.get("startDate") else "",
             unit=a.get("divAbbr", ""), unit_name=a.get("orgLongName2", ""), directorate=a.get("dirAbbr", ""),
             program_officer=a.get("poName", ""), amount_usd=int(float(amt)),
             kind="development" if DEV.match(a.get("title", "")) else "acquisition",
             institution=a.get("awardeeName", ""), state=a.get("awardeeStateCode", ""),
             title=re.sub(r"\s+", " ", a.get("title", "")).strip(), programs=a.get("fundProgramName", ""),
             url=f"https://www.nsf.gov/awardsearch/show-award/?AWD_ID={a.get('id', '')}")
    if note:
        r["why_relevant"] = note
        r["kind"] = r["kind"] if is_mri(a) else "not MRI"
    return r


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def summarize(rows: list[dict]) -> dict:
    units: dict[str, dict] = {}
    for r in rows:
        if "helium" in r["title"].lower():
            continue  # helium recovery awards are equipment, not instruments like this one
        key = ALIASES.get(r["unit"], r["unit"])
        u = units.setdefault(key, dict(name=r["unit_name"] if key == r["unit"] else "", directorate=r["directorate"], n=0,
                                             amounts=[], in_range=0, development=0, recent=0,
                                             recent_dev=0, officers_recent={}, latest=""))
        u["n"] += 1
        u["amounts"].append(r["amount_usd"])
        u["in_range"] += REQUEST[0] * 0.97 <= r["amount_usd"] <= REQUEST[1] * 1.03
        u["development"] += r["kind"] == "development"
        if r["award_date"] >= RECENT:
            u["recent"] += 1
            u["recent_dev"] += r["kind"] == "development"
            po = r["program_officer"] or "(none listed)"
            u["officers_recent"][po] = u["officers_recent"].get(po, 0) + 1
        u["latest"] = max(u["latest"], r["award_date"])
        if key == r["unit"]:
            u["name"] = r["unit_name"] if r["award_date"] >= u.get("_named", "") else u["name"]
            u["_named"] = max(u.get("_named", ""), r["award_date"])
    for u in units.values():
        u["median_usd"] = int(statistics.median(u["amounts"]))
        u["max_usd"] = max(u["amounts"])
        u["officers_recent"] = dict(sorted(u["officers_recent"].items(), key=lambda kv: -kv[1]))
        del u["amounts"]
        u.pop("_named", None)
    return dict(since=iso(SINCE), recent_since=RECENT, request_range_usd=REQUEST,
                note=("keyword search for MRI; counts are lower bounds; helium recovery awards excluded; "
                      "DMR awards counted under MRS (renamed in 2026)"),
                units=dict(sorted(units.items(), key=lambda kv: -kv[1]["n"])))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="summarize the committed CSV without fetching")
    args = ap.parse_args()
    data = HERE / "data"
    data.mkdir(exist_ok=True)
    csv_path = data / "nsf_mri_awards.csv"
    if args.offline:
        rows = list(csv.DictReader(csv_path.open()))
        for r in rows:
            r["amount_usd"] = int(r["amount_usd"])
            r["kind"] = "development" if DEV.match(r["title"]) else "acquisition"
        write_csv(csv_path, rows)
    else:
        seen: dict[str, dict] = {}
        for kw in ("MRI", '"Major Research Instrumentation"'):
            for a in search(kw):
                if is_mri(a) and a.get("id"):
                    seen[a["id"]] = a
        rows = sorted((row(a) for a in seen.values()), key=lambda r: (r["unit"], r["award_date"]))
        write_csv(csv_path, rows)
        analogs = []
        for aid, note in ANALOGS.items():
            a = by_id(aid)
            if a:
                analogs.append(row(a, note))
            time.sleep(0.3)
        write_csv(data / "analog_awards.csv", analogs)
        print(f"wrote {len(rows)} MRI awards and {len(analogs)} analogs")
    stats = summarize(rows)
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "unit_stats.json").write_text(json.dumps(stats, indent=1) + "\n")
    for k in ("MRS", "CMMI", "CBET", "CHE", "ECCS", "OAC", "CST", "CPIS"):
        u = stats["units"].get(k)
        if u:
            print(f"{k:5} n={u['n']:3} median=${u['median_usd']:,} in-range={u['in_range']} dev={u['development']}"
                  f" recent={u['recent']} (dev {u['recent_dev']}) latest={u['latest']} officers={u['officers_recent']}")


if __name__ == "__main__":
    sys.exit(main())
