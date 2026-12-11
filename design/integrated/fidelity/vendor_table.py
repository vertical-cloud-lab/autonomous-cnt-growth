"""Write vendor_vs_reconstruction.md from check_fidelity.py JSON files (later files win) and the hand-written readings in
vendor_notes.json. Needs the private vendor cache only to make the JSON files:

    python cad/library/check_fidelity.py <refs> --json /tmp/fidelity.json
    python design/integrated/fidelity/vendor_table.py /tmp/fidelity.json
"""
import ast, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
rows = {}
for f in sys.argv[1:]:
    for r in json.load(open(f)):
        rows[r["ref"]] = r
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
NOTE = json.load(open(Path(__file__).with_name("vendor_notes.json")))
out = ["# Vendor CAD against our reconstructions (PR 40 integration pass, 2026-12-11)", "",
 "The 25 vendor files cached privately in `cad/vendor-cache/` (from `vertical-cloud-lab/cnt-vendor-cad`) compared with the",
 "reconstructions the models use, by `cad/library/check_fidelity.py` (bounding box, 12 sections, volume, and sections 0.5 mm",
 "either side of every mating datum in the part's `DATUMS`). The vendor files are never committed, published or rendered;",
 "this table gives only the differences. Pass: every box length within 2 % and no box face moved more than 2 % of the",
 "part's size. Datum sections are reviewed by hand when over 1 %: chamfers, fillets, thread tips and drive sockets show up there.",
 "", "Re-run (needs the private cache):", "", "```bash",
 "/tmp/cadvenv/bin/python cad/library/check_fidelity.py " + " ".join(sorted(rows)) + " --out /tmp/fidelity.md --json /tmp/fidelity.json",
 "```", "",
 "| Part | Used in | Result | Box lengths X / Y / Z, ours against the maker's (%) | Largest box-face shift (mm, % of size) | Volume (%) | Worst mating-datum section (mm, % of section) | Reading |",
 "|---|---|---|---|---|---|---|---|"]
order = sorted(rows, key=lambda r: (not r.startswith("mcmaster"), r))
for ref in order:
    r = rows[ref]
    st = r["status"]; st = "explained" if st.startswith("explained") else st
    st = NOTE.get(ref, {}).get("result", st)
    if "dl" not in r:
        out.append(f"| [{r['vendor']} {r['pn']}](../../../cad/library/{ref}/) | {USED.get(ref,'')} | {st} | | | | | {NOTE.get(ref,{}).get('note','')} |"); continue
    dl = " / ".join(f"{x:+.1f}" for x in r["dl"])
    w = r.get("worst_datum") or {}
    wd = f"{w.get('datum')}: {w.get('diff_mm',0):.2f} ({w.get('pct',0):.1f} %)" if w else "none"
    vol = {"agilent/IDP3B01": "n/a (surfaces only)", "omron/E5CC-QX2ASM-800": "n/a (surfaces only)",
           "tdk-lambda/Z20-10-U": "n/a (hollow case)"}.get(ref, f"{r['dvol']:+.0f}" if r.get("dvol") is not None else "")
    out.append(f"| [{r['vendor']} {r['pn']}](../../../cad/library/{ref}/) | {USED.get(ref,'')} | {st} | {dl} | {r['shift']:.2f} ({r['shift_pct']:.1f} %) | {vol} | {wd} | {NOTE.get(ref,{}).get('note','')} |")
n = len(rows); npass = sum(1 for r in rows.values() if r['status'] == 'pass')
out += ["", f"{n} parts: {npass} pass outright, {sum(1 for r in rows.values() if r['status'].startswith('explained'))} explained by a `fidelity_note`, {sum(1 for r in rows.values() if r['status'] == 'FAIL')} fail."]
(ROOT / "design/integrated/fidelity/vendor_vs_reconstruction.md").write_text("\n".join(out) + "\n")
print("\n".join(out[-3:]))
