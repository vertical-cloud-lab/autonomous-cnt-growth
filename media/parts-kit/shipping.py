"""How the kit's large items ship, for the unboxing clips (Sterling at 0:53 of the v4 video: "funny to see a MiR 250
coming out of a cardboard box. Would be a crate on a pallet.").

Each entry says how the maker (or its distributor) ships the item, how sure that is, and where it says so:

- kind: "crate" (a plywood crate on a pallet; its cover, the four walls and the lid, lifts off in one piece),
  "collars" (stacked wooden pallet collars and a lid on a pallet, as MiR and Enabled Robotics ship; the lid comes off,
  then the collars one by one), "carton-pallet" (a carton on a pallet; its flaps open), "carton" (a plain carton, drawn
  as before: the entry only records that the item was looked at);
- basis: "maker states", "distributor or reseller states", "size from the maker" (the package's size is published,
  not what it is) or "assumed" (nothing public found; the reason is in `note`). The clip's label says so on screen;
- what, lead, how: the product's short name; words before "in" on the label ("assembled, arm folded, "); the
  label's wording of the basis when the default does not fit;
- assemble: the line's products ship assembled (kit_render.assembled_mesh puts them together);
- source: where the basis comes from (a public page or manual, with the page or section); empty when assumed;
- outside: the crate's or carton's outside size in mm (length, width, height, pallet included) where the source gives
  one; None means the package is drawn around the part with a fixed clearance;
- note: what the source says, in short.

Keys are BOM line ids, or "<line id>:<library ref>" for one product of a line that ships as several. The research
behind each entry (quotes, pages, what was assumed) is in media/narrated/v5-handoff/packaging.md.

A drawn line whose largest size is LARGE_MM or more and has no entry here is listed in each clip's steps.json
(`large_unpacked`), so a big item can't come out of a carton unexamined.
"""
from __future__ import annotations

LARGE_MM = 450.0

_CARTON = dict(kind="carton", basis="assumed", source="", outside=None,
               note="a parcel or freight carton, as is usual for a catalog part this size and weight; drawn as before")

PACK: dict[str, dict] = {
    # The MC250 ships as one robot: Enabled Robotics' crate holds the ER-FLEX on the MiR250 with the UR arm folded on
    # the tower, on a EUR pallet inside stacked pallet collars printed "ENABLED ROBOTICS", with foam blocks; it drives
    # off down a ramp. MiR's own crate for a bare MiR250 has the same parts: "The bottom of the box (the pallet) / The
    # lid of the box (the ramp) / The walls of the box / Protective foam blocks".
    "R1": dict(kind="collars", basis="maker states", what="MC250, assembled", lead="assembled, arm folded, ",
               source="Enabled Robotics, 'Unboxing the ER-FLEX Mobile Cobot in Under an Hour' "
                      "(youtube.com/watch?v=iJVw1z8hCdw, a frame showing the EUR pallet and the collars); MiR250 User "
                      "Guide 2.1, 'Unpacking' and 'Packing for transportation'",
               outside=(1200.0, 800.0, None), assemble=True,
               note="EUR pallet 1200 x 800 mm. Neither maker gives the crate's height or how the arm is folded: the "
                    "collars are stacked to clear the robot, and the arm is drawn in the robot model's stow pose "
                    "(design/robotics/cad/model.py, STOW_Q). Foam blocks and straps are not drawn."),
    "R11": dict(kind="carton", basis="maker states", what="MiR Charge 48V", outside=None,
                source="MiR Charge 48V Operating Guide v1.3, pp. 10-11: 'the content of the MiRCharge 48V box'",
                note="a box; the unit weighs 21 kg"),
    "G1": dict(kind="crate", basis="size from the maker", what="MTI OTF-1200X-S",
               source="MTI product page (web.archive.org copy of 2025-11-10): 'Shipping Package Size: 40''(L) x "
                      "30''(W) x 35''(H) Shipping Weight 110 lbs'; MTI's shipping page: 'Large items will be shipped "
                      "by LTL Freight'",
               outside=(1016.0, 762.0, 889.0),
               note="MTI gives the package's size and weight and sends it by freight, but not what the package is: "
                    "a plywood crate on a skid is assumed. MTI Korea lists 48 x 24 x 28 in. and 100 lb."),
    "SF28": dict(kind="carton-pallet", basis="maker states", what="Labconco XPert Nano 3887320", outside=None,
                 source="Labconco XPert Nano enclosures manual, pp. 8-9: 'Carefully remove the shrink-wrap or carton "
                        "on the enclosure' and 'placing a flat, low dolly under the shipping skid'",
                 note="a carton (or shrink-wrap) on a wooden skid; 116 kg"),
    "SF22": dict(kind="carton-pallet", basis="assumed", what="Matheson 1179F", outside=None, source="",
                 how="assumed: Matheson gives only its 540 lb shipping weight",
                 note="Matheson's 1170 brochure gives the shipping weight, 540 lb; a comparable USA Safety cabinet "
                      "'Ships fully assembled on a pallet by freight truck'"),
    "G40": dict(kind="carton", basis="maker states", what="Agilent IDP-3", outside=None,
                source="Agilent IDP-3 user manual (2023), p. 143: 'The pump is supplied in a special protective "
                       "packing'",
                note="a carton marked This End Up, 10.5 kg with the pump"),
    # not drawn in the kit (no model), recorded for the hand-off
    "SF35": dict(_CARTON, what="Labconco base stand", note="assumed: a carton with the frame and loose legs, 45 kg"),
    "LL1": dict(kind="carton-pallet", basis="maker states", what="Uline H-11220", outside=None,
                source="uline.com/Product/Detail/H-11220: 'SHIPS UNASSEMBLED VIA MOTOR FREIGHT'; instructions "
                       "IH-9638: 'Hardware packs are included in tabletop and frame packaging'",
                note="unassembled: a tabletop package and a frame package by motor freight (the pallet is assumed)"),
    "LL2": dict(kind="carton-pallet", basis="maker states", what="Uline H-11221", outside=None,
                source="uline.com/Product/Detail/H-11221: 'SHIPS UNASSEMBLED VIA MOTOR FREIGHT'",
                note="as LL1"),
}
# the other lines whose largest size is LARGE_MM or more: plates, sheets, tubing, enclosures and breadboards that a
# parcel or freight carton suits; looked at one by one (2026-12-15), none from a maker that ships it otherwise
for _id in ("G2", "G23", "G33", "G71", "G71a", "G72", "G72a", "G73", "G80", "M11", "M24", "M26", "R7a", "R9a",
            "R9b", "E817", "E818", "E820", "E821", "MTR6"):
    PACK.setdefault(_id, dict(_CARTON))


def lookup(line_id: str, ref: str | None = None) -> dict | None:
    """The packaging entry for a BOM line, or for one product of a composite line."""
    if ref is not None and f"{line_id}:{ref}" in PACK:
        return PACK[f"{line_id}:{ref}"]
    return PACK.get(line_id)


def label(p: dict | None) -> str:
    """The packaging line on the clip's label: what it ships in, and how sure that is."""
    if p is None:
        return ""
    what = {"crate": "a plywood crate on a pallet", "collars": "a crate of pallet collars on a pallet",
            "carton-pallet": "a carton on a pallet", "carton": "a carton"}[p["kind"]]
    how = p.get("how") or {"maker states": "as the maker ships it",
                           "distributor or reseller states": "as its distributor ships it",
                           "size from the maker": "the maker's package size; the crate is assumed",
                           "assumed": "assumed: no shipping details published"}[p["basis"]]
    return f"Ships {p.get('lead', '')}in {what} ({how})"
