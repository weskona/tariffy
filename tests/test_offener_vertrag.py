"""Vertrag ohne Ende, aelter als ein Jahr: die Hochrechnung nimmt den Verbrauch der letzten 12 Monate (Issue 141)."""

from __future__ import annotations

from datetime import date
from unittest.mock import patch

import pytest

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
