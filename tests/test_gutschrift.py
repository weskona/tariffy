"""Strom: Gutschrift je kWh aus einem Sensor, Satz ab Datum (Issue 215)."""

from __future__ import annotations

import random
from datetime import date

import pytest

from custom_components.tariffy import gutschrift as gs

from .test_coordinator import GOLDEN_KW, SENSOR, STROM
from .test_panel import frontend_env  # noqa: F401  (fixture)
from .test_reconfigure import _reconfigure

LADEN = "sensor.ladung"
BEGINN = date(2026, 1, 1)
HEUTE = date(2026, 7, 12)
GUT = {**STROM, "gutschrift_sensor": LADEN, "_gutschrift_verlauf": [{"ab": "2026-01-01", "satz": 0.12}]}
KW = {**GOLDEN_KW, "sensor_states": {SENSOR: "2481.17", LADEN: "400"}, "extra": {LADEN: ((400.0, 400.0), (0.0, 0.0))}}


# ------------------------------------------------------------------ reine Rechnung
def test_rows_are_sorted_one_per_day_and_bad_rows_are_skipped():
    daten = {"_gutschrift_verlauf": [
        {"ab": "2026-03-01", "satz": 0.1}, {"ab": "2026-01-01", "satz": 0.12}, {"ab": "2026-03-01", "satz": 0.11},
        {"ab": "kaputt", "satz": 0.1}, {"ab": "2026-04-01", "satz": -1}, {"ab": "2026-05-01", "satz": 5}, {"ab": "2026-06-01"}, "x",
        {"ab": "2026-07-01", "satz": float("nan")},
    ]}
    assert gs.zeilen(daten) == [(date(2026, 1, 1), 0.12), (date(2026, 3, 1), 0.11)]
    assert gs.zeilen({}) == [] and gs.zeilen({"_gutschrift_verlauf": "x"}) == []


def test_the_rate_applies_from_its_day():
    rows = [(date(2026, 1, 1), 0.12), (date(2026, 5, 1), 0.08)]
    assert gs.satz_am(rows, date(2025, 12, 31)) is None
    assert gs.satz_am(rows, date(2026, 4, 30)) == 0.12 and gs.satz_am(rows, date(2026, 5, 1)) == 0.08


def test_amount_is_quantity_times_rate_per_period():
    rows = [(BEGINN, 0.12), (date(2026, 5, 1), 0.08)]
    kum = {date(2026, 5, 1): 300.0}
    erg = gs.bisher(rows, BEGINN, HEUTE, kum, 500.0, 5000.0)
    assert erg["menge"] == 500.0 and erg["betrag"] == pytest.approx(300 * 0.12 + 200 * 0.08)
    assert erg["gekappt"] is False and erg["satz"] == 0.08


def test_the_quantity_is_never_more_than_the_consumption():
    erg = gs.bisher([(BEGINN, 0.12)], BEGINN, HEUTE, {}, 900.0, 600.0)
    assert erg["menge"] == 600.0 and erg["betrag"] == 72.0 and erg["gekappt"] is True


def test_without_intermediate_values_the_quantity_is_split_by_days():
    rows = [(BEGINN, 0.1), (date(2026, 4, 12), 0.2)]  # 101 and 92 days (today counts)
    erg = gs.bisher(rows, BEGINN, HEUTE, {}, 193.0, None)
    assert erg["menge"] == 193.0
    assert erg["betrag"] == pytest.approx(101 * 0.1 + 92 * 0.2, abs=0.02)


def test_no_rate_yet_or_unknown_quantity_gives_nothing():
    assert gs.bisher([(date(2026, 9, 1), 0.1)], BEGINN, HEUTE, {}, 10.0, 100.0) is None
    assert gs.bisher([(BEGINN, 0.1)], BEGINN, HEUTE, {}, None, 100.0) is None


def test_forecast_uses_the_daily_average_and_is_capped():
    erg = gs.bisher([(BEGINN, 0.1)], BEGINN, HEUTE, {}, 190.0, 5000.0)
    ende = date(2026, 12, 31)
    prog = gs.prognose([(BEGINN, 0.1)], HEUTE, ende, erg, 5000.0)
    assert prog["menge"] > 190.0 and prog["betrag"] == pytest.approx(prog["menge"] * 0.1, abs=0.02)
    gekappt = gs.prognose([(BEGINN, 0.1)], HEUTE, ende, erg, 250.0)
    assert gekappt["menge"] == 250.0
    assert gs.prognose([(BEGINN, 0.1)], ende, ende, erg, 5000.0) == {"menge": erg["menge"], "betrag": erg["betrag"]}
    assert gs.prognose([(BEGINN, 0.1)], HEUTE, ende, None, 5000.0) is None


def test_a_single_rate_from_the_start_equals_the_simple_calculation():
    rng = random.Random(215)
    for _ in range(500):
        satz = round(rng.uniform(0, 1), 4)
        gesamt = round(rng.uniform(0, 3000), 2)
        verbrauch = round(rng.uniform(1, 4000), 2)
        erg = gs.bisher([(BEGINN, satz)], BEGINN, HEUTE, {}, gesamt, verbrauch)
        menge = min(gesamt, verbrauch)
        assert erg["menge"] == pytest.approx(menge, abs=0.01)
        assert erg["betrag"] == pytest.approx(menge * satz, abs=0.011)


# ------------------------------------------------------------------ Koordinator
async def test_a_contract_without_a_sensor_calculates_exactly_as_before(contract):
    _, d = await contract.setup(STROM, **GOLDEN_KW)
    assert d["gutschrift_aktiv"] is False and d["gutschrift_bisher"] is None and d["gutschrift_prognose"] is None
    assert d["gutschrift_saetze"] == []
    assert isinstance(d["kosten_bisher"], float)


async def test_a_sensor_without_any_rate_changes_no_figure(contract):
    _, ohne = await contract.setup(STROM, **GOLDEN_KW)
    _, mit = await contract.setup({**STROM, "gutschrift_sensor": LADEN}, **KW)
    assert mit["gutschrift_aktiv"] is True and mit["gutschrift_bisher"] is None
    for key in ("kosten_bisher", "prognose_real", "guthaben_bisher", "verbrauch_bisher"):
        assert mit[key] == ohne[key], key


async def test_the_credit_lowers_costs_so_far_and_the_forecast(contract):
    _, ohne = await contract.setup(STROM, **GOLDEN_KW)
    entry, mit = await contract.setup(GUT, **KW)
    assert mit["gutschrift_menge"] == 400.0 and mit["gutschrift_bisher"] == 48.0 and mit["gutschrift_satz"] == 0.12
    assert mit["kosten_bisher"] == pytest.approx(ohne["kosten_bisher"] - 48.0, abs=0.01)
    assert mit["gutschrift_prognose"] > 48.0
    assert mit["prognose_real"] == pytest.approx(ohne["prognose_real"] + mit["gutschrift_prognose"], abs=0.02)
    assert mit["guthaben_bisher"] > ohne["guthaben_bisher"]
    assert mit["gutschrift_saetze"] == [{"ab": "2026-01-01", "satz": 0.12}]


async def test_a_sensor_value_above_the_consumption_is_capped(contract):
    kw = {**KW, "extra": {LADEN: ((9000.0, 9000.0), (0.0, 0.0))}, "sensor_states": {SENSOR: "2481.17", LADEN: "9000"}}
    _, d = await contract.setup(GUT, **kw)
    assert d["gutschrift_gekappt"] is True
    assert d["gutschrift_menge"] == pytest.approx(d["verbrauch_bisher"], abs=0.01)


async def test_sensors_exist_only_with_a_credit_sensor(contract, hass):
    from homeassistant.helpers import entity_registry as er

    entry, _ = await contract.setup(STROM, **GOLDEN_KW)
    ids = {e.unique_id for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)}
    assert not any("gutschrift" in i for i in ids)
    entry, _ = await contract.setup(GUT, **KW)
    ids = {e.unique_id for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)}
    assert any(i.endswith("gutschrift_bisher") for i in ids) and any(i.endswith("gutschrift_menge") for i in ids)
    assert not any(i.endswith("gutschrift_satz") or "identifier" in i for i in ids)


async def test_other_sparten_ignore_the_credit(contract):
    gas = {**STROM, "sparte": "gas", "gutschrift_sensor": LADEN, "_gutschrift_verlauf": GUT["_gutschrift_verlauf"]}
    _, d = await contract.setup(gas, **KW)
    assert d["gutschrift_aktiv"] is False and d["gutschrift_bisher"] is None


async def test_dual_tariff_credit_is_subtracted_too(contract):
    ht_nt = {
        **GUT, "sparte": "electricity_ht_nt", "arbeitspreis_nt": 0.2, "verbrauch_sensor_nt": "sensor.nt",
    }
    _, d = await contract.setup(
        ht_nt, **{**KW, "latest_nt": (300.0, 300.0), "offset_nt": (100.0, 100.0), "sensor_states": {**KW["sensor_states"], "sensor.nt": "300"}}
    )
    assert d["gutschrift_aktiv"] is True and d["gutschrift_bisher"] == 48.0


# ------------------------------------------------------------------ Speichern und Loeschen
async def test_save_edit_and_delete_through_the_panel(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(GUT, **KW)

    async def call(kind, **extra):
        await client.send_json_auto_id({"type": f"tariffy/{kind}", "entry_id": entry.entry_id, **extra})
        return await client.receive_json()

    assert (await call("gutschrift_save", values={"ab": "2026-05-01", "satz": 0.08}))["success"] is True
    await hass.async_block_till_done()
    assert entry.data["_gutschrift_verlauf"] == [{"ab": "2026-01-01", "satz": 0.12}, {"ab": "2026-05-01", "satz": 0.08}]
    assert entry.runtime_data.data["gutschrift_satz"] == 0.08
    assert (await call("gutschrift_save", index=1, values={"ab": "2026-06-01", "satz": 0.09}))["success"] is True
    assert entry.data["_gutschrift_verlauf"][1] == {"ab": "2026-06-01", "satz": 0.09}
    assert (await call("gutschrift_delete", index=9))["success"] is False
    assert (await call("gutschrift_delete", index=1))["success"] is True
    await hass.async_block_till_done()
    assert entry.data["_gutschrift_verlauf"] == [{"ab": "2026-01-01", "satz": 0.12}]


@pytest.mark.parametrize(
    ("values", "code"),
    [
        ({"ab": "kein-datum", "satz": 0.1}, "invalid_dates"),
        ({"satz": 0.1}, "invalid_dates"),
        ({"ab": "2026-03-01", "satz": -0.1}, "invalid_satz"),
        ({"ab": "2026-03-01", "satz": 1.5}, "invalid_satz"),
        ({"ab": "2026-03-01", "satz": "abc"}, "invalid_satz"),
        ({"ab": "2026-03-01"}, "invalid_satz"),
        ({"ab": "2026-01-01", "satz": 0.1}, "duplicate_date"),
    ],
)
async def test_bad_input_is_refused(frontend_env, contract, hass, hass_ws_client, values, code):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(GUT, **KW)
    await client.send_json_auto_id({"type": "tariffy/gutschrift_save", "entry_id": entry.entry_id, "values": values})
    reply = await client.receive_json()
    assert reply["success"] is False and reply["error"]["code"] == code
    assert entry.data["_gutschrift_verlauf"] == [{"ab": "2026-01-01", "satz": 0.12}]


async def test_only_electricity_has_a_credit_and_the_list_is_limited(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    internet, _ = await contract.setup({"sparte": "internet", "abschlag": 40.0, "beginn": "2026-01-01", "erinnerung_monate": "0"}, **GOLDEN_KW)
    await client.send_json_auto_id({"type": "tariffy/gutschrift_save", "entry_id": internet.entry_id, "values": {"ab": "2026-03-01", "satz": 0.1}})
    assert (await client.receive_json())["error"]["code"] == "not_available"
    voll = {**GUT, "_gutschrift_verlauf": [{"ab": f"2026-{m:02d}-{d:02d}", "satz": 0.1} for m in range(1, 13) for d in (1, 2, 3, 4, 5)][:50]}
    entry, _ = await contract.setup(voll, **KW)
    await client.send_json_auto_id({"type": "tariffy/gutschrift_save", "entry_id": entry.entry_id, "values": {"ab": "2026-12-20", "satz": 0.1}})
    assert (await client.receive_json())["error"]["code"] == "too_many"
    await client.send_json_auto_id({"type": "tariffy/gutschrift_save", "entry_id": "nope", "values": {"ab": "2026-12-20", "satz": 0.1}})
    assert (await client.receive_json())["error"]["code"] == "not_found"


async def test_a_normal_user_cannot_change_the_rates(frontend_env, contract, hass, hass_ws_client, hass_read_only_access_token):  # noqa: F811
    client = await hass_ws_client(access_token=hass_read_only_access_token)
    entry, _ = await contract.setup(GUT, **KW)
    await client.send_json_auto_id({"type": "tariffy/gutschrift_delete", "entry_id": entry.entry_id, "index": 0})
    assert (await client.receive_json())["error"]["code"] == "unauthorized"
    assert entry.data["_gutschrift_verlauf"] == [{"ab": "2026-01-01", "satz": 0.12}]


# ------------------------------------------------------------------ Formular
async def test_reconfigure_turns_rate_and_date_into_a_row_and_prefills_the_latest(frontend_env, contract, hass):  # noqa: F811
    entry, _ = await contract.setup(STROM, **GOLDEN_KW)
    daten = await _reconfigure(hass, entry, second={"gutschrift_satz": 0.12, "gutschrift_sensor": LADEN})
    assert daten["_gutschrift_verlauf"] == [{"ab": "2026-01-01", "satz": 0.12}]  # without a date: from the contract start
    assert "gutschrift_satz" not in daten and "gutschrift_ab" not in daten and daten["gutschrift_sensor"] == LADEN
    daten = await _reconfigure(hass, entry, second={"gutschrift_satz": 0.09, "gutschrift_ab": "2026-06-01"})
    assert daten["_gutschrift_verlauf"] == [{"ab": "2026-01-01", "satz": 0.12}, {"ab": "2026-06-01", "satz": 0.09}]
    # saving again without a change keeps the list as it is (the form shows the rate that applies today)
    daten = await _reconfigure(hass, entry)
    assert daten["_gutschrift_verlauf"] == [{"ab": "2026-01-01", "satz": 0.12}, {"ab": "2026-06-01", "satz": 0.09}]


async def test_reconfigure_keeps_the_list_when_the_rate_is_emptied(frontend_env, contract, hass):  # noqa: F811
    entry, _ = await contract.setup(GUT, **KW)
    daten = await _reconfigure(hass, entry, drop=("gutschrift_satz", "gutschrift_ab"))
    assert daten["_gutschrift_verlauf"] == [{"ab": "2026-01-01", "satz": 0.12}]


async def test_the_form_refuses_a_rate_above_one(hass):
    from custom_components.tariffy.config_flow import _gutschrift_fehler, _gutschrift_uebernehmen

    assert _gutschrift_fehler({"gutschrift_satz": 1.5}) == {"gutschrift_satz": "gutschrift_satz"}
    assert _gutschrift_fehler({"gutschrift_satz": -1}) and not _gutschrift_fehler({"gutschrift_satz": 0.12}) and not _gutschrift_fehler({})
    neu = _gutschrift_uebernehmen({}, {"beginn": "2026-02-01", "gutschrift_satz": "0,1"})
    assert neu["_gutschrift_verlauf"] == [{"ab": "2026-02-01", "satz": 0.1}]


# ------------------------------------------------------------------ Folgevertrag
async def test_a_follow_up_contract_keeps_the_sensor_and_the_current_rate(contract):
    daten = {**GUT, "_gutschrift_verlauf": [{"ab": "2026-01-01", "satz": 0.12}, {"ab": "2026-05-01", "satz": 0.08}],
             "gutschrift_start_wert": 5.0}
    entry, _ = await contract.setup(
        daten,
        options={"next_beginn": "2026-07-01", "next_ende": "2027-06-30", "next_anbieter": "Neu", "next_arbeitspreis": 0.25},
        **KW,
    )
    assert entry.data["anbieter"] == "Neu" and entry.data["gutschrift_sensor"] == LADEN
    assert entry.data["_gutschrift_verlauf"] == [{"ab": "2026-07-01", "satz": 0.08}]
    assert "gutschrift_start_wert" not in entry.data
