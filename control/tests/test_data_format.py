"""REQ-102 / TP-102: the run record opens with a generic reader (json, csv), validates against the
Bluesky event-model schemas and our own rules, and a planted fault in a record is caught."""
import csv
import json

from conftest import PERSON
from cntctl.dataio import export_csv, validate_run


def test_generic_reader(make_sup, recipe):
    res = make_sup().submit(recipe, attended_by=PERSON)
    lines = (res.run_dir / "documents.jsonl").read_text().splitlines()
    pairs = [json.loads(x) for x in lines]
    assert pairs[0][0] == "start" and pairs[-1][0] == "stop"
    pkg = json.loads(export_csv(res.run_dir).read_text())
    names = {r["name"] for r in pkg["resources"]}
    assert {"process", "insitu", "commands", "states", "indentation", "balance"} <= names
    with (res.run_dir / "streams" / "insitu.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert rows and float(rows[-1]["height_um"]) > 100
    units = {f["name"]: f.get("unit") for r in pkg["resources"] if r["name"] == "process" for f in r["schema"]["fields"]}
    assert units["furnace_T_C"] == "Cel" and units["c2h4_sccm"] == "cm3/min" and units["tube_p_kPa"] == "kPa"


def test_event_model_and_own_rules(make_sup, recipe):
    res = make_sup().submit(recipe, attended_by=PERSON)
    assert validate_run(res.run_dir) == []


def test_planted_record_faults_are_caught(make_sup, recipe):
    res = make_sup().submit(recipe, attended_by=PERSON)
    p = res.run_dir / "documents.jsonl"
    lines = p.read_text().splitlines()
    p.write_text("\n".join(lines[:-1]) + "\n")              # truncated: no stop document
    assert any("stop" in x for x in validate_run(res.run_dir))
    p.write_text("\n".join(lines) + "\n")
    curve = next(res.run_dir.glob("arrays/*.csv"))
    curve.write_text(curve.read_text() + "0,0,0\n")         # tampered bulk array
    assert any("hash differs" in x for x in validate_run(res.run_dir))


def test_failed_runs_are_records_too(make_sup, recipe):
    res = make_sup(fault_plan=[("gas_alarm", "GROW", 30)]).submit(recipe, attended_by=PERSON)
    assert res.exit_code == 1 and validate_run(res.run_dir) == []
    stop = json.loads((res.run_dir / "documents.jsonl").read_text().splitlines()[-1])[1]
    assert stop["exit_status"] == "abort" and stop["fault"]["name"] == "GAS_ALARM"
