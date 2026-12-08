"""Prognose aus der Zaehler-Historie des Vorjahres (Issue 155, Stufe 2): Strom und Gas, optional, Standard linear."""

from __future__ import annotations

from datetime import date
import json
from unittest.mock import patch

import pytest

from .test_insurance import TRANSLATIONS, _keys, _start
from .test_panel import frontend_env  # noqa: F401  (fixture)
from .test_reconfigure import _reconfigure

COORDINATOR = "custom_components.tariffy.coordinator"
NETZ = "sensor.netz"

STROM = {
    "sparte": "electricity", "anbieter": "Stadtwerke", "arbeitspreis": 0.30, "grundpreis": 10.0, "abschlag": 100.0,
    "beginn": "2026-01-01", "ende": "2026-12-31", "verbrauch_sensor": NETZ, "erinnerung_monate": "0",
}
GAS = {
    "sparte": "gas", "anbieter": "Gasag", "arbeitspreis": 0.10, "grundpreis": 10.0, "abschlag": 100.0, "gas_einheit": "m³",
    "brennwert": 10.0, "zustandszahl": 1.0, "beginn": "2026-01-01", "ende": "2026-12-31",
    "verbrauch_sensor": NETZ, "erinnerung_monate": "0",
}
HIST = {"prognose_methode": "historie"}

# Der Zaehler zaehlte 2025 von 1000 auf 3000: bis zum 1.7. 1200 kWh, danach 800 kWh. 2026 bisher 1800 (181 Tage).
SUMMEN = {date(2025, 1, 1): 1000.0, date(2025, 7, 1): 2200.0, date(2025, 12, 31): 3000.0}
BISHER = 1800.0
LINEAR = BISHER / 181 * 364  # die lineare Hochrechnung (Vertrag 364 Tage)
# k = 1800 / 1200 = 1,5; w = 1200 / 2000 = 0,6; k_eff = 1 + 0,5 * 0,6 = 1,3; 1800 + 800 * 1,3
HISTORIE = 1800 + 800 * 1.3


def _summen(tabelle):
    async def fake(_hass, _entity, tag):
        return tabelle.get(tag)

    return fake


async def _setup(contract, data, tabelle=SUMMEN, today="2026-07-01"):
    with patch(f"{COORDINATOR}._get_summe_am_tag", _summen(tabelle)):
        return await contract.setup(data, today=today, latest=(1000.0 + BISHER, 1000.0 + BISHER), offset=(1000.0, 1000.0))


def _prognose_sensor(hass):
    return [hass.states.get(e) for e in hass.states.async_entity_ids("sensor") if "refund_balance_due_contract_end" in e][0]


# ------------------------------------------------------------------------------ nothing changes without the option
async def test_without_the_option_the_forecast_is_the_linear_one(contract):
    _, d = await _setup(contract, STROM)
    assert d["verbrauch_hochgerechnet"] == pytest.approx(LINEAR, abs=0.1)
    assert d["prognose_methode"] == "linear" and d["prognose_methode_verwendet"] == "linear"
    assert d["prognose_linear"] is None and d["prognose_historie"] is None


async def test_the_option_linear_is_the_same_as_none(contract):
    _, plain = await _setup(contract, STROM)
    _, d = await _setup(contract, {**STROM, "prognose_methode": "linear"})
    assert d["verbrauch_hochgerechnet"] == plain["verbrauch_hochgerechnet"]
    assert d["prognose_real"] == plain["prognose_real"]


async def test_the_sensor_has_no_new_attributes_without_the_option(contract, hass):
    await _setup(contract, STROM)
    attrs = _prognose_sensor(hass).attributes
    assert not [k for k in attrs if k.startswith("prognose_") and k != "prognose_ohne_autarkie"]


# ----------------------------------------------------------------------------------------------- the forecast
async def test_the_forecast_follows_last_years_period(contract):
    _, d = await _setup(contract, {**STROM, **HIST})
    assert d["verbrauch_hochgerechnet"] == pytest.approx(HISTORIE, abs=0.1)
    assert d["prognose_methode_verwendet"] == "historie"
    assert d["prognose_linear"] == pytest.approx(LINEAR, abs=0.1)
    h = d["prognose_historie"]
    assert h["k"] == 1.5 and h["k_eff"] == 1.3 and h["ref_bisher"] == 1200.0 and h["ref_rest"] == 800.0
    assert h["referenz_von"] == "2025-01-01" and h["referenz_bis"] == "2025-12-31"


async def test_the_costs_follow_the_new_forecast_but_what_was_measured_stays(contract):
    _, plain = await _setup(contract, STROM)
    _, d = await _setup(contract, {**STROM, **HIST})
    assert d["prognose_real"] > plain["prognose_real"]  # less consumption expected than linear: more credit
    assert d["verbrauch_bisher"] == plain["verbrauch_bisher"] and d["kosten_bisher"] == plain["kosten_bisher"]


async def test_gas_is_forecast_in_its_own_unit(contract):
    _, d = await _setup(contract, {**GAS, **HIST})
    assert d["verbrauch_hochgerechnet"] == pytest.approx(HISTORIE, abs=0.1)  # m3, converted to kWh only for the cost


async def test_the_sensor_shows_both_values_with_the_option(contract, hass):
    await _setup(contract, {**STROM, **HIST})
    attrs = _prognose_sensor(hass).attributes
    assert attrs["prognose_methode_verwendet"] == "historie"
    assert attrs["prognose_linear"] == pytest.approx(LINEAR, abs=0.1)
    assert attrs["prognose_historie"]["k_eff"] == 1.3


async def test_the_panel_payload_has_no_new_keys(frontend_env, contract, hass):  # noqa: F811
    from custom_components.tariffy import panel

    entry, _ = await _setup(contract, {**STROM, **HIST})
    new = {"prognose_methode", "prognose_methode_verwendet", "prognose_linear", "prognose_historie"}
    assert not new & set(panel.contract_payload(hass, entry))


# ------------------------------------------------------------------------------------------- the fall back
@pytest.mark.parametrize(
    "tabelle",
    [
        {},  # no statistics at all
        {k: v for k, v in SUMMEN.items() if k != date(2025, 1, 1)},  # the start of the window is missing
        {k: v for k, v in SUMMEN.items() if k != date(2025, 7, 1)},
        {k: v for k, v in SUMMEN.items() if k != date(2025, 12, 31)},
        {date(2025, 1, 1): 1000.0, date(2025, 7, 1): 1000.0, date(2025, 12, 31): 1800.0},  # nothing counted so far last year
        {date(2025, 1, 1): 1000.0, date(2025, 7, 1): 2200.0, date(2025, 12, 31): 2000.0},  # the meter went backwards
    ],
)
async def test_unusable_history_keeps_the_linear_forecast(contract, tabelle):
    _, d = await _setup(contract, {**STROM, **HIST}, tabelle)
    assert d["verbrauch_hochgerechnet"] == pytest.approx(LINEAR, abs=0.1)
    assert d["prognose_methode"] == "historie" and d["prognose_methode_verwendet"] == "linear"
    assert d["prognose_historie"] is None and d["prognose_linear"] is None


async def test_a_term_longer_than_a_year_stays_linear(contract):
    # Ende 2027: the reference window would reach into the future
    _, d = await _setup(contract, {**STROM, **HIST, "ende": "2027-12-31"})
    assert d["prognose_methode_verwendet"] == "linear"


async def test_without_a_sensor_nothing_is_forecast_from_history(contract):
    data = {k: v for k, v in {**STROM, **HIST}.items() if k != "verbrauch_sensor"}
    _, d = await _setup(contract, data)
    assert d["verbrauch_hochgerechnet"] is None and d["prognose_methode_verwendet"] == "linear"


async def test_pv_self_sufficiency_goes_first(contract):
    _, d = await _setup(contract, {**STROM, **HIST, "pv_autarkie": True, "gesamtverbrauch_sensor": "sensor.haus"})
    assert d["prognose_methode_verwendet"] == "linear" and d["prognose_historie"] is None


async def test_the_dual_tariff_ignores_the_option(contract):
    data = {**STROM, **HIST, "sparte": "electricity_ht_nt", "arbeitspreis_nacht": 0.2, "verbrauch_sensor_nt": "sensor.nt"}
    _, d = await _setup(contract, data)
    assert d["prognose_methode_verwendet"] == "linear" and d["prognose_historie"] is None


async def test_water_ignores_the_option(contract):
    data = {**STROM, **HIST, "sparte": "water"}
    _, d = await _setup(contract, data)
    assert d["prognose_methode_verwendet"] == "linear" and d["prognose_historie"] is None


async def test_the_statistics_lookup_never_raises(hass):
    from custom_components.tariffy.coordinator import _get_summe_am_tag

    assert await _get_summe_am_tag(hass, NETZ, date(2025, 1, 1)) is None  # no recorder in the test


# ---------------------------------------------------------------------------- the form and the contract data
@pytest.mark.parametrize(("sparte", "step"), [("electricity", "energie"), ("gas", "gas")])
async def test_the_form_offers_the_option_and_is_translated(hass, sparte, step):
    result = await _start(hass, sparte)
    assert result["step_id"] == step and "prognose_methode" in _keys(result)
    for language in ("en", "de"):
        texts = json.loads((TRANSLATIONS / f"{language}.json").read_text(encoding="utf-8"))
        for name in (step, f"reconfigure_{step}"):
            assert texts["config"]["step"][name]["data"]["prognose_methode"], (language, name)
            assert texts["config"]["step"][name]["data_description"]["prognose_methode"], (language, name)
        assert set(texts["selector"]["prognose_methode"]["options"]) == {"linear", "historie"}


@pytest.mark.parametrize("sparte", ["water", "electricity_ht_nt", "internet"])
async def test_other_kinds_do_not_offer_it(hass, sparte):
    result = await _start(hass, sparte)
    assert "prognose_methode" not in _keys(result)


async def test_editing_keeps_the_option(frontend_env, contract, hass):  # noqa: F811
    entry, _ = await _setup(contract, {**STROM, **HIST})
    new = await _reconfigure(hass, entry)
    assert new["prognose_methode"] == "historie"


async def test_editing_a_contract_without_the_option_stays_linear(frontend_env, contract, hass):  # noqa: F811
    entry, _ = await _setup(contract, STROM)
    new = await _reconfigure(hass, entry)
    assert new.get("prognose_methode", "linear") == "linear"


async def test_a_tariff_switch_keeps_the_option(contract):
    options = {"next_beginn": "2026-07-01", "next_ende": "2027-06-30", "next_anbieter": "Neu", "next_arbeitspreis": 0.25}
    with patch(f"{COORDINATOR}._get_summe_am_tag", _summen(SUMMEN)):
        entry, _ = await contract.setup(
            {**STROM, **HIST}, today="2026-07-01", options=options,
            latest=(1000.0 + BISHER, 1000.0 + BISHER), offset=(1000.0, 1000.0),
        )
    assert entry.data["anbieter"] == "Neu" and entry.data["prognose_methode"] == "historie"
