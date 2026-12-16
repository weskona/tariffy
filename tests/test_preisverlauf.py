"""Preisverlauf, Stufe 1: Preise mit Datum werden festgehalten und angezeigt; keine Rechnung nutzt sie."""

from __future__ import annotations

import pytest

from custom_components.tariffy import backup
from custom_components.tariffy import coordinator as coord

from .test_coordinator import STROM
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


async def test_nothing_else_changes_with_a_price_history(frontend_env, contract, hass, hass_ws_client):  # noqa: F811
    """Stufe 1: the history is only kept and shown, every figure stays exactly as without it."""
    client = await hass_ws_client()
    entry, base = await contract.setup(STROM, **GOLDEN)
    await _call(client, "preisverlauf_save", entry_id=entry.entry_id, values={"ab": "2026-03-01", "arbeitspreis": 0.99, "grundpreis": 99})
    await _call(client, "preisverlauf_save", entry_id=entry.entry_id, values={"ab": "2027-01-01", "arbeitspreis": 0.01})
    await hass.async_block_till_done()
    now = entry.runtime_data.data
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
