"""Recipes are data: load, validate against the JSON schema, and hash.

The recipe hash is the SHA-256 of the recipe's canonical JSON (sorted keys, no whitespace), so the
same content gives the same hash whatever the YAML formatting. The envelope hash is the SHA-256 of
the envelope file's bytes, because the approved file itself is the artifact (envelope.py).
"""
from __future__ import annotations

import copy
import hashlib
import json
from importlib import resources
from pathlib import Path
from typing import Any

import jsonschema
import yaml

RECIPE_FORMAT = "cntctl-recipe/0.1"
FLAMMABLE_KINDS_DEFAULT = ("reduce", "grow")
ROBOT_KINDS = ("load", "unload", "transfer", "store")


def _schema() -> dict:
    return json.loads(resources.files("cntctl.schema").joinpath("recipe.schema.json").read_text())


def load_recipe(src: str | Path | dict) -> dict:
    """Load a recipe from a YAML/JSON path or a dict. Returns a deep copy; never mutated later."""
    if isinstance(src, dict):
        return copy.deepcopy(src)
    text = Path(src).read_text()
    data = yaml.safe_load(text)
    if not isinstance(data, dict):
        raise ValueError(f"{src}: a recipe must be a mapping, got {type(data).__name__}")
    return data


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def recipe_sha256(recipe: dict) -> str:
    return hashlib.sha256(canonical_json(recipe).encode()).hexdigest()


def schema_errors(recipe: dict) -> list[str]:
    """Structural errors only (limits are the envelope's job). Empty list means valid."""
    v = jsonschema.Draft202012Validator(_schema())
    out = []
    for e in sorted(v.iter_errors(recipe), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(p) for p in e.absolute_path) or "(root)"
        out.append(f"{where}: {e.message}")
    return out


def flammable_flow(gases: dict, flammable_keys: list[str]) -> float:
    return sum(float(gases.get(k, 0.0)) for k in flammable_keys)
