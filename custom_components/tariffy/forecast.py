"""Saisonale Prognose aus der eigenen Zaehler-Historie (Issue 155).

Reine Rechnung ohne Home Assistant, noch ohne Anbindung an den Coordinator: die lineare Hochrechnung
(`verbrauch_bisher / vergangene_tage * vertrag_gesamttage`) bleibt der Standard. Die Funktionen hier
rechnen den Rest der Laufzeit aus demselben Zeitraum des Vorjahres:

    ref_bisher = Verbrauch von (beginn - 1 Jahr) bis (heute - 1 Jahr)
    ref_rest   = Verbrauch von (heute - 1 Jahr) bis (ende - 1 Jahr)

    k     = verbrauch_bisher / ref_bisher                  # Niveau gegen das Vorjahr
    w     = ref_bisher / (ref_bisher + ref_rest)           # gesehener Anteil des Jahres, nach Verbrauch
    k_eff = begrenzt(1 + (k - 1) * w)                      # gedaempft: am Anfang zaehlt das Vorjahr mehr

    verbrauch_hochgerechnet = verbrauch_bisher + ref_rest * k_eff

Fehlen die Daten, liefern die Funktionen None; der Aufrufer bleibt dann bei der linearen Hochrechnung.
"""

from __future__ import annotations

from datetime import date
from typing import Any

# Anteil der Tage des Referenzfensters, die einen Statistikwert haben muessen
MIN_ABDECKUNG = 0.95
# Grenzen des gedaempften Faktors
K_MIN = 0.5
K_MAX = 2.0


def jahre_zurueck(tag: date, jahre: int = 1) -> date:
    """Derselbe Tag `jahre` Jahre frueher; der 29. Februar wird zum 28. Februar."""
    try:
        return tag.replace(year=tag.year - jahre)
    except ValueError:
        return tag.replace(year=tag.year - jahre, day=28)


def referenzfenster(
    beginn: date, heute: date, ende: date, jahre: int = 1
) -> tuple[tuple[date, date], tuple[date, date]] | None:
    """Die zwei Fenster der Vorjahre: (bisher, Rest), je als (von, bis). None bei unbrauchbaren Daten."""
    if not beginn < heute < ende:
        return None
    a, b, c = (jahre_zurueck(t, jahre) for t in (beginn, heute, ende))
    return (a, b), (b, c)


def abdeckung(tage_mit_werten: int, tage_gesamt: int) -> float:
    """Anteil 0..1 der Tage eines Fensters, fuer die die Statistik einen Wert hat."""
    if tage_gesamt <= 0:
        return 0.0
    return min(1.0, max(0.0, tage_mit_werten / tage_gesamt))


def ausreichend(abdeckungen: list[float]) -> bool:
    """Alle Fenster muessen die Mindestabdeckung erreichen."""
    return bool(abdeckungen) and all(a >= MIN_ABDECKUNG for a in abdeckungen)


def historie(bisher: float | None, ref_bisher: float | None, ref_rest: float | None) -> dict[str, Any] | None:
    """Hochrechnung aus der Historie: {"verbrauch", "k", "k_eff"} oder None, wenn sie sich nicht rechnen laesst
    (fehlende oder nicht positive Werte)."""
    if bisher is None or ref_bisher is None or ref_rest is None:
        return None
    if bisher < 0 or ref_bisher <= 0 or ref_rest < 0:
        return None
    k = bisher / ref_bisher
    w = ref_bisher / (ref_bisher + ref_rest)
    k_eff = min(K_MAX, max(K_MIN, 1.0 + (k - 1.0) * w))
    return {
        "verbrauch": round(bisher + ref_rest * k_eff, 1),
        "k": round(k, 3),
        "k_eff": round(k_eff, 3),
    }
