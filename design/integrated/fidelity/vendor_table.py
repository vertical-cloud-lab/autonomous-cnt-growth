"""Write vendor_vs_reconstruction.md from check_fidelity.py JSON files (later files win), at the issue 48 gates.
Needs the private vendor cache only to make the JSON files:

    python cad/library/check_fidelity.py --all-cached --with-default --json /tmp/fidelity.json
    python design/integrated/fidelity/vendor_table.py /tmp/fidelity*.json --before design/integrated/fidelity/before_issue48.json

--before adds each part's status and worst numbers from an earlier run of the same gates (the "before" of a fixing
pass). before_issue48.json keeps issue 48's: the models as they stood before its fixes, SS-400-3 as PR 53 left it
(issue 50), before its hand-checked exceptions were written as fidelity.exceptions, and G46 (MKS 0248D-10000SV) as
PR 62 left it (issue 59), before its CAD-true variant drew the file's sharp edges. The table carries differences
only, never the maker's sizes. The hand readings of the earlier 1 % pass (PR 40, issue 45) stay in vendor_notes.json.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
args = sys.argv[1:]
cut = args.index("--before") if "--before" in args else len(args)
fid_files, before_files = args[:cut], args[cut + 1:]          # every file after --before is a "before" file


def load(files):
    rows = {}
    for f in files:
        for r in json.load(open(f)):
            rows[r["ref"]] = r
    return rows


rows, before = load(fid_files), load(before_files)
USED = {
 "mcmaster-carr/2283T1": "safety (H2 cylinder rack)", "mcmaster-carr/5537T536": "growth frame", "mcmaster-carr/5537T67": "growth frame",
 "mcmaster-carr/5537T902": "growth frame and controls", "mcmaster-carr/5537T983": "growth frame", "mcmaster-carr/7592T663": "safety (sign)",
 "mcmaster-carr/91292A113": "mechanical", "mcmaster-carr/91828A251": "in-situ", "mcmaster-carr/92095A226": "growth frame",
 "mcmaster-carr/92095A240": "growth frame", "mcmaster-carr/92095A242": "growth frame", "mcmaster-carr/92095A286": "growth frame",
 "mcmaster-carr/92095A290": "growth frame", "mcmaster-carr/92196A146": "mechanical", "mcmaster-carr/92196A148": "mechanical",
 "mcmaster-carr/92196A151": "mechanical", "mcmaster-carr/92196A198": "growth gas panel, BOM G98", "mcmaster-carr/93625A200": "growth gas panel, BOM G79",
 "mcmaster-carr/91292A125": "growth gas panel, BOM G99", "mcmaster-carr/91292A126": "growth gas panel, BOM G58", "mcmaster-carr/91292A127": "growth gas panel, BOM G97",
 "mcmaster-carr/91292A128": "growth gas panel, BOM G96", "agilent/IDP3B01": "growth exhaust (pump)", "tdk-lambda/Z20-10-U": "growth controls (heater supply)",
 "omron/E5CC-QX2ASM-800": "growth controls (temperature controller)",
}
USED.update({f"kurt-j-lesker/{k}": v for k, v in {   # issue 45: Lesker's VacuCAD files (BOM line, or the subsystem)
 "AGV0250PVIF": "growth G16", "ASVQF25-24DC": "growth G42", "C41411000": "growth G39", "C6-0450": "growth G10",
 "CV0150SVQF": "growth G112", "F0275X000N": "growth G20", "F0450XQF40": "library (no BOM line)", "F0450XQF63": "growth G35",
 "FN-0275": "growth G19", "GA-0275": "growth G65", "GA-0450": "growth G63", "HBS25028138": "in-situ C10 (top viewport)",
 "HBS31224200": "growth G64", "HCUU2528-175S4": "in-situ C31 (purge spacers)", "HSS25028125P-7": "growth G110",
 "KJL275808": "growth G43", "MH-QF-B24": "growth G23", "QF-SSC-ALM": "growth G38", "QF16-075-C": "growth G118",
 "QF16-075-SRV": "growth G117", "QF25-100-C": "growth G116", "QF25-100-SRV": "growth G115", "QF25XQF16": "growth G111",
 "QF40-150-6X": "growth G22", "QF40-150-C": "mechanical in-situ probe", "QF40-150-SB": "growth G113",
 "QF40-150-SRV": "mechanical in-situ probe", "QF40XQF25": "growth G47", "QF40XVC100": "growth G14",
 "QF50-200-C": "mechanical in-situ probe", "QF50-200-SRV": "mechanical in-situ probe", "QF50-200-T": "mechanical in-situ probe",
 "QF50XQF40": "mechanical in-situ probe", "QF63-SAVR": "growth G37", "RF450X275": "growth G18", "SE024D3XX": "growth G41",
 "VPZL-275Q": "in-situ C10", "VPZL-450": "growth G17", "VZCUA38": "in-situ C13"}.items()})
USED["swagelok/SS-400-3"] = "growth G52"   # issue 50: Swagelok's STEP from TraceParts
USED["mks-instruments/0248D-10000SV"] = "growth G46 (option, not placed)"   # issue 59: MKS's 248A STEP from mks.com


def f(x, nd=3):
    if x is None:
        return "n/a"
    if isinstance(x, float) and (x != x or x in (float("inf"), float("-inf"))):
        return "none" if x == float("inf") else "n/a"
    return f"{x:.{nd}f}"


def nums(r):
    """(status, worst mating mm, matched, surface max mating, surface max elsewhere, RMS, volume %)."""
    m, s, v = r.get("mating") or {}, r.get("surface") or {}, r.get("volume") or {}
    st = r.get("status", "")
    st = "explained" if st.startswith("explained") else st
    w = m.get("worst_gated", m.get("worst"))
    if m.get("n") and m.get("matched") == 0:
        w = None
    vol = None if r.get("surfaces_only") else v.get("pct")
    return (st, w, f"{m.get('matched', 0)} of {m.get('n', 0)}", (s.get("mating") or {}).get("max"),
            (s.get("other") or {}).get("max"), (s.get("all") or {}).get("rms"), vol)


def variant(r):
    kw = r.get("build_kwargs") or {}
    return ", ".join(f"{k}={v}" for k, v in kw.items())


out = ["# Vendor CAD against our reconstructions, at hundredths of a millimeter (issue 48, 2026-12-11)", "",
 f"The {len(rows)} vendor files cached privately in `cad/vendor-cache/` compared with the reconstructions by",
 "`cad/library/check_fidelity.py` at the issue 48 gates, the defaults of both checkers (`fidelity_gates.py`):",
 "", "- **mating features** (every cylinder of 1 mm radius or more, every knife-edge tip and its cone angles, every planar",
 "  face on one of the part's DATUMS planes in the maker's file): diameter within 0.025 mm, position within 0.05 mm,",
 "  axis within 0.1 deg;",
 "- **envelope**: every bounding-box length, and each face of the box, within 0.1 mm or 0.1 %, whichever is larger;",
 "- **surface**: the maker's faces sampled densely (about 400,000 points: area-uniform samples plus every mesh node), the",
 "  exact distance from each to our surface, max within 0.1 mm on mating faces and 0.25 mm elsewhere, RMS reported;",
 "- **volume** within 0.5 %.", "",
 "\"Explained\" means every miss is covered by the part's `fidelity.exceptions` in `part.yaml`, each with its reason:",
 "honest cosmetic detail (thread helices, knurls, lettering) or a maker's file at odds with its own drawing. Where the",
 "file and the drawing disagree, the model keeps the drawing and the check compares the file with a CAD-true variant",
 "(the Variant column, from `vendor_cad.files[].build_kwargs`); the assemblies use the default. A file marked",
 "`fidelity_only` is compared here but kept out of the models (`build(\"auto\")` uses the reconstruction). Envelope models",
 "of complex products (power supplies, PLC modules, sensors) fail the surface and volume gates on purpose; their",
 "`fidelity_note` says what is faithful. The vendor files are never committed, published or rendered; this table gives",
 "only the differences. The hand readings of the earlier 1 % pass (PR 40, issue 45) are in `vendor_notes.json`.",
 "Swagelok's SS-400-3 STEP came from TraceParts signed in (issue 50) and reaches the private cache the way the Lesker",
 "files did (release `vendor-cad-traceparts-20261211`, encrypted). It was first checked at these gates by hand",
 "(`scripts/traceparts/tight_gates.py`, the `tight_gates` block of its `part.yaml`); its row here is the scripted check.",
 "MKS's 248A STEP (the 248D's predecessor, linked from the 248D page) came from mks.com signed in (issue 59) and reaches",
 "the cache the same way (release `vendor-cad-mks-20261211`). It is `fidelity_only` for G46 (0248D-10000SV), was checked",
 "by hand the same way, and is compared here with the CAD-true variant, as the scripted check (its Before is the variant",
 "as PR 62 left it, whose edge breaks missed the surface gate).",
 "", "Re-run (needs the private cache; the Before column is `before_issue48.json`, from issue 48's run of the same gates):",
 "", "```bash",
 "/tmp/cadvenv/bin/python cad/library/check_fidelity.py --all-cached --with-default --json /tmp/fidelity.json",
 "/tmp/cadvenv/bin/python design/integrated/fidelity/vendor_table.py /tmp/fidelity.json --before design/integrated/fidelity/before_issue48.json",
 "```", ""]
head = ["Part", "Used in", "Status", "Worst mating (mm)", "Mating matched", "Envelope worst (mm)",
        "Surface max, mating / elsewhere (mm)", "Surface RMS (mm)", "Volume (%)", "Variant", "Misses or exceptions"]
if before:
    head[3:3] = ["Before: status, worst mating (mm), surface max (mm), volume (%)"]
out += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
for ref in sorted(rows, key=lambda r: (r.split("/")[0], r)):
    r = rows[ref]
    st, w, mt, sm, so, rms, vol = nums(r)
    env = (r.get("envelope") or {}).get("worst")
    misses = "; ".join(r.get("misses") or []) or "; ".join(r.get("excused") or [])
    exc = ", ".join(sorted({e.get("what") or "" for e in r.get("exceptions") or [] if e.get("what")}))
    txt = misses if r.get("misses") else (f"excepted: {exc}" if exc else "; ".join(r.get("excused") or []))
    cells = [f"[{r['vendor']} {r['pn']}](../../../cad/library/{ref}/)", USED.get(ref, ""), st, f(w), mt, f(env),
             f"{f(sm)} / {f(so)}", f(rms), f(vol, 2), variant(r), txt.replace("|", "/")[:300]]
    if before:
        b = before.get(ref)
        if b:
            bst, bw, _, bsm, bso, _, bvol = nums(b)
            bsurf = max((x for x in (bsm, bso) if isinstance(x, (int, float))), default=None)
            cells[3:3] = [f"{bst}, {f(bw)}, {f(bsurf)}, {f(bvol, 2)}"]
        else:
            cells[3:3] = ["not run"]
    out.append("| " + " | ".join(cells) + " |")
n = len(rows)
cnt = {k: sum(1 for r in rows.values() if nums(r)[0] == k) for k in ("pass", "explained", "FAIL")}
line = f"{n} parts: {cnt['pass']} pass, {cnt['explained']} explained, {cnt['FAIL']} fail."
if before:
    bc = {k: sum(1 for r in before.values() if nums(r)[0] == k) for k in ("pass", "explained", "FAIL")}
    line += f" Before: {bc['pass']} pass, {bc['explained']} explained, {bc['FAIL']} fail of {len(before)}."
out += ["", line]
(ROOT / "design/integrated/fidelity/vendor_vs_reconstruction.md").write_text("\n".join(out) + "\n")
print(line)
