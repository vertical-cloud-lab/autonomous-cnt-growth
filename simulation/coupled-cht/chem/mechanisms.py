# Copied from simulation/gas-chemistry/scripts/mechanisms.py (run 3 of the simulation wave, branch claude/simulation-wave,
# commit f041611); only CACHE changed, to this folder's gitignored mech-cache/.
"""Download, hash-check and convert the candidate gas-phase mechanisms for the preheater model.

The mechanism files are not committed: they are the authors' work, and none of the three sites states a
license that allows redistribution. This script downloads each file from its authors' site, checks its
SHA-256 against the value recorded on 2026-12-11, and converts it to Cantera YAML with ck2yaml into
`../mechanisms/cache/` (gitignored). A changed hash stops the run: rerun with --accept-new-hash only after
reading what changed.

    python simulation/gas-chemistry/scripts/mechanisms.py            # fetch and convert all
    python simulation/gas-chemistry/scripts/mechanisms.py --list     # show the registry

Cantera 3.2.0 (ck2yaml --permissive). GRI-Mech 3.0 ships with Cantera (gri30.yaml) and is kept only as the
hand calculation's reference: it is a natural-gas combustion mechanism, not a pyrolysis one.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / "mech-cache"

CRECK = ("https://raw.githubusercontent.com/CRECKMODELING/Kinetic-Mechanisms/e70c7b72cb27/"
         "Gas-Phase/CoreMechanism_C0-C4/C1_C3_HT_114_1999/")
ABF = "http://combustion.berkeley.edu/soot/mechanisms/abf_files/"
ARAMCO = ("https://www.universityofgalway.ie/media/researchcentres/combustionchemistrycentre/files/"
          "mechanismdownloads/aramcomech30/")
NORINAGA = ("https://detchem.com/mechanisms/pyrolysis-of-ethylene-acetylene-and-propylene-in-cvd-of-carbon-"
            "10-march-2005/download/")

REGISTRY: dict[str, dict] = {
    "creck": {
        "label": "CRECK C1-C3 HT (2003 release), 114 species, 1999 reactions",
        "files": {
            "kinetics": (CRECK + "kinetics.CHEMKIN.CKI",
                         "ff072615efdc383739ed371ec8da08078c93fbffbf9c505e40fdd927566b6f3f"),
            "thermo": (CRECK + "thermo.CHEMKIN.CKT",
                       "98a9de4bd637079b1982213fc5dec5304c555f960297230696303842db0501d6"),
            "transport": (CRECK + "TOT2003.TRAN",
                          "270e97cbb505606496004757a747b373ea6e7c3bd3b2679bbe1fde0f5e577941"),
        },
        "cite": "Ranzi et al., Prog. Energy Combust. Sci. 38, 468 (2012), doi:10.1016/j.pecs.2012.03.004; "
                "Ranzi et al., Int. J. Chem. Kinet. 46, 512 (2014), doi:10.1002/kin.20867; C0-C2 core from "
                "Metcalfe et al., Int. J. Chem. Kinet. 45, 638 (2013), doi:10.1002/kin.20802 (the repo README's list)",
        "terms": "CRECK README: 'freely available in CHEMKIN format'; no LICENSE file in the repository "
                 "(checked 2026-12-11); not redistributed here",
        "repo_commit": "CRECKMODELING/Kinetic-Mechanisms e70c7b72cb27 (2023-11-07), last commit touching this folder",
    },
    "abf": {
        "label": "ABF (Appel, Bockhorn, Frenklach 2000), 1 bar version, 101 species, 544 reactions",
        "files": {
            "kinetics": (ABF + "abf_mech1bar.dat",
                         "da2e22261984403ac5c1fcc548be54003232e9d3645c0b5689b46a57b00e2f2d"),
            "thermo": (ABF + "abf_thermo.dat",
                       "e67b11df4a139f67c1e85c279901e45fa5a7d2988d64f375cba42da9f3196f99"),
            "transport": (ABF + "abf_transport.dat",
                          "95cacc1385d4028367d6ec0d2f2123293013bf453b93c9707df9ee6657e88ed2"),
        },
        "cite": "Appel, Bockhorn, Frenklach, Combust. Flame 121, 122 (2000), doi:10.1016/S0010-2180(99)00135-2",
        "terms": "no license stated on combustion.berkeley.edu/soot/mechanisms/abf.html (checked 2026-12-11); "
                 "not redistributed here",
    },
    "aramco3": {
        "label": "AramcoMech 3.0, 581 species, 3037 reactions",
        "files": {
            "kinetics": (ARAMCO + "AramcoMech3.0.MECH",
                         "4c1bbcc0e9b7e5ef813628cc76f291acd202e7ed2976326090cf7a6292fadbd6"),
            "thermo": (ARAMCO + "ARAMCOMECH30.THERM",
                       "9782155c1d08213155e7278fac5c63258553c8836ca9ab4d78bd341b0f0c3187"),
            "transport": (ARAMCO + "AramcoMech3.0.TRAN",
                          "c3085f7e0ca6f830763aa2195888e63a897b76c16006074e8720d919a672b87a"),
        },
        "cite": "Zhou et al., Combust. Flame 197, 423 (2018), doi:10.1016/j.combustflame.2018.08.006",
        "terms": "free download from the University of Galway Combustion Chemistry Centre; no license file; "
                 "not redistributed here",
    },
    "norinaga": {
        "label": "Norinaga-Deutschmann gas-phase mechanism for carbon CVD, DETCHEM version 1.0 (March 2005), "
                 "229 species, 758 reactions (2 irreversible), C and H only, no transport; converted by detchem2ck.py with Ar and N2 "
                 "added as inerts, one thermo typo fixed and 5 thermodynamically impossible reactions dropped "
                 "(231 species, 753 reactions; list in mechanisms/cache/norinaga2005_patches.txt)",
        "files": {
            "detchem": (NORINAGA + "gm_C2H4_C2H2_C3H6_2005_detchem.txt",
                        "5fd9ffc543037ff1cc765d9ead7a354d2a9985e14b06a2e70df78663a6c03f3e"),
            "thermo": (NORINAGA + "td__C2H4_C2H2_C3H6_2005.txt",
                       "8a043785ba1554b8dfe01a65830a96a220acbfb83d46efd14b439498272ffbb3"),
        },
        "convert": "detchem",
        "cite": "Norinaga and Deutschmann, Ind. Eng. Chem. Res. 46, 3547 (2007), doi:10.1021/ie061207p; "
                "Norinaga, Janardhanan, Deutschmann, Int. J. Chem. Kinet. 40, 199 (2008), doi:10.1002/kin.20302",
        "terms": "detchem.com mechanism page, no license or terms stated (checked 2026-12-11); not redistributed",
    },
    "gri30": {
        "label": "GRI-Mech 3.0 (ships with Cantera), 53 species, 325 reactions; reference only",
        "files": {},
        "cite": "Smith et al., GRI-Mech 3.0, http://combustion.berkeley.edu/gri-mech/",
        "terms": "bundled with Cantera",
    },
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(name: str, accept_new_hash: bool = False) -> Path:
    """Download one mechanism's files into the cache, check hashes, convert; return the YAML path."""
    if name == "gri30":
        return Path("gri30.yaml")
    entry = REGISTRY[name]
    d = CACHE / name
    d.mkdir(parents=True, exist_ok=True)
    out = CACHE / f"{name}.yaml"
    paths = {}
    for role, (url, want) in entry["files"].items():
        p = d / url.rsplit("/", 1)[-1]
        if not p.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "cantera-mechanism-fetch (research use)"})
            with urllib.request.urlopen(req, timeout=120) as r, open(p, "wb") as f:
                f.write(r.read())
        got = sha256(p)
        if got != want and not accept_new_hash:
            raise SystemExit(f"{name}/{p.name}: SHA-256 {got} differs from the recorded {want}; "
                             "read the change, then rerun with --accept-new-hash")
        paths[role] = p
    if not out.exists() and entry.get("convert") == "detchem":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import detchem2ck
        detchem2ck.convert(paths["detchem"], paths["thermo"], out)
    if not out.exists():
        cmd = [sys.executable, "-I", "-m", "cantera.ck2yaml", f"--input={paths['kinetics']}",
               f"--thermo={paths['thermo']}", f"--transport={paths['transport']}", f"--output={out}",
               "--permissive", "--quiet"]
        subprocess.run(cmd, check=True, cwd=str(d))
    return out


def yaml_path(name: str) -> str:
    """Path Cantera should load for a mechanism (fetching and converting it on first use)."""
    p = fetch(name)
    return str(p)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--accept-new-hash", action="store_true")
    ap.add_argument("names", nargs="*", default=[n for n in REGISTRY if n != "gri30"])
    a = ap.parse_args()
    if a.list:
        print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "files"} for k, v in REGISTRY.items()},
                         indent=1))
        return
    import cantera as ct
    for n in a.names:
        y = fetch(n, a.accept_new_hash)
        g = ct.Solution(str(y))
        print(f"{n}: {g.n_species} species, {g.n_reactions} reactions -> {y}")


if __name__ == "__main__":
    main()
