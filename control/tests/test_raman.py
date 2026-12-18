"""Raman stream (issue 84): the laser's interlock loop holds every property over every input combination, the
simulated in-situ spectra fit back to the D/G they were made with, and the fit's precision matches the S/N model."""
import math
from pathlib import Path

import pytest

from cntctl.raman import (FIELDS, INSITU_ENCLOSURE, LASER_INPUTS, SimRaman, check_laser_chain, fit_bands,
                          laser_chain)

CONTROL = Path(__file__).resolve().parents[1]


def healthy(**kw):
    i = {k: True for k in LASER_INPUTS}
    i.update(latched=True, reset=False)
    i.update(kw)
    return i


def test_every_property_over_every_input():
    assert check_laser_chain() == []


@pytest.mark.parametrize("opened", INSITU_ENCLOSURE)
def test_any_open_cover_drops_the_in_situ_laser_and_stays_down(opened):
    o = laser_chain(healthy(**{opened: False}))
    assert not o["laser_enable"] and not o["shutter_insitu_open"] and not o["latched_next"]
    # closing the cover again does not re-arm without a person's reset
    o2 = laser_chain(healthy(latched=o["latched_next"]))
    assert not o2["laser_enable"]
    assert laser_chain(healthy(latched=False, reset=True))["laser_enable"]


def test_sled_transfer_closes_the_shutter_only():
    o = laser_chain(healthy(sled_at_growth=False))
    assert o["laser_enable"] and not o["shutter_insitu_open"] and o["latched_next"]


def test_at_line_path_ignores_the_furnace_covers():
    o = laser_chain(healthy(sel_insitu=False, lid_closed=False))
    assert o["shutter_atline_open"] and not o["shutter_insitu_open"]
    assert not laser_chain(healthy(sel_insitu=False, atline_lid_closed=False))["laser_enable"]


def test_fit_recovers_the_ratio():
    for seed, truth in ((1, 0.6), (2, 1.0), (3, 1.4)):
        sim = SimRaman(seed=seed)
        fit = fit_bands(sim.acquire(300.0, 736.4, truth), 736.4)
        assert abs(fit["ID_IG"] - truth) < 4 * fit["ID_IG_sigma"], fit


def test_fit_precision_matches_the_sn_model():
    """snr.py's middle case gives G/D to +-5 % in 107 s at a 750 C set point (coupon 736 C); the full fit, with its
    background terms, should land within a factor of 1.6 of that."""
    sim = SimRaman(seed=7)
    fit = fit_bands(sim.acquire(106.6, 736.4, 1.0), 736.4)
    rel = fit["ID_IG_sigma"] / fit["ID_IG"]
    assert 0.05 / 1.6 < rel < 0.05 * 1.6, rel


def test_stream_fields_are_documented():
    text = (CONTROL / "data-format.md").read_text()
    assert "## Raman stream" in text
    missing = [f for f in FIELDS if f"`{f}`" not in text]
    assert not missing, missing


def test_envelope_has_raman_limits(env):
    assert env.v("raman.laser_mW_at_forest")["max"] <= 37
    assert set(env.v("raman.requires")) >= set(INSITU_ENCLOSURE) | {"sled_at_growth"}
    assert math.isfinite(env.v("raman.exposure_s")["max"])
