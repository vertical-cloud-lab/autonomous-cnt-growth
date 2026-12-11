"""Build /tmp/run8-lit/sources.md from the query log, the download log and the annotated
section C and D query tables. Run with python3 -I."""
import json
import re

P = "/tmp/run8-lit/parts/"
OUT = "/tmp/run8-lit/sources.md"

# Hand notes on what was kept, for the section A and B queries (key = line number in querylog.jsonl).
KEPT = {
    2: "wrong DOI guess for Zou 2012 (404); correct DOI found by line 4",
    3: "wrong DOI guess for Islam 2016 (404); correct DOI found by line 5",
    4: "Zou, van Duin, Sorescu, Top. Catal. 55, 391 (2012), 10.1007/s11244-012-9796-0; OSTI 1081572 full text downloaded",
    5: "Islam et al., PCCP 18, 761 (2016), 10.1039/C5CP06108C (abstract only)",
    6: "Lu et al., PCCP 20, 775 (2018), 10.1039/C7CP05958B, RPOIC-2017 (abstract only)",
    17: "Zou 2011 PhD thesis (title only), Zou JOM 2012, Islam 2016, Loi 2024, Sun 2020, Senftle 2016 review",
    19: "Shin 2015 ACS Catal., Zou JOM 2012, Yamada 2013 JCC; Gomzi 2021 (Mn oxides) and Bertels 2020 (H2 combustion) not kept",
    20: "Ostadhossein 2018 EML (the only Fe-ReaxFF CNT paper found), Elliott 2013 review, Yamanaka 2024, Jensen 2013 MTU thesis (PDF 403)",
    21: "nothing new beyond line 20",
    22: "no new Fe-C-H set; Thijs 2023 (Fe-O only, PDF 403) and Rommens 2023 Chem. Rev. noted, not read",
    23: "Lu Y et al., Phys. Scr. 2026 (universal ML force fields vs ReaxFF benchmark; PDF 403)",
    26: "Lu 2018 JPCC (grain boundaries), Guo 2024 J. Catal.; Farzi 2020 (Fe3C corrosion) noted, not read",
    28: "nothing kept (coke and anthracite graphitization)",
    34: "screened the 22 works citing Lu 2018 PCCP; the users kept are listed in survey A (Wen group follow-ups)",
    35: "screened the 90 works citing Islam 2016; the users kept are listed in survey A and B",
    36: "screened the 83 works citing Zou 2012 Top. Catal.; the users kept are listed in survey A and B",
    37: "screened the 86 works citing Zou 2012 JOM; the users kept are listed in survey A and B",
    55: "kept ffield.reax.Fe_O_C_H, README.reax and FeCH_BOP_I/II.poly, downloaded to /tmp/run8-ff/",
    56: "14 Fe-C models (EAM, MEAM, Tersoff, BOP); no ReaxFF",
    57: "the only Fe ReaxFF in OpenKIM is Aryanpour 2010 (Fe/H/O)",
    77: "nothing", 78: "one repository, not a parameter file", 79: "rate limited (403), not retried",
    80: "rate limited (403), not retried", 81: "rate limited (403), not retried",
    82: "no Fe/C/H ReaxFF parameter file", 83: "no Fe/C/H ReaxFF parameter file",
    84: "no Fe/C/H ReaxFF parameter file",
    95: "no open PDFs for Islam 2016, Lu 2018, Wang 2018, Liu 2023 or Cheng 2023",
    96: "Ding 2004 JPCB, Ohta 2009, Ding 2004 JCP, Khalilov 2015; Li 2025 (nanoreactor), Nishi 2013, Ribas 2009, Ding 2006 noted as unread leads",
    97: "nothing kept (reviews); Jourdain and Bichara 2013 passed to section D",
    99: "Khalilov 2015, Fukuhara 2020/2021, Elliott 2013, Gu 2026 Small Methods (read; experiment plus DFT, excluded)",
    100: "Raty 2005, Ohta 2009, Ding 2004 JCP, Hedman 2023/2024, Irle 2009; Wang 2017 (QM/MD with oxygen) noted",
    101: "Hedman 2024 Nat. Commun. and its Zenodo DeepCNT-22 model",
    102: "Ohta 2009, Wang 2014 Carbon; Saha 2016 noted",
    126: "same OA PDF lookup with TLDRs; no open PDFs",
    127: "confirmation of Hedman 2024", 128: "confirmation of Khalilov 2015", 129: "confirmation of Mueller 2010b",
    130: "nothing new",
    131: "Semantic Scholar reference lists elided by publisher; used OpenAlex referenced_works instead",
    132: "same as line 131", 133: "same as line 131",
    144: "nothing kept",
    145: "Lin 2026 (Fe5C2(111) carburization, GRL framework) noted, not read",
    146: "nothing relevant (Lu 2023 found by DOI lookup)",
    147: "Aral 2021 (acetylene on an Fe nanowire, ReaxFF) noted, not read",
    148: "nothing new for Fe",
    149: "Loi and Searles 2024 Langmuir; Thijs 2023 noted",
    151: "nothing beyond lines 20 and 99",
    152: "Wang et al. 2014 Carbon (acetylene-based growth, DFTB)",
    154: "screened the works citing Aryanpour 2010 that mention carbon; none validates the Fe-C terms",
    155: "screened the works citing Shin 2015 that mention iron; nothing beyond survey A",
    159: "Islam 2016 abstract (Crossref)", 160: "Zou JOM 2012: no abstract anywhere",
    161: "Lu 2018 CO: no abstract in Crossref (abstract taken from OpenAlex)",
    186: "nothing", 187: "listed ReaxFF repositories; none with an Fe/C/H file", 188: "nothing",
    189: "rate limited (403), not retried",
    191: "SCM-derived parameter database tool; no CHFe parameters published in it",
    197: "Ding, Rosen, Bolton Carbon 2005 (abstract; arXiv cond-mat/0607797)",
    210: "Ohta 2009 confirmation",
    212: "21 works cite Wang 2018 JPCC; nothing new for Fe-C-H kept",
    213: "6 works cite Liu 2023 PCCP; nothing new kept",
    214: "29 works cite Khalilov 2015 and mention iron; McLean 2026 (oxygen on Fe) kept",
    229: "Zhou et al. J. Comput. Chem. 2020 (Fe-C-H BOP), kept",
    230: "Fe-H-only reactive force field paper, noted, not read",
    231: "title noted, not read", 232: "review noted, not read",
    233: "title noted, not read (reactive MD of CH4 decomposition, a possible user of a Fe/C/H set)",
    234: "Zhou 2020 OSTI record 1608747 (no full text, 404)",
    235: "OSTI full texts used are listed in references.md",
    242: "Bentria 2022 files on figshare: figures and text only, no ffield",
    245: "Meng 2025 JOM (NN Fe-C-H) kept; Jensen 2013 thesis (PDF 403); Kholtobina 2020 passed to section C",
    246: "Meng 2025 kept; Allera 2022 (HAL) noted for section C",
    247: "title noted, not read", 248: "Li 2025 nanoreactor MD noted, not read",
}

KEPT.update({
    180: "kept Zenodo record 10215578 (DeepCNT-22 model, LAMMPS inputs, VASP settings), downloaded to /tmp/run8-ff/",
    181: "nothing beyond record 10215578", 182: "nothing beyond record 10215578",
    223: "no Fe barrier values kept (left as a section C gap)",
})

C_WORDS = ("adsorption", "Fe(110)", "Fe(100)", "cementite", "solution", "Hudson", "Sorescu", "Carter",
           "Domain", "Becquart", "Ackland", "interstitial", "allotropes", "Meschel", "Dragoni", "Rogal",
           "Kiuchi", "hydrogen solubility", "H interstitials", "vacancies", "C2Hx", "C2H4 dehydrogenation",
           "ethylene adsorption", "Fe(111)", "C2 hydrocarbon", "Fe-C alloys", "carbon interstitial",
           "Lo Ziegler", "Wood Vocadlo", "Kurz", "ethylene dehydrogenation", "di-sigma", "biblio batch",
           "PhysRevB", "cementite", "point defect", "hydrogen diffusivity", "Du Rogal")
D_WORDS = ("vertically aligned", "forest", "growth kinetics", "activation energ", "Bronikowski", "Puretzky",
           "Meshot", "Bedewy", "termination", "Arrhenius", "Raman", "lifetime", "Longer nanotubes",
           "Low temperature synthesis", "kinetic study", "in situ measurements", "growth dynamics",
           "array growth", "self-termination", "decoupled thermal", "surface diffusion: the low",
           "current understanding", "bundle arrays", "oxygen-free", "22070618", "nn2028715",
           "nl803277g", "s00339", "Chiang Sankaran", "carbon.2006.03.022", "ethylene decomposition iron surface carbon nanotube growth DFT")


def section_of(i, q):
    if i in KEPT:
        return "A/B"
    if any(w.lower() in q.lower() for w in D_WORDS):
        return "D"
    if any(w.lower() in q.lower() for w in C_WORDS):
        return "C"
    return "A/B"


def esc(s):
    return str(s).replace("|", "/").replace("\n", " ")


refs = ""
for f in ("refs_AB.md", "refs_C.md", "refs_D.md"):
    try:
        refs += open(P + f, encoding="utf-8").read().lower()
    except FileNotFoundError:
        pass

rows = []
for i, line in enumerate(open(P + "querylog.jsonl", encoding="utf-8"), 1):
    d = json.loads(line)
    q = d.get("query", "")
    sec = section_of(i, q)
    kept = KEPT.get(i, "")
    m = re.match(r'(?:work |refs |paper DOI:|DOI:"|)(10\.[^\s"]+)', q)
    if not kept and m:
        doi = m.group(1).lower().rstrip(",")
        kept = "cited in references.md" if doi in refs else "lookup only, not cited"
    if not kept and q.startswith("refs of W"):
        kept = "reference list screened for the force field the study used (see survey A, users and lineage)"
    if not kept and q.startswith("work W"):
        kept = "bibliographic lookup by OpenAlex id (source in references.md)"
    if not kept and d.get("engine", "").startswith("Europe PMC"):
        kept = "no PMC full text found"
    if not kept and sec == "A/B" and d.get("engine", "").startswith("Crossref"):
        kept = "bibliographic check of a source in references.md"
    if not kept and sec in ("C", "D"):
        kept = f"see the annotated section {sec} table"
    if not kept and ("top hit" in (d.get("note") or "")):
        kept = "top-hit check of a source listed in references.md (or noted as a lead)"
    if not kept:
        kept = "screened; nothing beyond the sources in references.md"
    rows.append((i, d.get("engine", ""), q, d.get("date", ""), d.get("hits"), d.get("note") or "", sec, kept))

dl = [json.loads(l) for l in open(P + "downloads.jsonl", encoding="utf-8")]

o = []
o.append("# Sources and queries: run 8 literature survey (Fe/C/H ReaxFF for CNT growth on Fe)\n")
o.append("All searches ran on 2026-12-11 (UTC) from the GitHub runner with plain HTTP requests and the "
         "User-Agent `run8-lit-survey/0.1 (scholarly literature survey script; python-requests)`, "
         "at most about three requests per second. I did not use Google Scholar, Sci-Hub, LibGen, "
         "sign-ins or spoofed browsers. A site that returned 403, a captcha or a JavaScript bot check "
         "was recorded and not retried.\n")
o.append("Engines: OpenAlex (`/works` search, `cites:` filter, `referenced_works`, abstract inverted "
         "index), Semantic Scholar (Graph API, batch), Crossref, arXiv API, Europe PMC REST, PubMed "
         "efetch, OSTI API, HAL API, NASA NTRS, the OpenKIM query API, the Zenodo API, the figshare "
         "API and the GitHub API. Section C and D queries ran in two parallel sub-searches, which logged "
         "to the same file. For OpenAlex relevance searches the hit count is the total number of "
         "matches, so a large number means a broad query, not a relevant one. Only the top 8 to 25 hits "
         "were screened.\n")
o.append("Contents: (1) the full query log with what was kept; (2) section C's annotated query table; "
         "(3) section D's annotated query table; (4) every download and fetch attempt.\n")
o.append("## 1. Full query log (every logged query, in order)\n")
o.append(f"{len(rows)} queries. Column \"Sec\" says which section the query served; for section C and D "
         "lines, the annotated tables in parts 2 and 3 give the detail.\n")
o.append("| # | Engine | Query | Date (UTC) | Hits | Sec | Kept / note |")
o.append("|---|---|---|---|---|---|---|")
for i, eng, q, date, hits, note, sec, kept in rows:
    k = kept if not note or note in kept else f"{kept} ({note})"
    o.append(f"| {i} | {esc(eng)} | {esc(q)[:160]} | {esc(date)} | {'' if hits is None else hits} | {sec} | {esc(k)} |")
o.append("")
for name, title in (("sources_C.md", "2. Section C annotated queries (reference values)"),
                    ("sources_D.md", "3. Section D annotated queries (rate comparisons)")):
    o.append(f"## {title}\n")
    try:
        body = open(P + name, encoding="utf-8").read()
    except FileNotFoundError:
        body = "(not available)\n"
    body = re.sub(r"^# .*\n", "", body, count=1)
    body = re.sub(r"^## ", "### ", body, flags=re.M)
    o.append(body.strip() + "\n")
o.append("## 4. Downloads and fetch attempts (all files under /tmp/run8-lit/dl/ or /tmp/run8-ff/)\n")
o.append("| # | Date (UTC) | URL | HTTP | Result | Saved as |")
o.append("|---|---|---|---|---|---|")
for j, d in enumerate(dl, 1):
    if d.get("blocked"):
        res = "blocked from runner (not retried)"
    elif d.get("error"):
        res = "error: " + esc(d["error"])[:60]
    elif d.get("status") and int(d["status"]) >= 400:
        res = "failed"
    else:
        res = "ok" + (f", {d.get('pages')} pages" if d.get("pages") else "")
    if d.get("note"):
        res += f"; {esc(d['note'])[:80]}"
    path = d.get("path") or ""
    saved = path if (res.startswith("ok") and path) else ""
    o.append(f"| {j} | {esc(d.get('date', ''))} | {esc(d.get('url', ''))} | {d.get('status', '')} | {res} | {saved} |")
o.append("")
open(OUT, "w", encoding="utf-8").write("\n".join(o))
print("wrote", OUT, len(rows), "queries,", len(dl), "downloads")
