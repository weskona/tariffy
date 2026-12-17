"""Next contract of a car insurance: the car details (no-claims classes, cover, excess) can change with the switch."""

from __future__ import annotations

import pytest
from homeassistant.data_entry_flow import FlowResultType

from custom_components.tariffy.backup import ALLOWED_OPTIONS
from custom_components.tariffy.const import BASIS_FELDER, KFZ_FELDER

from .test_insurance import KFZ

NEXT_KFZ = {
    "next_kennzeichen", "next_km_pro_jahr", "next_sf_haftpflicht", "next_kasko", "next_sf_kasko",
    "next_sb_teilkasko", "next_sb_vollkasko",
}
CAR = {
    **KFZ,
    "beginn": "2026-01-01",
    "ende": "2026-12-31",
    "sf_haftpflicht": "SF 12",
    "kasko": "full",
    "sf_kasko": "SF 10",
    "sb_teilkasko": 150,
    "sb_vollkasko": 300,
}


def _keys(result):
    return {str(k) for k in result["data_schema"].schema}


async def test_the_form_of_a_car_insurance_asks_for_the_car_details(hass, setup_contract):
    entry, _ = await setup_contract(CAR)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert NEXT_KFZ <= _keys(result)


@pytest.mark.parametrize("art", ["household", "house", "liability"])
async def test_other_kinds_of_insurance_do_not_ask(hass, setup_contract, art):
    entry, _ = await setup_contract({**CAR, "versicherungsart": art})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert not NEXT_KFZ & _keys(result)


async def test_other_categories_do_not_ask(hass, setup_contract):
    entry, _ = await setup_contract({"sparte": "internet", "anbieter": "A", "abschlag": 30.0, "beginn": "2026-01-01", "erinnerung_monate": "0"})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert not NEXT_KFZ & _keys(result)


async def test_the_form_starts_with_what_is_already_planned(hass, setup_contract):
    entry, _ = await setup_contract(CAR, options={"next_beginn": "2027-01-01", "next_sf_haftpflicht": "SF 13"})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    suggested = {str(k): k.description["suggested_value"] for k in result["data_schema"].schema if k.description}
    assert suggested["next_sf_haftpflicht"] == "SF 13"


async def test_the_details_are_stored_in_the_plan(hass, setup_contract):
    entry, _ = await setup_contract(CAR)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {"next_beginn": "2027-01-01", "next_sf_haftpflicht": "SF 13", "next_kasko": "partial", "next_sb_teilkasko": 300},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == {
        "next_beginn": "2027-01-01", "next_sf_haftpflicht": "SF 13", "next_kasko": "partial", "next_sb_teilkasko": 300,
    }


async def test_the_switch_takes_the_new_details_and_keeps_the_others(contract):
    options = {
        "next_beginn": "2027-01-01", "next_ende": "2027-12-31", "next_abschlag": 48.0,
        "next_sf_haftpflicht": "SF 13", "next_kasko": "partial", "next_sb_teilkasko": 500,
    }
    entry, _ = await contract.setup(CAR, today="2027-01-02", options=options)
    data = entry.data
    assert data["sf_haftpflicht"] == "SF 13" and data["kasko"] == "partial" and data["sb_teilkasko"] == 500
    assert data["sf_kasko"] == "SF 10" and data["sb_vollkasko"] == 300  # not entered: the current value stays
    assert data["kennzeichen"] == "B-XY 1234" and data["km_pro_jahr"] == 10000.0
    assert data["abschlag"] == 48.0 and entry.options == {}


async def test_a_switch_without_the_details_keeps_all_of_them(contract):
    """Until now the classes were lost with the switch; they stay now."""
    entry, _ = await contract.setup(CAR, today="2027-01-02", options={"next_beginn": "2027-01-01", "next_ende": "2027-12-31"})
    for key in KFZ_FELDER:
        assert entry.data[key] == CAR[key]


async def test_a_new_plate_and_kilometres_can_be_planned(contract):
    options = {"next_beginn": "2027-01-01", "next_ende": "2027-12-31", "next_kennzeichen": "HH-AB 9", "next_km_pro_jahr": 15000}
    entry, _ = await contract.setup(CAR, today="2027-01-02", options=options)
    assert entry.data["kennzeichen"] == "HH-AB 9" and entry.data["km_pro_jahr"] == 15000


def test_the_new_fields_are_part_of_the_switch_and_the_backup():
    assert set(KFZ_FELDER) <= set(BASIS_FELDER)
    assert NEXT_KFZ <= set(ALLOWED_OPTIONS)
