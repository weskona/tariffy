"""Ein Folgevertrag, der am Tag einer Abbuchung beginnt: diese Abbuchung zaehlt nur in der neuen Laufzeit (nicht in beiden)."""

from __future__ import annotations

import pytest

STREAMING = {
    "sparte": "streaming", "anbieter": "Netflix", "tarif": "Perfect Plus", "abschlag": 33.49, "zahlweise": "monthly",
    "beginn": "2026-01-12", "erinnerung_monate": "0",
}
OPTIONS = {"next_beginn": "2027-01-12", "next_abschlag": 35.49, "next_zahlweise": "monthly"}


async def test_the_payment_on_the_switch_day_counts_only_in_the_new_term(contract):
    _, d = await contract.setup(STREAMING, today="2027-01-11", options=OPTIONS)
    assert d["abschlag_bisher_gezahlt"] == pytest.approx(12 * 33.49, abs=0.01)  # Jan to Dec 2026
    await contract.advance_to("2027-01-12")
    entry = contract.entry
    assert entry.data["_historie"][-1]["abschlag_gezahlt"] == pytest.approx(12 * 33.49, abs=0.01)
    d = entry.runtime_data.data
    assert d["abschlag_bisher_gezahlt"] == pytest.approx(35.49, abs=0.01)
    assert d["kosten_gesamt"] == pytest.approx(12 * 33.49 + 35.49, abs=0.01)


async def test_a_fixed_end_after_the_switch_day_is_cut_the_same_way(contract):
    _, d = await contract.setup({**STREAMING, "ende": "2027-12-31"}, today="2027-01-11", options=OPTIONS)
    assert d["abschlag_bisher_gezahlt"] == pytest.approx(12 * 33.49, abs=0.01)


async def test_a_switch_that_is_not_yet_near_changes_nothing(contract):
    _, d = await contract.setup(STREAMING, today="2026-12-08", options=OPTIONS)
    assert d["abschlag_bisher_gezahlt"] == pytest.approx(12 * 33.49, abs=0.01)  # Dec 2026 is the 12th instalment


async def test_a_debit_day_before_the_switch_day_still_counts_in_the_old_term(contract):
    _, d = await contract.setup({**STREAMING, "beginn": "2026-01-01"}, today="2027-01-11", options=OPTIONS)
    assert d["abschlag_bisher_gezahlt"] == pytest.approx(13 * 33.49, abs=0.01)  # the 1 Jan 2027 debit was before the switch


async def test_without_a_switch_nothing_changes(contract):
    _, d = await contract.setup(STREAMING, today="2027-01-11")
    assert d["abschlag_bisher_gezahlt"] == pytest.approx(13 * 33.49, abs=0.01)  # unchanged: a monthly instalment counts once its month has begun
