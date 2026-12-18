"""Einspeisung (Issue 200): Verguetung der ins Netz eingespeisten Energie.

Reine Rechnung ohne Home Assistant. Der Netzbetreiber zahlt fuer jede eingespeiste kWh einen festen Satz, oft
ueber 20 Jahre festgeschrieben, und stellt den Messstellenbetrieb je Tag in Rechnung. Abgerechnet wird je
Abrechnungsjahr (Kalenderjahr oder Vertragsjahr); der Vertrag selbst laeuft ueber die ganze Festschreibung.

    Verguetung = eingespeiste kWh * Satz
    Saldo      = Verguetung - Messstellenbetrieb - ausgezahlte Abschlaege (+ Uebertrag)

Vorzeichen: + heisst, dass man noch Geld bekommt, - dass man zahlen muss.

Mit einer Anlagengroesse und einem zweiten Satz gibt es zwei Stufen: der Anteil der Anlage bis zur Grenze
(meist 10 kWp) bekommt Satz 1, der Rest Satz 2. Die eingespeiste Menge wird nach Anlagengroesse aufgeteilt, also
ist der Satz der gewichtete Mittelwert.
"""

from __future__ import annotations

import math
from datetime import date, timedelta
from typing import Any

from .const import (
    ABRECHNUNG_VERTRAGSJAHR,
    CONF_ANLAGE_KWP,
    CONF_JAHRESABLESUNGEN,
    CONF_MESSSTELLE_TAG,
    CONF_STUFE_GRENZE_KWP,
    CONF_VERGUETUNG,
    CONF_VERGUETUNG_2,
    STUFE_GRENZE_STANDARD,
    VERGUETUNG_MAX,
)

# Unter so vielen Tagen im Abrechnungsjahr ist eine lineare Hochrechnung keine Aussage (Sonne ist saisonal)
MIN_TAGE = 14

QUELLE_SENSOR = "sensor"
QUELLE_LETZTER = "letzter"
QUELLE_FEST = "fest"

METHODE_VORJAHR = "vorjahr"
METHODE_LINEAR = "linear"


def zahl(wert: Any) -> float | None:
    """Eine endliche Zahl oder None (leer, Text wie unavailable/unknown, NaN, unendlich)."""
    if wert is None or isinstance(wert, bool):
        return None
    try:
        z = float(str(wert).replace(",", ".")) if isinstance(wert, str) else float(wert)
    except (TypeError, ValueError):
        return None
    return z if math.isfinite(z) else None


def satz_pruefen(wert: Any) -> float | None:
    """Ein brauchbarer Verguetungssatz je kWh: eine endliche Zahl von 0 bis VERGUETUNG_MAX, sonst None.
    Negative Saetze und alles ueber der Obergrenze (Cent und Euro verwechselt) werden verworfen."""
    z = zahl(wert)
    if z is None or z < 0 or z > VERGUETUNG_MAX:
        return None
    return z


def satz_gewichtet(data: dict[str, Any]) -> float | None:
    """Der feste Satz aus dem Formular. Mit Anlagengroesse und Satz 2 der gewichtete Satz der zwei Stufen,
    sonst Satz 1. Ein ungueltiger Satz 1 gibt None, nie 0."""
    s1 = satz_pruefen(data.get(CONF_VERGUETUNG))
    if s1 is None:
        return None
    anlage = zahl(data.get(CONF_ANLAGE_KWP))
    s2 = satz_pruefen(data.get(CONF_VERGUETUNG_2))
    if anlage is None or anlage <= 0 or s2 is None:
        return s1
    grenze = zahl(data.get(CONF_STUFE_GRENZE_KWP))
    if grenze is None or grenze <= 0:
        grenze = STUFE_GRENZE_STANDARD
    unten = min(anlage, grenze)
    oben = max(anlage - grenze, 0.0)
    return round((unten * s1 + oben * s2) / anlage, 6)


def satz_bestimmen(
    sensor_wert: Any, letzter_gueltig: float | None, fest: float | None
) -> tuple[float | None, str | None]:
    """Der Satz, mit dem gerechnet wird, und woher er kommt.

    Ein gueltiger Wert des Satz-Sensors gilt. Sonst der letzte gueltige Wert des Sensors, sonst der feste Satz
    aus dem Formular, sonst unbekannt (None, nie 0)."""
    live = satz_pruefen(sensor_wert)
    if live is not None:
        return live, QUELLE_SENSOR
    if letzter_gueltig is not None:
        return letzter_gueltig, QUELLE_LETZTER
    if fest is not None:
        return fest, QUELLE_FEST
    return None, None


def _plus_jahre(tag: date, jahre: int) -> date:
    try:
        return tag.replace(year=tag.year + jahre)
    except ValueError:  # 29. Februar
        return tag.replace(year=tag.year + jahre, day=28)


def perioden(beginn: date | None, ende: date | None, heute: date, modus: str | None) -> list[tuple[date, date]]:
    """Alle Abrechnungsjahre vom Vertragsbeginn bis heute (bei Vertragsende bis dorthin), als (von, bis) einschliesslich.

    Kalenderjahr: 01.01. bis 31.12., das erste ab Beginn, das letzte bis zum Vertragsende. Vertragsjahr: ab dem
    Jahrestag des Beginns. Ohne Beginn gibt es keine Jahre."""
    if beginn is None:
        return []
    schluss = min(ende, heute) if ende is not None and ende >= beginn else heute
    if schluss < beginn:
        schluss = beginn
    jahre: list[tuple[date, date]] = []
    start = beginn
    if modus == ABRECHNUNG_VERTRAGSJAHR:
        k = 0
        while start <= schluss:
            naechster = _plus_jahre(beginn, k + 1)
            bis = naechster - timedelta(days=1)
            jahre.append((start, min(bis, ende) if ende is not None and ende >= start else bis))
            k += 1
            start = naechster
            if ende is not None and start > ende:
                break
    else:
        while start <= schluss:
            bis = date(start.year, 12, 31)
            jahre.append((start, min(bis, ende) if ende is not None and ende >= start else bis))
            start = date(start.year + 1, 1, 1)
            if ende is not None and start > ende:
                break
    return jahre


def aktuelle_periode(
    beginn: date | None, ende: date | None, heute: date, modus: str | None
) -> tuple[date, date] | None:
    """Das Abrechnungsjahr, in dem `heute` liegt; nach dem Vertragsende das letzte, vor dem Beginn das erste."""
    if beginn is None:
        return None
    alle = perioden(beginn, ende, max(heute, beginn), modus)
    for von, bis in alle:
        if von <= heute <= bis:
            return von, bis
    return alle[-1] if alle else None


def abzuschliessen(
    beginn: date | None, ende: date | None, heute: date, modus: str | None
) -> list[tuple[date, date]]:
    """Die Abrechnungsjahre, die zu Ende sind und automatisch in die Historie gehoeren: alle vor dem laufenden.
    Das letzte Jahr des Vertrags gehoert nicht dazu; es kommt mit dem Archivieren des Vertrags in die Historie."""
    aktuell = aktuelle_periode(beginn, ende, heute, modus)
    if aktuell is None:
        return []
    return [(von, bis) for von, bis in perioden(beginn, ende, heute, modus) if bis < aktuell[0]]


def tage(von: date, bis: date) -> int:
    """Tage von `von` bis einschliesslich `bis`."""
    return max(0, (bis - von).days + 1)


def monate(von: date, bis: date) -> float:
    """Monate von `von` bis einschliesslich `bis`: ganze Kalendermonate, ein Rest zaehlt nach Tagen (durch 30,44).
    Ein Kalenderjahr sind 12 Monate."""
    ende_ex = bis + timedelta(days=1)
    ganz = max(0, (ende_ex.year - von.year) * 12 + ende_ex.month - von.month)

    def plus(monat_n: int) -> date:
        m = von.month - 1 + monat_n
        jahr, mon = von.year + m // 12, m % 12 + 1
        letzter = (date(jahr + (mon == 12), mon % 12 + 1, 1) - timedelta(days=1)).day
        return date(jahr, mon, min(von.day, letzter))

    while ganz > 0 and plus(ganz) > ende_ex:
        ganz -= 1
    rest = max(0, (ende_ex - plus(ganz)).days)
    return round(ganz + rest / 30.44, 2)


def plausibel(eingespeist: float | None, data: dict[str, Any], tage_n: int) -> bool:
    """Mehr als Anlagengroesse mal 24 Stunden mal Tage kann keine Anlage einspeisen. Ohne Anlagengroesse
    gibt es keine Grenze."""
    if eingespeist is None:
        return True
    if eingespeist < 0:
        return False
    anlage = zahl(data.get(CONF_ANLAGE_KWP))
    if anlage is None or anlage <= 0 or tage_n <= 0:
        return True
    return eingespeist <= anlage * 24.0 * tage_n


def hochrechnen(
    bisher: float | None, vergangen: int, gesamt: int, vorjahr_anteil: float | None = None
) -> tuple[float | None, str | None]:
    """Die Einspeisung des ganzen Abrechnungsjahres und womit sie geschaetzt wurde.

    Mit dem Verlauf des Vorjahres (Anteil der Jahresmenge, der bis zum selben Tag eingespeist war) wird die
    Saison beruecksichtigt; sonst linear, aber erst nach MIN_TAGE Tagen. Ein fertiges Jahr ist seine Summe."""
    if bisher is None:
        return None, None
    if vergangen >= gesamt:
        return round(bisher, 2), None
    if vorjahr_anteil is not None and 0 < vorjahr_anteil <= 1:
        return round(bisher / vorjahr_anteil, 2), METHODE_VORJAHR
    if vergangen >= MIN_TAGE and gesamt > 0:
        return round(bisher / vergangen * gesamt, 2), METHODE_LINEAR
    return None, None


def abrechnung(
    eingespeist: float | None,
    satz: float | None,
    messstelle_tag: float | None,
    tage_n: int,
    ausgezahlt: float | None,
    uebertrag: float = 0.0,
) -> dict[str, float | None]:
    """Verguetung, Messstellenbetrieb und Saldo. Ohne Menge oder Satz sind Verguetung und Saldo unbekannt (None),
    nie 0."""
    verguetung = round(eingespeist * satz, 2) if eingespeist is not None and satz is not None else None
    messstelle = round(max(0.0, messstelle_tag or 0.0) * tage_n, 2)
    saldo = None
    if verguetung is not None:
        saldo = round(verguetung - messstelle - (ausgezahlt or 0.0) + uebertrag, 2)
    return {"verguetung": verguetung, "messstelle": messstelle, "saldo": saldo}


def messstelle_aus(data: dict[str, Any]) -> float | None:
    wert = zahl(data.get(CONF_MESSSTELLE_TAG))
    return wert if wert is not None and wert >= 0 else None


# ------------------------------------------------------------------ Jahresablesung
# Der Netzbetreiber rechnet bis zum gemeldeten Zaehlerstand vom Ablesetag ab (meist im Dezember). Was danach bis zum
# Jahresende eingespeist wird, gehoert ins naechste Abrechnungsjahr. Ohne Ablesung gilt der Abschluss zum Jahresende.


def ablesungen(data: dict[str, Any]) -> dict[date, tuple[date, float]]:
    """Die gueltigen Jahresablesungen: Beginn des Abrechnungsjahres -> (Ablesetag, Zaehlerstand in kWh)."""
    ergebnis: dict[date, tuple[date, float]] = {}
    for eintrag in data.get(CONF_JAHRESABLESUNGEN) or []:
        if not isinstance(eintrag, dict):
            continue
        try:
            jahr = date.fromisoformat(str(eintrag["jahr"])[:10])
            datum = date.fromisoformat(str(eintrag["datum"])[:10])
            stand = float(eintrag["stand"])
        except (KeyError, TypeError, ValueError):
            continue
        if math.isfinite(stand):
            ergebnis[jahr] = (datum, stand)
    return ergebnis


def perioden_effektiv(
    beginn: date | None,
    ende: date | None,
    heute: date,
    modus: str | None,
    ablese: dict[date, tuple[date, float]] | None = None,
) -> list[dict[str, Any]]:
    """Die Abrechnungsjahre mit ihren Jahresablesungen. Eine Ablesung beendet ihr Jahr am Ablesetag; das naechste Jahr
    beginnt am Tag danach (die Resttage bis zum Jahresende zaehlen dort). Je Jahr: key (Beginn des nominellen Jahres,
    die Kennung in der Historie), von, bis, nominal_bis, ablesung ((Tag, Stand) oder None)."""
    ablese = ablese or {}
    nominell = perioden(beginn, ende, heute, modus)
    spaet = heute
    for von, bis in nominell:
        if von in ablese and ablese[von][0] <= heute:
            spaet = max(spaet, bis + timedelta(days=1))
    if spaet != heute and beginn is not None:
        nominell = perioden(beginn, ende, spaet, modus)
    aus: list[dict[str, Any]] = []
    vorher: dict[str, Any] | None = None
    for von, bis in nominell:
        start = vorher["ablesung"][0] + timedelta(days=1) if vorher and vorher["ablesung"] else von
        ende_p = bis
        ablesung = None
        a = ablese.get(von)
        if a is not None and a[0] <= heute and start <= a[0] <= bis:
            ende_p, ablesung = a[0], a
        vorher = {"key": von, "von": start, "bis": ende_p, "nominal_bis": bis, "ablesung": ablesung}
        aus.append(vorher)
    return aus


def aktuelle_effektiv(perioden_liste: list[dict[str, Any]], heute: date) -> int | None:
    """Der Index des laufenden Abrechnungsjahres (das letzte nach dem Ende, das erste davor)."""
    if not perioden_liste:
        return None
    for i, p in enumerate(perioden_liste):
        if p["von"] <= heute <= p["bis"]:
            return i
    return len(perioden_liste) - 1 if heute > perioden_liste[-1]["bis"] else 0


def ablesung_faellig(periode: dict[str, Any], heute: date) -> bool:
    """Ab 30 Tage vor dem Ende des Abrechnungsjahres (Kalenderjahr: ab 1. Dezember), solange nichts eingetragen ist."""
    return periode["ablesung"] is None and 0 <= (periode["nominal_bis"] - heute).days <= 30


def gesamt(historie: Any, laufend: dict[str, Any] | None) -> dict[str, Any]:
    """Die Gesamtzahlen seit Vertragsbeginn: alle gebuchten Abrechnungsjahre (Historie, Werte wie gespeichert, fehlende
    werden uebersprungen) plus das laufende Jahr bisher (`laufend` mit eingespeist/verguetung/messstelle/ausgezahlt).
    Der Saldo ist Verguetung minus Messstellenbetrieb minus Ausgezahltes je Jahr (ohne Uebertraege, sonst zaehlten
    sie doppelt); ein Jahr ohne bekannte Verguetung geht nicht in den Saldo ein. Ohne jedes Jahr sind alle Werte None."""
    zeilen: list[dict[str, Any]] = [e for e in (historie or []) if isinstance(e, dict) and e.get("feed_in_jahr")]
    if laufend is not None:
        zeilen.append(laufend)
    if not zeilen:
        return {
            "einspeisung_gesamt_kwh": None, "verguetung_gesamt": None, "messstelle_gesamt": None,
            "ausgezahlt_gesamt": None, "saldo_gesamt": None, "jahre_gesamt": 0, "jahre_ohne_menge": 0,
        }
    kwh = verguetung = messstelle = ausgezahlt = saldo = 0.0
    ohne = 0
    for e in zeilen:
        menge, v = zahl(e.get("eingespeist")), zahl(e.get("verguetung"))
        m, a = zahl(e.get("messstelle")), zahl(e.get("ausgezahlt"))
        if menge is None:
            ohne += 1
        else:
            kwh += menge
        if v is not None:
            verguetung += v
            saldo += v - (m or 0.0) - (a or 0.0)
        messstelle += m or 0.0
        ausgezahlt += a or 0.0
    return {
        "einspeisung_gesamt_kwh": round(kwh, 2), "verguetung_gesamt": round(verguetung, 2),
        "messstelle_gesamt": round(messstelle, 2), "ausgezahlt_gesamt": round(ausgezahlt, 2),
        "saldo_gesamt": round(saldo, 2), "jahre_gesamt": len(zeilen), "jahre_ohne_menge": ohne,
    }
