"""Steuer-Helfer (Issue 225): sammelt und sortiert, was der Nutzer selbst einträgt.

Tariffy kennt keine Steuerregeln und rechnet nichts nach. Der Reiter „Steuer" zeigt je Kalenderjahr und
Thema die Einmalposten, die der Nutzer mit einem Thema versehen hat, und die Verträge, die er mit einem
Thema markiert hat. Alles ist freiwillig; ohne diese Felder ändert sich nichts.

Betrag eines Vertrags im Kalenderjahr = was in diesem Jahr tatsächlich gezahlt wurde:
- laufende Laufzeit: die Abbuchungen im Jahr (Pauschalvertrag: jede Zahlung am Zahltag, wie „Kosten bisher";
  Strom, Gas, Wasser: der Abschlagsverlauf anteilig nach Tagen, wie „Abschläge gezahlt"), nur bis heute;
- frühere Laufzeiten: der gezahlte Betrag der Laufzeit, anteilig nach Tagen auf die Kalenderjahre verteilt.
Davon zählt der eingetragene Prozentsatz als absetzbar. Einmalposten: eine Rechnung (negativer Betrag) zählt
als Kosten, eine Gutschrift mindert sie; „absetzbar" ist der eingetragene Betrag oder Prozentsatz, ohne Angabe
der volle Betrag. Posten ohne Datum haben kein Jahr und erscheinen nicht.
"""

from __future__ import annotations

from datetime import date
import math
from typing import Any

from homeassistant.core import HomeAssistant

from . import coordinator as coord
from .const import (
    CONF_ABSCHLAG,
    CONF_BEGINN,
    CONF_EINMALPOSTEN,
    CONF_ENDE,
    CONF_HISTORIE,
    CONF_OHNE_ABSCHLAG,
    CONF_SPARTE,
    CONF_STEUER,
    CONF_ZAHLWEISE,
    DEFAULT_ZAHLWEISE,
    DOMAIN,
    METERED_SPARTEN,
    SPARTE_ELECTRICITY,
    SPARTE_FEED_IN,
    SPARTE_LEASING,
    SPARTE_LOAN,
    STEUER_BELEG_MAX,
    STEUER_THEMA_MAX,
    UEBERTRAG_KENNZEICHEN,
    ZAHLWEISE_MONATE,
)

# Verträge mit eigener Zahlungslogik (Rate, Vergütung) lassen sich noch nicht markieren
NICHT_UNTERSTUETZT = frozenset({SPARTE_LOAN, SPARTE_LEASING, SPARTE_FEED_IN})


class SteuerError(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def _zahl(wert: Any) -> float | None:
    zahl = coord._f(wert)
    return zahl if zahl is not None and math.isfinite(zahl) else None


def posten_felder(values: dict[str, Any]) -> dict[str, Any]:
    """Die freiwilligen Steuerfelder eines Einmalpostens (nur gesetzte Felder), geprüft."""
    felder: dict[str, Any] = {}
    thema = str(values.get("thema") or "").strip()[:STEUER_THEMA_MAX]
    beleg = str(values.get("beleg") or "").strip()[:STEUER_BELEG_MAX]
    if thema:
        felder["thema"] = thema
    if beleg:
        felder["beleg"] = beleg
    absetzbar = values.get("absetzbar")
    if absetzbar not in (None, ""):
        wert = _zahl(str(absetzbar).replace(",", ".") if isinstance(absetzbar, str) else absetzbar)
        art = values.get("absetzbar_art") or "betrag"
        if wert is None or wert < 0 or art not in ("betrag", "prozent") or (art == "prozent" and wert > 100):
            raise SteuerError("invalid_absetzbar")
        felder["absetzbar"] = round(wert, 2)
        felder["absetzbar_art"] = art
    return felder


def vertrag_steuer(data: dict[str, Any]) -> dict[str, Any] | None:
    """Thema und Prozentsatz, mit dem ein Vertrag markiert ist (None: nicht steuerrelevant)."""
    roh = data.get(CONF_STEUER)
    if not isinstance(roh, dict):
        return None
    thema = str(roh.get("thema") or "").strip()[:STEUER_THEMA_MAX]
    if not thema:
        return None
    prozent = _zahl(roh.get("prozent"))
    if prozent is None or not 0 < prozent <= 100:
        prozent = 100.0
    return {"thema": thema, "prozent": round(prozent, 2)}


def unterstuetzt(data: dict[str, Any]) -> bool:
    return data.get(CONF_SPARTE) not in NICHT_UNTERSTUETZT


def vertrag_speichern(data: dict[str, Any], thema: Any, prozent: Any) -> dict[str, Any]:
    """Die Vertragsdaten mit neuer Markierung (leeres Thema entfernt sie)."""
    if not unterstuetzt(data):
        raise SteuerError("not_available")
    neu = dict(data)
    text = str(thema or "").strip()[:STEUER_THEMA_MAX]
    if not text:
        neu.pop(CONF_STEUER, None)
        return neu
    wert = 100.0 if prozent in (None, "") else _zahl(str(prozent).replace(",", ".") if isinstance(prozent, str) else prozent)
    if wert is None or not 0 < wert <= 100:
        raise SteuerError("invalid_prozent")
    neu[CONF_STEUER] = {"thema": text, "prozent": round(wert, 2)}
    return neu


def _gezahlt_bis(data: dict[str, Any], beginn: date, ende: date | None, abschlag: float, tag: date) -> float:
    """Bis zu `tag` (höchstens heute) gezahlter Betrag der laufenden Laufzeit, wie das Panel „Kosten bisher" (Pauschal)
    und „Abschläge gezahlt" (Strom, Gas, Wasser) rechnet."""
    if tag < beginn:
        return 0.0
    if data.get(CONF_SPARTE) in METERED_SPARTEN:
        monate = max(0, (tag - beginn).days) / 30.44
        if ende is not None:
            monate = min(monate, (ende - beginn).days / 30.44)
        return round(coord._abschlag_bisher_gezahlt(abschlag, monate, beginn, data), 2)
    zahlweise = data.get(CONF_ZAHLWEISE)
    if zahlweise not in ZAHLWEISE_MONATE:
        zahlweise = DEFAULT_ZAHLWEISE
    return coord._abschlag_nach_zahlungen(abschlag, ZAHLWEISE_MONATE[zahlweise], beginn, ende, tag, data)[0]


def vertrag_betraege(data: dict[str, Any], heute: date) -> dict[int, float]:
    """Im Kalenderjahr gezahlte Beträge des Vertrags (alle Laufzeiten), nur Jahre mit einem Betrag."""
    jahre: dict[int, float] = {}
    beginn = coord._parse_date(data.get(CONF_BEGINN))
    ende = coord._parse_date(data.get(CONF_ENDE))
    abschlag = _zahl(data.get(CONF_ABSCHLAG))
    ohne = bool(data.get(CONF_OHNE_ABSCHLAG)) and data.get(CONF_SPARTE) == SPARTE_ELECTRICITY
    if beginn is not None and abschlag is not None and not ohne:
        for jahr in range(beginn.year, heute.year + 1):
            davor = _gezahlt_bis(data, beginn, ende, abschlag, date(jahr - 1, 12, 31))
            bis = _gezahlt_bis(data, beginn, ende, abschlag, min(date(jahr, 12, 31), heute))
            if round(bis - davor, 2):
                jahre[jahr] = jahre.get(jahr, 0.0) + round(bis - davor, 2)
    for eintrag in data.get(CONF_HISTORIE) or []:
        if not isinstance(eintrag, dict):
            continue
        von, bis_ = coord._parse_date(eintrag.get("beginn")), coord._parse_date(eintrag.get("ende"))
        betrag = _zahl(eintrag.get("abschlag_gezahlt"))
        if betrag is None:
            betrag = _zahl(eintrag.get("kosten"))
        if von is None or bis_ is None or bis_ < von or betrag is None:
            continue
        tage = (bis_ - von).days + 1
        for jahr in range(von.year, bis_.year + 1):
            anteil = (min(bis_, date(jahr, 12, 31)) - max(von, date(jahr, 1, 1))).days + 1
            jahre[jahr] = jahre.get(jahr, 0.0) + betrag * anteil / tage
    return {jahr: round(wert, 2) for jahr, wert in sorted(jahre.items()) if round(wert, 2)}


def _kosten_posten(posten: dict[str, Any]) -> tuple[float, float]:
    """(Kosten, absetzbar) eines Einmalpostens: eine Rechnung (negativ) ist ein Kostenbetrag."""
    kosten = -float(posten["betrag"])
    wert = _zahl(posten.get("absetzbar"))
    if wert is None:
        return kosten, kosten
    if posten.get("absetzbar_art") == "prozent":
        return kosten, kosten * wert / 100
    return kosten, wert


def uebersicht(hass: HomeAssistant, heute: date) -> dict[str, Any]:
    """Der Reiter „Steuer": je Jahr die Themen mit Positionen und Summen, dazu alle Verträge zum Markieren."""
    je_jahr: dict[int, dict[str, dict[str, Any]]] = {}
    vertraege: list[dict[str, Any]] = []
    ohne_datum = 0

    def position(jahr: int, thema: str, pos: dict[str, Any], kosten: float | None, absetzbar: float) -> None:
        gruppe = je_jahr.setdefault(jahr, {}).setdefault(
            thema.casefold(), {"thema": thema, "summe": 0.0, "absetzbar": 0.0, "positionen": []}
        )
        gruppe["positionen"].append({**pos, "betrag": None if kosten is None else round(kosten, 2), "absetzbar": round(absetzbar, 2)})
        gruppe["summe"] += kosten or 0.0
        gruppe["absetzbar"] += absetzbar

    for entry in hass.config_entries.async_entries(DOMAIN):
        if getattr(entry, "runtime_data", None) is None:
            continue
        data = entry.data
        vertrag = vertrag_steuer(data)
        vertraege.append(
            {
                "entry_id": entry.entry_id,
                "title": entry.title,
                "sparte": data.get(CONF_SPARTE),
                "thema": vertrag["thema"] if vertrag else None,
                "prozent": vertrag["prozent"] if vertrag else None,
                "unterstuetzt": unterstuetzt(data),
            }
        )
        if vertrag:
            for jahr, betrag in vertrag_betraege(data, heute).items():
                position(
                    jahr,
                    vertrag["thema"],
                    {"art": "vertrag", "titel": entry.title, "entry_id": entry.entry_id, "prozent": vertrag["prozent"]},
                    betrag,
                    betrag * vertrag["prozent"] / 100,
                )
        for index, posten in enumerate(data.get(CONF_EINMALPOSTEN) or []):
            if not isinstance(posten, dict) or posten.get(UEBERTRAG_KENNZEICHEN):
                continue
            thema = str(posten.get("thema") or "").strip()
            if not thema or _zahl(posten.get("betrag")) is None:
                continue
            tag = coord._parse_date(posten.get("datum"))
            if tag is None:
                ohne_datum += 1
                continue
            kosten, absetzbar = _kosten_posten(posten)
            position(
                tag.year,
                thema,
                {
                    "art": "posten",
                    "titel": str(posten.get("bezeichnung") or "")[:100],
                    "vertrag": entry.title,
                    "entry_id": entry.entry_id,
                    "index": index,
                    "datum": tag.isoformat(),
                    "beleg": posten.get("beleg") or None,
                    "prozent": posten.get("absetzbar") if posten.get("absetzbar_art") == "prozent" else None,
                },
                kosten,
                absetzbar,
            )

    jahre: dict[str, Any] = {}
    for jahr in sorted(je_jahr):
        themen = sorted(je_jahr[jahr].values(), key=lambda g: g["thema"].casefold())
        for gruppe in themen:
            gruppe["summe"] = round(gruppe["summe"], 2)
            gruppe["absetzbar"] = round(gruppe["absetzbar"], 2)
            gruppe["positionen"].sort(key=lambda p: (p.get("datum") or "", p["titel"].casefold()))
        jahre[str(jahr)] = {"themen": themen, "absetzbar": round(sum(g["absetzbar"] for g in themen), 2)}
    vertraege.sort(key=lambda v: v["title"].casefold())
    return {"jahre": jahre, "vertraege": vertraege, "ohne_datum": ohne_datum, "heute_jahr": heute.year}
