"""How the kit's large items ship, for the unboxing clips (Sterling at 0:53 of the v4 video: "funny to see a MiR 250
coming out of a cardboard box. Would be a crate on a pallet.").

Each entry says how the maker (or its distributor) ships the item, how sure that is, and where it says so:

- kind: "crate" (a plywood crate on a pallet; its cover, the four walls and the lid, lifts off in one piece),
  "carton-pallet" (a carton on a pallet; its flaps open as before), "carton" (as before);
- basis: "maker states", "distributor or reseller states", or "assumed" (nothing public found; the reason is in
  `note`). The clip's label says "assumed" on screen for those;
- source: where the basis comes from (a public page or manual, with the page or section); empty when assumed;
- outside: the crate's or carton's outside size in mm (length, width, height, pallet included) where the source gives
  one; None means the package is drawn around the part with a fixed clearance;
- note: what the source says, in short.

Keys are BOM line ids, or "<line id>:<library ref>" for one product of a line that ships as several (R1: the MiR250,
the ER-FLEX top module and the UR12e arm are separate shipments).

A drawn line whose largest size is LARGE_MM or more and has no entry here is listed in each clip's steps.json
(`large_unpacked`), so a big item can't come out of a carton unexamined.
"""
from __future__ import annotations

LARGE_MM = 450.0

PACK: dict[str, dict] = {
    "R1:mobile-industrial-robots/mir250": dict(kind="crate", basis="assumed", what="MiR250", source="", outside=None,
                                               note="provisional"),
    "R1:enabled-robotics/102450": dict(kind="crate", basis="assumed", what="ER-FLEX top module", source="",
                                       outside=None, note="provisional"),
    "R1:universal-robots/ur12e-1300": dict(kind="carton-pallet", basis="assumed", what="UR12e arm", source="",
                                           outside=None, note="provisional"),
    "R11": dict(kind="carton-pallet", basis="assumed", what="MiR Charge 48V", source="", outside=None,
                note="provisional"),
    "G1": dict(kind="crate", basis="assumed", what="MTI OTF-1200X-S", source="", outside=None, note="provisional"),
}


def lookup(line_id: str, ref: str | None = None) -> dict | None:
    """The packaging entry for a BOM line, or for one product of a composite line."""
    if ref is not None and f"{line_id}:{ref}" in PACK:
        return PACK[f"{line_id}:{ref}"]
    return PACK.get(line_id)


def label(p: dict | None) -> str:
    """The packaging line on the clip's label: what it ships in, and how sure that is."""
    if p is None:
        return ""
    what = {"crate": "a plywood crate on a pallet", "carton-pallet": "a carton on a pallet",
            "carton": "a carton"}[p["kind"]]
    how = {"maker states": "as the maker ships it", "distributor or reseller states": "as its distributor ships it",
           "assumed": "assumed: no shipping details published"}[p["basis"]]
    return f"Ships in {what} ({how})"
