"""#141: the balance (credit / amount due) of the previous term can be carried over to the next contract."""

from __future__ import annotations

from datetime import date

import pytest

from custom_components.tariffy.coordinator import _einmal_summen

from .test_coordinator import SENSOR, STROM, TestTariffSwitch

OPTIONS = {**TestTariffSwitch.OPTIONS, "next_beginn": "2026-07-01"}


async def _switch(contract, options):
    await contract.setup(
        STROM,
        today="2026-06-30",
        options=options,
        latest=(2000.0, 2000.0),
        offset=(1000.0, 1000.0),
        sensor_states={SENSOR: "2000"},
    )
    saldo = contract.entry.runtime_data.data["guthaben_bisher"]
    contract.values["latest"] = (2100.0, 2100.0)
    contract.hass.states.async_set(SENSOR, "2100")
    await contract.advance_to("2026-07-01")
    return saldo, contract.entry


async def test_the_balance_becomes_a_carry_over_item(contract):
    saldo, entry = await _switch(contract, {**OPTIONS, "next_saldo_uebernehmen": True})
    assert saldo is not None and entry.data["anbieter"] == "Neuer Anbieter"
    posten = entry.data["_einmalposten"]
    assert len(posten) == 1
    assert posten[0]["betrag"] == pytest.approx(saldo, abs=0.01)
    assert posten[0]["datum"] == "2026-07-01" and posten[0]["uebertrag"] is True
    assert entry.options == {}  # the option is used up with the switch


async def test_without_the_box_nothing_is_carried_over(contract):
    _, entry = await _switch(contract, dict(OPTIONS))
    assert not entry.data.get("_einmalposten")


async def test_the_carry_over_counts_in_the_new_balance_but_not_in_the_total_cost(contract):
    saldo, entry = await _switch(contract, {**OPTIONS, "next_saldo_uebernehmen": True})
    d = entry.runtime_data.data
    assert d["einmalposten"][0]["uebertrag"] is True
    assert d["einmal_summe"] == 0  # a carry-over is no bonus and no bill: the total cost stays as it is
    # the balance of the new term = its own balance (paid - cost) plus the carried-over amount
    own = d["abschlag_bisher_gezahlt"] - d["kosten_bisher"]
    assert d["guthaben_bisher"] == pytest.approx(own + saldo, abs=0.02)


def test_a_carry_over_only_counts_in_the_current_term():
    data = {"_einmalposten": [
        {"bezeichnung": "Übertrag", "betrag": 120.0, "datum": "2026-07-01", "uebertrag": True},
        {"bezeichnung": "Gutschrift", "betrag": 30.0, "datum": "2026-08-01"},
    ]}
    liste, gesamt, laufend = _einmal_summen(data, date(2026, 7, 1), date(2026, 9, 1))
    assert gesamt == 30.0  # only the real credit
    assert laufend == 150.0  # the balance of the term has both
    assert liste[0]["uebertrag"] is True and "uebertrag" not in liste[1]
    # an earlier carry-over item (another term) is not part of the current balance
    _, _, spaeter = _einmal_summen(data, date(2026, 9, 1), date(2026, 10, 1))
    assert spaeter == 0.0


def test_a_carry_over_in_the_future_waits():
    data = {"_einmalposten": [{"bezeichnung": "Übertrag", "betrag": 50.0, "datum": "2026-12-01", "uebertrag": True}]}
    _, gesamt, laufend = _einmal_summen(data, date(2026, 12, 1), date(2026, 11, 20))
    assert gesamt == 0.0 and laufend == 0.0


def test_the_next_contract_form_offers_the_box_for_energy_only():
    from custom_components.tariffy.config_flow import _next_schema

    def keys(**kw):
        return {str(k) for k in _next_schema({}, **kw).schema}

    assert "next_saldo_uebernehmen" in keys(energie=True, gas=True)
    assert "next_saldo_uebernehmen" in keys(energie=True)
    assert "next_saldo_uebernehmen" not in keys(energie=False)


def test_the_box_is_kept_in_a_backup():
    from custom_components.tariffy.backup import sanitize_contract

    raw = {"title": "Gas", "data": {"sparte": "gas"}, "options": {"next_beginn": "2026-12-01", "next_saldo_uebernehmen": True}}
    assert sanitize_contract(raw)["options"]["next_saldo_uebernehmen"] is True
