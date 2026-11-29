"""Unit price from the supplier's cost statistic (e.g. Tibber's hourly totalCost)."""

from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

import pytest
from homeassistant.core import HomeAssistant

from custom_components.tariffy import backup
from custom_components.tariffy.coordinator import _get_price_from_costs, _preis_aus_kosten

SENSOR = "sensor.zaehler"
KOSTEN = "tibber:energy_totalcost_abc"
T0 = datetime(2026, 7, 1, tzinfo=UTC).timestamp()

STROM = {
    "sparte": "electricity",
    "anbieter": "Tibber",
    "arbeitspreis": 0.30,
    "grundpreis": 6.0,
    "abschlag": 100.0,
    "beginn": "2026-01-01",
    "ende": "2026-12-31",
    "verbrauch_sensor": SENSOR,
    "erinnerung_monate": "0",
    "kosten_statistik": KOSTEN,
}


def _rows(*werte):
    return [{"start": T0 + i * 3600, "change": w} for i, w in enumerate(werte)]


class TestPreisAusKosten:
    def test_total_cost_over_total_kwh(self):
        preis, abdeckung = _preis_aus_kosten(_rows(2.0, 0.5), _rows(4.0, 1.0))
        assert preis == pytest.approx(2.5 / 5.0)
        assert abdeckung == pytest.approx(1.0)

    def test_only_hours_the_supplier_already_reported(self):
        # the supplier lags behind: the third meter hour has no cost yet and is left out
        preis, abdeckung = _preis_aus_kosten(_rows(1.0, 1.0), _rows(2.0, 2.0, 50.0))
        assert preis == pytest.approx(0.5)
        assert abdeckung == pytest.approx(1.0)

    def test_coverage_counts_cost_hours_with_meter_value(self):
        _, abdeckung = _preis_aus_kosten(_rows(1.0, 1.0, 1.0, 1.0), _rows(2.0))
        assert abdeckung == pytest.approx(0.25)

    def test_hours_without_consumption_are_skipped(self):
        preis, _ = _preis_aus_kosten(_rows(1.0, 0.0), _rows(2.0, -300.0))
        assert preis == pytest.approx(0.5)

    def test_datetime_starts_are_understood(self):
        start = datetime(2026, 7, 1, tzinfo=UTC)
        preis, _ = _preis_aus_kosten([{"start": start, "change": 1.0}], [{"start": start, "change": 4.0}])
        assert preis == pytest.approx(0.25)

    @pytest.mark.parametrize(
        ("kosten", "verbrauch"),
        [
            ([], _rows(1.0)),
            (_rows(1.0), []),
            (_rows(1.0), _rows(0.0)),
            (_rows(None), _rows(1.0)),
            (_rows(0.0, 0.0), _rows(1.0, 2.0)),  # the supplier has not delivered yet: all zeros
            (_rows(-1.0), _rows(1.0)),
        ],
    )
    def test_nothing_to_divide(self, kosten, verbrauch):
        assert _preis_aus_kosten(kosten, verbrauch) is None


async def test_reads_both_statistics_and_converts_wh(hass: HomeAssistant):
    hass.states.async_set(SENSOR, "1000", {"unit_of_measurement": "Wh"})
    stats = {KOSTEN: _rows(1.5), SENSOR: _rows(3000.0)}
    calls = []

    def fake_stats(_hass, _start, _end, statistic_ids, period, units, types):
        calls.append((statistic_ids, period, types))
        return stats

    instance = MagicMock()

    async def run(job):
        return job()

    instance.async_add_executor_job = run
    with (
        patch("homeassistant.components.recorder.get_instance", return_value=instance),
        patch("homeassistant.components.recorder.statistics.statistics_during_period", fake_stats),
    ):
        result = await _get_price_from_costs(
            hass, KOSTEN, SENSOR, datetime(2026, 7, 1, tzinfo=UTC), datetime(2026, 7, 2, tzinfo=UTC)
        )
    assert result[0] == pytest.approx(0.5)
    assert calls == [({KOSTEN, SENSOR}, "hour", {"change"})]


async def test_errors_return_none(hass: HomeAssistant):
    with patch("homeassistant.components.recorder.get_instance", side_effect=KeyError("recorder")):
        assert (
            await _get_price_from_costs(
                hass, KOSTEN, SENSOR, datetime(2026, 7, 1, tzinfo=UTC), datetime(2026, 7, 2, tzinfo=UTC)
            )
            is None
        )


async def test_cost_price_beats_price_sensor(setup_contract):
    data = {**STROM, "arbeitspreis_sensor": "sensor.spot", "arbeitspreis_aufschlag": 0.02}
    _, d = await setup_contract(data, average_price=0.28, cost_price=(0.515, 0.99))
    # the supplier's cost already contains its markup
    assert d["arbeitspreis"] == pytest.approx(0.515)
    assert d["arbeitspreis_abrechnung"] == pytest.approx(0.515)
    assert d["arbeitspreis_mittelwert"] == pytest.approx(0.30)


async def test_cost_price_feeds_costs_so_far(setup_contract):
    _, d = await setup_contract(
        STROM, today="2026-07-01", latest=(1000.0, 1000.0), offset=(0.0, 0.0), cost_price=(0.25, 1.0)
    )
    monate = (datetime(2026, 7, 1) - datetime(2026, 1, 1)).days / 30.44
    assert d["kosten_bisher"] == pytest.approx(1000 * 0.25 + 6.0 * monate, abs=0.01)


async def test_works_without_price_sensor(setup_contract):
    _, d = await setup_contract(STROM, cost_price=(0.5, 1.0))
    assert d["arbeitspreis"] == pytest.approx(0.5)
    assert d["arbeitspreis_abrechnung"] == pytest.approx(0.5)


async def test_low_coverage_keeps_price_sensor(setup_contract):
    data = {**STROM, "arbeitspreis_sensor": "sensor.spot"}
    _, d = await setup_contract(data, average_price=0.28, cost_price=(0.515, 0.5))
    assert d["arbeitspreis_abrechnung"] is None
    assert d["arbeitspreis"] == pytest.approx(0.28)


async def test_no_statistic_yet_keeps_entered_price(setup_contract):
    _, d = await setup_contract(STROM, cost_price=None)
    assert d["arbeitspreis"] == pytest.approx(0.30)
    assert d["arbeitspreis_abrechnung"] is None


async def test_without_meter_ignored(setup_contract):
    data = {k: v for k, v in STROM.items() if k != "verbrauch_sensor"}
    _, d = await setup_contract(data, cost_price=(0.5, 1.0))
    assert d["arbeitspreis"] == pytest.approx(0.30)
    assert d["arbeitspreis_abrechnung"] is None


async def test_dual_tariff_ignores_it(setup_contract):
    data = {
        **STROM,
        "sparte": "electricity_ht_nt",
        "verbrauch_sensor_nt": "sensor.zaehler_nt",
        "arbeitspreis_nt": 0.20,
    }
    _, d = await setup_contract(data, cost_price=(0.5, 1.0))
    assert d["arbeitspreis"] == pytest.approx(0.30)
    assert d["arbeitspreis_abrechnung"] is None


async def test_without_field_nothing_changes(setup_contract):
    data = {k: v for k, v in STROM.items() if k != "kosten_statistik"}
    _, mit = await setup_contract(data, cost_price=(0.5, 1.0))
    assert mit["arbeitspreis"] == pytest.approx(0.30)
    assert mit["arbeitspreis_abrechnung"] is None
    assert mit["kosten_statistik"] is None


async def test_a_tariff_switch_keeps_the_statistic_or_takes_the_new_one(contract):
    base = {"next_beginn": "2026-07-01", "next_ende": "2027-06-30", "next_anbieter": "Neu", "next_abschlag": 90.0}
    entry, _ = await contract.setup(STROM, options=base)
    assert entry.data["anbieter"] == "Neu" and entry.data["kosten_statistik"] == KOSTEN


async def test_a_tariff_switch_can_set_a_new_statistic(contract):
    options = {
        "next_beginn": "2026-07-01",
        "next_ende": "2027-06-30",
        "next_anbieter": "Neu",
        "next_abschlag": 90.0,
        "next_kosten_statistik": "neu:energy_cost",
    }
    entry, _ = await contract.setup(STROM, options=options)
    assert entry.data["kosten_statistik"] == "neu:energy_cost"


def test_the_statistic_survives_a_backup():
    clean = backup.sanitize_contract(
        {"title": "Strom", "data": STROM, "options": {"next_kosten_statistik": "neu:energy_cost"}}
    )
    assert clean["data"]["kosten_statistik"] == KOSTEN
    assert clean["options"]["next_kosten_statistik"] == "neu:energy_cost"


async def test_a_statistic_of_zeros_keeps_the_contract_price(setup_contract):
    # a cost of 0 must not become a unit price of 0 (cost, forecast and instalment advice would be wrong)
    async def zeros(*_args, **_kwargs):
        return _preis_aus_kosten(_rows(0.0, 0.0, 0.0), _rows(1.0, 2.0, 3.0))

    with patch("custom_components.tariffy.coordinator._get_price_from_costs", zeros):
        _, d = await setup_contract(STROM, latest=(1000.0, 1000.0), offset=(0.0, 0.0))
    assert d["arbeitspreis_abrechnung"] is None
    assert d["arbeitspreis"] == pytest.approx(0.30)
