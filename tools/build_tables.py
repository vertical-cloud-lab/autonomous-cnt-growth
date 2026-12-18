#!/usr/bin/env python3
"""Check the tool lists and the maintenance schedule, then write their tables into tools/README.md.

    python3 tools/build_tables.py           # check; if everything passes, rewrite README.md's marked blocks
    python3 tools/build_tables.py --check   # check only, and fail if README.md's blocks are stale

Checks (exit 1 on any failure):
  1. Every tool named in the build clips' captions (design/build-animations/clips/*.py) and in the growth
     assembly instructions' tool lists (design/growth/build/ASSEMBLY.md) maps to a tools.csv row: hex keys,
     wrenches, sockets, spanners, crimp tools, benders, gauges, taps, drills, cutters, punches, straightedges.
     A sized tool (a 4 mm hex key, a 7/16 in. wrench, a 1/2 in. socket) needs a row that lists that size.
  2. Every maintenance task names its tools (tools.csv ids) and consumables (bom-consumables.csv ids), or "none",
     and has a known interval unit, a number of person-hours and a source for its interval.
  3. Every BOM id that tools.csv (in_bom) or maintenance.csv (item, in [brackets]) cites exists in a subsystem BOM.
  4. tools.csv ids are unique and TL-nn; maintenance.csv ids are unique and MT-nn.

Hours per year come from each task's interval (interval_n, interval_unit) and the operating assumptions in
ASSUME below (agent-proposed). Standard library only.
"""
from __future__ import annotations

import argparse
import ast
import csv
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
README = HERE / "README.md"
SUBSYSTEM_BOMS = ["design/growth/bom.csv", "design/in-situ/bom.csv", "design/mechanical/bom.csv",
                  "design/robotics/bom.csv", "control/bom-control.csv", "design/safety/bom.csv"]

# Operating assumptions (agent-proposed, not decided: the runs-per-year number is open question 12 in
# docs/overview.md, and another task owns throughput). "base" sets the totals; "high" is REQ-310's 25 runs a day.
ASSUME = {
    "base": dict(days=250, runs_per_day=10, pump_h_per_day=10, robot_h_per_day=8),
    "high": dict(days=250, runs_per_day=25, pump_h_per_day=20, robot_h_per_day=16),
}
# Events that are not set by the calendar, per year (agent estimates). Gas use, and so cylinder changes,
# scales with runs; a size 300 hydrogen cylinder lasts about 65 days (design/safety/README.md).
EVENTS = {
    "base": {"cylinder_change": 12, "probe_removal": 4, "gas_line_change": 2, "tc_replacement": 1},
    "high": {"cylinder_change": 30, "probe_removal": 4, "gas_line_change": 2, "tc_replacement": 2},
}
UNITS = {"day", "week", "month", "year", "run", "pump_h", "robot_h"} | {f"event:{k}" for k in EVENTS["base"]}

KEYWORDS = re.compile(r"hex key|wrench|\bsocket\b|spanner|crimp|bender|gauge|\btap\b|\bdrill\b|cutter|punch|"
                      r"straightedge", re.I)
# Uses of those words that are not tools: screw heads, electrical contacts, the indenter's punch, panel gauges.
NOT_TOOL = [r"socket heads?", r"alumina (?:flat )?punch", r"punch holder", r"\bthe punch\b", r"\bPunch, sheath",
            r"convection gauge", r"KJL275808 gauge", r"watch the gauge", r"pressure gauge"]
SIZE = r"(?P<size>\d+(?:\.\d+)? mm|\d+/\d+ in\.|0\.\d+ in\.)"
# (pattern, what the matching tools.csv row must contain). {size} means the row's spec must list that size.
RULES = [
    (SIZE + r",?\s+hex keys?", dict(tool="hex", spec="{size}")),
    (r"[Hh]ex keys?", dict(tool="hex l-key")),
    (SIZE + r"\s+(?:combination\s+)?wrench(?:es)?", dict(tool="wrench", spec="{size}")),
    (r"combination wrench", dict(tool="combination wrench")),
    (SIZE + r"\s+socket\b(?! head)", dict(tool="socket", spec="{size}")),
    (r"back-up wrench", dict(tool="wrench", used_for="back-up wrench")),
    (r"SM2 spanner(?: wrench)?", dict(tool="spanner", model="SPW604")),
    (r"\b(?P<pn>100190|101080)\b", dict(tool="crimp", model="{pn}")),
    (r"[Cc]rimp(?: tools?)?", dict(tool="crimp tool")),
    (r"(?:MS-HTB-4 |tube )?bender", dict(tool="bender", model="MS-HTB-4")),
    (r"[Gg]ap[- ]gauge|gap inspection gauge|MS-IG-468", dict(tool="gauge", model="MS-IG-468")),
    (r"(?:tube )?cutter", dict(tool="tube cutter")),
    (r"(?P<size>M\d+|\d+-\d+) tap\b", dict(tool="tap", spec="{size}")),
    (r"\btap (?P<size>M\d+|\d+-\d+)", dict(tool="tap", spec="{size}")),
    (r"\btap\b", dict(tool="tap")),
    (r"\b[Dd]rill\b", dict(tool="drill")),
    (r"Punch the controls box's door", dict(tool="square knockout punch")),  # two 45 mm E5CC cutouts
    (r"\bPunch the\b(?! controls box's door)|knockout punch", dict(tool="punch")),
    (r"straightedge", dict(tool="straightedge")),
]


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def caption_texts() -> list[tuple[str, str]]:
    """(source, text) for every caption-like string in the clips and every tool line in ASSEMBLY.md."""
    out = []
    for f in sorted((ROOT / "design/build-animations/clips").glob("*.py")):
        for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and " " in node.value:
                out.append((f.relative_to(ROOT).as_posix(), node.value))
    asm = ROOT / "design/growth/build/ASSEMBLY.md"
    if asm.exists():
        lines = asm.read_text(encoding="utf-8").splitlines()
        in_tools = False
        for line in lines:
            if line.startswith("**Tools:**"):
                in_tools = True
                rest = line[len("**Tools:**"):].strip()
                if rest:
                    out.append((asm.relative_to(ROOT).as_posix(), rest))
                    in_tools = False
                continue
            if in_tools:
                if line.startswith("- "):
                    out.append((asm.relative_to(ROOT).as_posix(), line[2:]))
                elif line.strip():
                    in_tools = False
    return out


def size_in(size: str, text: str) -> bool:
    return re.search(r"(?<![\d./])" + re.escape(size) + r"(?![\d/])", text) is not None


def find_row(tools: list[dict], need: dict, groups: dict) -> dict | None:
    for r in tools:
        ok = True
        for col, want in need.items():
            want = want.format(**groups)
            hay = r["tool"] if col == "tool" else r[col]
            if col == "spec":
                ok = size_in(want, r["spec"])
            elif col == "model":
                ok = want.lower() in (r["model"] + " " + r["tool"]).lower()
            else:
                ok = want.lower() in hay.lower()
            if not ok:
                break
        if ok:
            return r
    return None


def check_captions(tools: list[dict], errors: list[str]) -> list[tuple[str, str, str]]:
    """Return (source, phrase, tool_id) for every tool mention; append failures to errors."""
    found = []
    for src, text in caption_texts():
        skip = [m.span() for p in NOT_TOOL for m in re.finditer(p, text)]
        covered = []
        for pat, need in RULES:
            for m in re.finditer(pat, text):
                groups = {k: v for k, v in m.groupdict().items() if v}
                row = find_row(tools, need, groups)
                covered.append(m.span())
                if row is None:
                    errors.append(f"{src}: '{m.group(0)}' has no tools.csv row ({need})")
                else:
                    found.append((src, m.group(0), row["tool_id"]))
        for m in KEYWORDS.finditer(text):
            a, b = m.span()
            if any(s <= a and b <= e for s, e in skip):
                continue
            if not any(s <= a and b <= e for s, e in covered):
                ctx = text[max(0, a - 40):b + 30].replace("\n", " ")
                errors.append(f"{src}: tool word '{m.group(0)}' is not mapped to a tools.csv row: ...{ctx}...")
    return found


def bom_ids() -> set[str]:
    ids = set()
    for p in SUBSYSTEM_BOMS:
        if (ROOT / p).exists():
            ids |= {r["id"] for r in read_csv(ROOT / p)}
    return ids


def split_ids(field: str) -> list[str]:
    return [x.strip() for x in re.split(r"[;,]", field) if x.strip()]


def per_year(row: dict, scen: str) -> float:
    a = ASSUME[scen]
    n = float(row["interval_n"])
    unit = row["interval_unit"]
    base = {"day": a["days"], "week": a["days"] / 5, "month": 12, "year": 1,
            "run": a["days"] * a["runs_per_day"], "pump_h": a["days"] * a["pump_h_per_day"],
            "robot_h": a["days"] * a["robot_h_per_day"]}
    if unit.startswith("event:"):
        return EVENTS[scen][unit.split(":", 1)[1]] / n
    return base[unit] / n


def money(lo: float, hi: float) -> str:
    return f"${lo:,.0f}" if round(lo) == round(hi) else f"${lo:,.0f} to ${hi:,.0f}"


def bom_total(rows: list[dict]) -> tuple[float, float, int]:
    lo = hi = 0.0
    n = 0
    for r in rows:
        if r["status"] == "dropped":
            continue
        q = float(r["qty"] or 0)
        if q <= 0:
            continue
        n += 1
        a = float(r["unit_low_usd"] or r["unit_high_usd"] or 0)
        b = float(r["unit_high_usd"] or r["unit_low_usd"] or 0)
        lo += q * a
        hi += q * b
    return lo, hi, n


def cell(s: str) -> str:
    return s.replace("|", "/").replace("\n", " ")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="check only; fail if README.md's blocks are stale")
    args = ap.parse_args()

    tools = read_csv(HERE / "tools.csv")
    maint = read_csv(HERE / "maintenance.csv")
    btools = read_csv(HERE / "bom-tools.csv")
    bcons = read_csv(HERE / "bom-consumables.csv")
    errors: list[str] = []

    # 4. ids
    tids = [r["tool_id"] for r in tools]
    for t in tids:
        if not re.fullmatch(r"TL-\d{2}", t):
            errors.append(f"tools.csv: bad tool_id {t!r} (TL-nn)")
    for t in {t for t in tids if tids.count(t) > 1}:
        errors.append(f"tools.csv: {t} appears more than once")
    mids = [r["task_id"] for r in maint]
    for t in mids:
        if not re.fullmatch(r"MT-\d{2}", t):
            errors.append(f"maintenance.csv: bad task_id {t!r} (MT-nn)")
    for t in {t for t in mids if mids.count(t) > 1}:
        errors.append(f"maintenance.csv: {t} appears more than once")
    for r in tools:
        if r["phase"] not in {"assembly", "maintenance", "both"}:
            errors.append(f"tools.csv {r['tool_id']}: phase {r['phase']!r} is not assembly, maintenance or both")
        if r["byu_likely_has"] not in {"yes", "maybe", "no"}:
            errors.append(f"tools.csv {r['tool_id']}: byu_likely_has {r['byu_likely_has']!r} is not yes, maybe or no")

    # 5. every tool is bought here (bom-tools.csv), bought by a subsystem BOM (in_bom), or likely on hand ('yes')
    bought = {}
    for b in btools:
        m = re.search(r"tools\.csv (TL-\d{2})", b["item"])
        if not m or m.group(1) not in tids:
            errors.append(f"bom-tools.csv {b['id']}: item must name its tools.csv row as '(tools.csv TL-nn)'")
        else:
            bought[m.group(1)] = b
    for r in tools:
        homes = [h for h, ok in (("bom-tools.csv", r["tool_id"] in bought), ("a subsystem BOM", bool(r["in_bom"])),
                                 ("likely on hand", r["byu_likely_has"] == "yes")) if ok]
        if len(homes) != 1:
            errors.append(f"tools.csv {r['tool_id']}: should be in exactly one of bom-tools.csv, a subsystem BOM "
                          f"(in_bom) or 'yes' (likely on hand); found {homes or 'none'}")

    # 1. captions
    mentions = check_captions(tools, errors)

    # 2. maintenance rows
    tool_set, cons_set = set(tids), {r["id"] for r in bcons}
    for r in maint:
        w = f"maintenance.csv {r['task_id']}"
        for col, valid, what in (("tools", tool_set, "tools.csv"), ("consumables", cons_set, "bom-consumables.csv")):
            ids = split_ids(r[col])
            if not ids:
                errors.append(f"{w}: {col} is empty (write 'none' if the task needs none)")
            for i in ids:
                if i != "none" and i not in valid:
                    errors.append(f"{w}: {col} names {i}, which is not in {what}")
            if "none" in ids and len(ids) > 1:
                errors.append(f"{w}: {col} mixes 'none' with ids")
        if r["interval_unit"] not in UNITS:
            errors.append(f"{w}: interval_unit {r['interval_unit']!r} not in {sorted(UNITS)}")
        try:
            if float(r["interval_n"]) <= 0:
                raise ValueError
            float(r["person_hours"])
        except ValueError:
            errors.append(f"{w}: interval_n and person_hours must be numbers (interval_n > 0)")
        if not r["interval_source"]:
            errors.append(f"{w}: interval_source is empty (cite the manual, or write 'agent estimate')")
        if r["service_usd"] and not re.fullmatch(r"\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)?", r["service_usd"]):
            errors.append(f"{w}: service_usd {r['service_usd']!r} should be a number or low-high")

    # 3. BOM ids
    known = bom_ids()
    for r in tools:
        for i in split_ids(r["in_bom"]):
            if i not in known:
                errors.append(f"tools.csv {r['tool_id']}: in_bom {i} is not in any subsystem BOM")
    for r in maint:
        for grp in re.findall(r"\[([^\]]+)\]", r["item"]):
            for i in split_ids(grp):
                if i not in known:
                    errors.append(f"maintenance.csv {r['task_id']}: item cites {i}, which is not in any subsystem BOM")

    if errors:
        print(f"FAIL: {len(errors)} problem(s)")
        for e in errors:
            print("  -", e)
        return 1

    blocks = build_blocks(tools, maint, btools, bcons, mentions)
    text = README.read_text(encoding="utf-8")
    new = text
    for name, body in blocks.items():
        pat = re.compile(rf"(<!-- BEGIN {name} -->\n).*?(<!-- END {name} -->)", re.S)
        if not pat.search(new):
            print(f"FAIL: README.md has no <!-- BEGIN {name} --> ... <!-- END {name} --> block")
            return 1
        new = pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), new)
    if args.check:
        if new != text:
            print("FAIL: README.md's tables are stale: run python3 tools/build_tables.py")
            return 1
        print(f"OK: {len(tools)} tools, {len(maint)} tasks, {len(mentions)} caption mentions mapped; README current")
        return 0
    README.write_text(new, encoding="utf-8")
    print(f"OK: {len(tools)} tools, {len(maint)} tasks, {len(mentions)} caption mentions mapped; README.md written")
    return 0


def build_blocks(tools, maint, btools, bcons, mentions) -> dict[str, str]:
    blocks = {}
    # tools table
    lines = ["| Id | Tool | Model | Price (USD) | BYU likely has it | Used for | Torque | Phase | In a BOM |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in tools:
        price = r["price_usd"] + (f" ({r['price_basis']})" if r["price_basis"] else "")
        lines.append("| " + " | ".join(cell(x) for x in (
            r["tool_id"], r["tool"], r["model"], price, f"{r['byu_likely_has']}: {r['why']}", r["used_for"],
            r["torque"], r["phase"], r["in_bom"] or "")) + " |")
    blocks["tools-table"] = "\n".join(lines)

    # maintenance table
    lines = ["| Id | Item | Task | Interval | Interval source | Person-hours each | Times a year (base) | "
             "Hours a year (base) | Tools | Consumables |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in maint:
        py = per_year(r, "base")
        hrs = py * float(r["person_hours"])
        times = f"{py:.2f}".rstrip("0").rstrip(".") if float(r["person_hours"]) > 0 else "in other tasks"
        lines.append("| " + " | ".join(cell(x) for x in (
            r["task_id"], r["item"], r["task"], r["interval"], r["interval_source"], r["person_hours"],
            times, f"{hrs:.1f}", r["tools"], r["consumables"])) + " |")
    blocks["maintenance-table"] = "\n".join(lines)

    # assumptions
    a, h = ASSUME["base"], ASSUME["high"]
    lines = ["| Assumption (agent-proposed) | Base | High |", "|---|---|---|",
             f"| Operating days a year | {a['days']} | {h['days']} |",
             f"| Growth runs per operating day | {a['runs_per_day']} (one attended shift at REQ-310's 45 min a run) | "
             f"{h['runs_per_day']} (REQ-310: '25 or more runs a day are possible') |",
             f"| Runs a year | {a['days'] * a['runs_per_day']:,} | {h['days'] * h['runs_per_day']:,} |",
             f"| Scroll-pump hours a year | {a['days'] * a['pump_h_per_day']:,} | {h['days'] * h['pump_h_per_day']:,} |",
             f"| Robot hours a year | {a['days'] * a['robot_h_per_day']:,} | {h['days'] * h['robot_h_per_day']:,} |"]
    lines += [f"| Events a year: {k.replace('_', ' ')} | {v} | {EVENTS['high'][k]} |" for k, v in EVENTS["base"].items()]
    blocks["assumptions"] = "\n".join(lines)

    # totals
    t_lo, t_hi, t_n = bom_total(btools)
    c_lo, c_hi, c_n = bom_total(bcons)
    q0 = [r["id"] for r in btools if float(r["qty"] or 0) == 0]
    have = [r for r in tools if r["byu_likely_has"] == "yes"]
    inbom = [r for r in tools if r["in_bom"]]
    hrs = {s: sum(per_year(r, s) * float(r["person_hours"]) for r in maint) for s in ASSUME}
    svc_lo = svc_hi = 0.0
    for r in maint:
        if r["service_usd"]:
            lo, _, hi = r["service_usd"].partition("-")
            py = per_year(r, "base")
            svc_lo += py * float(lo)
            svc_hi += py * float(hi or lo)
    lines = [
        "| Total | Value |", "|---|---|",
        f"| Tools listed (tools.csv) | {len(tools)} |",
        f"| To buy here (bom-tools.csv, {t_n} lines with qty > 0) | {t_n} tools, {money(t_lo, t_hi)} |",
        f"| To borrow, or a shop does the job (bom-tools.csv qty 0: {', '.join(q0)}) | {len(q0)} tools |",
        f"| Already bought by a subsystem BOM ({', '.join(sorted({i for r in inbom for i in split_ids(r['in_bom'])}))}) "
        f"| {len(inbom)} tools |",
        f"| Likely on hand at BYU (tools.csv 'yes') | {len(have)} tools |",
        f"| First-year maintenance consumables and spares (bom-consumables.csv, {c_n} lines) | {money(c_lo, c_hi)} |",
        f"| Outside services a year, averaged (calibrations, extinguisher service; maintenance.csv service_usd) | "
        f"{money(svc_lo, svc_hi)} |",
        f"| Maintenance person-hours a year, base assumption | {hrs['base']:.0f} h |",
        f"| Maintenance person-hours a year, high assumption | {hrs['high']:.0f} h |",
        f"| Caption tool mentions mapped to tools.csv | {len(mentions)} |",
    ]
    blocks["totals"] = "\n".join(lines)
    return blocks


if __name__ == "__main__":
    sys.exit(main())
