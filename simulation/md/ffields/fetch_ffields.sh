#!/usr/bin/env bash
# Fetch the ReaxFF parameter files run 8 screened, pinned to a commit and checked by SHA-256.
# They are third-party files and are never committed (see ../.gitignore); this script is the record
# of where each came from. Usage: bash simulation/md/ffields/fetch_ffields.sh [DEST]
#
# Sources:
#  - by-student-2017/lammps_education_reaxff_win (GitHub, no license stated): a teaching collection
#    of published ReaxFF files in LAMMPS format, indexed against Table 6 of Mao et al., Prog. Energy
#    Combust. Sci. 97, 101084 (2023). Pinned at commit 055804c838e0 (2025-10-23). The file-to-paper
#    mapping is the collection's README; run 8 checked it against the papers' printed parameters
#    where they exist (see ../literature/ffield_availability.md).
#  - lammps/lammps potentials/ (GPL-2.0): ffield.reax.Fe_O_C_H, Aryanpour, van Duin and Kubicki,
#    J. Phys. Chem. A 114, 6298 (2010), pinned at the stable_22Jul2025_update4 tag.
set -euo pipefail
DEST=${1:-$(cd "$(dirname "$0")" && pwd)/files}
mkdir -p "$DEST"
COLL=https://raw.githubusercontent.com/by-student-2017/lammps_education_reaxff_win/055804c838e0d18aad321b631e138ca2e2635d9a/potentials
LMPP=https://raw.githubusercontent.com/lammps/lammps/stable_22Jul2025_update4/potentials
# name | url | sha256 | paper
while IFS='|' read -r name url sha paper; do
  [ -z "$name" ] && continue
  f="$DEST/$name"
  [ -f "$f" ] || curl -sSfL -m 120 -o "$f" "$url"
  got=$(sha256sum "$f" | cut -d' ' -f1)
  if [ "$got" != "$sha" ]; then echo "CHECKSUM MISMATCH: $name ($got)"; exit 1; fi
  echo "ok  $name  ($paper)"
done <<LIST
ffield.reax.2016X5.CHFe|$COLL/ffield.reax.2016X5.CHFe|3096afa195e4ff7688c44ffcf63a666c44dbdbc5908245a6da0d9955582d8b52|Islam, Zou, van Duin, Raman, PCCP 18, 761 (2016), doi:10.1039/C5CP06108C [chosen]
ffield.reax.040.CHOFeSCr|$COLL/ffield.reax.040.CHOFeSCr|cfd4260f7952b73af7a89445a00c39975d54818b16922f44c45443eb0aa52b9a|Shin et al., ACS Catal. 5, 7226 (2015), doi:10.1021/acscatal.5b01766
ffield.reax.2010X2.CHOFeCl|$COLL/ffield.reax.2010X2.CHOFeCl|46e947ca86d92c340ff1e099c6f7cef7dcf3c272fcec8dd87072aa2e40ce9d14|Aryanpour, van Duin, Kubicki, JPCA 114, 6298 (2010), full CHOFeCl file
ffield.reax.2019X1.CHOFeAlNiCuSCr|$COLL/ffield.reax.2019X1.CHOFeAlNiCuSCr|715227b3c42a74b2f2241f733b57a4d7d4081b769ed417211e7d09ec23d8e87c|Shabnam et al., PCCP 21, 9865 (2019) (Fe-C and Fe-H off)
ffield.reax.2018X10.CHOFe|$COLL/ffield.reax.2018X10.CHOFe|a489e675335c3d4e652c76f889fb94328c1fe58f79884370304deeab3f047696|Petucci et al., JCP 149, 014702 (2018) (no Fe bonds)
ffield.reax.080.COFe|$COLL/ffield.reax.080.COFe|e5eb833cdc8c0fd5854790bf027c42f86f8d4667d0d346581b308563b0b0cd5f|Lu et al., JPCC 122, 27582 (2018) (no H; file format rejected by LAMMPS)
ffield.reax.2021X24B.CFe|$COLL/ffield.reax.2021X24B.CFe|88f593a8eee2e1a11e84dec1aaea1cf534174af19747464b4bfde5be4e070339|Jongejan, MSc thesis, TU Eindhoven (2021)
ffield.reax.045.CHNi|$COLL/ffield.reax.045.CHNi|e433e4b5cc071fe9b2836f68a699698ad288f5565a7488c54bb63d505d920807|Mueller, van Duin, Goddard, JPCC 114, 4939 (2010) (Ni comparator)
ffield.reax.Fe_O_C_H|$LMPP/ffield.reax.Fe_O_C_H|201cb64d0f9c3f1ff89b72119692fcb81d8b87bbe1bea26756822e5d927ccb80|Aryanpour et al. 2010, LAMMPS copy (workflow test and negative control)
LIST
