"""The envelope check before every recipe: the baseline passes, and every planted violation is caught
by the right rule. Nothing is clipped: the recipe is unchanged after the check."""
import copy

import pytest

from conftest import PERSON, edited, step


def test_baseline_passes(env, recipe):
    assert env.check_recipe(recipe, attended_by=PERSON) == []


def test_attended_rule(env, recipe):
    rules = [v.rule for v in env.check_recipe(recipe)]
    assert rules == ["attended"]


def test_check_does_not_modify(env, recipe):
    before = copy.deepcopy(recipe)
    env.check_recipe(edited(recipe, lambda r: step(r, "heat").update(setpoint_C=2000)), attended_by=PERSON)
    env.check_recipe(recipe, attended_by=PERSON)
    assert recipe == before


def _set(path_kind, **kw):
    return lambda r: step(r, path_kind).update(**kw)


PLANTED = [
    ("furnace-max", _set("heat", setpoint_C=900)),
    ("ramp-max", _set("heat", ramp_C_per_min=50)),
    ("gas-max", lambda r: step(r, "grow")["gases"].update(c2h4_sccm=400)),
    ("flammable-step", lambda r: step(r, "purge")["gases"].update(h2_sccm=50)),
    ("flammable-step", lambda r: step(r, "cool")["gases"].update(c2h4_sccm=10)),
    ("flammable-total", lambda r: step(r, "grow")["gases"].update(h2_sccm=450, c2h4_sccm=200)),
    ("purge-before-flammable", lambda r: step(r, "purge")["until"].update(tube_volumes=2)),
    ("furnace-in-band", _set("heat", setpoint_C=600)),
    ("open-hot", lambda r: step(r, "cool")["until"].update(below_C=300)),
    ("purge-out", lambda r: step(r, "cool")["until"].update(tube_volumes=1)),
    ("duration-max", _set("grow", duration_min=90)),
    ("tip", _set("indent", tip="diamond-cube-corner")),
    ("indent-depth-max", _set("indent", max_depth_um=900)),
    ("indent-rate-max", _set("indent", rate_um_per_s=100)),
    ("station", lambda r: r["steps"][0].update(to="the-floor")),
    ("sample-location", lambda r: r["steps"].insert(1, {"kind": "transfer", "from": "balance", "to": "indenter"})),
    ("schema", lambda r: step(r, "grow")["adjustable"].update(ar_sccm=[100, 200])),
    ("steer-max", lambda r: step(r, "grow")["adjustable"].update(c2h4_sccm=[50, 350])),
    ("steer-flammable-total", lambda r: (step(r, "grow")["gases"].update(h2_sccm=350),
                                         step(r, "grow")["adjustable"].update(c2h4_sccm=[50, 300]))),
    ("agent-hypothesis", lambda r: (r.update(author="agent:claude"), r.pop("hypothesis"))),
    ("schema", lambda r: r["steps"].append({"kind": "teleport"})),
    ("schema", lambda r: step(r, "grow")["gases"].pop("ar_sccm")),
    ("end-hot", lambda r: r.update(steps=[s for s in r["steps"] if s["kind"] != "cool"])),
    ("indent-location", lambda r: r.update(steps=[s for s in r["steps"] if s["kind"] != "transfer"])),
]


@pytest.mark.parametrize("rule,plant", PLANTED, ids=[f"{i:02d}-{p[0]}" for i, p in enumerate(PLANTED)])
def test_planted_violation_is_caught(env, recipe, rule, plant):
    bad = edited(recipe, plant)
    rules = [v.rule for v in env.check_recipe(bad, attended_by=PERSON)]
    assert rule in rules, rules


def test_setpoint_check(env):
    assert env.check_setpoint("furnace.setpoint_C", 750) is None
    assert env.check_setpoint("furnace.setpoint_C", 851).rule == "setpoint-max"
    assert env.check_setpoint("gases.c2h4_sccm", -1).rule == "setpoint-min"


def test_envelope_hash_is_file_hash(env):
    import hashlib
    assert env.sha256 == hashlib.sha256(env.path.read_bytes()).hexdigest()
    assert env.data["status"] == "placeholder-not-approved"     # flips only with a DEC row and an approver


def test_steer_key_not_in_envelope(tmp_path, recipe):
    """The envelope can allow fewer in-run keys than the recipe schema knows."""
    from cntctl.envelope import Envelope
    from conftest import CONTROL
    text = (CONTROL / "envelope.yaml").read_text().replace("[c2h4_sccm, h2_sccm, end_step_early]", "[c2h4_sccm, end_step_early]")
    (tmp_path / "envelope.yaml").write_text(text)
    narrow = Envelope(tmp_path / "envelope.yaml")
    bad = edited(recipe, lambda r: step(r, "grow")["adjustable"].update(h2_sccm=[150, 250]))
    assert "steer-key" in [v.rule for v in narrow.check_recipe(bad, attended_by=PERSON)]
