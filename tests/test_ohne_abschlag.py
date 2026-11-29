"""Electricity billed monthly by consumption (Tibber and co.): no instalment, monthly bill."""

from __future__ import annotations

from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

SENSOR = "sensor.zaehler"
PRICE_STATS = "custom_components.tariffy.coordinator._get_price_stats"

STROM = {
    "sparte": "electricity",
    "anbieter": "Tibber",
    "arbeitspreis": 0.30,
    "grundpreis": 6.0,
    "abschlag": 0.0,
    "ohne_abschlag": True,
    "beginn": "2026-01-01",
    "verbrauch_sensor": SENSOR,
    "erinnerung_monate": "0",
}


def _tage_seit(tag: str) -> float:
    start = datetime.fromisoformat(tag).replace(tzinfo=dt_util.get_default_time_zone())
    return (dt_util.now() - start).total_seconds() / 86400


async def test_monthly_cost_and_forecast(setup_contract):
    # 100 kWh since 1 July (the patched statistics give the same start reading for every day)
    _, d = await setup_contract(STROM, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0))
    tage = _tage_seit("2026-07-01")
    assert d["kosten_monat"] == pytest.approx(100 * 0.30 + 6.0 * tage / 31, abs=0.01)
    assert d["prognose_monat"] == pytest.approx(100 * 31 / tage * 0.30 + 6.0, abs=0.01)
    details = d["monat_details"]
    assert details["monat_ab"] == "2026-07-01"
    assert details["verbrauch_monat"] == pytest.approx(100.0)
    assert details["preis_methode"] == "vertrag"
    assert details["grundpreis_monat"] == pytest.approx(6.0)


async def test_no_instalment_figures(setup_contract):
    _, d = await setup_contract(STROM, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0))
    assert d["ohne_abschlag"] is True
    assert d["abschlag"] is None
    for key in ("prognose_real", "guthaben_bisher", "abschlag_anpassung_empfohlen", "empfohlener_abschlag"):
        assert d.get(key) is None, key
    # the real cost so far stays
    assert d["kosten_bisher"] is not None


async def test_dynamic_price_of_the_month(setup_contract):
    data = {**STROM, "arbeitspreis_sensor": "sensor.spot", "arbeitspreis_aufschlag": 0.01}
    with patch(PRICE_STATS, AsyncMock(return_value=(0.28, 0.24))):
        _, d = await setup_contract(data, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0))
    tage = _tage_seit("2026-07-01")
    assert d["monat_details"]["preis_methode"] == "verbrauchsgewichtet"
    assert d["monat_details"]["preis_monat"] == pytest.approx(0.25)
    assert d["kosten_monat"] == pytest.approx(100 * 0.25 + 6.0 * tage / 31, abs=0.01)


async def test_dynamic_price_falls_back_to_mean(setup_contract):
    data = {**STROM, "arbeitspreis_sensor": "sensor.spot"}
    with patch(PRICE_STATS, AsyncMock(return_value=(0.28, None))):
        _, d = await setup_contract(data, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0))
    assert d["monat_details"]["preis_methode"] == "mittelwert"
    assert d["monat_details"]["preis_monat"] == pytest.approx(0.28)


async def test_cost_statistic_gives_the_price_of_the_month(setup_contract):
    # the supplier's real cost beats the price sensor, also for the monthly bill
    data = {**STROM, "arbeitspreis_sensor": "sensor.spot", "kosten_statistik": "tibber:energy_totalcost_x"}
    with patch(PRICE_STATS, AsyncMock(return_value=(0.28, 0.24))):
        _, d = await setup_contract(
            data, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0), cost_price=(0.27, 0.95)
        )
    tage = _tage_seit("2026-07-01")
    assert d["monat_details"]["preis_methode"] == "abrechnung"
    assert d["monat_details"]["preis_monat"] == pytest.approx(0.27)
    assert d["kosten_monat"] == pytest.approx(100 * 0.27 + 6.0 * tage / 31, abs=0.01)


async def test_cost_statistic_with_too_few_hours_is_ignored(setup_contract):
    data = {**STROM, "arbeitspreis_sensor": "sensor.spot", "kosten_statistik": "tibber:energy_totalcost_x"}
    with patch(PRICE_STATS, AsyncMock(return_value=(0.28, 0.24))):
        _, d = await setup_contract(
            data, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0), cost_price=(0.27, 0.5)
        )
    assert d["monat_details"]["preis_methode"] == "verbrauchsgewichtet"


async def test_contract_starting_this_month(setup_contract):
    _, d = await setup_contract(
        {**STROM, "beginn": "2026-07-05"}, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0)
    )
    tage = _tage_seit("2026-07-05")
    assert d["monat_details"]["monat_ab"] == "2026-07-05"
    assert d["monat_details"]["tage_gesamt"] == pytest.approx(27)
    # only the days with a contract carry the standing charge
    assert d["prognose_monat"] == pytest.approx(100 * 27 / tage * 0.30 + 6.0 * 27 / 31, abs=0.01)


async def test_no_forecast_in_the_first_hours(setup_contract):
    _, d = await setup_contract(
        STROM, today="2026-07-01", latest=(1401.0, 1401.0), offset=(1400.0, 1400.0)
    )
    if _tage_seit("2026-07-01") < 0.5:
        assert d["prognose_monat"] is None
        assert d["kosten_monat"] is not None


async def test_without_meter_no_monthly_figures(setup_contract):
    data = {k: v for k, v in STROM.items() if k != "verbrauch_sensor"}
    _, d = await setup_contract(data)
    assert d["kosten_monat"] is None
    assert d["prognose_monat"] is None


async def test_flag_only_for_single_register_electricity(setup_contract):
    data = {
        **STROM,
        "sparte": "electricity_ht_nt",
        "abschlag": 40.0,
        "verbrauch_sensor_nt": "sensor.zaehler_nt",
        "arbeitspreis_nt": 0.20,
    }
    _, d = await setup_contract(data, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0))
    assert d["ohne_abschlag"] is False
    assert d["abschlag"] == pytest.approx(40.0)
    assert d["kosten_monat"] is None


async def test_without_flag_nothing_changes(setup_contract):
    data = {**STROM, "ohne_abschlag": False, "abschlag": 40.0}
    _, d = await setup_contract(data, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0))
    assert d["abschlag"] == pytest.approx(40.0)
    assert d["prognose_real"] is not None
    assert d["kosten_monat"] is None


async def test_entities(hass: HomeAssistant, setup_contract):
    entry, _ = await setup_contract(STROM, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0))
    registry = er.async_get(hass)
    keys = {
        e.unique_id.removeprefix(f"{entry.entry_id}_")
        for e in er.async_entries_for_config_entry(registry, entry.entry_id)
        if e.domain == "sensor"
    }
    assert {"kosten_monat", "prognose_monat", "kosten_bisher"} <= keys
    assert not keys & {"abschlag", "jahreskosten", "prognose_real", "guthaben_bisher", "empfohlener_abschlag", "abschlag_anpassung_empfohlen"}

    entity_id = registry.async_get_entity_id("sensor", "tariffy", f"{entry.entry_id}_prognose_monat")
    state = hass.states.get(entity_id)
    assert state.attributes["unit_of_measurement"] == hass.config.currency
    assert state.attributes["preis_methode"] == "vertrag"


async def test_entities_with_instalment(hass: HomeAssistant, setup_contract):
    entry, _ = await setup_contract(
        {**STROM, "ohne_abschlag": False, "abschlag": 40.0}, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0)
    )
    registry = er.async_get(hass)
    keys = {
        e.unique_id.removeprefix(f"{entry.entry_id}_")
        for e in er.async_entries_for_config_entry(registry, entry.entry_id)
    }
    assert "abschlag" in keys
    assert not keys & {"kosten_monat", "prognose_monat"}


# ---- tariff switch, history, instalment plan, backup, panel (#130, conditions of the second PR) ----

SWITCH = {"next_beginn": "2026-07-01", "next_ende": "2027-06-30", "next_anbieter": "Neu"}


async def test_a_tariff_switch_keeps_monthly_billing(contract):
    entry, d = await contract.setup(STROM, options=SWITCH, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0))
    assert entry.data["anbieter"] == "Neu" and entry.data["ohne_abschlag"] is True
    assert d["ohne_abschlag"] is True
    # the archived term had no instalment: no 0 € instalment and no balance
    term = entry.data["_historie"][-1]
    assert term["abschlag"] is None and term["saldo"] is None and term["abschlag_gezahlt"] is None


async def test_a_tariff_switch_can_go_back_to_an_instalment(contract):
    options = {**SWITCH, "next_ohne_abschlag": False, "next_abschlag": 80.0}
    entry, d = await contract.setup(STROM, options=options, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0))
    assert entry.data["ohne_abschlag"] is False and entry.data["abschlag"] == 80.0
    assert d["ohne_abschlag"] is False and d["abschlag"] == pytest.approx(80.0)


async def test_a_tariff_switch_can_start_monthly_billing(contract):
    data = {**STROM, "ohne_abschlag": False, "abschlag": 80.0}
    entry, d = await contract.setup(
        data, options={**SWITCH, "next_ohne_abschlag": True}, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0)
    )
    assert entry.data["ohne_abschlag"] is True and d["abschlag"] is None
    assert entry.data["_historie"][-1]["abschlag"] == 80.0  # the old term had its instalment


@pytest.mark.parametrize("current", [True, False])
async def test_the_next_contract_form_starts_with_the_current_value(hass: HomeAssistant, setup_contract, current):
    entry, _ = await setup_contract({**STROM, "ohne_abschlag": current, "abschlag": 0.0 if current else 80.0})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    field = next(k for k in result["data_schema"].schema if str(k) == "next_ohne_abschlag")
    assert field.default() is current


async def test_the_next_contract_form_has_no_switch_for_gas_or_ht_nt(hass: HomeAssistant, setup_contract):
    entry, _ = await setup_contract(
        {"sparte": "gas", "anbieter": "Gas", "arbeitspreis": 0.1, "grundpreis": 10.0, "abschlag": 50.0,
         "beginn": "2026-01-01", "erinnerung_monate": "0"}
    )
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert "next_ohne_abschlag" not in {str(k) for k in result["data_schema"].schema}


async def test_an_old_instalment_plan_is_not_shown(setup_contract):
    data = {**STROM, "_abschlag_verlauf": [{"ab": "2026-01-01", "betrag": 50.0}]}
    _, d = await setup_contract(data, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0))
    assert d["abschlagsverlauf"] == []
    _, mit = await setup_contract(
        {**data, "ohne_abschlag": False, "abschlag": 50.0}, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0)
    )
    assert mit["abschlagsverlauf"]


def test_the_switch_survives_a_backup():
    from custom_components.tariffy import backup

    clean = backup.sanitize_contract({"title": "Strom", "data": STROM, "options": {"next_ohne_abschlag": False}})
    assert clean["data"]["ohne_abschlag"] is True
    assert clean["options"]["next_ohne_abschlag"] is False


def test_the_panel_may_show_the_monthly_figures():
    from custom_components.tariffy import panel

    assert {"ohne_abschlag", "kosten_monat", "prognose_monat"} <= set(panel.CONTRACT_FIELDS)


def test_all_texts_in_both_languages():
    import json
    from pathlib import Path

    base = Path(__file__).parent.parent / "custom_components" / "tariffy"
    for path in (base / "strings.json", base / "translations" / "en.json", base / "translations" / "de.json"):
        texts = json.loads(path.read_text(encoding="utf-8"))
        steps = texts["config"]["step"]
        for step in ("energie", "reconfigure_energie"):
            assert steps[step]["data"]["ohne_abschlag"] and steps[step]["data_description"]["ohne_abschlag"], (path, step)
        assert texts["options"]["step"]["init"]["data"]["next_ohne_abschlag"], path


@pytest.mark.parametrize(("ticked", "stored"), [(True, None), (False, False)])
async def test_the_next_contract_form_stores_the_switch_only_when_it_changes(
    hass: HomeAssistant, setup_contract, ticked, stored
):
    entry, _ = await setup_contract(STROM)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_beginn": "2026-09-01", "next_ohne_abschlag": ticked}
    )
    assert entry.options.get("next_ohne_abschlag") is stored


async def test_a_month_above_the_whole_term_gives_no_figures(contract):
    # like #126: the statistic gives 0 (or nothing) at the start of the month, so the month would
    # show the whole meter reading. More than the whole term is impossible: rather "unknown".
    from datetime import date

    async def offset(_hass, _entity_id, at_date):
        return (0.0, 0.0) if at_date == date(2026, 7, 1) else (1400.0, 1400.0)

    with patch("custom_components.tariffy.coordinator._get_historic_value", offset):
        _, d = await contract.setup(STROM, latest=(1500.0, 1500.0))
    assert d["verbrauch_bisher"] == pytest.approx(100.0)
    assert d["kosten_monat"] is None and d["prognose_monat"] is None


async def test_a_month_equal_to_the_term_is_fine(contract):
    # contract started this month: month and term are the same consumption
    _, d = await contract.setup(
        {**STROM, "beginn": "2026-07-01"}, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0)
    )
    assert d["monat_details"]["verbrauch_monat"] == pytest.approx(100.0)
    assert d["kosten_monat"] is not None


async def test_switching_an_existing_contract_keeps_the_old_entities(hass: HomeAssistant, contract):
    # the instalment sensors are no longer created, but not deleted (their history stays);
    # switched off again they are back with the same entity
    entry, _ = await contract.setup(
        {**STROM, "ohne_abschlag": False, "abschlag": 40.0}, latest=(1500.0, 1500.0), offset=(1400.0, 1400.0)
    )
    registry = er.async_get(hass)
    abschlag_id = registry.async_get_entity_id("sensor", "tariffy", f"{entry.entry_id}_abschlag")
    assert abschlag_id

    hass.config_entries.async_update_entry(entry, data={**entry.data, "ohne_abschlag": True})
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert registry.async_get(abschlag_id) is not None  # kept in the registry
    assert hass.states.get(abschlag_id) is None or hass.states.get(abschlag_id).state == "unavailable"
    assert registry.async_get_entity_id("sensor", "tariffy", f"{entry.entry_id}_kosten_monat")

    hass.config_entries.async_update_entry(entry, data={**entry.data, "ohne_abschlag": False})
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert registry.async_get_entity_id("sensor", "tariffy", f"{entry.entry_id}_abschlag") == abschlag_id
    assert hass.states.get(abschlag_id).state not in (None, "unavailable")
