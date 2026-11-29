"""#130: consumption-weighted price of a dynamic tariff from the statistics."""

from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from custom_components.tariffy.coordinator import _get_price_stats

START = datetime(2026, 1, 1, tzinfo=timezone.utc)
END = datetime(2026, 1, 2, tzinfo=timezone.utc)


async def _run(stats):
    """Run _get_price_stats with a fake recorder returning `stats`."""
    instance = MagicMock()

    instance.async_add_executor_job = AsyncMock(side_effect=lambda func: func())
    with (
        patch("homeassistant.components.recorder.get_instance", return_value=instance),
        patch(
            "homeassistant.components.recorder.statistics.statistics_during_period",
            return_value=stats,
        ),
    ):
        return await _get_price_stats(MagicMock(), "sensor.preis", "sensor.verbrauch", START, END)


@pytest.mark.asyncio
async def test_weighted_differs_from_simple_mean():
    stats = {
        "sensor.preis": [
            {"start": 1, "mean": 0.10},
            {"start": 2, "mean": 0.30},
        ],
        "sensor.verbrauch": [
            {"start": 1, "change": 3.0},  # cheap hour: most of the consumption
            {"start": 2, "change": 1.0},
        ],
    }
    einfach, gewichtet = await _run(stats)
    assert einfach == pytest.approx(0.20)
    assert gewichtet == pytest.approx((3 * 0.10 + 1 * 0.30) / 4)


@pytest.mark.asyncio
async def test_state_replaces_missing_mean():
    stats = {"sensor.preis": [{"start": 1, "mean": None, "state": 0.2}, {"start": 2, "state": 0.4}]}
    einfach, gewichtet = await _run(stats)
    assert einfach == pytest.approx(0.3)
    assert gewichtet is None  # no consumption data -> caller keeps the simple mean


@pytest.mark.asyncio
async def test_hours_without_consumption_or_price_are_skipped():
    stats = {
        "sensor.preis": [{"start": 1, "mean": 0.10}, {"start": 2, "mean": 0.50}],
        "sensor.verbrauch": [
            {"start": 1, "change": 2.0},
            {"start": 3, "change": 9.0},  # no price for this hour
            {"start": 2, "change": 0.0},  # nothing used
        ],
    }
    _, gewichtet = await _run(stats)
    assert gewichtet == pytest.approx(0.10)


@pytest.mark.asyncio
async def test_no_price_statistics():
    assert await _run({}) == (None, None)


@pytest.mark.asyncio
async def test_recorder_error_gives_none():
    with patch("homeassistant.components.recorder.get_instance", side_effect=RuntimeError):
        result = await _get_price_stats(MagicMock(), "sensor.preis", None, START, END)
    assert result == (None, None)
