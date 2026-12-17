"""The operating envelope: every recipe is checked before it runs, every setpoint when it is sent.

Nothing is clipped. `check_recipe` returns every violation it finds (an empty list means the
recipe may be queued); the supervisor refuses to start a recipe with any violation, and refuses any
setpoint outside the envelope during the run (fault ENVELOPE_SETPOINT, then a safe stop).

The envelope file is the approved artifact, so its hash is the SHA-256 of the file's bytes.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from .recipe import ROBOT_KINDS, schema_errors

DEFAULT_PATH = Path(__file__).resolve().parents[1] / "envelope.yaml"
HEATING_KINDS = ("heat",)
TUBE_STATION = "furnace-boat"


@dataclass(frozen=True)
class Violation:
    where: str      # e.g. "steps[4].gases.c2h4_sccm"
    rule: str       # short rule id, e.g. "gas-max"
    message: str

    def __str__(self) -> str:
        return f"{self.where}: [{self.rule}] {self.message}"


class Envelope:
    def __init__(self, path: str | Path = DEFAULT_PATH):
        self.path = Path(path)
        self.raw = self.path.read_bytes()
        self.data: dict[str, Any] = yaml.safe_load(self.raw)
        self.sha256 = hashlib.sha256(self.raw).hexdigest()
        self.version = str(self.data.get("envelope_version"))
        g = self.data["gases"]
        self.gas_keys = [k for k, v in g.items() if isinstance(v, dict) and "flammable" in v]
        self.flammable_keys = [k for k in self.gas_keys if g[k]["flammable"]]

    # -- small accessors -------------------------------------------------------------------------
    def v(self, dotted: str) -> Any:
        node: Any = self.data
        for part in dotted.split("."):
            node = node[part]
        return node["value"] if isinstance(node, dict) and "value" in node else node

    def lim(self, dotted: str) -> tuple[float | None, float | None]:
        node = self.v(dotted)
        return node.get("min"), node.get("max")

    def _range(self, where: str, key: str, value: float, out: list[Violation], rule: str) -> None:
        lo, hi = self.lim(key)
        if lo is not None and value < lo:
            out.append(Violation(where, f"{rule}-min", f"{value} is below the envelope minimum {lo} ({key})"))
        if hi is not None and value > hi:
            out.append(Violation(where, f"{rule}-max", f"{value} is above the envelope maximum {hi} ({key})"))

    # -- runtime check ---------------------------------------------------------------------------
    def check_setpoint(self, key: str, value: float) -> Violation | None:
        """Check one setpoint as it is sent. Keys: furnace.setpoint_C, furnace.ramp_C_per_min,
        gases.<gas>_sccm, indenter.force_mN, indenter.depth_um, indenter.rate_um_per_s."""
        out: list[Violation] = []
        self._range(f"setpoint {key}", key, float(value), out, "setpoint")
        return out[0] if out else None

    # -- the recipe check ------------------------------------------------------------------------
    def check_recipe(self, recipe: dict, attended_by: str | None = None) -> list[Violation]:
        out = [Violation(e.split(":")[0], "schema", e) for e in schema_errors(recipe)]
        if out:
            return out   # limits cannot be checked on a malformed recipe
        steps = recipe["steps"]
        flam_kinds = set(self.v("gases.flammable_steps"))
        min_vol = float(self.v("purge.min_tube_volumes"))
        open_below = float(self.v("handling.open_below_C"))
        pick_below = float(self.v("handling.robot_pick_below_C"))
        stations = set(self.v("handling.stations"))
        band_lo, band_hi = self.lim("furnace.growth_band_C")
        tips = set(self.v("indenter.tips"))
        steer_keys = set(self.v("steering.allowed_keys"))
        flam_max = self.v("gases.flammable_total_sccm")["max"]

        # who wrote it
        if recipe["author"].startswith("agent:") and not recipe.get("hypothesis"):
            out.append(Violation("hypothesis", "agent-hypothesis",
                                 "an agent-proposed recipe must state the hypothesis or expected result it tests (REQ-104)"))

        sample = recipe["sample"]
        for key in ("from_station", "to_station"):
            if sample[key] not in stations:
                out.append(Violation(f"sample.{key}", "station", f"unknown station {sample[key]!r}"))
        location = sample["from_station"]

        purged_volumes = 0.0          # inert tube volumes since the tube was last opened
        furnace_sp = 25.0             # assumed ambient at the start; the supervisor reads the real value
        furnace_cool_confirmed = True  # tube may be opened
        heated = False
        flam_seen = False
        cooled_after_flam = True
        est_min = 0.0
        tube_volume_L = float(self.v("tube.volume_L"))

        for i, st in enumerate(steps):
            w = f"steps[{i}]"
            kind = st["kind"]
            gases = st.get("gases")
            if gases is not None:
                for gk, val in gases.items():
                    self._range(f"{w}.gases.{gk}", f"gases.{gk}", float(val), out, "gas")
                flam = sum(float(gases[k]) for k in self.flammable_keys)
                if flam > 0 and kind not in flam_kinds:
                    out.append(Violation(f"{w}.gases", "flammable-step",
                                         f"flammable gas in a {kind!r} step; allowed only in {sorted(flam_kinds)}"))
                if flam > flam_max:
                    out.append(Violation(f"{w}.gases", "flammable-total",
                                         f"flammable total {flam} sccm is above {flam_max} sccm"))
                total = sum(float(v) for v in gases.values())
                if total <= 0 and kind in ("purge", "cool"):
                    out.append(Violation(f"{w}.gases", "purge-flow", "a purge or cool step needs inert flow"))
            else:
                flam = 0.0
            if "water_ppm" in st:                  # issue 84: the water line
                wv = float(st["water_ppm"])
                self._range(f"{w}.water_ppm", "water.ppm", wv, out, "water")
                water_kinds = set(self.v("water.water_steps"))
                if wv > 0 and kind not in water_kinds:
                    out.append(Violation(f"{w}.water_ppm", "water-step",
                                         f"water in a {kind!r} step; allowed only in {sorted(water_kinds)}"))

            if kind in ROBOT_KINDS:
                frm, to = st["from"], st["to"]
                for k, s in (("from", frm), ("to", to)):
                    if s not in stations:
                        out.append(Violation(f"{w}.{k}", "station", f"unknown station {s!r}"))
                if frm != location:
                    out.append(Violation(f"{w}.from", "sample-location",
                                         f"the sample is at {location!r}, not {frm!r}"))
                if TUBE_STATION in (frm, to):
                    if not furnace_cool_confirmed:
                        out.append(Violation(w, "open-hot",
                                             f"the tube is opened before a cool step brings it below {open_below} C"))
                    if not cooled_after_flam:
                        out.append(Violation(w, "open-before-purge-out",
                                             "the tube is opened after flammable gas without an inert purge-out"))
                    purged_volumes = 0.0      # opening the tube lets air in
                if frm == TUBE_STATION and heated and not furnace_cool_confirmed:
                    out.append(Violation(w, "pick-hot", f"the robot picks above {pick_below} C"))
                location = to
                est_min += 1.0

            elif kind == "purge":
                if location != TUBE_STATION:
                    out.append(Violation(w, "purge-without-sample",
                                         "purge with the sample outside the tube (load it first)"))
                purged_volumes += float(st["until"]["tube_volumes"])
                flow_Lpm = sum(float(v) for v in st["gases"].values()) / 1000.0
                est_min += float(st["until"]["tube_volumes"]) * tube_volume_L / max(flow_Lpm, 1e-6)

            elif kind == "heat":
                self._range(f"{w}.setpoint_C", "furnace.setpoint_C", float(st["setpoint_C"]), out, "furnace")
                self._range(f"{w}.ramp_C_per_min", "furnace.ramp_C_per_min", float(st["ramp_C_per_min"]), out, "ramp")
                if location != TUBE_STATION:
                    out.append(Violation(w, "heat-without-sample", "heating with the sample outside the tube"))
                ramp = max(float(st["ramp_C_per_min"]), 1e-6)
                est_min += abs(float(st["setpoint_C"]) - furnace_sp) / ramp + float(st["until"]["for_s"]) / 60.0
                furnace_sp = float(st["setpoint_C"])
                heated = True
                furnace_cool_confirmed = furnace_sp <= open_below

            elif kind in ("reduce", "grow"):
                dkey = f"steps.{kind}_duration_min"
                self._range(f"{w}.duration_min", dkey, float(st["duration_min"]), out, "duration")
                est_min += float(st["duration_min"])
                if flam > 0:
                    flam_seen = True
                    cooled_after_flam = False
                    if purged_volumes < min_vol:
                        out.append(Violation(w, "purge-before-flammable",
                                             f"{purged_volumes:g} inert tube volumes since the tube was closed; "
                                             f"at least {min_vol:g} needed before flammable gas"))
                    if not (band_lo <= furnace_sp <= band_hi):
                        out.append(Violation(w, "furnace-in-band",
                                             f"flammable gas with the furnace set to {furnace_sp:g} C, "
                                             f"outside the growth band {band_lo}-{band_hi} C"))
                    if location != TUBE_STATION:
                        out.append(Violation(w, "grow-without-sample", "flammable step with the sample outside the tube"))
                adj = st.get("adjustable", {})
                for ak, rng in adj.items():
                    if ak not in steer_keys:
                        out.append(Violation(f"{w}.adjustable.{ak}", "steer-key",
                                             f"{ak!r} is not an in-run adjustable key ({sorted(steer_keys)})"))
                        continue
                    if ak == "end_step_early":
                        continue
                    lo, hi = float(rng[0]), float(rng[1])
                    if lo > hi:
                        out.append(Violation(f"{w}.adjustable.{ak}", "steer-range", "range is reversed"))
                    for val in (lo, hi):
                        self._range(f"{w}.adjustable.{ak}", f"gases.{ak}", val, out, "steer")
                    nominal = float(st["gases"][ak])
                    if not lo <= nominal <= hi:
                        out.append(Violation(f"{w}.adjustable.{ak}", "steer-nominal",
                                             f"the step's own value {nominal} is outside its adjustable range"))
                if adj:
                    worst = {k: float(st["gases"][k]) for k in self.flammable_keys}
                    for ak, rng in adj.items():
                        if ak in worst:
                            worst[ak] = max(float(rng[0]), float(rng[1]))
                    if sum(worst.values()) > flam_max:
                        out.append(Violation(f"{w}.adjustable", "steer-flammable-total",
                                             f"with every adjustable at its maximum the flammable total "
                                             f"{sum(worst.values()):g} sccm exceeds {flam_max} sccm"))

            elif kind == "cool":
                self._range(f"{w}.setpoint_C", "furnace.setpoint_C", float(st["setpoint_C"]), out, "furnace")
                below = float(st["until"]["below_C"])
                vols = float(st["until"]["tube_volumes"])
                if location == TUBE_STATION:
                    purged_volumes += vols
                if below > open_below:
                    out.append(Violation(f"{w}.until.below_C", "open-hot",
                                         f"cooling only to {below} C; the tube opens below {open_below} C"))
                if below > pick_below:
                    out.append(Violation(f"{w}.until.below_C", "pick-hot",
                                         f"cooling only to {below} C; the robot picks below {pick_below} C"))
                if flam_seen and vols < min_vol:
                    out.append(Violation(f"{w}.until.tube_volumes", "purge-out",
                                         f"{vols:g} tube volumes of purge-out after flammable gas; at least {min_vol:g}"))
                furnace_cool_confirmed = below <= open_below
                if vols >= min_vol:
                    cooled_after_flam = True
                est_min += max(furnace_sp - below, 0) / 10.0      # rough: 10 C/min forced cooling
                furnace_sp = float(st["setpoint_C"])

            elif kind == "weigh":
                if location != "balance":
                    out.append(Violation(w, "weigh-location", f"weighing with the sample at {location!r}"))
                est_min += 1.0

            elif kind == "indent":
                if location != "indenter":
                    out.append(Violation(w, "indent-location", f"indenting with the sample at {location!r}"))
                if st["tip"] not in tips:
                    out.append(Violation(f"{w}.tip", "tip", f"tip {st['tip']!r} is not in the tip library"))
                self._range(f"{w}.max_depth_um", "indenter.depth_um", float(st["max_depth_um"]), out, "indent-depth")
                self._range(f"{w}.rate_um_per_s", "indenter.rate_um_per_s", float(st["rate_um_per_s"]), out, "indent-rate")
                self._range(f"{w}.sites", "indenter.sites", float(st["sites"]), out, "indent-sites")
                if "max_force_mN" in st:
                    self._range(f"{w}.max_force_mN", "indenter.force_mN", float(st["max_force_mN"]), out, "indent-force")
                est_min += st["sites"] * (2 * float(st["max_depth_um"]) / float(st["rate_um_per_s"]) + 30) / 60.0

        if location != sample["to_station"]:
            out.append(Violation("sample.to_station", "sample-end",
                                 f"the recipe leaves the sample at {location!r}, not {sample['to_station']!r}"))
        if heated and not furnace_cool_confirmed:
            out.append(Violation("steps", "end-hot", "the recipe ends without cooling the furnace"))
        if flam_seen and not cooled_after_flam:
            out.append(Violation("steps", "end-flammable", "the recipe ends without an inert purge-out"))
        max_run = float(self.v("operation.max_run_duration_min"))
        if est_min > max_run:
            out.append(Violation("steps", "run-duration", f"estimated {est_min:.0f} min exceeds {max_run:.0f} min"))
        needs_person = heated or flam_seen
        if needs_person and self.v("operation.attended_required") and not attended_by:
            out.append(Violation("attended_by", "attended",
                                 "this recipe heats the furnace or flows flammable gas: until EHS approves unattended "
                                 "operation, a named person at the instrument must be given (attended_by)"))
        return out


def estimate_minutes(env: Envelope, recipe: dict) -> float:
    """Rough duration of a recipe that passed the check (the same arithmetic as the duration rule)."""
    total, sp = 0.0, 25.0
    vol = float(env.v("tube.volume_L"))
    for st in recipe["steps"]:
        k = st["kind"]
        if k == "purge":
            total += st["until"]["tube_volumes"] * vol / (sum(st["gases"].values()) / 1000.0)
        elif k == "heat":
            total += abs(st["setpoint_C"] - sp) / st["ramp_C_per_min"] + st["until"]["for_s"] / 60.0
            sp = st["setpoint_C"]
        elif k in ("reduce", "grow"):
            total += st["duration_min"]
        elif k == "cool":
            total += max(sp - st["until"]["below_C"], 0) / 10.0
            sp = st["setpoint_C"]
        elif k == "indent":
            total += st["sites"] * (2 * st["max_depth_um"] / st["rate_um_per_s"] + 30) / 60.0
        else:
            total += 1.0
    return total
