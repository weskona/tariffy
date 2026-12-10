"""#147: contracts with the same group name are added up in the costs tab of the panel."""

from __future__ import annotations

from custom_components.tariffy.backup import sanitize_contract
from custom_components.tariffy.config_flow import _common_schema
from custom_components.tariffy.panel import CONTRACT_FIELDS

from . import test_coordinator
from .test_coordinator import STROM


def test_the_group_is_a_field_of_the_contract_form_and_of_the_panel_data(hass):
    schema = _common_schema(hass, {}, mit_name=True)
    assert "gruppe" in {str(key) for key in schema.schema}
    assert "gruppe" in CONTRACT_FIELDS


async def test_the_group_name_is_cleaned_and_empty_means_none(contract):
    _, d = await contract.setup({**STROM, "gruppe": "  Stadt Musterstadt  "}, today="2026-07-12")
    assert d["gruppe"] == "Stadt Musterstadt"
    _, d = await contract.setup({**STROM, "gruppe": "   "}, today="2026-07-12")
    assert d["gruppe"] is None


async def test_without_a_group_nothing_changes(contract):
    _, d = await contract.setup(STROM, today="2026-07-12")
    assert d["gruppe"] is None


async def test_a_very_long_name_is_cut(contract):
    _, d = await contract.setup({**STROM, "gruppe": "x" * 200}, today="2026-07-12")
    assert len(d["gruppe"]) == 60


async def test_the_group_stays_at_a_switch_to_the_next_contract(contract):
    await contract.setup(
        {**STROM, "gruppe": "Stadt"},
        today="2026-07-12",
        options={**test_coordinator.TestTariffSwitch.OPTIONS, "next_beginn": "2026-07-01"},
    )
    assert contract.entry.data["gruppe"] == "Stadt"
    assert contract.entry.data["anbieter"] == "Neuer Anbieter"


def test_the_group_is_kept_in_a_backup():
    raw = {"title": "Wasser", "data": {"sparte": "water", "gruppe": "Stadt"}, "options": {}}
    assert sanitize_contract(raw)["data"]["gruppe"] == "Stadt"
