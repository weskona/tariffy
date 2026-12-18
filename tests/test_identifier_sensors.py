"""HACS review: contract identifiers (customer and meter numbers, licence plate, market location) are no entities and no
attributes any more; every Home Assistant user could read them. The panel shows them to administrators."""

from __future__ import annotations

from homeassistant.helpers import entity_registry as er

from custom_components.tariffy.const import DOMAIN

from .test_coordinator import STROM
from .test_insurance import KFZ

KEYS = ("kundennummer", "kennzeichen", "zaehlernummer", "zaehlernummer_nt")
DATA = {**STROM, "kundennummer": "K-4711", "zaehlernummer": "Z-1", "marktlokation": "DE0123", "zaehlernummer_nt": "Z-2"}


def _unique_ids(hass, entry):
    return {e.unique_id for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)}


def _everything_readable(hass, entry):
    """All states and attributes of the entities of the entry, as text."""
    registry = er.async_get(hass)
    out = []
    for e in er.async_entries_for_config_entry(registry, entry.entry_id):
        state = hass.states.get(e.entity_id)
        if state is not None:
            out.append(f"{state.state} {dict(state.attributes)}")
    return " ".join(out)


async def test_no_sensor_carries_an_identifier(hass, setup_contract):
    entry, _ = await setup_contract(DATA)
    ids = _unique_ids(hass, entry)
    assert not {f"{entry.entry_id}_{key}" for key in KEYS} & ids
    text = _everything_readable(hass, entry)
    for secret in ("K-4711", "Z-1", "DE0123", "Z-2"):
        assert secret not in text


async def test_an_insurance_has_no_plate_sensor_and_no_plate_in_any_state(hass, setup_contract):
    entry, _ = await setup_contract(dict(KFZ))
    assert f"{entry.entry_id}_kennzeichen" not in _unique_ids(hass, entry)
    assert "B-XY 1234" not in _everything_readable(hass, entry)


async def test_the_next_contract_attributes_have_no_customer_number(hass, setup_contract):
    entry, _ = await setup_contract(
        DATA, options={"next_beginn": "2027-01-01", "next_kundennummer": "K-NEU", "next_anbieter": "Neu"}
    )
    text = _everything_readable(hass, entry)
    assert "Neu" in text and "K-NEU" not in text  # the rest of the plan is still shown


async def test_sensors_of_earlier_versions_are_removed_from_the_registry(hass, setup_contract):
    entry, _ = await setup_contract(DATA)
    registry = er.async_get(hass)
    stale = {
        key: registry.async_get_or_create("sensor", DOMAIN, f"{entry.entry_id}_{key}", config_entry=entry).entity_id
        for key in KEYS
    }
    keep = registry.async_get_or_create("sensor", DOMAIN, f"{entry.entry_id}_anbieter", config_entry=entry).entity_id
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    for entity_id in stale.values():
        assert registry.async_get(entity_id) is None
    assert registry.async_get(keep) is not None  # the other sensors stay
