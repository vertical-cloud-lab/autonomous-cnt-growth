"""The water line's model and check (issue 84; design/growth/gas-ends/water_options.md)."""
import pytest

from cntctl import water as W

LIM = {"saturator_tolerance_C": 1.0, "hygrometer_factor": 2.0, "hygrometer_offset_ppm": 20.0}


def test_saturator_numbers_match_the_design_note():
    assert W.e_water_kPa(10.0) == pytest.approx(1.228, abs=0.002)        # Buck 1996 at 10 C
    assert W.x_sat_ppm(10.0, 87.1) == pytest.approx(14097, rel=0.002)    # water_options.md W3
    assert W.carrier_sccm(200, 1700, 10.0, 87.1) == pytest.approx(24.12, abs=0.02)    # dry argon, water_options.md W3


@pytest.mark.parametrize("ppm,q", [(10, 1000), (100, 1700), (300, 1700)])
def test_carrier_and_delivered_are_inverses(ppm, q):
    qc = W.carrier_sccm(ppm, q, 10.0, 87.1)
    assert W.delivered_ppm(qc, q, 10.0, 87.1) == pytest.approx(ppm, rel=1e-9)


def test_unreachable_water_is_refused():
    with pytest.raises(ValueError):
        W.carrier_sccm(20000, 1000, 10.0, 87.1)


def test_check():
    ok = {"t_sat_C": 10.1, "t_set_C": 10.0, "computed_ppm": 100.0, "hygro_ppm": 120.0, "baseline_ppm": 5.0}
    assert W.check(100, ok, LIM) is None
    assert W.check(0, dict(ok, t_sat_C=20.0), LIM) is None                  # water off: nothing to check
    assert "saturator" in W.check(100, dict(ok, t_sat_C=11.5), LIM)
    assert "hygrometer" in W.check(100, dict(ok, hygro_ppm=5.0), LIM)       # dry saturator
    assert "hygrometer" in W.check(100, dict(ok, hygro_ppm=400.0), LIM)     # far too wet
