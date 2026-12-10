"""Geplante Aenderung des Abschlags: ein Preis, der erst ab einem Tag in der Zukunft gilt (zum Beispiel eine angekuendigte Erhoehung)."""

from __future__ import annotations

from datetime import date

import pytest

from custom_components.tariffy import coordinator as coord

from .test_panel import frontend_env  # noqa: F401  (fixture)

STREAMING = {
    "sparte": "streaming", "anbieter": "Netflix", "tarif": "Perfect Plus", "abschlag": 33.49, "zahlweise": "monthly",
    "beginn": "2026-01-12", "erinnerung_monate": "0",
}
PLAN = {"ab": "2027-01-12", "betrag": 35.49}
HEUTE = "2026-12-08"


async def _call(client, **extra):
    await client.send_json_auto_id({"type": "tariffy/abschlag_geplant_save", **extra})
    return await client.receive_json()


# ---------------------------------------------------------------- the pure part
def test_nothing_happens_before_the_day_or_without_a_plan():
    data = {"abschlag": 33.49, "beginn": "2026-01-12", "_abschlag_geplant": PLAN}
    assert coord.abschlag_geplant_anwenden(data, date(2027, 1, 11)) is None
    assert coord.abschlag_geplant_anwenden({"abschlag": 33.49}, date(2027, 6, 1)) is None


def test_on_the_day_the_amount_is_taken_over_with_a_stamp():
    data = {"abschlag": 33.49, "beginn": "2026-01-12", "_abschlag_geplant": PLAN}
    neu = coord.abschlag_geplant_anwenden(data, date(2027, 1, 12))
    assert neu["abschlag"] == 35.49 and "_abschlag_geplant" not in neu
    assert neu["_abschlag_ab_datum"] == "2027-01-12" and neu["_abschlag_vorheriger_wert"] == 33.49


def test_a_late_start_of_home_assistant_still_counts_from_the_planned_day():
    data = {"abschlag": 33.49, "beginn": "2026-01-12", "_abschlag_geplant": PLAN}
    neu = coord.abschlag_geplant_anwenden(data, date(2027, 1, 20))
    assert neu["_abschlag_ab_datum"] == "2027-01-12"


def test_with_a_history_the_change_is_one_more_row():
    verlauf = [{"ab": "2026-01-12", "betrag": 30.0}, {"ab": "2026-06-01", "betrag": 33.49}]
    data = {"abschlag": 33.49, "beginn": "2026-01-12", "_abschlag_verlauf": verlauf, "_abschlag_geplant": PLAN}
    neu = coord.abschlag_geplant_anwenden(data, date(2027, 1, 12))
    assert [e["ab"] for e in neu["_abschlag_verlauf"]] == ["2026-01-12", "2026-06-01", "2027-01-12"]
    assert neu["_abschlag_verlauf"][-1]["betrag"] == 35.49 and neu["abschlag"] == 35.49
    assert "_abschlag_geplant" not in neu


def test_an_earlier_change_by_hand_is_kept_as_history():
    data = {"abschlag": 33.49, "beginn": "2026-01-12", "_abschlag_ab_datum": "2026-06-01", "_abschlag_vorheriger_wert": 30.0,
            "_abschlag_geplant": PLAN}
    neu = coord.abschlag_geplant_anwenden(data, date(2027, 1, 12))
    assert neu["_abschlag_verlauf"] == [
        {"ab": "2026-01-12", "betrag": 30.0}, {"ab": "2026-06-01", "betrag": 33.49}, {"ab": "2027-01-12", "betrag": 35.49}]
    assert neu["abschlag"] == 35.49


def test_a_row_entered_since_stays_the_current_amount():
    verlauf = [{"ab": "2026-01-12", "betrag": 33.49}, {"ab": "2027-01-15", "betrag": 40.0}]
    data = {"abschlag": 40.0, "beginn": "2026-01-12", "_abschlag_verlauf": verlauf, "_abschlag_geplant": PLAN}
    neu = coord.abschlag_geplant_anwenden(data, date(2027, 1, 16))
    assert neu["abschlag"] == 40.0 and len(neu["_abschlag_verlauf"]) == 3


@pytest.mark.parametrize("junk", ["x", {"ab": "kaputt", "betrag": 5}, {"ab": "2027-01-12"}, {"ab": "2027-01-12", "betrag": 0}])
def test_a_broken_plan_is_dropped_without_touching_the_amount(junk):
    neu = coord.abschlag_geplant_anwenden({"abschlag": 33.49, "_abschlag_geplant": junk}, date(2026, 1, 1))
    assert neu == {"abschlag": 33.49}
    assert coord.abschlag_geplant({"_abschlag_geplant": junk}) is None


# ---------------------------------------------------------------- in a running contract
async def test_the_price_changes_by_itself_on_the_day(contract):
    _, d = await contract.setup({**STREAMING, "_abschlag_geplant": PLAN}, today=HEUTE)
    entry = contract.entry
    assert entry.data["abschlag"] == 33.49 and "_abschlag_geplant" in entry.data  # nothing changes before the day
    assert d["abschlag_geplant"] == {"ab": "2027-01-12", "betrag_je_zahlung": 35.49}
    vorher = d["abschlag_bisher_gezahlt"]
    _, ohne = await contract.setup(STREAMING, today=HEUTE)
    assert vorher == ohne["abschlag_bisher_gezahlt"]  # the plan changes no figure before its day
    assert ohne["abschlag_geplant"] is None

    await contract.setup({**STREAMING, "_abschlag_geplant": PLAN}, today=HEUTE)
    await contract.advance_to("2027-01-12")
    entry = contract.entry
    d = entry.runtime_data.data
    assert entry.data["abschlag"] == 35.49 and "_abschlag_geplant" not in entry.data
    assert d["abschlag_geplant"] is None
    # twelve payments at 33.49 (Jan to Dec 2026) plus the one of 12 Jan 2027 at the new price
    assert d["abschlag_bisher_gezahlt"] == pytest.approx(12 * 33.49 + 35.49, abs=0.01)


# ---------------------------------------------------------------- the panel call
async def test_the_call_saves_per_month_and_removes(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup({**STREAMING, "zahlweise": "quarterly", "abschlag": 90.0}, today=HEUTE)
    assert (await _call(client, entry_id=entry.entry_id, row={"ab": "2027-01-12", "betrag": 105}))["success"] is True
    assert entry.data["_abschlag_geplant"] == {"ab": "2027-01-12", "betrag": 35.0}  # stored per month
    await hass.async_block_till_done()
    assert entry.runtime_data.data["abschlag_geplant"] == {"ab": "2027-01-12", "betrag_je_zahlung": 105.0}
    assert (await _call(client, entry_id=entry.entry_id))["success"] is True  # without a row: removed
    assert "_abschlag_geplant" not in entry.data and entry.data["abschlag"] == 90.0


@pytest.mark.parametrize(
    ("row", "code"),
    [
        ({"ab": "2026-12-08", "betrag": 35}, "invalid_dates"),  # today is not in the future
        ({"ab": "2026-01-01", "betrag": 35}, "invalid_dates"),
        ({"ab": "kaputt", "betrag": 35}, "invalid_dates"),
        ({"ab": "2027-01-12", "betrag": 0}, "invalid_abschlag"),
        ({"ab": "2027-01-12", "betrag": -3}, "invalid_abschlag"),
        ({"ab": "2027-01-12", "betrag": "abc"}, "invalid_abschlag"),
        ({"ab": "2027-01-12"}, "invalid_abschlag"),
    ],
)
async def test_bad_rows_are_refused_and_nothing_changes(frontend_env, contract, hass, hass_ws_client, row, code):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup(STREAMING, today=HEUTE)
    reply = await _call(client, entry_id=entry.entry_id, row=row)
    assert reply["success"] is False and reply["error"]["code"] == code
    assert "_abschlag_geplant" not in entry.data and entry.data["abschlag"] == 33.49


async def test_a_day_after_the_end_of_the_contract_is_refused(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    entry, _ = await contract.setup({**STREAMING, "ende": "2027-01-11"}, today=HEUTE)
    reply = await _call(client, entry_id=entry.entry_id, row=PLAN)
    assert reply["success"] is False and reply["error"]["code"] == "invalid_dates"


async def test_a_contract_without_a_plan_gets_no_new_field_in_the_panel(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    client = await hass_ws_client()
    await contract.setup(STREAMING, today=HEUTE)
    await client.send_json_auto_id({"type": "tariffy/contracts"})
    reply = await client.receive_json()
    assert reply["success"] is True
    assert reply["result"]["contracts"]
    assert all("abschlag_geplant" not in c for c in reply["result"]["contracts"])
