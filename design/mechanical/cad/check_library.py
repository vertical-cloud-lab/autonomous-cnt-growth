#!/usr/bin/env python3
"""Fidelity of the mechanical module's library parts: our reconstruction (own) against the maker's
STEP where it is cached (cad/vendor-cache/, fetched by cad/library/fetch_vendor_cad.py), in the
part's own frame (at the configuration the maker drew, from part.yaml `fidelity_compare`). Writes
out/library_fidelity.md; exits 1 if a cached part differs by 2 % or more in
an overall dimension or its center is more than 1 mm off (both frames must agree for the model's
datums to hold), unless part.yaml explains the difference under `fidelity_exception`.

    /tmp/cadvenv/bin/python design/mechanical/cad/check_library.py [--out design/mechanical/cad/out]

Parts with no vendor CAD (Lesker behind a login, Transducer Techniques, Omega, the screws drawn from
the standard) are listed with the source and confidence their part.yaml records.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import library as L  # noqa: E402

PARTS = [("accu-glass", "112056"), ("accu-glass", "100201"), ("accu-glass", "100791"), ("accu-glass", "100330"),
         ("accu-glass", "101040"), ("kurt-j-lesker", "QF50-200-T"), ("kurt-j-lesker", "QF50XQF40"),
         ("kurt-j-lesker", "QF40-150-C"), ("kurt-j-lesker", "QF40-150-SRV"), ("kurt-j-lesker", "QF50-200-C"),
         ("kurt-j-lesker", "QF50-200-SRV"), ("transducer-techniques", "GSO-100"), ("omega", "KMQIN-062U-24"),
         ("thorlabs", "DRV225"), ("thorlabs", "MTS25/M-Z8"), ("thorlabs", "PAS005"), ("thorlabs", "KB25/M"),
         ("thorlabs", "MB3060/M"), ("thorlabs", "AV4/M"), ("thorlabs", "CS165MU/M"), ("thorlabs", "M530L4"),
         ("thorlabs", "SM2F32-A"), ("edmund-optics", "63-729"), ("panasonic", "HL-G103-S-J"),
         ("mcmaster-carr", "92196A146"), ("mcmaster-carr", "92196A148"), ("mcmaster-carr", "92196A151"),
         ("mcmaster-carr", "91292A113"), ("thorlabs", "SH4MS06"), ("thorlabs", "SH4MS10"), ("thorlabs", "SH4MS16"),
         ("thorlabs", "SH4MS30"), ("thorlabs", "SH4MS40"), ("thorlabs", "SH6MS10"), ("thorlabs", "SH6MS16"),
         ("thorlabs", "SH6MS20")]


def own_and_vendor(vendor, pn, kw):
    m = L.module(vendor, pn)
    if hasattr(m, "own"):
        own = m.own(**kw)
        ven = m.vendor() if hasattr(m, "vendor") else None
    else:
        own = m.build("drawing", **kw)[0]
        try:
            ven, used = m.build("vendor")
            ven = ven if used == "vendor" else None
        except (FileNotFoundError, ValueError):
            ven = None
    return own, ven


def dims(wp):
    bb = wp.val().BoundingBox() if len(wp.vals()) == 1 else None
    if bb is None:
        import cadquery as cq
        bb = cq.Compound.makeCompound([v for v in wp.vals()]).BoundingBox()
    vol = sum(getattr(v, "Volume", lambda: 0.0)() for v in wp.vals())
    return (bb.xlen, bb.ylen, bb.zlen), (bb.center.x, bb.center.y, bb.center.z), vol


def meta(vendor, pn):
    f = L.folder(vendor, pn) / "part.yaml"
    try:
        return yaml.safe_load(f.read_text()) or {}
    except Exception:
        return {}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    a = ap.parse_args()
    rows, bad = [], []
    for vendor, pn in PARTS:
        y = meta(vendor, pn)
        kw = y.get("fidelity_compare") or {}       # e.g. the stroke the maker's STEP is drawn at
        own, ven = own_and_vendor(vendor, pn, kw)
        d_o, c_o, v_o = dims(own)
        src = (y.get("cad_source") or y.get("reconstruction") or y.get("cad", {}) or "")
        if isinstance(src, dict):
            src = src.get("source") or src.get("basis") or ""
        if ven is None:
            note = "no vendor CAD cached" if (y.get("vendor_cad") or {}).get("files") else "no vendor CAD (see part.yaml)"
            rows.append((f"{vendor}/{pn}", " x ".join(f"{v:.2f}" for v in d_o), "", "", "", "", note))
            continue
        d_v, c_v, v_v = dims(ven)
        worst = max(abs(o - v) / v * 100 for o, v in zip(d_o, d_v) if v > 1e-6)
        off = max(abs(o - v) for o, v in zip(c_o, c_v))
        vr = (v_o / v_v * 100) if v_v > 1e-6 else float("nan")
        exc = y.get("fidelity_exception")
        ok = worst < 2.0 and off <= 1.0
        if not ok and not exc:
            bad.append(f"{vendor}/{pn}")
        rows.append((f"{vendor}/{pn}", " x ".join(f"{v:.2f}" for v in d_o), " x ".join(f"{v:.2f}" for v in d_v),
                     f"{worst:.2f}", f"{off:.2f}", f"{vr:.0f}",
                     ("pass" if ok else ("explained: " + str(exc) if exc else "FAIL"))))
    out = ["# Library fidelity: mechanical module", "",
           "Our reconstruction (`own()`, what `model.py --cad own` uses) against the maker's STEP from "
           "`cad/vendor-cache/` in the part's own frame. Overall dimensions (bounding box, mm), the worst "
           "axis difference, the bounding-box center offset (frames must agree) and our volume as a "
           "percentage of the vendor's (volumes differ where we leave out threads, text and internal parts; "
           "the dimensions and frames are what the model's checks rely on). Generated by "
           "`design/mechanical/cad/check_library.py`.", "",
           "| Part | Own x, y, z | Vendor x, y, z | Worst axis (%) | Center offset (mm) | Volume own/vendor (%) | Result |",
           "|---|---|---|---|---|---|---|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    out += ["", f"{sum(1 for r in rows if r[2])} parts compared against vendor STEP; "
                f"{sum(1 for r in rows if not r[2])} have no vendor CAD (their part.yaml records the drawing, "
                "the features taken from it and the confidence of each).", ""]
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "library_fidelity.md").write_text("\n".join(out))
    for r in rows:
        print(" | ".join(r))
    if bad:
        print("FAIL: " + ", ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
