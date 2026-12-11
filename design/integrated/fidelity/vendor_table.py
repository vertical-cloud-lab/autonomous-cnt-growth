"""Write vendor_vs_reconstruction.md from check_fidelity.py JSON files (later files win), check_mating.py JSON files
(--mating) and the hand-written readings in vendor_notes.json. Needs the private vendor cache only to make the JSON files:

    python cad/library/check_fidelity.py <refs> --json /tmp/fidelity.json
    python cad/library/check_mating.py <refs> --json /tmp/mating.json
    python design/integrated/fidelity/vendor_table.py /tmp/fidelity.json --mating /tmp/mating.json
"""
import ast, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
args = sys.argv[1:]
mating_files = [args[i + 1] for i, a in enumerate(args) if a == "--mating"]
fid_files = [a for i, a in enumerate(args) if a != "--mating" and (i == 0 or args[i - 1] != "--mating")]
rows, mating = {}, {}
for f in fid_files:
    for r in json.load(open(f)):
        rows[r["ref"]] = r
for f in mating_files:
    for r in json.load(open(f)):
        mating[r["ref"]] = r
USED = {
 "mcmaster-carr/2283T1": "safety (H2 cylinder rack)", "mcmaster-carr/5537T536": "growth frame", "mcmaster-carr/5537T67": "growth frame",
 "mcmaster-carr/5537T902": "growth frame and controls", "mcmaster-carr/5537T983": "growth frame", "mcmaster-carr/7592T663": "safety (sign)",
 "mcmaster-carr/91292A113": "mechanical", "mcmaster-carr/91828A251": "in-situ", "mcmaster-carr/92095A226": "growth frame",
 "mcmaster-carr/92095A240": "growth frame", "mcmaster-carr/92095A242": "growth frame", "mcmaster-carr/92095A286": "growth frame",
 "mcmaster-carr/92095A290": "growth frame", "mcmaster-carr/92196A146": "mechanical", "mcmaster-carr/92196A148": "mechanical",
 "mcmaster-carr/92196A151": "mechanical", "mcmaster-carr/92196A198": "growth gas panel, BOM G98 (drawn generically in the model)", "mcmaster-carr/93625A200": "growth gas panel, BOM G79 (drawn generically)",
 "mcmaster-carr/91292A125": "growth gas panel, BOM G99 (drawn generically)", "mcmaster-carr/91292A126": "growth gas panel, BOM G58 (drawn generically)", "mcmaster-carr/91292A127": "growth gas panel, BOM G97 (drawn generically)",
 "mcmaster-carr/91292A128": "growth gas panel, BOM G96 (drawn generically)", "agilent/IDP3B01": "growth exhaust (pump)", "tdk-lambda/Z20-10-U": "growth controls (heater supply)",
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


MATED = ("kurt-j-lesker/", "swagelok/", "mks-instruments/")   # issues 45, 50 and 59; the PR 40 parts were read section by section


def mating_cell(ref):
    m = mating.get(ref)
    if not ref.startswith(MATED) or not m or "matched" not in m:
        return ""
    return f"{m['matched']} of {m['vendor_features']}"
NOTE = json.load(open(Path(__file__).with_name("vendor_notes.json")))
ncmp = sum(1 for r in rows.values() if "dl" in r)
out = ["# Vendor CAD against our reconstructions (PR 40 integration pass, the Lesker VacuCAD files, TraceParts and MKS, 2026-12-11)", "",
 f"The {ncmp} vendor files cached privately in `cad/vendor-cache/` compared with the reconstructions the models use, by",
 "`cad/library/check_fidelity.py` (bounding box, 12 sections, volume, and sections 0.5 mm either side of every mating datum",
 "in the part's `DATUMS`) and `cad/library/check_mating.py` (every cylinder of 1 mm radius or more and every knife-edge tip",
 "in the maker's file, matched to the reconstruction's within 1 %: bores, holes, bolt circles, flange and tube ODs, knife",
 "edges). 25 files come from `vertical-cloud-lab/cnt-vendor-cad` (PR 40); the Kurt J. Lesker STP files were downloaded",
 "signed in on 2026-12-11 (issue 45) and reach the private repo through Sterling's local session (release",
 "`vendor-cad-lesker-20261211`, encrypted). Swagelok's SS-400-3 STEP came from TraceParts signed in (issue 50) and reaches",
 "it the same way (release `vendor-cad-traceparts-20261211`), as does MKS's 248A STEP from mks.com (issue 59, release",
 "`vendor-cad-mks-20261211`). The vendor files are never committed, published or rendered; this table gives",
 "only the differences. Pass: every box length within 2 % and no box face moved more than 2 % of the part's size. Datum",
 "sections and unmatched mating surfaces are reviewed by hand: chamfers, fillets, thread tips and drive sockets show up there,",
 "and makers' files leave out or add details (wing nuts, fittings, leak-check grooves). \"Mating surfaces matched\" is filled",
 "for the Lesker, Swagelok and MKS rows only: of the maker's cylinders and knife-edge tips, how many the reconstruction has at the same radius",
 "and axis. The rest are named in the Reading column when they matter for a fit; most are thread, fitting or chamfer detail",
 "that the reconstructions leave out on purpose. A file marked `fidelity_only` in its `part.yaml` (Lesker's rings drawn as",
 "sold, a simplified or generic file, or one at odds with Lesker's own drawing) is compared here but kept out of the models:",
 "`build(\"auto\")` uses the reconstruction for it, as for a surfaces-only file.",
 "", "Re-run (needs the private cache):", "", "```bash",
 "/tmp/cadvenv/bin/python cad/library/check_fidelity.py " + " ".join(sorted(rows)) + " --out /tmp/fidelity.md --json /tmp/fidelity.json",
 "/tmp/cadvenv/bin/python cad/library/check_mating.py " + " ".join(sorted(r for r in rows if "dl" in rows[r] and r.startswith(MATED))) + " --json /tmp/mating.json",
 "/tmp/cadvenv/bin/python design/integrated/fidelity/vendor_table.py /tmp/fidelity.json --mating /tmp/mating.json",
 "```", "",
 "| Part | Used in | Result | Box lengths X / Y / Z, ours against the maker's (%) | Largest box-face shift (mm, % of size) | Volume (%) | Worst mating-datum section (mm, % of section) | Mating surfaces matched | Reading |",
 "|---|---|---|---|---|---|---|---|---|"]
order = sorted(rows, key=lambda r: (not r.startswith("mcmaster"), r))
for ref in order:
    r = rows[ref]
    st = r["status"]; st = "explained" if st.startswith("explained") else st
    st = NOTE.get(ref, {}).get("result", st)
    if "dl" not in r:
        out.append(f"| [{r['vendor']} {r['pn']}](../../../cad/library/{ref}/) | {USED.get(ref,'')} | {st} | | | | | | {NOTE.get(ref,{}).get('note','')} |"); continue
    dl = " / ".join(f"{x:+.1f}" for x in r["dl"])
    w = r.get("worst_datum") or {}
    wd = f"{w.get('datum')}: {w.get('diff_mm',0):.2f} ({w.get('pct',0):.1f} %)" if w else "none"
    vol = {"agilent/IDP3B01": "n/a (surfaces only)", "omron/E5CC-QX2ASM-800": "n/a (surfaces only)",
           "tdk-lambda/Z20-10-U": "n/a (hollow case)", "kurt-j-lesker/CV0150SVQF": "n/a (surfaces only)"}.get(
              ref, f"{r['dvol']:+.0f}" if r.get("dvol") is not None else "")
    out.append(f"| [{r['vendor']} {r['pn']}](../../../cad/library/{ref}/) | {USED.get(ref,'')} | {st} | {dl} | {r['shift']:.2f} ({r['shift_pct']:.1f} %) | {vol} | {wd} | {mating_cell(ref)} | {NOTE.get(ref,{}).get('note','')} |")
n = len(rows); npass = sum(1 for r in rows.values() if r['status'] == 'pass')
nnot = sum(1 for r in rows.values() if r['status'].startswith('not compared'))
out += ["", f"{n} parts: {npass} pass outright, {sum(1 for r in rows.values() if r['status'].startswith('explained'))} explained by a `fidelity_note`, {sum(1 for r in rows.values() if r['status'] == 'FAIL')} fail"
        + (f", {nnot} not compared (no vendor file offered)." if nnot else ".")]


def tight_rows():   # parts checked by hand at issue 48's tight gates before its scripts merged (part.yaml `tight_gates`)
    import yaml
    for ref in sorted(rows):
        y = ROOT / "cad/library" / ref / "part.yaml"
        t = (yaml.safe_load(y.read_text()) or {}).get("tight_gates") if y.exists() else None
        if not isinstance(t, dict):
            continue
        r = t.get("results", {})
        box = r.get("box_mm", {})
        surf = r.get("surface_mm", {})
        vol = r.get("volume_pct", {})
        sc = "; ".join(f"{k.replace('_', ' ')} {v:.3f}" for k, v in surf.items()
                       if isinstance(v, (int, float)) and k not in ("points", "near_edge_excluded_mm"))
        exc = "; ".join(f"{e.get('what')} ({e.get('kind')}: {', '.join(e.get('gates', []))})" for e in t.get("exceptions", []))
        yield (f"| [{ref}](../../../cad/library/{ref}/part.yaml) | {t.get('compared', '')} | "
               + " / ".join(f"{x:+.3f}" for x in box.get("lengths", [])) + f"; faces {box.get('faces_max', 0):.3f} | "
               + f"{r.get('mating_mm', {}).get('worst', '')} | {sc} | raw {vol.get('raw', 0):+.2f}; envelope {vol.get('envelope', 0):+.2f} | "
               + "; ".join(t.get("fixed", [])) + f" | {exc} |")


tr = list(tight_rows())
if tr:
    out += ["", "## Tight gates by hand (issues 50 and 59)", "",
            "Issue 48 tightens these checks: mating features within 0.025 mm in radius and 0.05 mm in position, every box length",
            "within 0.1 mm or 0.1 %, surface deviation at most 0.1 mm on mating faces, and volume within 0.5 %. Until its scripts merge,",
            "a part checked at those targets by hand carries a `tight_gates` block in its `part.yaml` (who ran it, what was compared,",
            "the numbers, what was fixed and each exception with its reason), and is listed here. \"Away\" means more than",
            "`near_edge_excluded_mm` from an edge of either shape; distances are in mm. Re-run:",
            "`/tmp/cadvenv/bin/python scripts/traceparts/tight_gates.py <ref>` (needs the private cache).", "",
            "| Part | Compared | Box lengths X / Y / Z (mm) | Worst mating feature (mm) | Surface (mm) | Volume (%) | Fixed | Exceptions (kind: gates) |",
            "|---|---|---|---|---|---|---|---|"] + tr
(ROOT / "design/integrated/fidelity/vendor_vs_reconstruction.md").write_text("\n".join(out) + "\n")
print("\n".join(out[-3:]))
