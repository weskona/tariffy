"""Preisverlauf, Stufe 1: Preise mit Datum werden festgehalten und angezeigt; keine Rechnung nutzt sie."""

from __future__ import annotations

from datetime import date
from unittest.mock import patch

import pytest

from custom_components.tariffy import backup
from custom_components.tariffy import coordinator as coord

from .test_coordinator import SENSOR, STROM
from .test_panel import GOLDEN, frontend_env  # noqa: F401  (fixture)
from .test_reconfigure import _reconfigure

GAS = {**STROM, "sparte": "gas", "abschlag": 120.0}


async def _call(client, kind, **extra):
    await client.send_json_auto_id({"type": f"tariffy/{kind}", **extra})
    return await client.receive_json()


# ---------------------------------------------------------------- the pure part
def test_the_price_history_is_sorted_one_row_per_day_and_junk_is_ignored():
    data = {"sparte": "electricity", "_preisverlauf": [
        {"ab": "2027-01-01", "arbeitspreis": 0.35, "grundpreis": 12},
        {"ab": "2026-06-01", "arbeitspreis": 0.30},
        {"ab": "2026-06-01", "arbeitspreis": 0.31},          # the later row of a day wins
        {"ab": "kaputt", "arbeitspreis": 1}, {"ab": "2026-07-01"}, {"ab": "2026-08-01", "arbeitspreis": -1},
        {"ab": "2026-09-01", "arbeitspreis_nt": 0.2},        # not a price field of this category
        "x", None,
    ]}
    assert coord.preisverlauf(data) == [
        {"ab": "2026-06-01", "arbeitspreis": 0.31},
        {"ab": "2027-01-01", "arbeitspreis": 0.35, "grundpreis": 12.0},
    ]
    assert coord.preisverlauf({"sparte": "electricity"}) == []
    assert coord.preisverlauf({"sparte": "electricity", "_preisverlauf": "x"}) == []
    assert coord.preisverlauf({"sparte": "internet", "_preisverlauf": [{"ab": "2026-06-01", "arbeitspreis": 1}]}) == []


# ---------------------------------------------------------------- saving
async def test_rows_are_saved_sorted_and_reach_the_panel(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, base = await contract.setup(STROM, **GOLDEN)
    assert base["preisverlauf"] == []
    assert (await _call(client, "preisverlauf_save", entry_id=entry.entry_id,
                        values={"ab": "2027-01-01", "arbeitspreis": 0.35, "grundpreis": "12,5".replace(",", ".")}))["success"]
    assert (await _call(client, "preisverlauf_save", entry_id=entry.entry_id,
                        values={"ab": "2026-02-01", "arbeitspreis": "0.30", "grundpreis": ""}))["success"]
    await hass.async_block_till_done()
    assert entry.runtime_data.data["preisverlauf"] == [
        {"ab": "2026-02-01", "arbeitspreis": 0.3},
        {"ab": "2027-01-01", "arbeitspreis": 0.35, "grundpreis": 12.5},
    ]


async def test_a_history_after_the_end_of_the_term_changes_no_figure(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    """Prices that start only after the end of the term change nothing: every figure stays as without them."""
    client = await hass_ws_client()
    entry, base = await contract.setup(STROM, **GOLDEN)
    await _call(client, "preisverlauf_save", entry_id=entry.entry_id, values={"ab": "2027-01-01", "arbeitspreis": 0.99, "grundpreis": 99})
    await _call(client, "preisverlauf_save", entry_id=entry.entry_id, values={"ab": "2027-06-01", "arbeitspreis": 0.01})
    await hass.async_block_till_done()
    now = entry.runtime_data.data
    assert now["preisverlauf_wirksam"] is False
    for key, value in base.items():
        if key not in ("preisverlauf", "einmalposten", "einmal_summe"):
            assert now[key] == value, key


async def test_a_row_can_be_replaced_and_deleted(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(STROM, **GOLDEN)
    for ab, preis in (("2026-02-01", 0.30), ("2027-01-01", 0.35)):
        await _call(client, "preisverlauf_save", entry_id=entry.entry_id, values={"ab": ab, "arbeitspreis": preis})
    # replacing keeps the position by date: the first row gets a later day than the second one
    assert (await _call(client, "preisverlauf_save", entry_id=entry.entry_id, index=0,
                        values={"ab": "2027-06-01", "arbeitspreis": 0.31}))["success"]
    assert [z["ab"] for z in entry.data["_preisverlauf"]] == ["2027-01-01", "2027-06-01"]
    assert (await _call(client, "preisverlauf_delete", entry_id=entry.entry_id, index=0))["success"]
    assert [z["ab"] for z in entry.data["_preisverlauf"]] == ["2027-06-01"]
    assert (await _call(client, "preisverlauf_delete", entry_id=entry.entry_id, index=0))["success"]
    assert "_preisverlauf" not in entry.data
    assert (await _call(client, "preisverlauf_delete", entry_id=entry.entry_id, index=0))["error"]["code"] == "not_found"


@pytest.mark.parametrize(
    ("values", "code"),
    [
        ({"ab": "kein-datum", "arbeitspreis": 0.3}, "invalid_dates"),
        ({"ab": "2026-02-01"}, "invalid_preis"),                          # a row without any price
        ({"ab": "2026-02-01", "arbeitspreis": 0}, "invalid_preis"),       # a unit price of zero
        ({"ab": "2026-02-01", "arbeitspreis": -0.1}, "invalid_preis"),
        ({"ab": "2026-02-01", "arbeitspreis": "abc"}, "invalid_preis"),
        ({"ab": "2026-02-01", "arbeitspreis_nt": 0.2}, "invalid_preis"),  # not a field of electricity
    ],
)
async def test_invalid_rows_are_refused(frontend_env, contract, hass, hass_ws_client, values, code):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(STROM, **GOLDEN)
    assert (await _call(client, "preisverlauf_save", entry_id=entry.entry_id, values=values))["error"]["code"] == code
    assert "_preisverlauf" not in entry.data


async def test_a_day_counts_once_and_the_list_is_limited(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(STROM, **GOLDEN)
    await _call(client, "preisverlauf_save", entry_id=entry.entry_id, values={"ab": "2026-02-01", "arbeitspreis": 0.3})
    assert (await _call(client, "preisverlauf_save", entry_id=entry.entry_id,
                        values={"ab": "2026-02-01", "arbeitspreis": 0.4}))["error"]["code"] == "duplicate_date"
    rows = [{"ab": f"2027-{m:02d}-{d:02d}", "arbeitspreis": 0.3} for m in range(1, 13) for d in (1, 2, 3, 4)]
    hass.config_entries.async_update_entry(entry, data={**entry.data, "_preisverlauf": rows[:40]})
    assert (await _call(client, "preisverlauf_save", entry_id=entry.entry_id,
                        values={"ab": "2030-01-01", "arbeitspreis": 0.3}))["error"]["code"] == "too_many"


async def test_only_energy_and_water_contracts_have_a_price_history(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(
        {"sparte": "internet", "anbieter": "Glasfaser", "abschlag": 40.0, "beginn": "2026-01-01", "ende": "2026-12-31", "erinnerung_monate": "0"},
        **GOLDEN,
    )
    assert (await _call(client, "preisverlauf_save", entry_id=entry.entry_id,
                        values={"ab": "2026-02-01", "arbeitspreis": 0.3}))["error"]["code"] == "not_available"


async def test_gas_and_water_take_their_own_price_fields(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(GAS, **GOLDEN)
    assert (await _call(client, "preisverlauf_save", entry_id=entry.entry_id,
                        values={"ab": "2026-02-01", "arbeitspreis": 0.1, "grundpreis": 9, "arbeitspreis_abwasser": 2}))["success"]
    assert entry.data["_preisverlauf"] == [{"ab": "2026-02-01", "arbeitspreis": 0.1, "grundpreis": 9.0}]  # no wastewater price for gas


# ---------------------------------------------------------------- editing, renewing, backup
async def test_editing_keeps_the_price_history(frontend_env, contract, hass):  # noqa: F811
    rows = [{"ab": "2027-01-01", "arbeitspreis": 0.35}]
    entry, _ = await contract.setup({**STROM, "_preisverlauf": rows}, **GOLDEN)
    assert (await _reconfigure(hass, entry))["_preisverlauf"] == rows


async def test_a_tariff_switch_starts_without_the_old_price_history(contract):
    options = {"next_beginn": "2026-11-01", "next_ende": "2027-10-31", "next_anbieter": "Neu", "next_abschlag": 90.0}
    entry, _ = await contract.setup({**STROM, "_preisverlauf": [{"ab": "2026-03-01", "arbeitspreis": 0.35}]}, options=options, **{**GOLDEN, "today": "2026-11-18"})
    assert entry.data["anbieter"] == "Neu"
    assert "_preisverlauf" not in entry.data


def test_the_price_history_survives_a_backup():
    rows = [{"ab": "2027-01-01", "arbeitspreis": 0.35}]
    assert backup.sanitize_contract({"title": "Strom", "data": {**STROM, "_preisverlauf": rows}})["data"]["_preisverlauf"] == rows


# ---------------------------------------------------------------- step 2: "cost so far" per price period
# the meter reads 1000 at the start (1 Jan), 1600 on 1 Apr and 2481.17 on 12 Jul (192 days; Jan-Mar are 90 days)
STAENDE = {date(2026, 1, 1): 1000.0, date(2026, 4, 1): 1600.0, date(2026, 6, 1): 2000.0, date(2026, 7, 12): 2481.17}


@pytest.fixture
def staende():
    """The statistics of the meter at the days of the price changes (the fixture's own stand-in ignores the day)."""
    async def historic(_hass, _entity_id, at_date):
        wert = STAENDE.get(at_date)
        return (wert, wert) if wert is not None else (None, None)

    with patch("custom_components.tariffy.coordinator._get_historic_value", historic):
        yield


def _seg(menge: float, preis: float, tage: int, grund: float) -> float:
    return menge * preis + grund * tage / 30.44


async def test_costs_so_far_use_the_price_that_applied_in_each_period(frontend_env, contract, hass, staende):  # noqa: F811
    rows = [{"ab": "2026-04-01", "arbeitspreis": 0.35, "grundpreis": 13.0}]
    entry, base = await contract.setup({**STROM, "_preisverlauf": rows}, **GOLDEN)
    plain = (await _plain(contract, hass))["kosten_bisher"]
    expected = round(_seg(600.0, 0.2977, 90, 11.51) + _seg(881.17, 0.35, 102, 13.0), 2)
    assert base["kosten_bisher"] == expected and base["preisverlauf_wirksam"] is True
    assert expected != plain  # the new prices do change the figure
    # the balance follows the new figure
    assert base["guthaben_bisher"] == pytest.approx(base["abschlag_bisher_gezahlt"] - expected, abs=0.01)


async def _plain(contract, hass, daten=STROM):
    """The same contract without a price history (a second entry, set up after the first one)."""
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    entry = MockConfigEntry(domain="tariffy", title=f"Plain {len(hass.config_entries.async_entries('tariffy'))}", data=daten)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry.runtime_data.data


async def test_a_history_with_the_same_prices_gives_the_figure_without_one(frontend_env, contract, hass, staende):  # noqa: F811
    rows = [{"ab": "2026-04-01", "arbeitspreis": 0.2977, "grundpreis": 11.51}, {"ab": "2026-06-01", "arbeitspreis": 0.2977}]
    entry, with_rows = await contract.setup({**STROM, "_preisverlauf": rows}, **GOLDEN)
    plain = await _plain(contract, hass)
    assert with_rows["preisverlauf_wirksam"] is True
    assert with_rows["kosten_bisher"] == pytest.approx(plain["kosten_bisher"], abs=0.01)


async def test_a_row_before_the_start_replaces_the_price_of_the_contract(frontend_env, contract, hass, staende):  # noqa: F811
    entry, base = await contract.setup({**STROM, "_preisverlauf": [{"ab": "2025-12-01", "arbeitspreis": 0.40}]}, **GOLDEN)
    assert base["kosten_bisher"] == round(_seg(1481.17, 0.40, 192, 11.51), 2)


async def test_a_missing_statistic_keeps_the_figure_without_history(frontend_env, contract, hass):  # noqa: F811
    """No stand at the day of the change (the stand-in of the fixture knows none): nothing is guessed."""
    async def nothing(_hass, _entity_id, at_date):
        return (1000.0, 1000.0) if at_date == date(2026, 1, 1) else (None, None)

    with patch("custom_components.tariffy.coordinator._get_historic_value", nothing):
        entry, base = await contract.setup({**STROM, "_preisverlauf": [{"ab": "2026-04-01", "arbeitspreis": 0.35}]}, **GOLDEN)
    assert base["preisverlauf_wirksam"] is False
    assert base["kosten_bisher"] == round(1481.17 * 0.2977 + 11.51 * 192 / 30.44, 2)


@pytest.mark.parametrize(
    "extra",
    [{"arbeitspreis_sensor": "sensor.boerse"}, {"verbrauch_start_wert": 1000.0}, {"tiered": True}, {"arbeitspreis_nacht": 0.2}],
)
async def test_contracts_with_their_own_price_logic_keep_the_figure_without_history(frontend_env, contract, hass, staende, extra):  # noqa: F811
    rows = [{"ab": "2026-04-01", "arbeitspreis": 0.35}]
    entry, base = await contract.setup({**STROM, **extra, "_preisverlauf": rows}, **GOLDEN, average_price=0.30)
    assert base["preisverlauf_wirksam"] is False
    assert base["preisverlauf_startwert"] is bool(extra.get("verbrauch_start_wert"))  # nur der Startwert loest den Hinweis aus


async def test_gas_counts_the_conversion_factor_in_every_period(frontend_env, contract, hass, staende):  # noqa: F811
    gas = {**STROM, "sparte": "gas", "gas_einheit": "kWh", "arbeitspreis": 0.10, "grundpreis": 9.0, "abschlag": 120.0,
           "_preisverlauf": [{"ab": "2026-06-01", "arbeitspreis": 0.12}]}
    entry, base = await contract.setup(gas, **GOLDEN)
    assert base["kosten_bisher"] == round(_seg(1000.0, 0.10, 151, 9.0) + _seg(481.17, 0.12, 41, 9.0), 2)


async def test_two_register_tariffs_use_both_prices_per_period(frontend_env, contract, hass):  # noqa: F811
    ht_nt = {**STROM, "sparte": "electricity_ht_nt", "arbeitspreis": 0.30, "arbeitspreis_nt": 0.20, "verbrauch_sensor_nt": "sensor.nt",
             "_preisverlauf": [{"ab": "2026-04-01", "arbeitspreis": 0.34, "arbeitspreis_nt": 0.24}]}
    stand = {SENSOR: {date(2026, 1, 1): 1000.0, date(2026, 4, 1): 1300.0}, "sensor.nt": {date(2026, 1, 1): 500.0, date(2026, 4, 1): 700.0}}

    async def historic(_hass, entity_id, at_date):
        wert = stand[entity_id].get(at_date)
        return (wert, wert) if wert is not None else (None, None)

    with patch("custom_components.tariffy.coordinator._get_historic_value", historic):
        entry, base = await contract.setup(ht_nt, latest=(1800.0, 1800.0), offset=(1000.0, 1000.0), latest_nt=(1100.0, 1100.0), offset_nt=(500.0, 500.0), today="2026-07-12", sensor_states={SENSOR: "1800", "sensor.nt": "1100"})
    ht1, nt1, ht2, nt2 = 300.0, 200.0, 500.0, 400.0
    grund = lambda tage: 11.51 * tage / 30.44  # noqa: E731
    assert base["kosten_bisher"] == round(ht1 * 0.30 + nt1 * 0.20 + grund(90) + ht2 * 0.34 + nt2 * 0.24 + grund(102), 2)


async def test_water_adds_the_wastewater_price_of_each_period(frontend_env, contract, hass, staende):  # noqa: F811
    water = {**STROM, "sparte": "water", "wasser_einheit": "m³", "arbeitspreis": 2.0, "arbeitspreis_abwasser": 3.0, "abwasser_typ": "price_per_unit",
             "grundpreis": 5.0, "abschlag": 40.0, "_preisverlauf": [{"ab": "2026-06-01", "arbeitspreis": 2.2, "arbeitspreis_abwasser": 3.4}]}
    entry, base = await contract.setup(water, **GOLDEN)
    assert base["kosten_bisher"] == round(_seg(1000.0, 5.0, 151, 5.0) + _seg(481.17, 5.6, 41, 5.0), 2)



# ---- Stufe 3: Prognose und Abschlag-Empfehlung ----

def _rest_kosten(base: dict, schnitte: list[tuple[date, float, float]], grund0: float = 11.51) -> float:
    """Costs of the whole term by hand: costs so far plus, for every piece of the rest (split at the month starts and
    at the given days), the share of the expected rest consumption at the price of the piece and the base price for the
    remaining months by days. `schnitte`: [(from day, unit price, base price)] ascending."""
    from custom_components.tariffy import forecast

    heute, ende = date(2026, 7, 12), date(2026, 12, 31)
    stuecke = forecast.segmente(heute, ende, [s[0] for s in schnitte[1:]])
    tage = sum((b - v).days for v, b in stuecke)
    rest = base["verbrauch_hochgerechnet"] - 1481.17
    rest_monate = ((ende - date(2026, 1, 1)).days - 192) / 30.44
    summe = base["kosten_bisher"]
    for von, bis in stuecke:
        preis, grund = [(p, g) for d, p, g in schnitte if d <= von][-1]
        summe += rest * (bis - von).days / tage * preis + grund * rest_monate * (bis - von).days / tage
    return round(summe, 2)


async def test_an_announced_price_enters_the_forecast_and_the_instalment_recommendation(frontend_env, contract, hass):  # noqa: F811
    rows = [{"ab": "2026-10-01", "arbeitspreis": 0.35, "grundpreis": 13.0}]
    entry, base = await contract.setup({**STROM, "_preisverlauf": rows}, **GOLDEN)
    plain = await _plain(contract, hass)
    assert base["preisverlauf_prognose"] is True and base["preisverlauf_wirksam"] is False
    assert base["kosten_bisher"] == plain["kosten_bisher"]  # the past is untouched
    gesamt = _rest_kosten(base, [(date(2026, 7, 12), 0.2977, 11.51), (date(2026, 10, 1), 0.35, 13.0)])
    assert base["prognose_real"] == pytest.approx(round(40.0 * 364 / 30.44, 2) - gesamt, abs=0.05)
    assert base["abschlag_anpassung_empfohlen"] > plain["abschlag_anpassung_empfohlen"]
    assert base["prognose_real"] < plain["prognose_real"]
    assert sum(m["kosten"] for m in base["prognose_monate"]) > sum(m["kosten"] for m in plain["prognose_monate"] or [{"kosten": 0}])


async def test_a_history_with_the_prices_of_the_contract_gives_the_forecast_without_one(frontend_env, contract, hass):  # noqa: F811
    rows = [{"ab": "2026-10-01", "arbeitspreis": 0.2977, "grundpreis": 11.51}]
    entry, base = await contract.setup({**STROM, "_preisverlauf": rows}, **GOLDEN)
    plain = await _plain(contract, hass)
    assert base["preisverlauf_prognose"] is True
    for key in ("prognose_real", "abschlag_anpassung_empfohlen", "abschlag_naechste_laufzeit"):
        assert base[key] == pytest.approx(plain[key], abs=0.02), key


@pytest.mark.parametrize("extra", [{"tiered": True}, {"arbeitspreis_nacht": 0.2}, {"verbrauch_start_wert": 1000.0}])
async def test_contracts_with_their_own_price_logic_keep_the_forecast(frontend_env, contract, hass, extra):  # noqa: F811
    entry, base = await contract.setup({**STROM, **extra, "_preisverlauf": [{"ab": "2026-10-01", "arbeitspreis": 0.35}]}, **GOLDEN, average_price=0.30)
    assert base["preisverlauf_prognose"] is False


async def test_the_old_announced_price_change_is_part_of_the_history(frontend_env, contract, hass):  # noqa: F811
    """A price change entered in the contract and a row of the history work together; with the same day the row wins."""
    wechsel = {"preis_aenderung_datum": "2026-09-01", "arbeitspreis_neu": 0.30}
    both = (await contract.setup({**STROM, **wechsel, "_preisverlauf": [{"ab": "2026-11-01", "arbeitspreis": 0.40}]}, **GOLDEN))[1]
    only_old = await _plain(contract, hass, {**STROM, **wechsel})
    assert only_old["prognose_preiswechsel"] is not None and only_old["preisverlauf_prognose"] is False
    assert both["preisverlauf_prognose"] is True
    gesamt = _rest_kosten(both, [(date(2026, 7, 12), 0.2977, 11.51), (date(2026, 9, 1), 0.30, 11.51), (date(2026, 11, 1), 0.40, 11.51)])
    assert both["prognose_real"] == pytest.approx(round(40.0 * 364 / 30.44, 2) - gesamt, abs=0.05)
    same_day = await _plain(contract, hass, {**STROM, **wechsel, "_preisverlauf": [{"ab": "2026-09-01", "arbeitspreis": 0.50}]})
    gesamt = _rest_kosten(same_day, [(date(2026, 7, 12), 0.2977, 11.51), (date(2026, 9, 1), 0.50, 11.51)])
    assert same_day["prognose_real"] == pytest.approx(round(40.0 * 364 / 30.44, 2) - gesamt, abs=0.05)


async def test_past_and_future_rows_work_together(frontend_env, contract, hass, staende):  # noqa: F811
    rows = [{"ab": "2026-04-01", "arbeitspreis": 0.35, "grundpreis": 13.0}, {"ab": "2026-10-01", "arbeitspreis": 0.40}]
    entry, base = await contract.setup({**STROM, "_preisverlauf": rows}, **GOLDEN)
    assert base["preisverlauf_wirksam"] is True and base["preisverlauf_prognose"] is True
    gesamt = _rest_kosten(base, [(date(2026, 7, 12), 0.35, 13.0), (date(2026, 10, 1), 0.40, 13.0)], 13.0)
    assert base["prognose_real"] == pytest.approx(round(40.0 * 364 / 30.44, 2) - gesamt, abs=0.05)


async def test_a_missing_statistic_for_a_past_row_keeps_the_old_forecast(frontend_env, contract, hass):  # noqa: F811
    async def nothing(_hass, _entity_id, at_date):
        return (1000.0, 1000.0) if at_date == date(2026, 1, 1) else (None, None)

    with patch("custom_components.tariffy.coordinator._get_historic_value", nothing):
        entry, base = await contract.setup({**STROM, "_preisverlauf": [{"ab": "2026-04-01", "arbeitspreis": 0.35}, {"ab": "2026-10-01", "arbeitspreis": 0.40}]}, **GOLDEN)
        plain = await _plain(contract, hass, STROM)
    assert base["preisverlauf_prognose"] is False
    assert base["prognose_real"] == plain["prognose_real"]


async def test_gas_forecast_uses_the_conversion_factor(frontend_env, contract, hass):  # noqa: F811
    gas = {**STROM, "sparte": "gas", "gas_einheit": "kWh", "arbeitspreis": 0.10, "grundpreis": 9.0, "abschlag": 120.0}
    entry, base = await contract.setup({**gas, "_preisverlauf": [{"ab": "2026-10-01", "arbeitspreis": 0.20}]}, **GOLDEN)
    plain = await _plain(contract, hass, gas)
    assert base["preisverlauf_prognose"] is True
    assert base["prognose_real"] < plain["prognose_real"] and base["abschlag_anpassung_empfohlen"] > plain["abschlag_anpassung_empfohlen"]
