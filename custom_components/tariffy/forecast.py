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

import calendar
from datetime import date, timedelta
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


def mittel(paare: list[tuple[float, float]]) -> tuple[float, float] | None:
    """Mittel von (ref_bisher, ref_rest) ueber mehrere Jahre; None ohne Jahre."""
    if not paare:
        return None
    return (sum(p[0] for p in paare) / len(paare), sum(p[1] for p in paare) / len(paare))


# Standardprofile: Anteil des Jahresverbrauchs je Monat (Januar bis Dezember) in Prozent
STANDARDPROFILE: dict[str, list[float]] = {
    "electricity": [9.5, 8.5, 8.5, 8.0, 7.5, 7.2, 7.3, 7.5, 7.8, 8.5, 9.5, 10.2],  # Haushalt
    "gas": [17.0, 15.0, 12.0, 7.0, 4.0, 2.5, 2.0, 2.0, 3.5, 8.0, 12.5, 14.5],  # Heizgas
    "water": [8.5, 7.7, 8.5, 8.2, 8.5, 8.2, 8.5, 8.5, 8.2, 8.5, 8.2, 8.5],  # ohne Garten
}


def parse_profil(text: object) -> tuple[list[float] | None, bool]:
    """Die eigenen Monatsanteile: leer (kein Profil, kein Fehler) oder genau zwoelf Zahlen >= 0 mit Summe > 0,
    getrennt durch Leerzeichen oder Semikolon. Rueckgabe (Werte | None, Fehler)."""
    if text is None or not str(text).strip():
        return None, False
    teile = str(text).replace(";", " ").split()
    try:
        werte = [float(x.replace(",", ".")) for x in teile]
    except ValueError:
        return None, True
    if len(werte) != 12 or any(w < 0 for w in werte) or sum(werte) <= 0:
        return None, True
    return werte, False


def profil_anteil(profil: list[float], von: date, bis: date) -> float:
    """Anteil eines Jahresverbrauchs, der nach dem Profil auf die Tage von `von` (einschliesslich) bis `bis`
    (ausschliesslich) faellt. Jeder Tag bekommt den Tagesanteil seines Monats; ein ganzes Jahr ergibt 1."""
    summe = sum(profil)
    if summe <= 0 or len(profil) != 12 or bis <= von:
        return 0.0
    anteil = 0.0
    tag = von
    while tag < bis:
        anteil += profil[tag.month - 1] / summe / calendar.monthrange(tag.year, tag.month)[1]
        tag += timedelta(days=1)
    return anteil


def profil_prognose(
    bisher: float | None,
    jahresverbrauch: float | None,
    profil: list[float],
    beginn: date,
    heute: date,
    ende: date,
) -> dict[str, Any] | None:
    """Prognose aus dem Jahresverbrauch und dem Monatsprofil: dieselbe gedaempfte Rechnung wie `historie`,
    mit den Referenzen aus dem Profil statt aus der Statistik. None ohne Jahresverbrauch oder bei unbrauchbaren Daten."""
    if not jahresverbrauch or jahresverbrauch <= 0 or not beginn < heute < ende:
        return None
    ref_bisher = jahresverbrauch * profil_anteil(profil, beginn, heute)
    ref_rest = jahresverbrauch * profil_anteil(profil, heute, ende)
    ergebnis = historie(bisher, ref_bisher, ref_rest)
    if ergebnis is None:
        return None
    return {**ergebnis, "ref_bisher": round(ref_bisher, 1), "ref_rest": round(ref_rest, 1)}


def segmente(heute: date, ende: date, wechsel: date | list[date] | None = None) -> list[tuple[date, date]]:
    """Der Rest der Laufzeit [heute, ende) in Stuecke, geteilt an jedem Monatsanfang und an jedem Preiswechsel."""
    if not heute < ende:
        return []
    grenzen = {heute, ende}
    tag = date(heute.year, heute.month, 1)
    while tag < ende:
        if tag > heute:
            grenzen.add(tag)
        tag = date(tag.year + (tag.month == 12), tag.month % 12 + 1, 1)
    if wechsel is None:
        wechsel_liste: list[date] = []
    elif isinstance(wechsel, date):
        wechsel_liste = [wechsel]
    else:
        wechsel_liste = list(wechsel)
    for tag_wechsel in wechsel_liste:
        if heute < tag_wechsel < ende:
            grenzen.add(tag_wechsel)
    ordnung = sorted(grenzen)
    return list(zip(ordnung, ordnung[1:]))


def anteile(gewichte: list[float]) -> list[float] | None:
    """Gewichte auf Anteile (Summe 1) normieren; None, wenn nichts zu verteilen ist."""
    summe = sum(gewichte)
    if not gewichte or summe <= 0 or any(g < 0 for g in gewichte):
        return None
    return [g / summe for g in gewichte]


def monatsliste(
    stuecke: list[tuple[date, date]],
    verbrauch: list[float],
    preise: list[float | None],
) -> list[dict[str, Any]]:
    """Je Monat der Restlaufzeit: erwarteter Verbrauch und Arbeitskosten (ohne Grundpreis)."""
    monate: dict[str, dict[str, Any]] = {}
    for (von, _bis), v, preis in zip(stuecke, verbrauch, preise):
        eintrag = monate.setdefault(f"{von.year:04d}-{von.month:02d}", {"verbrauch": 0.0, "kosten": 0.0 if preise else None})
        eintrag["verbrauch"] += v
        if preis is not None and eintrag["kosten"] is not None:
            eintrag["kosten"] += v * preis
        elif preis is None:
            eintrag["kosten"] = None
    return [
        {
            "monat": monat,
            "verbrauch": round(e["verbrauch"], 1),
            "kosten": None if e["kosten"] is None else round(e["kosten"], 2),
        }
        for monat, e in monate.items()
    ]
