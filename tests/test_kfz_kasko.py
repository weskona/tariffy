"""Car insurance: no-claims classes, comprehensive cover and excess (issue #189)."""

from __future__ import annotations

from homeassistant.data_entry_flow import FlowResultType

from custom_components.tariffy import panel

from .test_insurance import KFZ, _assert_texts, _reconfigure_to, _start

KASKO_FELDER = {"sf_haftpflicht", "kasko", "sf_kasko", "sb_teilkasko", "sb_vollkasko"}


async def test_the_car_step_takes_the_new_details_and_stores_them(hass):
    result = await _start(hass, "insurance")
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"versicherungsart": "car"})
    assert result["step_id"] == "versicherung_kfz"
    _assert_texts(result)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            "sf_haftpflicht": "SF 12",
            "kasko": "full",
            "sf_kasko": "SF ½",
            "sb_teilkasko": 150,
            "sb_vollkasko": 300,
        },
    )
    assert result["step_id"] == "pauschal"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"abschlag": 45.0})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    data = result["data"]
    assert data["sf_haftpflicht"] == "SF 12" and data["sf_kasko"] == "SF ½"
    assert data["kasko"] == "full" and data["sb_teilkasko"] == 150 and data["sb_vollkasko"] == 300


async def test_every_detail_is_optional(hass):
    result = await _start(hass, "insurance")
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"versicherungsart": "car"})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"abschlag": 45.0})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert not KASKO_FELDER & set(result["data"])


async def test_other_kinds_do_not_ask_for_them(hass):
    result = await _start(hass, "insurance")
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"versicherungsart": "household"})
    assert result["step_id"] == "pauschal"
    assert not KASKO_FELDER & {str(k) for k in result["data_schema"].schema}


async def test_the_panel_payload_carries_the_details(hass, setup_contract):
    entry, _ = await setup_contract(
        {**KFZ, "sf_haftpflicht": "SF 12", "kasko": "partial", "sf_kasko": "SF 10", "sb_teilkasko": 150.0}
    )
    payload = panel.contract_payload(hass, entry)
    assert payload["sf_haftpflicht"] == "SF 12" and payload["kasko"] == "partial"
    assert payload["sf_kasko"] == "SF 10" and payload["sb_teilkasko"] == 150.0
    assert payload["sb_vollkasko"] is None


async def test_a_contract_without_the_details_is_unchanged(hass, setup_contract):
    entry, _ = await setup_contract(dict(KFZ))
    payload = panel.contract_payload(hass, entry)
    assert all(payload.get(key) is None for key in KASKO_FELDER)


async def test_changing_the_type_away_from_car_drops_the_new_details(hass, setup_contract):
    entry, _ = await setup_contract({**KFZ, "kasko": "full", "sf_haftpflicht": "SF 12", "sb_vollkasko": 300.0})
    data, steps = await _reconfigure_to(hass, entry, "house")
    assert steps == ["reconfigure_pauschal"]
    assert not KASKO_FELDER & set(data)


async def test_the_details_can_be_edited_later(hass, setup_contract):
    entry, _ = await setup_contract({**KFZ, "kasko": "partial", "sb_teilkasko": 150.0})
    data, steps = await _reconfigure_to(hass, entry, "car")
    assert steps == ["reconfigure_versicherung_kfz", "reconfigure_pauschal"]
    assert data["kasko"] == "partial" and data["sb_teilkasko"] == 150.0
