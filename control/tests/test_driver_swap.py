"""REQ-103 / TP-103: swap the mass flow controllers for a second maker's (different protocol, units
and standard conditions) by changing only the driver; the recipe, supervisor and record schema stay."""
from conftest import PERSON
from cntctl.dataio import read_documents, streams, validate_run
from cntctl.devices.base import MassFlowController
from cntctl.devices.sim_maker_b import STD_RATIO_B_TO_PROJECT, FakeMakerBPort, MakerBMfc


def _keys(run_dir):
    return {n: set(d["data_keys"]) for n, (d, _) in streams(read_documents(run_dir)).items()}


def test_same_recipe_same_schema(make_sup, recipe, tmp_path):
    a = make_sup(mfc_maker="A", runs=tmp_path / "a").submit(recipe, attended_by=PERSON)
    b = make_sup(mfc_maker="B", runs=tmp_path / "b").submit(recipe, attended_by=PERSON)
    assert a.exit_code == b.exit_code == 0
    assert _keys(a.run_dir) == _keys(b.run_dir)
    assert validate_run(b.run_dir) == []
    assert abs(a.results["final_height_um"] - b.results["final_height_um"]) < 10
    makers = {d["maker"] for d in read_documents(b.run_dir)[0][1]["devices"] if d["device_class"] == "MassFlowController"}
    assert makers == {"maker-b (hypothetical)"}


def test_maker_b_driver_against_its_fake_port(make_sup):
    w = make_sup().inst.world
    mfc = MakerBMfc(FakeMakerBPort(w, "c2h4", 0.35), "c2h4", 0.35, serial="T1")
    assert isinstance(mfc, MassFlowController)
    mfc.set_flow_sccm(100.0)
    assert abs(w.flow_sp["c2h4"] - 100.0) < 0.01           # converted to the 0 C standard and back (4-digit percent)
    w.flow["c2h4"] = 100.0
    assert abs(mfc.read_flow_sccm().value - 100.0) < 0.01
    assert abs(STD_RATIO_B_TO_PROJECT - 273.15 / 298.15) < 1e-12
