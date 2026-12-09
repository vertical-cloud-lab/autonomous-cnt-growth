"""One recipe end to end on simulated devices (furnace, MFCs, height sensor, balance, indenter,
robot, safety I/O), with the envelope checked first."""
import json

from conftest import PERSON
from cntctl.dataio import read_documents, streams, validate_run

ORDER = ["CHECK", "TRANSFER", "PURGE", "HEAT", "STABILIZE", "REDUCE", "GROW", "COOL_PURGE", "SAFE_TO_OPEN",
         "TRANSFER", "MEASURE", "TRANSFER", "MEASURE", "TRANSFER", "DONE", "IDLE"]


def test_baseline_end_to_end(make_sup, recipe):
    sup = make_sup()
    res = sup.submit(recipe, attended_by=PERSON)
    assert (res.exit_code, res.status, res.final_state) == (0, "completed", "IDLE")
    assert [h[2] for h in sup.history] == ORDER
    r = res.results
    assert 150 <= r["final_height_um"] <= 300          # the recipe's own expected interval
    assert r["tau_resolved"] and 5 < r["tau_min"] < 30
    assert 0.95 < r["porosity_fraction"] < 1.0
    assert r["stiffness_mN_per_um"] > 0
    assert sup.inst.world.sample.location == "magazine-out"
    assert validate_run(res.run_dir) == []


def test_flammable_gas_only_in_reduce_and_grow(make_sup, recipe):
    res = make_sup().submit(recipe, attended_by=PERSON)
    proc = streams(read_documents(res.run_dir))["process"][1]
    for ev in proc:
        d = ev["data"]
        if d["h2_sccm"] > 6.0 or d["c2h4_sccm"] > 6.0:          # readings carry noise (sigma 1.0 and 0.6 sccm)
            assert d["state"] in ("REDUCE", "GROW", "COOL_PURGE"), d["state"]   # COOL_PURGE: decay within seconds
        if d["state"] in ("TRANSFER", "PURGE", "HEAT", "STABILIZE"):
            assert d["h2_sp_sccm"] == 0 and d["c2h4_sp_sccm"] == 0
        if d["flammable_enable"]:
            assert d["latched_next"] and d["endcap_closed"]


def test_start_document_carries_provenance(make_sup, recipe):
    res = make_sup().submit(recipe, attended_by=PERSON)
    start = read_documents(res.run_dir)[0][1]
    for k in ("recipe_sha256", "envelope_sha256", "envelope_version", "software", "devices", "attended_by",
              "hypothesis", "t0_utc", "time_base", "units_note", "envelope_check"):
        assert k in start, k
    assert start["envelope_check"]["passed"] is True
    roles = {d["role"] for d in start["devices"]}
    assert {"furnace", "mfc-ar", "mfc-h2", "mfc-c2h4", "height-sensor", "balance", "indenter", "robot", "io-node"} <= roles
    summary = json.loads((res.run_dir / "summary.json").read_text())
    assert summary["recipe_sha256"] == start["recipe_sha256"]


def test_refused_recipe_moves_nothing(make_sup, recipe):
    sup = make_sup()
    res = sup.submit(recipe)                              # no attended_by: refused
    assert (res.exit_code, res.status) == (2, "refused")
    names = [n for n, _ in read_documents(res.run_dir)]
    st = streams(read_documents(res.run_dir))
    assert names[0] == "start" and names[-1] == "stop"
    assert st["commands"][1] == [] and st["robot"][1] == []
    assert sup.inst.world.sample.location == "magazine-in"


def test_hold_refuses(make_sup, recipe):
    sup = make_sup()
    sup.hold = True
    assert sup.submit(recipe, attended_by=PERSON).exit_code == 2


def test_steering_ends_growth_when_it_stops(make_sup, recipe):
    """At 820 C the catalyst dies within minutes; the in-situ watcher ends the step early, within the
    latency limit, and the decision is recorded with its reason."""
    from conftest import step
    step(recipe, "heat")["setpoint_C"] = 820
    step(recipe, "grow")["duration_min"] = 30
    res = make_sup().submit(recipe, attended_by=PERSON)
    assert res.exit_code == 0
    dec = streams(read_documents(res.run_dir))["decisions"][1]
    assert len(dec) == 1 and dec[0]["data"]["accepted"] and dec[0]["data"]["key"] == "end_step_early"
    assert dec[0]["data"]["latency_s"] <= 10.0
    assert res.results["growth_min"] < 25
