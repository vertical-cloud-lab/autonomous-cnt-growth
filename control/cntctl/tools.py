"""The agent's tool surface: everything Claude (or any agent or outside user) may do, and nothing else.

The same functions back the CLI (`python -m cntctl ...`, what an agent runs over SSH) and can be
exposed as MCP tools later without change. Each tool has a JSON-schema for its arguments.

Deliberately absent, and checked by tests/test_tools.py: changing the envelope, arming or resetting
the safety chain, acknowledging a fault, clearing a HOLD, raw device writes, and any bypass. Those
are a person's actions at the instrument or through a reviewed pull request.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .dataio import export_csv, validate_run
from .envelope import Envelope
from .recipe import load_recipe

FORBIDDEN = ("set_envelope", "edit_envelope", "reset_chain", "arm_chain", "press_reset", "acknowledge",
             "clear_hold", "set_hold", "bypass_interlock", "raw_write", "set_flow_direct", "force_output")


class Lab:
    """What the tools act on: one envelope, one supervisor (one queue: a single process owns the
    hardware, so two agent sessions cannot drive it minutes apart; byu-vcl's HOLD lesson)."""

    def __init__(self, supervisor, envelope: Envelope):
        self.sup, self.env = supervisor, envelope

    # -- read-only -------------------------------------------------------------------------------
    def get_envelope(self) -> dict:
        return {"version": self.env.version, "status": self.env.data.get("status"), "sha256": self.env.sha256,
                "limits": self.env.data}

    def get_status(self) -> dict:
        s = self.sup
        return {"state": s.state.value, "hold": s.hold,
                "awaiting_ack": None if s.awaiting_ack is None else
                {"code": s.awaiting_ack.code.value, "name": s.awaiting_ack.code.name, "message": s.awaiting_ack.message}}

    def list_runs(self) -> list[dict]:
        out = []
        for p in sorted(self.sup.runs_dir.glob("*/summary.json")):
            d = json.loads(p.read_text())
            out.append({k: d[k] for k in ("run_id", "status", "exit_code", "final_state")})
        return out

    def read_run(self, run_id: str) -> dict:
        d = self.sup.runs_dir / run_id
        summary = json.loads((d / "summary.json").read_text())
        if not (d / "datapackage.json").exists():
            export_csv(d)
        summary["problems"] = validate_run(d)
        summary["streams"] = sorted(p.name for p in (d / "streams").glob("*.csv"))
        return summary

    # -- acting, always through the envelope ------------------------------------------------------
    def check_recipe(self, recipe: dict, attended_by: str | None = None) -> dict:
        v = self.env.check_recipe(load_recipe(recipe), attended_by=attended_by)
        return {"ok": not v, "violations": [str(x) for x in v], "envelope_sha256": self.env.sha256}

    def submit_recipe(self, recipe: dict, attended_by: str | None = None) -> dict:
        r = self.sup.submit(load_recipe(recipe), attended_by=attended_by)
        d = asdict(r)
        d["run_dir"] = str(r.run_dir)
        d["violations"] = [str(v) for v in r.violations]
        return d


RECIPE_ARG = {"type": "object", "description": "a cntctl-recipe/0.1 recipe (control/data-format.md section 3)"}
TOOLS = {
    "get_envelope": {"description": "Read the operating envelope (read-only) and its SHA-256.",
                     "input_schema": {"type": "object", "properties": {}, "additionalProperties": False}},
    "get_status": {"description": "Supervisor state, HOLD, and any fault awaiting a person.",
                   "input_schema": {"type": "object", "properties": {}, "additionalProperties": False}},
    "list_runs": {"description": "Every run with its status and exit code.",
                  "input_schema": {"type": "object", "properties": {}, "additionalProperties": False}},
    "read_run": {"description": "A run's summary, validation problems and CSV streams.",
                 "input_schema": {"type": "object", "required": ["run_id"],
                                  "properties": {"run_id": {"type": "string"}}, "additionalProperties": False}},
    "check_recipe": {"description": "Check a recipe against the envelope without running it.",
                     "input_schema": {"type": "object", "required": ["recipe"],
                                      "properties": {"recipe": RECIPE_ARG, "attended_by": {"type": "string"}},
                                      "additionalProperties": False}},
    "submit_recipe": {"description": "Check, then run a recipe. Refused (exit code 2) if it fails the check, "
                                     "a HOLD is set, or a fault awaits a person.",
                      "input_schema": {"type": "object", "required": ["recipe"],
                                       "properties": {"recipe": RECIPE_ARG, "attended_by": {"type": "string"}},
                                       "additionalProperties": False}},
}
assert not set(TOOLS) & set(FORBIDDEN)
