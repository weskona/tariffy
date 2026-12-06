"""#149: the history stores more unit prices of a term (wastewater, low tariff) for the price development."""

from __future__ import annotations

from . import test_coordinator
from .test_aussen import MAIN, WATER
from .test_history import GOLDEN, TERM, _call, _statistics, frontend_env  # noqa: F401  (fixture)

OPTIONS = {**test_coordinator.TestTariffSwitch.OPTIONS, "next_beginn": "2027-01-01"}


async def _switch(contract, data, **kwargs):
    await contract.setup(data, today="2026-12-31", options=dict(OPTIONS), **kwargs)
    await contract.advance_to("2027-01-01")
    return contract.entry.data["_historie"][-1]


async def test_a_water_term_keeps_the_wastewater_price(contract, hass):
    hass.states.async_set(MAIN, "150", {"unit_of_measurement": "m³"})
    term = await _switch(contract, WATER, latest=(150.0, 150.0), offset=(0.0, 0.0))
    assert term["arbeitspreis"] == 2.0
    assert term["arbeitspreis_abwasser"] == 3.0
    assert "arbeitspreis_nt" not in term


async def test_a_dual_tariff_term_keeps_the_low_tariff_price(contract):
    data = dict(test_coordinator.TestDualTariff.HT_NT)
    term = await _switch(
        contract, data, latest=(1300.0, 1300.0), offset=(1000.0, 1000.0), latest_nt=(800.0, 800.0), offset_nt=(500.0, 500.0),
    )
    assert term["arbeitspreis"] == 0.30
    assert term["arbeitspreis_nt"] == 0.20
    assert "arbeitspreis_abwasser" not in term


async def test_other_terms_get_no_new_keys(contract):
    term = await _switch(contract, test_coordinator.STROM, latest=(2481.17, 2481.17), offset=(1000.0, 1000.0))
    assert "arbeitspreis_abwasser" not in term and "arbeitspreis_nt" not in term


async def test_editing_a_term_keeps_its_wastewater_price(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    old = {"sparte": "electricity", "beginn": "2024-01-01", "ende": "2024-12-31", "arbeitspreis": 0.3, "arbeitspreis_abwasser": 3.0}
    entry, _ = await contract.setup({**test_coordinator.STROM, "_historie": [old]}, **GOLDEN)
    with _statistics():
        reply = await _call(client, "history_save", entry_id=entry.entry_id, index=0, values={**TERM, "arbeitspreis": 0.31})
    assert reply["success"] is True
    (term,) = entry.data["_historie"]
    assert term["arbeitspreis"] == 0.31  # the edit counts
    assert term["arbeitspreis_abwasser"] == 3.0  # what the dialog does not know stays
