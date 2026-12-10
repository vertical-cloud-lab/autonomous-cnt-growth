"""REQ-104 / TP-104: a 10-iteration closed loop on simulated devices. Each iteration proposes with a
hypothesis, passes the envelope check, runs, is interpreted against its expectation and logged."""
import json

from conftest import BASELINE, PERSON
from cntctl.campaign import GPProposer, Proposal, run_campaign

SPACE = {"furnace_C": (690.0, 820.0), "c2h4_sccm": (40.0, 280.0)}


def test_ten_iterations(make_sup):
    sup = make_sup()
    hist = run_campaign(sup, GPProposer(), BASELINE, 10, "t01", SPACE, attended_by=PERSON)
    assert len(hist) == 10
    assert all(h["exit_code"] == 0 and h["envelope_violations"] == [] for h in hist)
    assert all(h["hypothesis"] and h["verdict"] for h in hist)
    tested = [h for h in hist if h["expected"]]
    assert len(tested) >= 6 and all(h["verdict"].split(":")[0] in ("consistent", "refuted") for h in tested)
    best_first3 = max(h["measured"] for h in hist[:3])
    assert max(h["measured"] for h in hist) >= best_first3
    lines = (sup.runs_dir / "campaign-t01" / "decisions.jsonl").read_text().splitlines()
    assert len(lines) == 10 and json.loads(lines[-1])["run_id"]


class Reckless:
    """A proposer that asks for too much: the envelope stops it before anything runs."""
    def propose(self, view):
        return Proposal({"furnace_C": 950.0, "c2h4_sccm": 500.0}, "hotter is better", {}, "guess", "agent:reckless")


def test_out_of_envelope_proposals_never_run(make_sup):
    sup = make_sup()
    hist = run_campaign(sup, Reckless(), BASELINE, 3, "t02", SPACE, attended_by=PERSON)
    assert all(h["run_id"] is None and h["exit_code"] == 2 for h in hist)
    assert not list(sup.runs_dir.glob("cnt01-*"))           # no run folder: nothing was even queued
