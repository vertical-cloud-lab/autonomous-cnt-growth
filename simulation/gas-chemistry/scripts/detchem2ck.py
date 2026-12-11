"""Convert the Norinaga-Deutschmann gas-phase mechanism (DETCHEM/HOMREA format, version 1.0, March 2005)
to CHEMKIN, then to Cantera YAML with ck2yaml.

The DETCHEM-format file is used, not the CHEMKIN file on the same page, whose fall-off low-pressure
A-factors are off by 10^6 (the Pi extraction's comparison with the 2007 supporting information).
Format (file header): k = A T^b exp(-Ea/RT), A in cm, mol, s, Ea in kJ/mol; every reaction reversible,
backward rates from thermodynamics; "+M(n)" marks a third body with the collision-efficiency group n
listed at the end of the file; a "LOW" line after a reaction makes it a fall-off reaction (Lindemann,
or Troe with a "TROE a T*** T* T**" line, CHEMKIN's order). Lines starting with "*" are comments; the
"**** times x" comments record adjustments already applied to A by the authors.

Species names that CHEMKIN cannot parse are renamed in both files: a leading digit (3CH2 -> CH2,
1CH2 -> CH2(S), 1-C6H12 -> C6H12-1, 4m1pent -> C6H12-4M1P), "*" -> "J", a trailing "-" -> "JX",
")" -> "_". Reactions with the same reactants and products (either direction) are marked DUPLICATE.
">" in place of "=" marks an irreversible reaction (two in the file); it becomes "=>". Ar and N2 are
added as inert species (NASA polynomials from Cantera's bundled gri30.yaml; third-body efficiency 1)
so that diluted validation feeds can be run; the published file has C and H only.

Changes to the published files (each is listed in norinaga2005_patches.txt next to the output):

- Thermo typo: ACH3CH3 (xylene, one temperature range written twice) has a1 = +2.9605 in its
  high-temperature set and -2.9605 in its low-temperature set. The low set gives 17.6 kJ/mol at
  298 K (xylene isomers: 17-19 kJ/mol) and Cp/R = 15.4 at 300 K; the high set adds 5.9 R to Cp and
  makes xylene 10^15 times too stable above 1000 K, so the high set's a1 is set to -2.9605.
- DROP: reactions whose forward rate, as written, is thermodynamically impossible (the reaction is
  endothermic by much more than its activation energy, so detailed balance gives a reverse rate
  constant 10^3 to 10^23 times the collision limit at 800 C). In DETCHEM these run in partial
  equilibrium that lies far to the reactant side and carry almost no net flux; with their reverse
  rates, Cantera's integrator fails. Removing them is the closest integrable equivalent.
  norinaga_drop_check.py bounds the effect: it keeps them irreversible as written (their whole
  forward rate, none of the reverse) and reruns V1, V1b and V3.

    python simulation/gas-chemistry/scripts/detchem2ck.py <mechanism.txt> <thermo.txt> <out.yaml>
"""
from __future__ import annotations

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[EeDd][-+]?\d+)?"
RX = re.compile(rf"^(?P<eq>.*?[=>].*?)\s*(?P<A>[-+]?(?:\d+\.?\d*|\.\d+)[EeDd][-+]?\d+)\s*(?P<b>{NUM})\s+(?P<Ea>{NUM})\s*$")
# source line numbers of reactions removed (see the module docstring), with the reason recorded in
# the patch file; kr/klim is the reverse rate constant over the collision limit at 800 C, 8 kPa
DROP = {
    103: "C2H2 + H = CH + 1CH2: endothermic 566 kJ/mol, Ea 48 kJ/mol; kr/klim 2e23",
    237: "C3H6 + C2H = C4H61 + CH: endothermic 190 kJ/mol, Ea 0; kr/klim 1e7",
    300: "C4H2 + C4H2 = C8H2 + H + H: endothermic 452 kJ/mol, Ea 234 kJ/mol; kr/klim 2e6",
    811: "A3CH2 = A3CH2R + H: endothermic 111 kJ/mol, Ea 50 kJ/mol; kr/klim 3e7",
    139: "C2H3 + C2H3 = C4H4 + H + H: endothermic 173 kJ/mol, Ea 0; kr/klim 1e4",
}
THERMO_FIX = {"ACH3CH3": "high-temperature a1 set to the low-temperature a1 (-2.9605; sign typo)"}
FIXED = {"3CH2": "CH2", "1CH2": "CH2(S)", "1-C6H12": "C6H12-1", "4m1pent": "C6H12-4M1P"}


def sanitize(name: str) -> str:
    if name in FIXED:
        return FIXED[name]
    n = name.replace("*", "J").replace(")", "_")
    if n.endswith("-"):
        n = n[:-1] + "JX"
    return n


def inert_thermo() -> list[str]:
    """CHEMKIN thermo entries for AR and N2 from Cantera's bundled GRI-Mech 3.0 (inert diluents)."""
    import cantera as ct
    g = ct.Solution("gri30.yaml", transport_model=None)
    out = []
    for nm, el in (("AR", "AR  1"), ("N2", "N   2")):
        th = g.species(nm).thermo
        c = th.coeffs  # Tmid, high-T a1..a7, low-T a1..a7
        v = list(c[1:8]) + list(c[8:15])
        out.append(f"{nm:<18}{'GRI30':<6}{el:<20}G{th.min_temp:10.3f}{th.max_temp:10.3f}{c[0]:8.2f}".ljust(79) + "1")
        for row, (a, b) in zip("234", ((0, 5), (5, 10), (10, 14))):
            out.append("".join(f"{x:15.8E}" for x in v[a:b]).ljust(79) + row)
    return out


def parse(path: Path, dropped_as: str = "drop"):
    """dropped_as="drop" removes the DROP reactions; "forward" keeps them, irreversible as written (the
    worst case used by norinaga_drop_check.py: their full forward rate with none of the reverse)."""
    lines = Path(path).read_text(errors="replace").splitlines()
    rxns, eff = [], {}
    i = 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s.startswith("COLLISION EFFICIENCIES"):
            j = i + 1
            while j + 1 < len(lines) and lines[j].strip().startswith("M("):
                head = lines[j].split("=")
                grp = head[0].strip()
                names = [x.strip() for x in head[1].split("+")]
                vals = [float(v) for v in lines[j + 1].split()]
                eff[grp] = dict(zip(names, vals))
                j += 2
            break
        if not s or s.startswith("*") or ("=" not in s and ">" not in s) or s.startswith(("LOW", "TROE")):
            if s.startswith("LOW") and rxns:
                rxns[-1]["low"] = [float(x) for x in re.findall(NUM, s[3:])][:3]
            elif s.startswith("TROE") and rxns:
                rxns[-1]["troe"] = [float(x) for x in re.findall(NUM, s[4:])]
            i += 1
            continue
        m = RX.match(ln.rstrip())
        if not m:
            raise ValueError(f"line {i + 1} not understood: {ln!r}")
        rev = "=" in m.group("eq")
        lhs, rhs = m.group("eq").split("=" if rev else ">")
        R = [x.strip() for x in lhs.split("+") if x.strip()]
        P = [x.strip() for x in rhs.split("+") if x.strip()]
        mR = [x for x in R if x.startswith("M(")]
        mP = [x for x in P if x.startswith("M(")]
        rxns.append({"line": i + 1, "rev": rev, "R": [x for x in R if not x.startswith("M(")],
                     "P": [x for x in P if not x.startswith("M(")], "M": (mR or mP or [None])[0],
                     "A": float(m.group("A").replace("D", "E")), "b": float(m.group("b")), "Ea": float(m.group("Ea"))})
        i += 1
    # the LOW/TROE lines follow their reaction directly; the loop above attached them
    if dropped_as == "drop":
        return [r for r in rxns if r["line"] not in DROP], eff
    if dropped_as.startswith("forward"):
        # "forward": all five kept, irreversible as written; "forward:<line>": only that one kept
        keep = set(DROP) if dropped_as == "forward" else {int(dropped_as.split(":")[1])}
        rxns = [r for r in rxns if r["line"] not in DROP or r["line"] in keep]
        for r in rxns:
            if r["line"] in keep:
                r["rev"] = False
    return rxns, eff  # "reversible": as published (DETCHEM's treatment; Cantera cannot integrate it)


def write_chemkin(rxns, eff, thermo_in: Path, ck_out: Path, th_out: Path):
    species = []
    for r in rxns:
        for s in r["R"] + r["P"]:
            if s not in species:
                species.append(s)
    names = {s: sanitize(s) for s in species}
    th_lines = Path(thermo_in).read_text(errors="replace").splitlines()
    out_th, k = ["THERMO", "   300.000  1000.000  5000.000"], 0
    th_names = set()
    while k < len(th_lines):
        ln = th_lines[k]
        if len(ln) >= 80 and ln[79] == "1" and k + 3 < len(th_lines):
            nm = ln[:18].split()[0]
            new = sanitize(nm)
            th_names.add(nm)
            out_th.append(new.ljust(18) + ln[18:])
            body = list(th_lines[k + 1:k + 4])
            if nm in THERMO_FIX:  # high-T a1 (line 2, columns 1-15) <- low-T a1 (line 3, columns 31-45)
                body[0] = body[1][30:45] + body[0][15:]
            out_th += body
            k += 4
            continue
        k += 1
    out_th += inert_thermo()
    out_th.append("END")
    missing = [s for s in species if s not in th_names]
    if missing:
        raise ValueError(f"species without thermo: {missing}")
    if len(set(names.values())) != len(names):
        dup = [v for v, c in Counter(names.values()).items() if c > 1]
        raise ValueError(f"renaming collides: {dup}")
    Path(th_out).write_text("\n".join(out_th) + "\n")
    keyset = Counter()
    for r in rxns:
        a = tuple(sorted(r["R"])), tuple(sorted(r["P"]))
        keyset[tuple(sorted(a))] += 1
    out = ["ELEMENTS C H AR N END", "SPECIES"]
    out += ["  " + " ".join(names[s] for s in species[i:i + 8]) for i in range(0, len(species), 8)]
    out += ["  AR N2"]
    out += ["END", "REACTIONS KJOULES/MOLE MOLES"]
    for r in rxns:
        lhs = " + ".join(names[s] for s in r["R"])
        rhs = " + ".join(names[s] for s in r["P"])
        if r.get("low"):
            eq = f"{lhs} (+M) = {rhs} (+M)"
        elif r["M"]:
            eq = f"{lhs} + M = {rhs} + M"
        else:
            eq = f"{lhs} = {rhs}"
        if not r["rev"]:
            eq = eq.replace(" = ", " => ", 1)
        out.append(f"{eq:60s} {r['A']:.4E} {r['b']:8.3f} {r['Ea']:10.3f}   ! line {r['line']}")
        if r["M"]:
            e = eff[r["M"]]
            out.append("    " + " ".join(f"{names.get(s, sanitize(s))}/{v:.2f}/" for s, v in e.items()
                                         if s in names or sanitize(s) in names.values()))
        if r.get("low"):
            A, b, Ea = r["low"]
            out.append(f"    LOW / {A:.4E} {b:.3f} {Ea:.3f} /")
            if r.get("troe"):
                out.append("    TROE / " + " ".join(f"{x:g}" for x in r["troe"]) + " /")
        a = tuple(sorted(r["R"])), tuple(sorted(r["P"]))
        if keyset[tuple(sorted(a))] > 1:
            out.append("    DUPLICATE")
    out.append("END")
    Path(ck_out).write_text("\n".join(out) + "\n")
    return names


def convert(mech: Path, thermo: Path, out_yaml: Path, dropped_as: str = "drop") -> Path:
    rxns, eff = parse(mech, dropped_as)
    d = Path(out_yaml).parent
    stem = "norinaga2005" if dropped_as == "drop" else f"norinaga2005_{dropped_as.replace(':', '_')}"
    ck, th = d / f"{stem}.ck", d / f"{stem}.therm"
    names = write_chemkin(rxns, eff, thermo, ck, th)
    subprocess.run([sys.executable, "-I", "-m", "cantera.ck2yaml", f"--input={ck}", f"--thermo={th}",
                    f"--output={out_yaml}", "--permissive", "--quiet"], check=True, cwd=str(d))
    if dropped_as != "drop":
        return Path(out_yaml)
    (d / "norinaga2005_names.txt").write_text("\n".join(f"{k} -> {v}" for k, v in names.items() if k != v) + "\n")
    (d / "norinaga2005_patches.txt").write_text(
        "".join(f"dropped, source line {k}: {v}\n" for k, v in sorted(DROP.items()))
        + "".join(f"thermo, {k}: {v}\n" for k, v in THERMO_FIX.items())
        + "".join(f"irreversible ('>'), source line {r['line']}\n" for r in rxns if not r["rev"]))
    return Path(out_yaml)


if __name__ == "__main__":
    print(convert(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])))
