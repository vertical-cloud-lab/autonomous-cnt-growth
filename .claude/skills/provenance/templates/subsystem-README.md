# <Subsystem name>

**Status (YYYY-MM-DD):** <concept / modeled / POC done / design frozen / built / tested / released>.
Update this line in every pull request that changes the subsystem; a status older than the newest
commit here is a finding.

**Revision:** <A, B, ...> (released as the tag `<subsystem>-rev<X>`, or not yet released)

## What it does

<Two or three sentences. The requirements it meets (REQ-nnn) and the science questions they serve
(SQ-nn).>

## Files

| Path | What it is | Made by |
|---|---|---|
| `cad/model.py` | Parametric model, the source of every CAD file | hand + agent |
| `out/` | STEP, STL, renders, mass table (generated; see `out/MANIFEST.json`) | `cad/model.py` |
| `../../build/<subsystem>/steps.json` | Assembly steps (generated instructions come from it) | hand + agent |

## How to regenerate

```bash
python3.12 -m venv /tmp/cadvenv && /tmp/cadvenv/bin/pip install -r requirements-cad.txt
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python cad/model.py --out out --render
python .claude/skills/provenance/scripts/manifest.py write out --cmd "<the line above>" \
    --packages cadquery,cadquery-ocp,pyvista
```

## Checks that must pass

```bash
/tmp/cadvenv/bin/python cad/model.py --out out            # interference, clearance, line of sight
python .claude/skills/assembly-instructions/scripts/check_assembly.py ../../build/<subsystem>/steps.json \
    --bom ../../bom/bom.csv --model cad/model.py
python .claude/skills/provenance/scripts/manifest.py check out --sources cad
```

## Open items

<Findings, unconfirmed dimensions (vendor STEP not yet fetched, measured value missing), risks.>
