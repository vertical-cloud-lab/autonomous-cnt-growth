"""Checks of the gas-ends CAD model (issue 84): the model's own checks pass, and every BOM id the model and the
render labels use is a line in design/growth/bom.csv (so a renumbered BOM shows up here, not in a published still).

    /tmp/cadvenv/bin/python -m pytest -q design/growth/gas-ends/tests/test_model_ends.py
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

import pytest

pytest.importorskip("cadquery")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent / "cad"))

import model_ends as ME  # noqa: E402

BOM_IDS = {r["id"] for r in csv.DictReader(open(ROOT / "design/growth/bom.csv", newline=""))}
ID = re.compile(r"\b(G[EW]?\d{2,3})\b")


@pytest.fixture(scope="module")
def model():
    return ME.build()


def test_checks_pass(model):
    P, info = model
    failed = [(name, detail) for name, ok, detail in ME.checks(P, info) if not ok]
    assert not failed, failed


def test_part_ids_are_bom_lines(model):
    P, _ = model
    missing = sorted({(k, m) for k, v in P.items() if v.get("new") for m in ID.findall(str(v.get("bom")))
                      if m not in BOM_IDS})
    assert not missing, missing


def test_part_names_match_their_bom_ids(model):
    """A part named GExx_... or GWxx_... carries that id."""
    P, _ = model
    wrong = [(k, v["bom"]) for k, v in P.items() if re.match(r"G[EW]\d{2}_", k) and not str(v["bom"]).startswith(k[:4])]
    assert not wrong, wrong


def test_label_ids_are_bom_lines(model):
    pytest.importorskip("pyvista")
    import render_ends as RE
    P, info = model
    missing = []
    for name, v in RE.views(info, P).items():
        for text, _a, _ in v["labels"]:
            missing += [(name, text, m) for m in ID.findall(text) if m not in BOM_IDS]
    assert not missing, missing
