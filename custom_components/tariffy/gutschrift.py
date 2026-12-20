"""Gutschrift je kWh (Strom und Strom HT/NT, Issue 215): reine Rechnung ohne Home Assistant.

Manche Tarife schreiben fuer eine gemessene Menge einen Satz in EUR/kWh gut (z. B. der SmartConnect-Bonus von
Octopus fuer gesteuert geladene Energie). Die Menge liefert ein aufsummierender Sensor, der Satz gilt ab einem
Datum (Verlauf `_gutschrift_verlauf`, Zeilen {"ab": Datum, "satz": EUR/kWh}).

Die Gutschrift ist Menge mal Satz, je Zeitraum mit dem Satz, der damals galt. Die gutgeschriebene Menge ist nie
groesser als der Verbrauch im selben Zeitraum: das fangt einen falschen oder zurueckgesetzten Sensor ab. Die
Prognose rechnet die Menge nach dem Tagesdurchschnitt seit dem ersten Satz hoch, nicht nach dem Gesamtverbrauch
(das Laden eines E-Autos schwankt stark), und kappt sie am hochgerechneten Verbrauch.
"""

from __future__ import annotations

import math
from datetime import date, timedelta
from typing import Any

from .const import CONF_GUTSCHRIFT_VERLAUF, GUTSCHRIFT_SATZ_MAX


def _datum(wert: Any) -> date | None:
    try:
        return date.fromisoformat(str(wert)[:10]) if wert else None
    except ValueError:
        return None


def zeilen(data: dict[str, Any]) -> list[tuple[date, float]]:
    """Der Verlauf der Saetze, aufsteigend nach Datum, je Tag eine Zeile (die spaetere gilt). Unbrauchbare Zeilen
    (aus einer Sicherung) werden uebergangen. Leer ohne Verlauf."""
    roh = data.get(CONF_GUTSCHRIFT_VERLAUF)
    if not isinstance(roh, list):
        return []
    je_tag: dict[date, float] = {}
    for eintrag in roh:
        if not isinstance(eintrag, dict):
            continue
        tag = _datum(eintrag.get("ab"))
        try:
            satz = float(eintrag.get("satz"))
        except (TypeError, ValueError):
            continue
        if tag is None or not math.isfinite(satz) or satz < 0 or satz > GUTSCHRIFT_SATZ_MAX:
            continue
        je_tag[tag] = satz
    return sorted(je_tag.items())


def satz_am(rows: list[tuple[date, float]], tag: date) -> float | None:
    """Der Satz, der an `tag` gilt (die letzte Zeile bis zu diesem Tag); None davor."""
    satz: float | None = None
    for ab, wert in rows:
        if ab <= tag:
            satz = wert
        else:
            break
    return satz


def start(rows: list[tuple[date, float]], beginn: date) -> date | None:
    """Der erste Tag, an dem eine Gutschrift zaehlt: der Vertragsbeginn, wenn schon ein Satz gilt, sonst der Tag
    der ersten Zeile. None ohne Zeilen."""
    if not rows:
        return None
    return max(beginn, rows[0][0])


def schnitte(rows: list[tuple[date, float]], beginn: date, bis: date) -> list[date]:
    """Die Tage, an denen ein Abschnitt mit eigenem Satz beginnt (aufsteigend), im Zeitraum [Start, bis). Leer, wenn
    kein Satz bis `bis` gilt."""
    erster = start(rows, beginn)
    if erster is None or erster >= bis:
        return []
    tage = {erster}
    for ab, _satz in rows:
        if erster < ab < bis:
            tage.add(ab)
    return sorted(tage)


def _kappen(mengen: list[float], grenze: float | None) -> tuple[list[float], bool]:
    summe = sum(mengen)
    if grenze is None or summe <= grenze + 1e-9:
        return mengen, False
    faktor = max(grenze, 0.0) / summe if summe > 0 else 0.0
    return [m * faktor for m in mengen], True


def bisher(
    rows: list[tuple[date, float]],
    beginn: date,
    heute: date,
    kumuliert: dict[date, float | None],
    gesamt: float | None,
    verbrauch_bisher: float | None,
) -> dict[str, Any] | None:
    """Menge und Gutschrift seit Vertragsbeginn bis `heute`.

    `kumuliert` ist die Menge des Sensors seit Vertragsbeginn zum Beginn jedes Abschnitts (siehe `schnitte`),
    `gesamt` die Menge bis heute. Fehlt der Wert eines Abschnitts, wird die Menge nach Tagen verteilt. None, wenn
    es keine Zeile mit einem Satz bis heute gibt oder die Menge unbekannt ist."""
    if gesamt is None:
        return None
    tage = schnitte(rows, beginn, heute + timedelta(days=1))
    if not tage:
        return None
    grenzen = [*tage, heute + timedelta(days=1)]
    abschnitte = list(zip(grenzen[:-1], grenzen[1:], strict=True))
    erster = tage[0]
    basis = 0.0 if erster <= beginn else kumuliert.get(erster)
    werte = [kumuliert.get(t) for t in tage[1:]]
    if (erster > beginn and basis is None) or any(w is None for w in werte):
        # ohne Zwischenstaende: die Menge seit dem ersten Satz nach Tagen auf die Abschnitte verteilen
        rest = max(gesamt - (basis or 0.0), 0.0)
        gesamt_tage = sum((b - v).days for v, b in abschnitte) or 1
        mengen = [rest * (b - v).days / gesamt_tage for v, b in abschnitte]
    else:
        stand = [basis or 0.0, *[float(w) for w in werte], gesamt]  # type: ignore[arg-type]
        mengen = [max(stand[i + 1] - stand[i], 0.0) for i in range(len(abschnitte))]
    mengen, gekappt = _kappen(mengen, verbrauch_bisher)
    saetze = [satz_am(rows, v) or 0.0 for v, _b in abschnitte]
    betrag = sum(m * s for m, s in zip(mengen, saetze, strict=True))
    menge = sum(mengen)
    tage_zaehler = (heute - erster).days
    return {
        "menge": round(menge, 2),
        "betrag": round(betrag, 2),
        "gekappt": gekappt,
        "start": erster,
        "tagesmenge": (menge / tage_zaehler) if tage_zaehler > 0 else None,
        "satz": satz_am(rows, heute),
    }


def prognose(
    rows: list[tuple[date, float]],
    heute: date,
    ende: date,
    ergebnis: dict[str, Any] | None,
    verbrauch_hochgerechnet: float | None,
) -> dict[str, Any] | None:
    """Menge und Gutschrift bis zum Ende der Laufzeit: das, was bisher gutgeschrieben ist, plus der Rest nach dem
    Tagesdurchschnitt seit dem ersten Satz, mit dem Satz, der an jedem Tag gilt. Die Menge der ganzen Laufzeit ist
    nie groesser als der hochgerechnete Verbrauch. None ohne Ergebnis `bisher` oder ohne Restlaufzeit."""
    if ergebnis is None:
        return None
    tagesmenge = ergebnis.get("tagesmenge")
    rest_tage = (ende - heute).days
    if tagesmenge is None or rest_tage <= 0:
        return {"menge": ergebnis["menge"], "betrag": ergebnis["betrag"]}
    grenzen = sorted({heute, ende, *[ab for ab, _s in rows if heute < ab < ende]})
    abschnitte = list(zip(grenzen[:-1], grenzen[1:], strict=True))
    mengen = [tagesmenge * (b - v).days for v, b in abschnitte]
    grenze = None if verbrauch_hochgerechnet is None else verbrauch_hochgerechnet - ergebnis["menge"]
    mengen, _gekappt = _kappen(mengen, grenze)
    saetze = [satz_am(rows, v) or 0.0 for v, _b in abschnitte]
    betrag_rest = sum(m * s for m, s in zip(mengen, saetze, strict=True))
    return {
        "menge": round(ergebnis["menge"] + sum(mengen), 2),
        "betrag": round(ergebnis["betrag"] + betrag_rest, 2),
    }
