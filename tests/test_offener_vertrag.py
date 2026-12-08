"""Vertrag ohne Ende, aelter als ein Jahr: die Hochrechnung nimmt den Verbrauch der letzten 12 Monate (Issue 141)."""

from __future__ import annotations

from datetime import date
from unittest.mock import patch

import pytest

from .test_panel import frontend_env  # noqa: F401  (fixture)

COORDINATOR = "custom_components.tariffy.coordinator"
NETZ = "sensor.netz"
NT = "sensor.netz_nt"

# Beginn 1.10.2025, heute 8.12.2026: 433 Tage. Verbrauch bisher 5400 kWh.
OFFEN = {
    "sparte": "electricity", "anbieter": "Stadtwerke", "arbeitspreis": 0.30, "grundpreis": 10.0, "abschlag": 100.0,
    "beginn": "2025-10-01", "verbrauch_sensor": NETZ, "erinnerung_monate": "0",
}
HEUTE = "2026-12-08"
BISHER = 5400.0
ALT = BISHER / 433 * 365  # die bisherige Rechnung: Mittel seit Vertragsbeginn auf 365 Tage
# die letzten 365 Tage bis gestern (7.12.): 7.12.2025 bis 7.12.2026
JAHR = {date(2025, 12, 7): 100.0, date(2026, 12, 7): 5100.0}


def _summen(tabelle):
    async def fake(_hass, entity, tag):
        return (tabelle.get(entity, {}) if any(isinstance(k, str) for k in tabelle) else tabelle).get(tag)

    return fake


async def _setup(contract, data, tabelle=JAHR):
    with patch(f"{COORDINATOR}._get_summe_am_tag", _summen(tabelle)):
        return await contract.setup(
            data, today=HEUTE, latest=(1000.0 + BISHER, 1000.0 + BISHER), offset=(1000.0, 1000.0),
            latest_nt=(2000.0 + 600.0, 2000.0 + 600.0), offset_nt=(2000.0, 2000.0),
        )


async def test_an_open_contract_older_than_a_year_uses_the_last_12_months(contract):
    _, d = await _setup(contract, OFFEN)
    assert d["verbrauch_bisher"] == BISHER
    assert d["verbrauch_hochgerechnet"] == pytest.approx(5000.0)
    assert d["verbrauch_hochgerechnet"] != pytest.approx(ALT, abs=1)


async def test_the_forecast_costs_follow_the_projection(contract):
    _, alt = await _setup(contract, OFFEN, {})
    _, neu = await _setup(contract, OFFEN)
    assert alt["verbrauch_hochgerechnet"] == pytest.approx(ALT, abs=0.1)
    assert neu["prognose_real"] == pytest.approx(alt["prognose_real"] - (5000.0 - alt["verbrauch_hochgerechnet"]) * 0.30, abs=0.05)
    assert neu["kosten_bisher"] == alt["kosten_bisher"]


@pytest.mark.parametrize(
    "tabelle",
    [
        {},  # no statistics
        {date(2026, 12, 7): 5100.0},  # the start of the window is missing
        {date(2025, 12, 7): 100.0},  # the end is missing
        {date(2025, 12, 7): 100.0, date(2026, 12, 7): 100.0},  # nothing counted (meter replaced)
    ],
)
async def test_without_usable_statistics_nothing_changes(contract, tabelle):
    _, d = await _setup(contract, OFFEN, tabelle)
    assert d["verbrauch_hochgerechnet"] == pytest.approx(ALT, abs=0.1)


@pytest.mark.parametrize(
    "extra",
    [
        {"ende": "2027-09-30"},  # a contract with an end keeps its term
        {"beginn": "2026-01-01"},  # younger than a year
        {"pv_autarkie": True},
    ],
)
async def test_other_contracts_are_not_touched(contract, extra):
    _, plain = await _setup(contract, {**OFFEN, **extra}, {})
    _, d = await _setup(contract, {**OFFEN, **extra})
    assert d["verbrauch_hochgerechnet"] == plain["verbrauch_hochgerechnet"]
    assert d["prognose_real"] == plain["prognose_real"]


async def test_the_dual_tariff_adds_both_registers(contract):
    data = {**OFFEN, "sparte": "electricity_ht_nt", "verbrauch_sensor_nt": NT, "arbeitspreis_nt": 0.20}
    tabelle = {NETZ: JAHR, NT: {date(2025, 12, 7): 10.0, date(2026, 12, 7): 710.0}}
    _, d = await _setup(contract, data, tabelle)
    assert d["verbrauch_hochgerechnet"] == pytest.approx(5000.0 + 700.0)
    _, kein = await _setup(contract, data, {NETZ: JAHR})  # the low tariff register has no statistics
    assert kein["verbrauch_hochgerechnet"] != pytest.approx(5700.0)


async def test_the_flag_marks_a_rolling_year_only_when_it_is_used(contract):
    _, d = await _setup(contract, OFFEN)
    assert d["verbrauch_rollierend"] is True
    for tabelle, extra in (({}, {}), (JAHR, {"ende": "2027-09-30"}), (JAHR, {"beginn": "2026-01-01"})):
        _, d = await _setup(contract, {**OFFEN, **extra}, tabelle)
        assert d["verbrauch_rollierend"] is False


@pytest.mark.parametrize(("tabelle", "erwartet"), [(JAHR, True), ({}, False)])
async def test_the_panel_gets_the_flag_only_for_a_rolling_year(frontend_env, contract, hass, hass_ws_client, tabelle, erwartet):  # noqa: F811
    client = await hass_ws_client()
    await _setup(contract, OFFEN, tabelle)
    await client.send_json_auto_id({"type": "tariffy/contracts"})
    contracts = (await client.receive_json())["result"]["contracts"]
    assert contracts and all(("verbrauch_rollierend" in c) is erwartet for c in contracts)


# ---------------------------------------------------------------- the instalment advice after the first year
async def test_after_the_first_year_the_advice_fits_one_year(contract):
    _, d = await _setup(contract, OFFEN)
    jahr = 5000.0 * 0.30 + 10.0 * 12  # the last 365 days at the price, plus the base price for twelve months
    assert d["abschlag_naechste_laufzeit"] == pytest.approx(jahr / 12, abs=0.01)
    assert d["abschlag_anpassung_empfohlen"] == d["abschlag_naechste_laufzeit"]
    assert d["abschlag_kurz_vor_ende"] is False  # no end in sight: no "year is almost over" wording


async def test_without_statistics_the_advice_uses_the_linear_value(contract):
    _, d = await _setup(contract, OFFEN, {})
    assert d["abschlag_anpassung_empfohlen"] == pytest.approx((ALT * 0.30 + 10.0 * 12) / 12, abs=0.05)


async def test_no_advice_without_an_instalment(contract):
    _, d = await _setup(contract, {k: v for k, v in OFFEN.items() if k != "abschlag"})
    assert d["abschlag_anpassung_empfohlen"] is None


async def test_contracts_with_an_end_or_in_their_first_year_keep_their_advice(contract):
    _, mit_ende = await _setup(contract, {**OFFEN, "beginn": "2026-01-01", "ende": "2027-12-31"})
    _, erstes = await _setup(contract, {**OFFEN, "beginn": "2026-03-01"})  # 282 days: still in the first year
    for d in (mit_ende, erstes):  # worked out over the rest of the term, as before
        assert d["abschlag_anpassung_empfohlen"] is not None
    assert mit_ende["abschlag_anpassung_empfohlen"] != mit_ende["abschlag_naechste_laufzeit"]
