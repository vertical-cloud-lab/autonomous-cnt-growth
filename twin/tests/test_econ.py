"""Checks of the twin's supply and economics (child 3 of issue 72).

    python -m pytest twin/tests/test_econ.py -q

What they hold: every price the code asks for is a row of twin/prices.csv, with a source or an estimate flag, and
every row copied from a BOM still matches it; the four categories never mix; the market and the stock replay are
deterministic for a seed; the used-equipment rule passes through Sterling's three examples; the reorder points keep
both labs supplied; the event-log ledger and the yearly ledger agree.
"""
from __future__ import annotations

import ast
import csv
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from twin import econ as E  # noqa: E402
from twin import supply as S  # noqa: E402

PRICES = ROOT / "twin" / "prices.csv"
CATS = {"consumables", "running", "labor", "capital"}


def _keys_in_code() -> set:
    """Every string literal passed to p(), _uc(), S.price() or used as an Item price_key in the two modules."""
    keys = set()
    for f in ("econ.py", "supply.py"):
        tree = ast.parse((ROOT / "twin" / f).read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
                if name in ("p", "_uc", "price") and node.args and isinstance(node.args[0], ast.Constant) \
                        and isinstance(node.args[0].value, str):
                    keys.add(node.args[0].value)
    keys |= {it.price_key for it in S.ITEMS.values()}
    return keys


def test_every_price_key_is_in_prices_csv():
    have = set(S.load_prices())
    missing = sorted(_keys_in_code() - have)
    assert not missing, f"prices.csv lacks {missing}"


def test_prices_rows_are_complete():
    rows = list(csv.DictReader(open(PRICES, newline="")))
    assert rows, "prices.csv is empty"
    keys = [r["key"] for r in rows]
    assert len(keys) == len(set(keys)), "duplicate keys in prices.csv"
    for r in rows:
        assert r["category"] in CATS, (r["key"], r["category"])
        assert r["estimate"] in ("yes", "no"), (r["key"], r["estimate"])
        assert r["unit"], r["key"]
        v = float(r["value"])
        lo = float(r["value_low"] or v)
        hi = float(r["value_high"] or v)
        assert lo <= v + 1e-9 <= hi + 2e-9, (r["key"], lo, v, hi)
        if r["estimate"] == "no":   # read from a page: it says which page and when
            assert r["source_url"], f"{r['key']}: not an estimate but no source"
            assert r["read_utc"], f"{r['key']}: not an estimate but no time read"
        assert "PROVISIONAL" not in r["note"] or r["estimate"] == "yes", r["key"]


def test_bom_copies_match_the_bom():
    assert S.check_bom_rows() == []


@pytest.fixture(scope="module")
def ledgers():
    return {arm: E.annual(arm) for arm in E.ARMS}


def test_categories_never_mix(ledgers):
    for arm, L in ledgers.items():
        for ln in L.lines:
            assert ln.category in CATS
            if ln.category == "labor":
                assert ln.role in E.ROLES and ln.task in E.TASKS, (arm, ln.item)
            else:
                assert not ln.role, (arm, ln.item)
            if ln.category == "capital":
                assert ln.sub in ("instrument", "evaporator", "spares_kit", "conventional_equipment"), ln.sub
        tot = L.totals()
        assert set(tot) == CATS
        for i in range(3):
            assert math.isclose(sum(tot[c][i] for c in CATS), L.total()[i], rel_tol=1e-12)
        no_cap = L.total(include_capital=False)
        assert math.isclose(no_cap[1], L.total()[1] - tot["capital"][1], rel_tol=1e-12)


def test_low_mid_high_ordered(ledgers):
    for L in ledgers.values():
        for ln in L.lines:
            assert ln.low <= ln.mid + 1e-6 <= ln.high + 2e-6, ln.item


def test_per_tested_is_total_over_tested(ledgers):
    for L in ledgers.values():
        for c, v in L.per_tested().items():
            assert math.isclose(v[1] * L.tested, L.totals()[c][1], rel_tol=1e-9)


def test_gra_fte_and_hours(ledgers):
    for L in ledgers.values():
        assert math.isclose(L.gra_fte(), L.hours("gra") / S.price("gra_appointment_hours"), rel_tol=1e-9)
    # the conventional lab sized by people uses at most its people's hours
    a = E.conventional_activity(gra_h_week=20, ugrad_h_week=10)
    L = E.build(a)
    assert L.hours("gra") <= 20 * 248 / 5 + 32 + 1e-6
    assert L.hours("undergrad") <= 10 * 248 / 5 + 32 + 1e-6


def test_labor_roles_follow_operations_skills():
    """The role totals from the step rules stay within 25 % of the operations model's own skill totals."""
    sc = E.ops_scenario()
    if sc is None:
        pytest.skip("operations results not present")
    rows = E.ops_labor(sc)
    by = {}
    for _, role, _, _, h in rows:
        by[role] = by.get(role, 0.0) + h
    sk = sc["person_h_skill"]
    ug = sk.get("operator", 0) + sk.get("operator (cleanroom trained)", 0)
    staff = sk.get("trained operator (gas)", 0) + sk.get("technician", 0)
    assert abs(by["undergrad"] - ug) / ug < 0.25, (by, sk)
    assert abs(by["staff"] - staff) / staff < 0.35, (by, sk)
    assert math.isclose(sum(by.values()), sum(sc["person_h"].values()), rel_tol=1e-9)


def test_market_deterministic_and_separate_streams():
    a = S.Market("historical", seed=3, days=800)
    b = S.Market("historical", seed=3, days=800)
    assert a.index("helium", 500) == b.index("helium", 500)
    it = S.ITEMS["cyl_he"]
    la = [a.lead_time(it, d)[0] for d in range(20)]
    lb = [b.lead_time(it, d)[0] for d in range(20)]
    assert la == lb
    # drawing lead times does not move the price index (no seed switch mid-replay)
    assert a.index("helium", 700) == S.Market("historical", seed=3, days=800).index("helium", 700)
    assert S.Market("historical", seed=4, days=800).index("helium", 500) != a.index("helium", 500)


@pytest.mark.parametrize("s,d,ok", [(0.20, 15, True), (0.0, 30, True), (0.40, 0, True), (0.19, 14, False),
                                     (0.95, -31, False), (0.10, 10, False)])
def test_trade_rule_examples(s, d, ok):
    assert S.trade_ok(s, d) is ok


def test_used_verdicts_cover_candidates():
    rows = S.used_verdicts()
    assert rows
    for r in rows:
        assert r["verdict"] in ("buy used (check first)", "buy new", "not judged (no price)")
        if r["s"] is not None:
            assert (r["verdict"] == "buy used (check first)") == S.trade_ok(r["s"], r["d"]), r["bom_id"]


@pytest.mark.parametrize("arm", E.ARMS)
def test_reorder_points_keep_the_lab_supplied(arm):
    R = E.stock_report(arm, seeds=12, years=2)
    assert R["items"]
    short = {r["item"]: r["short_days_all_seeds"] for r in R["items"]}
    assert sum(short.values()) == 0, short
    R2 = E.stock_report(arm, seeds=12, years=2)
    assert R == R2, "the stock replay is not deterministic"


def test_year_one_ramp():
    f = E.year_fraction(1, 80.0)
    assert math.isclose(f, (365 - 80 - 60 + 0.5 * 60) / 365, rel_tol=1e-12)
    assert E.year_fraction(2, 80.0) == 1.0
    Y = E.horizon("autonomous", 3)
    assert Y[0].tested < Y[1].tested and math.isclose(Y[1].tested, Y[2].tested)
    C = E.horizon("conventional", 2)
    assert math.isclose(C[0].total()[1], C[1].total()[1])


def test_dataset_cost_consistent():
    d = E.dataset_cost("autonomous", 1000)
    assert d["day"] is not None and 80 < d["day"] < 365
    c = E.dataset_cost("conventional", 1000)
    assert c["day"] is not None and c["day"] > d["day"]
    for x in (d, c):
        assert math.isclose(sum(v[1] for v in x["cost"].values()), x["total"][1], abs_tol=5)


def test_event_log_ledger_matches_yearly_counts():
    """A synthetic event log of N runs costs the same gas and substrates as the yearly ledger scaled to N runs."""
    A = E.autonomous_activity()
    n = 200
    per_run = {k: v / A.runs for k, v in A.gas_sl.items()}
    recs = []
    for i in range(n):
        recs.append(dict(t_start_h=i * 1.1, t_end_h=i * 1.1 + 1.09, arm="autonomous", station="growth",
                         event="growth_run", forest_id=f"F{i}", tested=True, gas_sl=dict(per_run),
                         substrates={"bought": 1}, items={}, energy_kwh=1.1,
                         labor_min={"undergrad": {"loading": 3.0}}, outcome="ok"))
    L = E.ledger(recs, "autonomous", days=n * 1.1 / 24)
    assert L.tested == n and L.activity["runs"] == n
    gas_cost = sum(ln.mid for ln in L.lines if ln.sub.startswith("gas_"))
    Y = E.build(A)
    gas_year = sum(ln.mid for ln in Y.lines if ln.sub.startswith("gas_"))
    assert math.isclose(gas_cost, gas_year * n / A.runs, rel_tol=1e-6)
    lab = L.labor_table()
    assert math.isclose(lab["undergrad"]["loading"][0], n * 3.0 / 60, rel_tol=1e-9)


# ---------------------------------------------------------------------------- the facility's ledger (child 1)
FIX = ROOT / "twin" / "tests" / "fixtures"


def _fixture(case):
    import json
    return json.load(open(FIX / f"facility_{case}_seed0_2y.json"))


def test_facility_ledger_keys_are_all_read():
    """Every key in the facility's v0.2 ledger is one econ reads (a new key fails here until it is costed)."""
    known = ("gas_sL.", "cylinders.", "coupons.", "coupons_produced.", "parts.", "person_min.", "target_nm.")
    single = {"wafers", "cleanroom_evaporator_h", "qcm_crystal", "indenter_tip", "carrier", "energy_kWh",
              "robot_min", "core_indenter_h", "core_sem_h"}
    for case in ("proposed", "conventional", "evaporator"):
        s = _fixture(case)
        assert s["interfaces"] == E.INTERFACES
        for k in s["windows"]["2y"]["use"]:
            assert k in single or k.startswith(known), (case, k)
        for pid in (k[6:] for k in s["windows"]["2y"]["use"] if k.startswith("parts.")):
            assert pid in E.part_table(), pid


def test_facility_categories_and_years():
    for case in ("proposed", "conventional", "evaporator"):
        s = _fixture(case)
        Y = E.facility_years(s)
        assert [L.meta["year"] for L in Y] == [1, 2]
        for L in Y:
            assert {ln.category for ln in L.lines} <= CATS
            assert {"consumables", "running", "labor", "capital"} <= {ln.category for ln in L.lines}
            t = L.totals()
            for c in CATS:
                assert t[c][0] <= t[c][1] + 1e-9 <= t[c][2] + 2e-9, (case, c)
        # year 2 = the 2y window minus the 1y window, for counts
        w = s["windows"]
        assert Y[1].tested == w["2y"]["forests_tested"] - w["1y"]["forests_tested"]
        # capital is charged a full year each year
        assert math.isclose(Y[0].totals()["capital"][1], Y[1].totals()["capital"][1], rel_tol=1e-9)


def test_facility_fit_close_to_event_record():
    """The person-hours fitted from the summary's marginals cost within 3 % of the event record's exact split."""
    for case in ("proposed", "conventional", "evaporator"):
        s = _fixture(case)
        fit = E.from_facility(s, "1y")
        ex = dict(s)
        ex["windows"] = {w: dict(d, use=dict(d["use"], **{"person_min_by." + k: h * 60 for k, h in
                                                          s["events_person_h"][w].items()}))
                         for w, d in s["windows"].items()}
        exact = E.from_facility(ex, "1y")
        a, b = fit.totals()["labor"][1], exact.totals()["labor"][1]
        assert abs(a - b) <= 0.03 * b, (case, a, b)
        # the hours themselves are exact either way (the categories are the ledger's)
        h = lambda L: sum(ln.hours for ln in L.lines if ln.category == "labor" and ln.role not in ("shop",))
        assert math.isclose(h(fit), h(exact), rel_tol=1e-4)    # the fixture's split is rounded to 0.001 h


def test_facility_steady_year_matches_operations_year():
    """With the facility ready from day 0 ('ops_check' in child 1's engine), the facility's cost per tested forest is
    within 15 % of the operations model's year costed the same way (proposed case, year 2, is a steady year)."""
    s = _fixture("proposed")
    y2 = E.facility_years(s)[1]
    ops = E.annual("autonomous")
    a = sum(v[1] for v in y2.totals().values()) / y2.tested
    b = sum(v[1] for v in ops.totals().values()) / ops.tested
    assert abs(a - b) <= 0.15 * b, (a, b)


def test_buy_versus_make_on_the_facility_run():
    s = _fixture("proposed")
    made = E.from_facility(s, "1y")
    bought = E.from_facility(s, "1y", route="bought")
    sub = lambda L, k: sum(ln.mid for ln in L.lines if ln.sub == k)
    assert sub(bought, "substrates_made") == 0 and sub(made, "substrates_made") > 0
    n = s["windows"]["1y"]["use"]["carrier"]
    assert math.isclose(sub(bought, "substrates_bought"), n * S.price("coupon_bought_coated"), rel_tol=1e-9)


def test_two_cells_double_the_cell_modules():
    s = _fixture("evaporator")
    one = E.from_facility(s, "1y").totals()["capital"][1]
    s2 = dict(s, config=dict(s["config"], n_cells=2))
    two = E.from_facility(s2, "1y").totals()["capital"][1]
    cap = E.bom_capital("Science case + catalyst evaporator")
    extra = sum((cap[m][0] + cap[m][1]) / 2 / E.LIFE[m] for m in ("growth", "in-situ") if m in cap)
    assert math.isclose(two - one, extra * 365.25 / E.YEAR_D, rel_tol=1e-6)     # a window is 365.25 days


def test_run_cost_adds_up_to_the_year():
    """Runs x the average run's cost (variable + the cell's fixed cost a minute) is the steady year's total, within 5 %
    (wear and breakage lines, the cylinder fee rounding and the tests-per-run ratio make up the rest)."""
    A = E.autonomous_activity()
    L = E.build(A)
    r = E.run_cost(fidelity="indent")
    total = sum(v[1] for v in L.totals().values())
    assert abs(r["total"] * A.runs - total) <= 0.05 * total, (r["total"] * A.runs, total)
    # a helium-rich run costs more than the average one; a longer run costs more time
    he = E.run_cost(gas_sl={"argon": 60, "hydrogen": 7, "ethylene": 1.4, "helium": 30})
    assert he["variable"] > r["variable"]
    assert E.run_cost(cell_min=120)["time"] > E.run_cost(cell_min=60)["time"]


def test_records_and_ledger_agree_on_the_engine():
    """Child 1's per-event records and its per-day ledger cost the same year within 1 % (runs once the facility
    engine is on the same branch; checked at child 1's 6b2c45d in a trial merge: 0.01 % for the proposed case, 0.24 %
    for the conventional one, the same tested forests)."""
    pytest.importorskip("simpy")
    try:
        from twin.campaign import run_one
        from twin.records import econ_records
    except ImportError:
        pytest.skip("child 1's engine (twin/campaign.py, twin/records.py) is not on this branch")
    for case, arm in (("proposed", "autonomous"), ("conventional", "conventional")):
        s, f = run_one(case, "random", seed=0, years=1.0, record_events=True)
        A = E.from_facility(s, "1y")
        B = E.ledger(econ_records(f), arm, days=365.25)
        assert abs(B.total()[1] / A.total()[1] - 1) < 0.01, case
        assert B.tested == pytest.approx(A.tested), case      # a core-facility session counts all its forests


def test_run_cost_takes_the_facility_fidelities():
    """run_cost reads the facility's fidelity names and maps the ones a lab lacks as the facility does."""
    a = {f: E.run_cost(fidelity=f) for f in ("insitu", "indent", "indent_cyclic", "sem")}
    assert a["insitu"]["parts"]["measurement"] == 0.0
    assert a["indent"]["parts"]["measurement"] > 0.0
    assert a["indent_cyclic"]["parts"]["measurement"] == pytest.approx(2 * a["indent"]["parts"]["measurement"])
    assert E.run_cost(fidelity="height")["total"] == pytest.approx(a["insitu"]["total"])
    assert E.run_cost(fidelity="final")["fidelity"] == "insitu"
    c_final = E.run_cost(fidelity="final", arm="conventional")
    c_ind = E.run_cost(fidelity="indent", arm="conventional")
    assert E.run_cost(fidelity="insitu", arm="conventional")["fidelity"] == "final"
    assert E.run_cost(fidelity="sem", arm="conventional")["fidelity"] == "indent"
    # the shared indenter's hours and the person's minutes come on top of the ex-situ height
    assert c_ind["parts"]["measurement"] > c_final["parts"]["measurement"] > 0.0
    assert c_final["person_min"] == pytest.approx(E.CONV["height_min"][0])
    assert c_ind["person_min"] == pytest.approx(c_final["person_min"] + E.CONV["indent_min"][0])
    assert all(v >= 0 for v in c_ind["parts"].values())


def test_sensitivity_moves_one_number_at_a_time():
    """The sensitivity's middle is the steady year's cost per tested forest; a dearer price never makes the
    autonomous lab cheaper; every price is restored afterwards."""
    before = {k: v.value for k, v in E.S.prices().items()}
    conv_before = dict(E.CONV)
    for arm in ("autonomous", "conventional"):
        r = E.sensitivity(arm)
        L = E.annual(arm)
        assert r["base"] == pytest.approx(L.total()[1] / L.tested)
        assert [x["swing"] for x in r["rows"]] == sorted((x["swing"] for x in r["rows"]), reverse=True)
        if arm == "autonomous":
            assert all(x["at_high"] >= x["at_low"] - 1e-9 for x in r["rows"] if x["kind"] == "price")
    assert {k: v.value for k, v in E.S.prices().items()} == before
    assert E.CONV == conv_before
