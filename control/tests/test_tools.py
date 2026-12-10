"""The agent's tool surface (design/autonomy.md section 4): what an agent may do, and the absence of
anything that could widen the envelope, arm the chain or acknowledge a fault. REQ-105 / TP-105: an
outside user's recipe is checked, then run."""
import json

from conftest import PERSON, edited, step
from cntctl import tools
from cntctl.__main__ import main


def test_forbidden_tools_absent():
    assert not set(tools.TOOLS) & set(tools.FORBIDDEN)
    assert not any(hasattr(tools.Lab, name) for name in tools.FORBIDDEN)


def test_every_tool_has_a_schema():
    for name, spec in tools.TOOLS.items():
        assert spec["description"] and spec["input_schema"]["type"] == "object"
        assert hasattr(tools.Lab, name)


def test_outside_user_recipe(make_sup, recipe, env):
    lab = tools.Lab(make_sup(), env)
    user_recipe = edited(recipe, lambda r: r.update(author="user:univ-x-lab-member", name="outside-user-750c"))
    bad = edited(user_recipe, lambda r: step(r, "heat").update(setpoint_C=1000))
    assert lab.check_recipe(bad, attended_by=PERSON)["ok"] is False
    assert lab.submit_recipe(bad, attended_by=PERSON)["exit_code"] == 2
    ok = lab.submit_recipe(user_recipe, attended_by=PERSON)
    assert ok["exit_code"] == 0
    info = lab.read_run(ok["run_id"])
    assert info["problems"] == [] and "insitu.csv" in info["streams"]
    assert [r["exit_code"] for r in lab.list_runs()] == [2, 0]


def test_cli_check_and_interlocks(capsys):
    from conftest import BASELINE
    assert main(["check", str(BASELINE)]) == 2                       # refused without a person present
    assert main(["check", str(BASELINE), "--attended-by", PERSON]) == 0
    assert main(["interlocks"]) == 0
    assert main(["--json", "tools"]) == 0
    out = capsys.readouterr().out
    assert "submit_recipe" in out
