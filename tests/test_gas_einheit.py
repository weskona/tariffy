"""Gas in kWh, therm oder MBtu: Brennwert und Zustandszahl rechnen den Verbrauch nicht um.

Das Formular belegt beide mit 11,0 und 0,95 vor. Wer als Einheit kWh waehlte und sie stehen liess, sah Kosten,
Prognose und Abschlag-Empfehlung mit etwa dem 10,5-fachen Verbrauch, sobald ein Zaehler-Sensor den Verbrauch lieferte."""

from __future__ import annotations

import pytest

from custom_components.tariffy.coordinator import gas_kwh_faktor

from .test_coordinator import SENSOR, TestGas
from .test_history import GOLDEN, STROM, _calc  # noqa: F401  (fixture-Importe wie in test_history)

MONATE = 192 / 30.44  # Grundpreis bis zum 12.7.2026
MONATE_ALT = 12.0  # die abgelaufene Laufzeit 2024: zwölf ganze Monate


async def _setup(setup_contract, **extra):
    data = {**TestGas.GAS, **extra}
    return await setup_contract(
        data, today="2026-07-12", latest=(1100.0, 1100.0), offset=(1000.0, 1000.0), sensor_states={SENSOR: "1100"},
    )


@pytest.mark.parametrize(
    ("einheit", "brennwert", "zustandszahl", "faktor"),
    [
        ("kWh", 11.0, 0.95, 1.0),
        ("kWh", None, None, 1.0),
        ("therm", 11.0, 0.95, 29.3071),
        ("MBtu", 11.0, 0.95, 293.071),
        ("m³", 11.2, 0.95, 11.2 * 0.95),
        ("CCF", 10.0, 1.0, 10.0),
        ("ft³", 10.0, 0.9, 9.0),
        ("m³", None, 0.95, None),
        ("m³", 11.2, None, None),
        (None, 11.2, 0.95, 11.2 * 0.95),  # ohne Einheit gilt wie bisher das Volumen
    ],
)
def test_the_factor_depends_on_the_unit(einheit, brennwert, zustandszahl, faktor):
    ergebnis = gas_kwh_faktor(einheit, brennwert, zustandszahl)
    if faktor is None:
        assert ergebnis is None
    else:
        assert ergebnis == pytest.approx(faktor)


@pytest.mark.parametrize(("brennwert", "zustandszahl"), [("11.0", "0.95"), ("1.0", "1.0"), ("11.2", "0.95")])
async def test_kwh_gas_costs_ignore_the_calorific_value(setup_contract, brennwert, zustandszahl):
    _, d = await _setup(setup_contract, gas_einheit="kWh", brennwert=brennwert, zustandszahl=zustandszahl)
    assert d["verbrauch_bisher"] == pytest.approx(100.0)
    assert d["kosten_bisher"] == pytest.approx(100 * 0.10 + 10.0 * MONATE, abs=0.02)


async def test_kwh_gas_forecast_ignores_the_calorific_value(setup_contract):
    _, mit = await _setup(setup_contract, gas_einheit="kWh", brennwert="11.0", zustandszahl="0.95")
    _, ohne = await _setup(setup_contract, gas_einheit="kWh", brennwert="1.0", zustandszahl="1.0")
    for key in ("prognose_real", "verbrauch_hochgerechnet", "kosten_bisher", "empfohlener_abschlag"):
        assert mit[key] == ohne[key], key


async def test_therm_gas_uses_its_fixed_factor(setup_contract):
    _, d = await _setup(setup_contract, gas_einheit="therm", brennwert="11.0", zustandszahl="0.95")
    assert d["kosten_bisher"] == pytest.approx(100 * 29.3071 * 0.10 + 10.0 * MONATE, abs=0.02)


async def test_volume_gas_is_unchanged(setup_contract):
    _, d = await _setup(setup_contract, gas_einheit="m³")
    assert d["kosten_bisher"] == pytest.approx(100 * 11.2 * 0.95 * 0.10 + 10.0 * MONATE, abs=0.02)


async def test_kwh_gas_in_the_history_ignores_the_calorific_value(contract, hass):
    gas = {**STROM, "sparte": "gas", "brennwert": "11.0", "zustandszahl": "0.95", "gas_einheit": "kWh"}
    entry, _ = await contract.setup(gas, **GOLDEN)
    result = await _calc(hass, entry)
    assert result["values"]["kosten"] == pytest.approx(round(3200.0 * 0.30 + 10.0 * MONATE_ALT, 2))
