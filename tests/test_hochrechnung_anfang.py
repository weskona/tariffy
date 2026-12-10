"""#141: in the first days of a term the running day counts in part in the extrapolation."""

from __future__ import annotations

from homeassistant.util import dt as dt_util

from .test_coordinator import SENSOR, STROM

TERM = {**STROM, "beginn": "2026-12-01", "ende": "2026-12-31"}


def _fraction_of_today() -> float:
    now = dt_util.now()
    return (now.hour * 3600 + now.minute * 60 + now.second) / 86400


async def _setup(contract, today, used=20.0):
    _, d = await contract.setup(
        TERM,
        today=today,
        latest=(1000.0 + used, 1000.0 + used),
        offset=(1000.0, 1000.0),
        sensor_states={SENSOR: str(1000.0 + used)},
    )
    return d


async def test_day_one_counts_the_running_day_in_part(contract):
    d = await _setup(contract, "2026-12-02")  # one full day plus part of the second one
    expected = round(20.0 / (1 + _fraction_of_today()) * 30, 1)
    assert d["verbrauch_hochgerechnet"] == expected
    assert d["verbrauch_hochgerechnet"] < 20.0 / 1 * 30  # not the full-days-only value


async def test_the_forecast_does_not_jump_inside_a_day(contract):
    d = await _setup(contract, "2026-12-02")
    before = d["verbrauch_hochgerechnet"]
    contract.freezer.move_to("2026-12-02 20:00:00")  # later the same day, the same consumption
    await contract.entry.runtime_data.async_refresh()
    after = contract.entry.runtime_data.data["verbrauch_hochgerechnet"]
    assert after < before  # more time has passed for the same consumption: a lower rate, not a higher one


async def test_after_the_first_two_weeks_nothing_changes(contract):
    d = await _setup(contract, "2026-12-16")  # 15 full days
    assert d["verbrauch_hochgerechnet"] == round(20.0 / 15 * 30, 1)


async def test_the_last_early_day_counts_in_part(contract):
    d = await _setup(contract, "2026-12-15")  # 14 full days: still the early phase
    assert d["verbrauch_hochgerechnet"] == round(20.0 / (14 + _fraction_of_today()) * 30, 1)
