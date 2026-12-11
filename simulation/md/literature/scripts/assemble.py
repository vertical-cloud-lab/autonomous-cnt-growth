"""Assemble survey.md and references.md from the part files. Run with python3 -I."""
import re
P = "/tmp/run8-lit/parts/"
rd = lambda f: open(P + f, encoding="utf-8").read().strip() + "\n"

# survey.md
head = rd("survey_head.md")
ab = rd("survey_AB.md")
c = rd("survey_C.md")
c = re.sub(r"^## ", "### ", c, flags=re.M)
c = re.sub(r"^# C\.", "## C.", c, count=1, flags=re.M)
c = c.replace("Full citations are in `parts/refs_C.md`", "Full citations are in `references.md`")
d = rd("survey_D.md")
survey = "\n".join([head, ab, c, d])
open("/tmp/run8-lit/survey.md", "w", encoding="utf-8").write(survey)

# references.md
hdr = """# References: run 8 literature survey (Fe/C/H ReaxFF for CNT growth on Fe)

One bullet per source. Each gives authors, title, journal, volume, pages, year and DOI link; the
access type (`oa` with the URL actually read, `abstract-only` or `metadata-only`); what was verified
and where; and key numbers. A source used in more than one section appears once in each, with what
was checked for that section. Sections A and B were searched together. Sections C and D came from
parallel sub-searches and keep their own formatting. Downloaded copies are under `/tmp/run8-lit/dl/`.
Publisher PDFs are not redistributed; link the DOI.
"""
ab = rd("refs_AB.md")
ab = re.sub(r"^### ", "## ", ab, flags=re.M)
parts = [hdr, ab]
for f, title in (("refs_C.md", "## C. Reference values (sources for section C)"),
                 ("refs_D.md", "## D. Rate comparisons (sources for section D)")):
    t = rd(f)
    t = re.sub(r"^## ", "### ", t, flags=re.M)
    t = re.sub(r"^# .*$", title, t, count=1, flags=re.M)
    parts.append(t)
open("/tmp/run8-lit/references.md", "w", encoding="utf-8").write("\n".join(parts))
print("ok")
