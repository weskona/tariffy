"""#133: Kuendigungsfrist in Tagen, eigener Titel/Text der Erinnerung und Uhrzeit."""

from __future__ import annotations

from datetime import time

import pytest
from homeassistant.core import HomeAssistant

from custom_components.tariffy.coordinator import (
    _erinnerungstext,
    _kuendigung_bis,
    _uhrzeit_wert,
)

from .test_coordinator import STROM

DATA = {**STROM, "ende": "2026-09-30", "erinnerung_monate": "1"}


def _notification(hass: HomeAssistant):
    notifications = hass.data.get("persistent_notification", {})
    return next((n for key, n in notifications.items() if key.startswith("tariffy_kuendigung_")), None)


def test_cancellation_deadline_with_days():
    from datetime import date

    end = date(2026, 12, 31)
    assert _kuendigung_bis(end, 0, 14) == date(2026, 12, 17)
    assert _kuendigung_bis(end, 1, 0) == date(2026, 11, 30)
    assert _kuendigung_bis(end, 1, 14) == date(2026, 11, 16)  # months first, then days
    assert _kuendigung_bis(end, 0, 0) is None
    assert _kuendigung_bis(None, 1, 14) is None


def test_time_and_text_helpers():
    assert _uhrzeit_wert("09:30:00") == time(9, 30)
    assert _uhrzeit_wert("07:05") == time(7, 5)
    assert _uhrzeit_wert("") is None and _uhrzeit_wert("abc") is None and _uhrzeit_wert(None) is None
    assert _erinnerungstext("[vertrag] endet am [ende]", vertrag="Mobil", ende="2026-12-31") == "Mobil endet am 2026-12-31"
    assert _erinnerungstext("{unveraendert} [x]", vertrag="A") == "{unveraendert} [x]"


async def test_days_move_the_deadline_and_the_reminder(contract):
    _, d = await contract.setup({**DATA, "kuendigungsfrist_tage": 14}, today="2026-07-01")
    assert str(d["kuendigung_bis"]) == "2026-09-16"
    assert str(d["erinnerung_datum"]) == "2026-08-16"  # 1 month before the deadline
    assert d["kuendigungsfrist_tage"] == 14 and d["kuendigungsfrist"] is None


async def test_without_days_nothing_changes(contract):
    _, d = await contract.setup({**DATA, "kuendigungsfrist": 3}, today="2026-07-01")
    assert str(d["kuendigung_bis"]) == "2026-06-30"
    assert str(d["erinnerung_datum"]) == "2026-05-30"  # 1 + 3 months before the end
    assert d["kuendigungsfrist_tage"] is None


@pytest.mark.parametrize("value", [0, "", None, "abc"])
async def test_empty_days_mean_not_set(contract, value):
    _, d = await contract.setup({**DATA, "kuendigungsfrist_tage": value}, today="2026-07-01")
    assert d["kuendigungsfrist_tage"] is None and d["kuendigung_bis"] is None


async def test_own_title_and_text_are_used(contract, hass: HomeAssistant):
    data = {
        **DATA,
        "kuendigungsfrist_tage": 14,
        "erinnerung_titel": "Vertrag endet",
        "erinnerung_text": "[vertrag] pruefen, kuendigen bis [kuendigung_bis]",
    }
    await contract.setup(data, today="2026-09-10")
    note = _notification(hass)
    assert note["title"] == "Vertrag endet"
    assert "pruefen, kuendigen bis 2026-09-16" in note["message"]


async def test_standard_text_without_own_text(contract, hass: HomeAssistant):
    await contract.setup({**DATA, "kuendigungsfrist_tage": 14}, today="2026-09-10")
    note = _notification(hass)
    assert note["title"].startswith("Kündigung: ")
    assert "14 Tag(e)" in note["message"] and "2026-09-16" in note["message"]


async def test_reminder_waits_for_the_own_time(contract, hass: HomeAssistant):
    # the test clock is 12:00 UTC (early morning in the test time zone): 23:00 is still ahead
    _, d = await contract.setup({**DATA, "erinnerung_uhrzeit": "23:00:00"}, today="2026-09-10")
    assert d["erinnerung_aktiv"] is True  # the reminder is due (the sensor shows it)
    assert d["erinnerung_uhrzeit"] == "23:00"
    assert _notification(hass) is None  # but the message waits for its time


async def test_reminder_comes_after_the_own_time(contract, hass: HomeAssistant):
    await contract.setup({**DATA, "erinnerung_uhrzeit": "00:30:00"}, today="2026-09-10")
    assert _notification(hass) is not None
