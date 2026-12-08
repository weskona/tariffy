"""Die reine Rechnung der saisonalen Prognose (Issue 155)."""

from __future__ import annotations

from datetime import date

import pytest

from custom_components.tariffy import forecast as fc


def test_the_numbers_of_the_issue():
    # Gas, 24 Tage, 246,58 m3 bisher; Vorjahr 2264 m3 gesamt, davon 246,58 / 1,256 bisher
    ref_bisher = 246.58 / 1.256
    result = fc.historie(246.58, ref_bisher, 2264 - ref_bisher)
    assert result is not None
    assert result["k"] == pytest.approx(1.256, abs=0.001)
    assert result["k_eff"] == pytest.approx(1.022, abs=0.001)
    assert result["verbrauch"] == pytest.approx(2360, abs=3)


def test_the_same_level_as_last_year_keeps_last_years_rest():
    result = fc.historie(100.0, 100.0, 900.0)
    assert result == {"verbrauch": 1000.0, "k": 1.0, "k_eff": 1.0}


def test_late_in_the_term_the_factor_counts_fully():
    # fast das ganze Jahr gesehen: w ~ 1, also k_eff ~ k
    result = fc.historie(1100.0, 1000.0, 10.0)
    assert result["k_eff"] == pytest.approx(1.099, abs=0.002)


def test_the_factor_is_limited():
    assert fc.historie(10_000.0, 100.0, 100.0)["k_eff"] == fc.K_MAX
    assert fc.historie(1.0, 1000.0, 10.0)["k_eff"] == fc.K_MIN


@pytest.mark.parametrize(
    ("bisher", "ref_bisher", "ref_rest"),
    [(None, 1.0, 1.0), (1.0, None, 1.0), (1.0, 1.0, None), (-1.0, 1.0, 1.0), (1.0, 0.0, 1.0), (1.0, -5.0, 1.0), (1.0, 1.0, -1.0)],
)
def test_unusable_input_gives_none(bisher, ref_bisher, ref_rest):
    assert fc.historie(bisher, ref_bisher, ref_rest) is None


def test_nothing_consumed_so_far_still_uses_the_reference():
    # k = 0, w = 0,1 -> k_eff = 0,9
    result = fc.historie(0.0, 50.0, 450.0)
    assert result == {"verbrauch": 405.0, "k": 0.0, "k_eff": 0.9}


def test_years_back_handles_the_29th_of_february():
    assert fc.jahre_zurueck(date(2028, 2, 29)) == date(2027, 2, 28)
    assert fc.jahre_zurueck(date(2026, 12, 5)) == date(2025, 12, 5)
    assert fc.jahre_zurueck(date(2028, 2, 29), 4) == date(2024, 2, 29)


def test_reference_windows():
    windows = fc.referenzfenster(date(2026, 11, 11), date(2026, 12, 5), date(2027, 11, 10))
    assert windows == (
        (date(2025, 11, 11), date(2025, 12, 5)),
        (date(2025, 12, 5), date(2026, 11, 10)),
    )


@pytest.mark.parametrize(
    ("beginn", "heute", "ende"),
    [
        (date(2026, 12, 5), date(2026, 12, 5), date(2027, 12, 5)),  # noch kein Tag vergangen
        (date(2026, 1, 1), date(2027, 1, 1), date(2027, 1, 1)),  # Laufzeit zu Ende
        (date(2026, 12, 5), date(2026, 11, 1), date(2027, 12, 5)),
    ],
)
def test_no_reference_window_without_a_running_term(beginn, heute, ende):
    assert fc.referenzfenster(beginn, heute, ende) is None


def test_coverage():
    assert fc.abdeckung(24, 24) == 1.0
    assert fc.abdeckung(0, 0) == 0.0
    assert fc.abdeckung(100, 50) == 1.0
    assert fc.ausreichend([1.0, 0.96])
    assert not fc.ausreichend([1.0, 0.9])
    assert not fc.ausreichend([])
