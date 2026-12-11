#!/usr/bin/env python3
"""Write the audit worklist (issue 51): one row per live BOM line with the page to check and how to read it.

    python scripts/bom_audit/worklist.py > /tmp/audit/worklist.tsv

Methods: `browser-local` (renders in a plain headed Chrome from the runner: McMaster, Thorlabs),
`browser-pi` (blocks the runner: through the CubXL Pi), `plain` (plain fetch works), `none` (no link yet).
"""
import csv
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ["design/growth/bom.csv", "design/in-situ/bom.csv", "design/mechanical/bom.csv",
           "design/robotics/bom.csv", "control/bom-control.csv", "design/safety/bom.csv"]
LOCAL = ("mcmaster.com", "thorlabs.com")
PI = ("lesker.com", "digikey.com", "automationdirect.com", "dwyeromega.com", "omega.com", "agilent.com",
      "zoro.com", "kele.com", "tainstruments.com", "laboratory-equipment.com", "mouser.com", "grainger.com")


def method(link: str) -> str:
    if not link:
        return "none"
    host = urlparse(link).netloc.lower().removeprefix("www.")
    if host.endswith(LOCAL):
        return "browser-local"
    if host.endswith(PI):
        return "browser-pi"
    return "plain"


def main():
    w = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    w.writerow(["id", "source", "method", "vendor", "pn", "qty", "status", "url"])
    for rel in SOURCES:
        for r in csv.DictReader(open(ROOT / rel, newline="")):
            if not r["id"].strip():
                continue
            link = r["link"].strip()
            pn = (r["vendor_pn"] or r["manufacturer_pn"]).strip()
            if "mcmaster" in r["vendor"].lower() and pn and not link:
                link = f"https://www.mcmaster.com/{pn}/"
            w.writerow([r["id"], rel, method(link), r["vendor"], pn, r["qty"], r["status"], link])


if __name__ == "__main__":
    main()
