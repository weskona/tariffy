"""Kredit / Finanzierung: Tilgungsplan eines Annuitaetendarlehens.

Reine Rechnung ohne Home Assistant. Aus Summe, Zins, Laufzeit und Zahlweise ergibt sich der
Plan: jede Rate besteht aus Zinsen (auf die Restschuld) und Tilgung; die Restschuld sinkt
von Rate zu Rate, der Zinsanteil mit ihr. Eine eingetragene Rate hat Vorrang vor der
berechneten; eine Schlussrate bzw. ein Restwert wird am Ende gezahlt.

Der Zins je Zahlung ist der Sollzins (nominal) geteilt durch die Zahlungen pro Jahr, so wie
Banken die Rate rechnen. Fehlt der Sollzins, wird er aus dem effektiven Jahreszins abgeleitet.
Der Plan ist bewusst einfach: ein fester Zins ueber die ganze Laufzeit. Sondertilgungen (Issue 214) senken die
Restschuld ab der naechsten Rate, deren Termin auf oder nach ihrem Datum liegt; die Rate bleibt gleich, der Kredit
ist frueher getilgt. Ohne Sondertilgungen rechnet alles wie vorher.
"""

from __future__ import annotations

import calendar
from datetime import date
from typing import Any

from .const import (
    CONF_BEGINN,
    CONF_EFFEKTIVZINS,
    CONF_ERSTE_ZAHLUNG,
    CONF_KREDIT_RATE,
    CONF_KREDIT_SUMME,
    CONF_LAUFZEIT_MONATE,
    CONF_SCHLUSSRATE,
    CONF_SOLLZINS,
    CONF_SONDER_GEPLANT,
    CONF_SONDER_STICHTAG,
    CONF_SONDERTILGUNGEN,
    CONF_ZAHLWEISE,
    CONF_ZINSBINDUNG_ENDE,
    DEFAULT_ZAHLWEISE,
    ZAHLWEISE_MONATE,
)

# Eine eingetragene Rate, die um mehr als diesen Anteil von der berechneten abweicht, wird gemeldet.
ABWEICHUNG_SCHWELLE = 0.01


def _zahl(wert: Any) -> float | None:
    try:
        zahl = float(wert)
    except (TypeError, ValueError):
        return None
    return zahl if zahl == zahl else None  # NaN raus


def _datum(wert: Any) -> date | None:
    try:
        return date.fromisoformat(str(wert)) if wert else None
    except ValueError:
        return None


def plus_monate(tag: date, monate: int) -> date:
    index = tag.month - 1 + monate
    jahr = tag.year + index // 12
    monat = index % 12 + 1
    return date(jahr, monat, min(tag.day, calendar.monthrange(jahr, monat)[1]))


def periodenzins(sollzins: float | None, effektivzins: float | None, intervall: int) -> float | None:
    """Zinssatz je Zahlung (Anteil, nicht Prozent). Der Sollzins gilt als nominal pro Jahr; ohne ihn
    wird der Satz aus dem effektiven Jahreszins abgeleitet. None, wenn beides fehlt."""
    if sollzins is not None:
        return sollzins / 100 * intervall / 12
    if effektivzins is not None:
        return (1 + effektivzins / 100) ** (intervall / 12) - 1
    return None


def annuitaet(summe: float, satz: float, anzahl: int, schluss: float = 0.0) -> float:
    """Gleichbleibende Rate, die `summe` in `anzahl` Zahlungen bis auf `schluss` tilgt."""
    if anzahl <= 0:
        return summe
    if satz <= 0:
        return (summe - schluss) / anzahl
    faktor = (1 + satz) ** anzahl
    return (summe - schluss / faktor) * satz * faktor / (faktor - 1)


def plan(summe: float, satz: float, rate: float, anzahl: int) -> tuple[list[dict[str, float]], float]:
    """Der Tilgungsplan: je Zahlung Zinsen, Tilgung und Restschuld danach. Gibt auch die Restschuld
    nach der letzten Zahlung zurueck (die Schlussrate). Ist die Schuld frueher getilgt, endet der Plan."""
    zahlungen, rest, _wirkung = plan_sonder(summe, satz, rate, anzahl, None)
    return zahlungen, rest


def plan_sonder(
    summe: float,
    satz: float,
    rate: float,
    anzahl: int,
    sonder: dict[int, list[tuple[date, float]]] | None,
) -> tuple[list[dict[str, float]], float, list[tuple[date, float]]]:
    """Wie plan(), mit Sondertilgungen: `sonder` ordnet einer Zahlung (Index; `anzahl` = nach der letzten) die
    Sondertilgungen zu, die vor ihr auf die Restschuld gehen. Die Rate bleibt gleich. Gibt zusaetzlich zurueck,
    was jede Sondertilgung tatsaechlich getilgt hat (nie mehr als die Restschuld): [(Datum, Betrag)]."""
    zahlungen: list[dict[str, float]] = []
    wirkung: list[tuple[date, float]] = []
    rest = summe

    def _sonder(index: int) -> None:
        nonlocal rest
        for tag, betrag in (sonder or {}).get(index, ()):
            wirklich = min(betrag, rest) if rest > 0 else 0.0
            rest -= wirklich
            wirkung.append((tag, wirklich))

    for i in range(anzahl):
        _sonder(i)
        if rest <= 0.005:
            break
        zins = rest * satz
        tilgung = min(rate - zins, rest)
        rest -= tilgung
        zahlungen.append({"zins": zins, "tilgung": tilgung, "rest": max(rest, 0.0)})
    else:
        _sonder(anzahl)  # nach der letzten Rate: sie mindert die Schlussrate
    if zahlungen and sonder:
        zahlungen[-1]["rest"] = max(rest, 0.0)
    return zahlungen, max(rest, 0.0), wirkung


def _sonder_eintraege(data: dict[str, Any]) -> list[tuple[date, float]]:
    """Die gueltigen Sondertilgungen des Kredits (Datum, Betrag), nach Datum sortiert."""
    liste: list[tuple[date, float]] = []
    for eintrag in data.get(CONF_SONDERTILGUNGEN) or []:
        if not isinstance(eintrag, dict):
            continue
        tag, betrag = _datum(eintrag.get("datum")), _zahl(eintrag.get("betrag"))
        if tag is None or betrag is None or betrag <= 0:
            continue
        liste.append((tag, betrag))
    return sorted(liste)


def _termine(erste: date, intervall: int, anzahl: int) -> list[date]:
    return [plus_monate(erste, i * intervall) for i in range(anzahl)]


def _monatsende(tag: date) -> date:
    return date(tag.year, tag.month, calendar.monthrange(tag.year, tag.month)[1])


def _index_fuer(termine: list[date], tag: date) -> int:
    """Vor welcher Zahlung eine Sondertilgung wirkt: die erste mit Termin NACH dem Monatsende ihres Datums (Stichtag
    Monatsende, so verrechnen die meisten Banken: die Rate im selben Monat rechnet ihre Zinsen noch auf dem alten
    Saldo). Liegt sie nach der letzten Rate, ist es `len(termine)`."""
    ende = _monatsende(tag)
    for i, termin in enumerate(termine):
        if termin > ende:
            return i
    return len(termine)


def _zuordnen(termine: list[date], eintraege: list[tuple[date, float]]) -> dict[int, list[tuple[date, float]]]:
    zugeordnet: dict[int, list[tuple[date, float]]] = {}
    for tag, betrag in eintraege:
        zugeordnet.setdefault(_index_fuer(termine, tag), []).append((tag, betrag))
    return zugeordnet


def geplante_sondertilgungen(
    data: dict[str, Any], heute: date, bis: date, entered: list[tuple[date, float]]
) -> list[tuple[date, float]]:
    """Die geplante jaehrliche Sondertilgung (Betrag + Stichtag, jedes Jahr am selben Tag) als einzelne Termine nach
    heute bis `bis`. In einem Jahr, in dem schon eine Sondertilgung eingetragen ist, gilt die Planung als erfuellt."""
    betrag = _zahl(data.get(CONF_SONDER_GEPLANT))
    stichtag = _datum(data.get(CONF_SONDER_STICHTAG))
    if betrag is None or betrag <= 0 or stichtag is None:
        return []
    eingetragen = {tag.year for tag, _ in entered}
    termine: list[tuple[date, float]] = []
    for jahr in range(max(stichtag.year, heute.year), bis.year + 1):
        if jahr in eingetragen:
            continue
        tag = date(jahr, stichtag.month, min(stichtag.day, calendar.monthrange(jahr, stichtag.month)[1]))
        if heute < tag <= bis:
            termine.append((tag, betrag))
    return termine


def _restschuld_zum(summe: float, zahlungen: list[dict[str, float]], termine: list[date], wirkung: list[tuple[date, float]], stichtag: date) -> float:
    """Die Restschuld an einem Tag: Darlehen minus alle bis dahin getilgten Raten und Sondertilgungen."""
    getilgt = sum(z["tilgung"] for z, termin in zip(zahlungen, termine) if termin <= stichtag)
    getilgt += sum(betrag for tag, betrag in wirkung if tag <= stichtag)
    return max(summe - getilgt, 0.0)


def _monate_zwischen(von: date, bis: date) -> int:
    return (bis.year - von.year) * 12 + (bis.month - von.month)


def berechne(data: dict[str, Any], heute: date) -> dict[str, Any]:
    """Alle Werte eines Kredits zum Stichtag. Leer, wenn Summe, Laufzeit oder Zins fehlen."""
    summe = _zahl(data.get(CONF_KREDIT_SUMME))
    laufzeit = _zahl(data.get(CONF_LAUFZEIT_MONATE))
    soll = _zahl(data.get(CONF_SOLLZINS))
    effektiv = _zahl(data.get(CONF_EFFEKTIVZINS))
    beginn = _datum(data.get(CONF_BEGINN))
    zahlweise = data.get(CONF_ZAHLWEISE)
    intervall = ZAHLWEISE_MONATE.get(zahlweise, ZAHLWEISE_MONATE[DEFAULT_ZAHLWEISE])
    ergebnis: dict[str, Any] = {"ende": plus_monate(beginn, int(laufzeit)) if (beginn and laufzeit) else None}
    if not summe or summe <= 0 or not laufzeit or laufzeit < 1 or beginn is None:
        return ergebnis
    satz = periodenzins(soll, effektiv, intervall)
    if satz is None or satz < 0:
        return ergebnis

    anzahl = max(1, round(laufzeit / intervall))
    schluss_eingabe = max(_zahl(data.get(CONF_SCHLUSSRATE)) or 0.0, 0.0)
    berechnet = annuitaet(summe, satz, anzahl, schluss_eingabe)
    eingegeben = _zahl(data.get(CONF_KREDIT_RATE))
    rate = eingegeben if eingegeben and eingegeben > 0 else berechnet
    erste = _datum(data.get(CONF_ERSTE_ZAHLUNG)) or plus_monate(beginn, intervall)
    alle_termine = _termine(erste, intervall, anzahl)
    eintraege = _sonder_eintraege(data)

    # der Plan ohne Sondertilgungen (Vergleich) und der mit den eingetragenen (massgeblich)
    ohne_zahlungen, ohne_schluss, _ = plan_sonder(summe, satz, rate, anzahl, None)
    if eintraege:
        zahlungen, schlussrate, wirkung = plan_sonder(summe, satz, rate, anzahl, _zuordnen(alle_termine, eintraege))
    else:
        zahlungen, schlussrate, wirkung = ohne_zahlungen, ohne_schluss, []

    termine = alle_termine[: len(zahlungen)]
    # Die Schlussrate wird mit der letzten Rate gezahlt
    for eintrag in zahlungen:
        eintrag["betrag"] = eintrag["zins"] + eintrag["tilgung"]
    if zahlungen and schlussrate > 0.005:
        zahlungen[-1]["betrag"] += schlussrate
        zahlungen[-1]["tilgung"] += schlussrate
        zahlungen[-1]["rest"] = 0.0

    geleistet = [i for i, tag in enumerate(termine) if tag <= heute]
    offen = [i for i in range(len(zahlungen)) if i not in geleistet]
    zinsen_bisher = sum(zahlungen[i]["zins"] for i in geleistet)
    sonder_bisher = sum(betrag for tag, betrag in wirkung if tag <= heute)
    tilgung_bisher = sum(zahlungen[i]["tilgung"] for i in geleistet) + sonder_bisher
    gezahlt = zinsen_bisher + sum(zahlungen[i]["tilgung"] for i in geleistet)
    restsumme = sum(zahlungen[i]["betrag"] for i in offen)
    zinsen_gesamt = sum(z["zins"] for z in zahlungen)
    gesamt = sum(z["betrag"] for z in zahlungen)
    naechste = zahlungen[offen[0]] if offen else None

    abweichung = None
    if eingegeben and eingegeben > 0 and berechnet > 0:
        abweichung = (eingegeben - berechnet) / berechnet

    ergebnis.update(
        {
            "kredit_summe": summe,
            "kredit_sollzins": soll,
            "kredit_effektivzins": effektiv,
            "kredit_rate": round(rate, 2),
            "kredit_rate_berechnet": round(berechnet, 2),
            "kredit_rate_abweichung": round(abweichung * 100, 2) if abweichung is not None else None,
            "kredit_rate_passt": abs(abweichung) <= ABWEICHUNG_SCHWELLE if abweichung is not None else None,
            "kredit_zahlungen_gesamt": len(zahlungen),
            "kredit_zahlungen_geleistet": len(geleistet),
            "kredit_restschuld": round(max(summe - tilgung_bisher, 0.0), 2),
            "kredit_zinsen_bisher": round(zinsen_bisher, 2),
            "kredit_tilgung_bisher": round(tilgung_bisher, 2),
            "kredit_gezahlt": round(gezahlt, 2),
            "kredit_restsumme": round(restsumme, 2),
            "kredit_zinsen_gesamt": round(zinsen_gesamt, 2),
            "kredit_gesamtkosten": round(gesamt, 2),
            "kredit_schlussrate": round(schlussrate, 2),
            "kredit_tilgung_prozent": round(min(tilgung_bisher / summe * 100, 100.0), 1),
            "kredit_erste_zahlung": erste,
            "kredit_naechste_zahlung": termine[offen[0]] if offen else None,
            "kredit_naechste_betrag": round(naechste["betrag"], 2) if naechste else None,
            "kredit_zins_anteil": round(naechste["zins"], 2) if naechste else None,
            "kredit_tilgung_anteil": round(naechste["tilgung"], 2) if naechste else None,
        }
    )

    # Issue 214: Sondertilgungen, Tilgungsende und Zinsbindung
    def _ende(zlg: list[dict[str, float]], wirk: list[tuple[date, float]]) -> date | None:
        tage = ([alle_termine[len(zlg) - 1]] if zlg else []) + [tag for tag, betrag in wirk if betrag > 0]
        return max(tage) if tage else None

    ende_plan = _ende(zahlungen, wirkung)
    ende_ohne = _ende(ohne_zahlungen, [])
    ergebnis.update(
        {
            "kredit_sondertilgung_summe": round(sonder_bisher, 2),
            "kredit_sondertilgung_anzahl": len(eintraege),
            "kredit_tilgungsende": ende_plan,
            "kredit_tilgungsende_ohne_sonder": ende_ohne if eintraege else None,
            "kredit_tilgungsende_frueher_monate": (
                max(_monate_zwischen(ende_plan, ende_ohne), 0) if eintraege and ende_plan and ende_ohne else None
            ),
            "kredit_zinsen_ersparnis": (
                round(sum(z["zins"] for z in ohne_zahlungen) - zinsen_gesamt, 2) if eintraege else None
            ),
            "kredit_tilgungsende_prognose": None,
            "kredit_zinsbindung_ende": None,
            "kredit_restschuld_zinsbindung": None,
            "kredit_sonder_geplant": _zahl(data.get(CONF_SONDER_GEPLANT)),
            "kredit_sonder_stichtag": _datum(data.get(CONF_SONDER_STICHTAG)),
        }
    )
    # geplante jaehrliche Sondertilgung: nur Prognose, die Werte von heute bleiben unberuehrt
    letzter = alle_termine[-1]
    geplant = geplante_sondertilgungen(data, heute, letzter, eintraege)
    prognose_zlg, prognose_wirk = zahlungen, wirkung
    if geplant:
        prognose_zlg, prognose_rest, prognose_wirk = plan_sonder(
            summe, satz, rate, anzahl, _zuordnen(alle_termine, sorted(eintraege + geplant))
        )
        if prognose_zlg and prognose_rest > 0.005:  # die Schlussrate geht mit der letzten Rate
            prognose_zlg[-1]["tilgung"] += prognose_rest
        ergebnis["kredit_tilgungsende_prognose"] = _ende(prognose_zlg, prognose_wirk)
    zinsbindung = _datum(data.get(CONF_ZINSBINDUNG_ENDE))
    if zinsbindung is not None:
        prognose_termine = alle_termine[: len(prognose_zlg)]
        zlg = [dict(z) for z in prognose_zlg]
        ergebnis["kredit_zinsbindung_ende"] = zinsbindung
        ergebnis["kredit_restschuld_zinsbindung"] = round(
            _restschuld_zum(summe, zlg, prognose_termine, prognose_wirk, zinsbindung), 2
        )
    return ergebnis


def sonder_wirkt_ab(data: dict[str, Any], tag: date) -> date | None:
    """Ab welcher Rate eine Sondertilgung an diesem Tag wirkt (Termin dieser Rate, die erste nach dem Monatsende des
    Datums), None ohne gueltigen Plan."""
    beginn = _datum(data.get(CONF_BEGINN))
    laufzeit = _zahl(data.get(CONF_LAUFZEIT_MONATE))
    if beginn is None or not laufzeit or laufzeit < 1:
        return None
    intervall = ZAHLWEISE_MONATE.get(data.get(CONF_ZAHLWEISE), ZAHLWEISE_MONATE[DEFAULT_ZAHLWEISE])
    erste = _datum(data.get(CONF_ERSTE_ZAHLUNG)) or plus_monate(beginn, intervall)
    termine = _termine(erste, intervall, max(1, round(laufzeit / intervall)))
    index = _index_fuer(termine, tag)
    return termine[index] if index < len(termine) else None


def vorschau(data: dict[str, Any], heute: date, tag: date, betrag: float, ersetzt: int | None = None) -> dict[str, Any]:
    """Was eine Sondertilgung bewirken wuerde (fuer die Vorschau im Dialog, es wird nichts gespeichert):
    die Restschuld an dem Tag danach und das Tilgungsende vorher und nachher. `ersetzt` ist die Position einer
    bestehenden Sondertilgung, die dabei ersetzt wird."""
    liste = [dict(e) for e in (data.get(CONF_SONDERTILGUNGEN) or []) if isinstance(e, dict)]
    vorher = berechne(data, heute)  # der Stand jetzt, mit der Sondertilgung, die dabei ersetzt wird
    if ersetzt is not None and 0 <= ersetzt < len(liste):
        del liste[ersetzt]
    nachher = berechne({**data, CONF_SONDERTILGUNGEN: [*liste, {"datum": tag.isoformat(), "betrag": betrag}]}, heute)
    if not nachher.get("kredit_summe"):
        return {}
    # Restschuld an dem Tag, nach der Sondertilgung (heute oder in der Zukunft)
    erg = berechne({**data, CONF_SONDERTILGUNGEN: [*liste, {"datum": tag.isoformat(), "betrag": betrag}]}, tag)
    return {
        "restschuld_danach": erg.get("kredit_restschuld"),
        "tilgungsende": nachher.get("kredit_tilgungsende"),
        "tilgungsende_vorher": vorher.get("kredit_tilgungsende"),
        "monate_frueher": (
            max(_monate_zwischen(nachher["kredit_tilgungsende"], vorher["kredit_tilgungsende"]), 0)
            if nachher.get("kredit_tilgungsende") and vorher.get("kredit_tilgungsende")
            else None
        ),
        "wirkt_ab": sonder_wirkt_ab(data, tag),
    }
