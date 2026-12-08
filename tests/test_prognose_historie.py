"""Prognose aus der Zaehler-Historie des Vorjahres (Issue 155, Stufe 2): Strom und Gas, optional, Standard linear."""

from __future__ import annotations

from datetime import date
import json
from unittest.mock import patch

import pytest

from custom_components.tariffy import forecast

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
    """Die Statistik-Summen: eine Tabelle {Tag: Summe} fuer alle Sensoren oder {Sensor: {Tag: Summe}}."""

    async def fake(_hass, entity, tag):
        je_sensor = any(isinstance(k, str) for k in tabelle)
        return (tabelle.get(entity, {}) if je_sensor else tabelle).get(tag)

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


async def test_the_panel_payload_has_no_new_keys_without_the_option(frontend_env, contract, hass):  # noqa: F811
    from custom_components.tariffy import panel

    entry, _ = await _setup(contract, STROM)
    new = {"prognose_methode", "prognose_methode_verwendet", "prognose_linear", "prognose_historie",
           "prognose_monate", "prognose_verteilung", "prognose_preiswechsel"}
    assert not new & set(panel.contract_payload(hass, entry))


async def test_the_panel_payload_carries_the_months_with_the_option(frontend_env, contract, hass):  # noqa: F811
    from custom_components.tariffy import panel

    entry, _ = await _setup(contract, {**STROM, **HIST})
    payload = panel.contract_payload(hass, entry)
    assert payload["prognose_methode_verwendet"] == "historie" and payload["prognose_monate"]
    assert "prognose_linear" not in payload and "prognose_historie" not in payload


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
    assert d["prognose_historie"] is None
    assert d["prognose_linear"] == pytest.approx(LINEAR, abs=0.1)  # the linear value is always there when a method is chosen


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


async def test_the_statistics_lookup_never_raises(hass):
    from custom_components.tariffy.coordinator import _get_summe_am_tag

    assert await _get_summe_am_tag(hass, NETZ, date(2025, 1, 1)) is None  # no recorder in the test


# ---------------------------------------------------------------------------- the form and the contract data
@pytest.mark.parametrize(
    ("sparte", "step"),
    [("electricity", "energie"), ("gas", "gas"), ("electricity_ht_nt", "energie_ht_nt"), ("water", "wasser")],
)
async def test_the_form_offers_the_option_and_is_translated(hass, sparte, step):
    result = await _start(hass, sparte)
    assert result["step_id"] == step and "prognose_methode" in _keys(result)
    for language in ("en", "de"):
        texts = json.loads((TRANSLATIONS / f"{language}.json").read_text(encoding="utf-8"))
        for name in (step, f"reconfigure_{step}"):
            assert texts["config"]["step"][name]["data"]["prognose_methode"], (language, name)
            assert texts["config"]["step"][name]["data_description"]["prognose_methode"], (language, name)
        assert set(texts["selector"]["prognose_methode"]["options"]) == {
            "linear", "historie", "historie_2", "historie_3", "profil",
        }
        assert texts["config"]["step"][step]["data"]["prognose_profil"]
        assert texts["config"]["error"]["prognose_profil"]


@pytest.mark.parametrize("sparte", ["internet", "mobile", "insurance"])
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


# ------------------------------------------------------------------- Stufe 3: Hoch-/Niedertarif und Wasser
NT = "sensor.netz_nt"
HT_NT = {**STROM, "sparte": "electricity_ht_nt", "verbrauch_sensor_nt": NT, "arbeitspreis_nt": 0.20}
# HT: bisher 900, Vorjahr 600 bis zum 1.7., 400 danach: k = 1,5, w = 0,6, k_eff = 1,3 -> 900 + 400 * 1,3 = 1420
# NT: bisher 300, Vorjahr 300 und 400: k = 1, k_eff = 1 -> 300 + 400 = 700
HT_TAB = {date(2025, 1, 1): 0.0, date(2025, 7, 1): 600.0, date(2025, 12, 31): 1000.0}
NT_TAB = {date(2025, 1, 1): 0.0, date(2025, 7, 1): 300.0, date(2025, 12, 31): 700.0}


async def _setup_ht_nt(contract, data, tabelle=None):
    tabelle = tabelle if tabelle is not None else {NETZ: HT_TAB, NT: NT_TAB}
    with patch(f"{COORDINATOR}._get_summe_am_tag", _summen(tabelle)):
        return await contract.setup(
            data, today="2026-07-01", latest=(900.0, 900.0), offset=(0.0, 0.0),
            latest_nt=(300.0, 300.0), offset_nt=(0.0, 0.0),
        )


async def test_the_dual_tariff_is_forecast_per_register(contract):
    _, d = await _setup_ht_nt(contract, {**HT_NT, **HIST})
    assert d["prognose_methode_verwendet"] == "historie"
    assert d["prognose_historie"]["ht"]["verbrauch"] == pytest.approx(1420.0, abs=0.1)
    assert d["prognose_historie"]["nt"]["verbrauch"] == pytest.approx(700.0, abs=0.1)
    assert d["verbrauch_hochgerechnet"] == pytest.approx(2120.0, abs=0.2)
    assert d["prognose_historie"]["preis"] == pytest.approx((1420 * 0.30 + 700 * 0.20) / 2120, abs=1e-5)


async def test_the_dual_tariff_mix_price_follows_the_forecast(contract):
    _, linear = await _setup_ht_nt(contract, HT_NT)
    _, d = await _setup_ht_nt(contract, {**HT_NT, **HIST})
    # linear: the mix of the measured period (900 : 300 -> 0.275); the history shifts it to the forecast mix
    assert linear["prognose_methode_verwendet"] == "linear"
    assert linear["arbeitspreis"] == pytest.approx(0.275, abs=1e-5)
    assert d["prognose_historie"]["preis"] == pytest.approx(0.266981, abs=1e-5)
    assert d["verbrauch_bisher"] == linear["verbrauch_bisher"] and d["kosten_bisher"] == linear["kosten_bisher"]


@pytest.mark.parametrize(
    "tabelle",
    [
        {NETZ: HT_TAB},  # the low tariff register has no statistics
        {NT: NT_TAB},  # the high tariff register has none
        {NETZ: HT_TAB, NT: {**NT_TAB, date(2025, 7, 1): 0.0}},  # nothing counted in the low tariff so far
    ],
)
async def test_the_dual_tariff_needs_both_registers(contract, tabelle):
    _, d = await _setup_ht_nt(contract, {**HT_NT, **HIST}, tabelle)
    assert d["prognose_methode_verwendet"] == "linear" and d["prognose_historie"] is None
    assert d["verbrauch_hochgerechnet"] == pytest.approx(1200 / 181 * 364, abs=0.2)


async def test_the_dual_tariff_without_the_option_is_unchanged(contract):
    _, d = await _setup_ht_nt(contract, HT_NT)
    assert d["prognose_methode"] == "linear" and d["prognose_historie"] is None
    assert d["verbrauch_hochgerechnet"] == pytest.approx(1200 / 181 * 364, abs=0.2)


MAIN = "sensor.wasser_haupt"
GARDEN = "sensor.wasser_garten"
WASSER = {
    "sparte": "water", "anbieter": "Stadtwerke", "arbeitspreis": 2.0, "grundpreis": 5.0, "abschlag": 30.0,
    "beginn": "2026-01-01", "ende": "2026-12-31", "erinnerung_monate": "0", "verbrauch_sensor": MAIN,
    "abwasser_typ": "price_per_unit", "arbeitspreis_abwasser": 3.0,
}
GARTEN = {"name": "Garten", "sensor": GARDEN}
# Hauptzaehler: bisher 150, Vorjahr 100 bis zum 12.7. und 150 danach: k = 1,5, w = 0,4, k_eff = 1,2 -> 150 + 150 * 1,2 = 330
MAIN_TAB = {date(2025, 1, 1): 0.0, date(2025, 7, 12): 100.0, date(2025, 12, 31): 250.0}
# Garten: bisher 40, im Vorjahr 30 bis zum 12.7. und im Winter nichts mehr: k = 4/3, w = 1 -> 40 + 0
GARTEN_TAB = {date(2025, 1, 1): 0.0, date(2025, 7, 12): 30.0, date(2025, 12, 31): 30.0}
WASSER_HOCH = 330.0


async def _setup_wasser(contract, hass, data, tabelle, garden=40.0, garden_unit="m³"):
    hass.states.async_set(MAIN, "150", {"unit_of_measurement": "m³"})
    hass.states.async_set(GARDEN, str(garden), {"unit_of_measurement": garden_unit})
    with patch(f"{COORDINATOR}._get_summe_am_tag", _summen(tabelle)):
        return await contract.setup(
            data, today="2026-07-12", latest=(150.0, 150.0), offset=(0.0, 0.0),
            extra={GARDEN: ((garden, garden), (0.0, 0.0))},
        )


async def test_water_without_an_outdoor_meter_uses_the_history(contract, hass):
    _, d = await _setup_wasser(contract, hass, {**WASSER, **HIST}, {MAIN: MAIN_TAB})
    assert d["prognose_methode_verwendet"] == "historie"
    assert d["verbrauch_hochgerechnet"] == pytest.approx(WASSER_HOCH, abs=0.1)
    assert d["arbeitspreis_gesamt_wasser"] == pytest.approx(5.0)  # the price does not move


async def test_water_with_an_outdoor_meter_forecasts_both_meters(contract, hass):
    data = {**WASSER, **HIST, "_aussenzaehler": [GARTEN]}
    _, d = await _setup_wasser(contract, hass, data, {MAIN: MAIN_TAB, GARDEN: GARTEN_TAB})
    assert d["prognose_methode_verwendet"] == "historie"
    assert d["verbrauch_hochgerechnet"] == pytest.approx(WASSER_HOCH, abs=0.1)
    # the garden is dry in winter: 40 m3 in the whole term, the rest (290) is wastewater at 5.0, the garden at 2.0
    assert d["prognose_historie"]["garten_verbrauch"] == pytest.approx(40.0, abs=0.1)
    assert d["prognose_historie"]["preis"] == pytest.approx((290 * 5.0 + 40 * 2.0) / 330, abs=1e-5)


async def test_an_outdoor_meter_without_history_is_extrapolated_linearly(contract, hass):
    data = {**WASSER, **HIST, "_aussenzaehler": [GARTEN]}
    _, d = await _setup_wasser(contract, hass, data, {MAIN: MAIN_TAB})
    garden = 40.0 / 192 * 364
    assert d["prognose_methode_verwendet"] == "historie"
    assert d["prognose_historie"]["garten_verbrauch"] == pytest.approx(garden, abs=0.2)
    assert d["prognose_historie"]["preis"] == pytest.approx(((330 - garden) * 5.0 + garden * 2.0) / 330, abs=1e-4)


async def test_an_outdoor_meter_in_litres_is_converted(contract, hass):
    litres = {k: v * 1000 for k, v in GARTEN_TAB.items()}
    data = {**WASSER, **HIST, "_aussenzaehler": [GARTEN]}
    _, d = await _setup_wasser(contract, hass, data, {MAIN: MAIN_TAB, GARDEN: litres}, garden=40000.0, garden_unit="l")
    assert d["prognose_historie"]["garten_verbrauch"] == pytest.approx(40.0, abs=0.1)


async def test_water_without_the_main_history_stays_linear(contract, hass):
    data = {**WASSER, **HIST, "_aussenzaehler": [GARTEN]}
    _, d = await _setup_wasser(contract, hass, data, {GARDEN: GARTEN_TAB})
    assert d["prognose_methode_verwendet"] == "linear" and d["prognose_historie"] is None
    assert d["verbrauch_hochgerechnet"] == pytest.approx(150 / 192 * 364, abs=0.2)


async def test_water_without_the_option_is_unchanged(contract, hass):
    data = {**WASSER, "_aussenzaehler": [GARTEN]}
    _, d = await _setup_wasser(contract, hass, data, {MAIN: MAIN_TAB, GARDEN: GARTEN_TAB})
    assert d["prognose_methode"] == "linear" and d["prognose_historie"] is None
    assert d["verbrauch_hochgerechnet"] == pytest.approx(150 / 192 * 364, abs=0.2)


# ------------------------------------------------------------------- Stufe 4: Mittel mehrerer Jahre und Monatsprofil
# 2024: bis zum 1.7. 1000, danach 600 (2025: 1200 und 800)
SUMMEN_2J = {
    **SUMMEN, date(2024, 1, 1): 0.0, date(2024, 7, 1): 1000.0, date(2024, 12, 31): 1600.0,
}
HIST_2 = {"prognose_methode": "historie_2"}
HIST_3 = {"prognose_methode": "historie_3"}


def _erwartet(ref_bisher, ref_rest):
    from custom_components.tariffy import forecast
    return forecast.historie(BISHER, ref_bisher, ref_rest)["verbrauch"]


async def test_two_years_are_averaged(contract):
    _, d = await _setup(contract, {**STROM, **HIST_2}, SUMMEN_2J)
    assert d["prognose_methode_verwendet"] == "historie"
    assert d["prognose_historie"]["jahre"] == 2
    assert d["prognose_historie"]["ref_bisher"] == pytest.approx(1100.0) and d["prognose_historie"]["ref_rest"] == pytest.approx(700.0)
    assert d["verbrauch_hochgerechnet"] == pytest.approx(_erwartet(1100, 700), abs=0.1)


async def test_three_years_use_the_years_with_statistics(contract):
    # 2023 fehlt: gemittelt wird ueber 2025 und 2024
    _, d = await _setup(contract, {**STROM, **HIST_3}, SUMMEN_2J)
    assert d["prognose_historie"]["jahre"] == 2
    assert d["verbrauch_hochgerechnet"] == pytest.approx(_erwartet(1100, 700), abs=0.1)


async def test_the_average_needs_at_least_one_year(contract):
    _, d = await _setup(contract, {**STROM, **HIST_2}, {date(2024, 1, 1): 0.0})
    assert d["prognose_methode_verwendet"] == "linear" and d["prognose_historie"] is None
    assert d["verbrauch_hochgerechnet"] == pytest.approx(LINEAR, abs=0.1)


async def test_the_average_with_only_the_last_year_equals_the_single_year_method(contract):
    _, d = await _setup(contract, {**STROM, **HIST_2}, SUMMEN)
    assert d["prognose_historie"]["jahre"] == 1
    assert d["verbrauch_hochgerechnet"] == pytest.approx(HISTORIE, abs=0.1)


async def test_a_year_without_consumption_is_skipped(contract):
    flat = {**SUMMEN, date(2024, 1, 1): 5.0, date(2024, 7, 1): 5.0, date(2024, 12, 31): 5.0}
    _, d = await _setup(contract, {**STROM, **HIST_2}, flat)
    assert d["prognose_historie"]["jahre"] == 1


# Profil: Gewichte nach Tagen im Monat ergeben genau Tage/365 (2026: 181 Tage bis zum 1.7., 183 danach)
TAGE_PROFIL = "31 28 31 30 31 30 31 31 30 31 30 31"
PROFIL = {**STROM, "prognose_methode": "profil", "jahresverbrauch": 3650.0, "prognose_profil": TAGE_PROFIL}


def test_the_profile_share_of_a_whole_year_is_one():
    from custom_components.tariffy import forecast
    for profil in forecast.STANDARDPROFILE.values():
        assert forecast.profil_anteil(profil, date(2026, 1, 1), date(2027, 1, 1)) == pytest.approx(1.0)
    gleich = [1.0] * 12
    assert forecast.profil_anteil(gleich, date(2026, 1, 1), date(2026, 2, 1)) == pytest.approx(1 / 12)


@pytest.mark.parametrize(
    ("text", "ok"),
    [("", True), (None, True), (TAGE_PROFIL, True), ("1;2;3;4;5;6;7;8;9;10;11;12", True), ("1,5 " + "1 " * 11, True),
     ("1 2 3", False), ("a " * 12, False), ("-1 " + "1 " * 11, False), ("0 " * 12, False)],
)
def test_the_own_profile_is_validated(text, ok):
    from custom_components.tariffy import forecast
    _werte, fehler = forecast.parse_profil(text)
    assert fehler is (not ok)


async def test_the_profile_forecast_needs_no_statistics(contract):
    _, d = await _setup(contract, PROFIL, {})
    ref_b, ref_r = 3650 * 181 / 365, 3650 * 183 / 365
    assert d["prognose_methode_verwendet"] == "profil"
    assert d["prognose_profil"]["ref_bisher"] == pytest.approx(ref_b, abs=0.1)
    assert d["prognose_profil"]["ref_rest"] == pytest.approx(ref_r, abs=0.1)
    assert d["prognose_profil"]["profil"] == "eigen"
    assert d["verbrauch_hochgerechnet"] == pytest.approx(_erwartet(ref_b, ref_r), abs=0.1)
    assert d["prognose_linear"] == pytest.approx(LINEAR, abs=0.1)


async def test_the_profile_falls_back_to_a_standard_profile(contract):
    _, d = await _setup(contract, {**PROFIL, "prognose_profil": ""}, {})
    assert d["prognose_methode_verwendet"] == "profil" and d["prognose_profil"]["profil"] == "standard"


async def test_the_profile_needs_the_annual_usage(contract):
    for fehlt in ({"jahresverbrauch": None}, {"jahresverbrauch": 0.0}):
        _, d = await _setup(contract, {**PROFIL, **fehlt}, {})
        assert d["prognose_methode_verwendet"] == "linear" and d["prognose_profil"] is None
        assert d["verbrauch_hochgerechnet"] == pytest.approx(LINEAR, abs=0.1)


async def test_the_profile_is_not_used_with_pv_self_sufficiency(contract):
    _, d = await _setup(contract, {**PROFIL, "pv_autarkie": True}, {})
    assert d["prognose_methode_verwendet"] != "profil"


async def test_the_profile_is_not_used_for_the_dual_tariff(contract):
    _, d = await _setup(contract, {**PROFIL, "sparte": "electricity_ht_nt"}, {})
    assert d["prognose_methode_verwendet"] == "linear"


async def test_the_sensor_shows_the_profile_attribute_only_with_the_option(contract, hass):
    await _setup(contract, PROFIL, {})
    assert _prognose_sensor(hass).attributes["prognose_methode_verwendet"] == "profil"
    assert _prognose_sensor(hass).attributes["prognose_profil"]["profil"] == "eigen"


async def test_a_bad_own_profile_is_rejected_by_the_form(hass):
    from custom_components.tariffy.config_flow import _profil_fehler
    assert _profil_fehler({"prognose_profil": "1 2 3"}) == {"prognose_profil": "prognose_profil"}
    assert _profil_fehler({"prognose_profil": TAGE_PROFIL}) == {}
    assert _profil_fehler({}) == {}


# ------------------------------------------------- Stufe 5: Monatsliste und Preisaenderung innerhalb der Laufzeit
WECHSEL = {"preis_aenderung_datum": "2026-10-01", "arbeitspreis_neu": 0.40}
REST = LINEAR - BISHER  # der Rest der Laufzeit nach der linearen Hochrechnung
REST_NEU = REST * 91 / 183  # 1.10. bis 30.12.: 91 Tage von 183
GEMISCHT = 0.30 + 0.10 * REST_NEU / LINEAR


def _monate(d):
    return {m["monat"]: m for m in d["prognose_monate"]}


def test_the_rest_of_the_term_is_split_at_every_month_and_at_the_price_change():
    seg = forecast.segmente(date(2026, 7, 1), date(2026, 12, 31))
    assert [s[0] for s in seg] == [date(2026, m, 1) for m in range(7, 13)] and seg[-1][1] == date(2026, 12, 31)
    mitten = forecast.segmente(date(2026, 7, 15), date(2026, 9, 1), date(2026, 8, 10))
    assert mitten == [(date(2026, 7, 15), date(2026, 8, 1)), (date(2026, 8, 1), date(2026, 8, 10)), (date(2026, 8, 10), date(2026, 9, 1))]
    assert forecast.segmente(date(2026, 7, 1), date(2026, 9, 1), date(2026, 6, 1)) == forecast.segmente(date(2026, 7, 1), date(2026, 9, 1))
    assert forecast.segmente(date(2026, 9, 1), date(2026, 7, 1)) == []


def test_the_month_list_sums_a_split_month():
    seg = forecast.segmente(date(2026, 8, 1), date(2026, 9, 1), date(2026, 8, 11))
    liste = forecast.monatsliste(seg, [10.0, 20.0], [0.3, 0.4])
    assert liste == [{"monat": "2026-08", "verbrauch": 30.0, "kosten": 11.0}]
    assert forecast.anteile([1.0, 3.0]) == [0.25, 0.75] and forecast.anteile([0.0]) is None and forecast.anteile([]) is None


async def test_nothing_is_added_without_the_option_or_a_price_change(contract, hass):
    _, d = await _setup(contract, STROM)
    assert d["prognose_monate"] is None and d["prognose_preiswechsel"] is None
    assert not [k for k in _prognose_sensor(hass).attributes if k in ("prognose_monate", "prognose_verteilung", "prognose_preiswechsel")]


async def test_a_price_change_splits_the_forecast_and_mixes_the_price(contract):
    _, plain = await _setup(contract, STROM)
    _, d = await _setup(contract, {**STROM, **WECHSEL})
    assert d["prognose_methode_verwendet"] == "linear" and d["prognose_verteilung"] == "linear"
    assert d["verbrauch_hochgerechnet"] == plain["verbrauch_hochgerechnet"]
    assert d["prognose_preiswechsel"]["arbeitspreis_gemischt"] == pytest.approx(GEMISCHT, abs=1e-5)
    assert d["prognose_preiswechsel"]["arbeitspreis_neu"] == 0.40 and d["prognose_preiswechsel"]["datum"] == "2026-10-01"
    # the cost at contract end follows the mixed price; what was measured so far does not change
    assert d["prognose_real"] == pytest.approx(plain["prognose_real"] - LINEAR * (GEMISCHT - 0.30), abs=0.02)
    assert d["kosten_bisher"] == plain["kosten_bisher"]
    monate = _monate(d)
    assert list(monate) == [f"2026-{m:02d}" for m in range(7, 13)]
    assert sum(m["verbrauch"] for m in monate.values()) == pytest.approx(REST, abs=0.5)
    assert sum(m["kosten"] for m in monate.values()) == pytest.approx((REST - REST_NEU) * 0.30 + REST_NEU * 0.40, abs=0.1)
    assert monate["2026-09"]["kosten"] == pytest.approx(monate["2026-09"]["verbrauch"] * 0.30, abs=0.1)
    assert monate["2026-10"]["kosten"] == pytest.approx(monate["2026-10"]["verbrauch"] * 0.40, abs=0.1)


async def test_a_price_change_works_for_gas_in_kwh(contract):
    _, d = await _setup(contract, {**GAS, **WECHSEL, "arbeitspreis_neu": 0.20})
    monate = _monate(d)
    assert monate["2026-10"]["kosten"] == pytest.approx(monate["2026-10"]["verbrauch"] * 10.0 * 0.20, abs=0.6)
    assert monate["2026-08"]["kosten"] == pytest.approx(monate["2026-08"]["verbrauch"] * 10.0 * 0.10, abs=0.6)


@pytest.mark.parametrize(
    "extra",
    [
        {"preis_aenderung_datum": "2026-03-01", "arbeitspreis_neu": 0.40},  # already in the past
        {"preis_aenderung_datum": "2027-03-01", "arbeitspreis_neu": 0.40},  # after the contract end
        {"preis_aenderung_datum": "2026-10-01"},  # no price
        {"arbeitspreis_neu": 0.40},  # no date
        {**WECHSEL, "sparte": "electricity_ht_nt", "verbrauch_sensor_nt": NT, "arbeitspreis_nt": 0.2},
        {**WECHSEL, "tiered": True},
    ],
)
async def test_an_unusable_price_change_is_ignored(contract, extra):
    _, plain = await _setup(contract, STROM)
    _, d = await _setup(contract, {**STROM, **extra})
    assert d["prognose_preiswechsel"] is None
    if extra.get("sparte") != "electricity_ht_nt":
        assert d["prognose_real"] == plain["prognose_real"]


def test_the_form_wants_the_date_and_the_price_together():
    from custom_components.tariffy.config_flow import _prognose_fehler
    assert _prognose_fehler({}) == {} and _prognose_fehler(dict(WECHSEL)) == {}
    assert _prognose_fehler({"preis_aenderung_datum": "2026-10-01"}) == {"arbeitspreis_neu": "preis_wechsel"}
    assert _prognose_fehler({"arbeitspreis_neu": 0.4}) == {"preis_aenderung_datum": "preis_wechsel"}


# the meter counted last year: Jul-Oct 100 each, Nov and Dec 200 each (800 in the rest of the year)
JAHRESGANG = {
    **SUMMEN, date(2025, 8, 1): 2300.0, date(2025, 9, 1): 2400.0, date(2025, 10, 1): 2500.0,
    date(2025, 11, 1): 2600.0, date(2025, 12, 1): 2800.0,
}


async def test_the_months_follow_the_history(contract):
    _, d = await _setup(contract, {**STROM, **HIST}, JAHRESGANG)
    assert d["prognose_verteilung"] == "historie"
    rest = HISTORIE - BISHER
    monate = _monate(d)
    assert monate["2026-07"]["verbrauch"] == pytest.approx(rest * 0.125, abs=0.1)
    assert monate["2026-11"]["verbrauch"] == pytest.approx(rest * 0.25, abs=0.1)
    assert monate["2026-12"]["verbrauch"] == pytest.approx(rest * 0.25, abs=0.1)
    assert sum(m["verbrauch"] for m in monate.values()) == pytest.approx(rest, abs=0.5)
    assert monate["2026-07"]["kosten"] == pytest.approx(monate["2026-07"]["verbrauch"] * 0.30, abs=0.1)


async def test_months_without_monthly_statistics_are_spread_by_days(contract):
    _, d = await _setup(contract, {**STROM, **HIST})  # only the three window dates have statistics
    assert d["prognose_methode_verwendet"] == "historie" and d["prognose_verteilung"] == "linear"
    assert d["prognose_monate"][0]["verbrauch"] == pytest.approx((HISTORIE - BISHER) * 31 / 183, abs=0.1)


async def test_the_months_follow_the_profile(contract):
    _, d = await _setup(contract, PROFIL, {})
    assert d["prognose_verteilung"] == "profil"
    # the profile weights are the days of the months: the same as by days
    assert d["prognose_monate"][0]["verbrauch"] == pytest.approx(d["prognose_profil"]["ref_rest"] * 0 + (d["verbrauch_hochgerechnet"] - BISHER) * 31 / 183, abs=0.1)


async def test_the_sensor_shows_the_months_and_the_price_change(contract, hass):
    await _setup(contract, {**STROM, **WECHSEL})
    attrs = _prognose_sensor(hass).attributes
    assert attrs["prognose_verteilung"] == "linear" and len(attrs["prognose_monate"]) == 6
    assert attrs["prognose_preiswechsel"]["datum"] == "2026-10-01"
