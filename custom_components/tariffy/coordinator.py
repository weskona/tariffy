"""Coordinator: Berechnung, Tarifwechsel und Kündigungs-Erinnerung."""

from __future__ import annotations

import calendar
import math
import logging
from collections.abc import Callable
from datetime import date, datetime, time, timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from . import autarkie as pv
from . import einspeisung, forecast, gutschrift, leasing, loan
from .const import (
    ABRECHNUNG_KALENDERJAHR,
    ABWASSER_TYP_PAUSCHAL,
    ABWASSER_TYP_PREIS,
    ABWASSER_TYP_PROZENT,
    BASIS_FELDER,
    CONF_ABRECHNUNGSJAHR,
    CONF_ABSCHLAG,
    CONF_ABSCHLAG_AB_DATUM,
    CONF_ABSCHLAG_GEPLANT,
    CONF_ABSCHLAG_VERLAUF,
    CONF_ABSCHLAG_VORHERIGER_WERT,
    CONF_ABSCHLAG_WARNUNG,
    CONF_ABSCHLAG_WARNUNG_BESTAETIGT,
    CONF_ABSCHLAG_WARNUNG_NOTIFY_GESENDET,
    CONF_ABSCHLAG_WARNUNG_SCHWELLE,
    CONF_ABWASSER_TYP,
    CONF_ANBIETER,
    CONF_ANLAGE_KWP,
    CONF_ARBEITSPREIS,
    CONF_ARBEITSPREIS_ABWASSER,
    CONF_ARBEITSPREIS_AUFSCHLAG,
    CONF_ARBEITSPREIS_NACHT,
    CONF_ARBEITSPREIS_NEU,
    CONF_ARBEITSPREIS_NT,
    CONF_ARBEITSPREIS_SENSOR,
    CONF_ARCHIVIERT,
    CONF_AUSSENZAEHLER,
    CONF_AUTARKIE_MANUELL,
    CONF_AUTARKIE_SENSOR,
    CONF_BEGINN,
    CONF_BONUS,
    CONF_BRENNWERT,
    CONF_EFFEKTIVZINS,
    CONF_EINMALPOSTEN,
    CONF_STEUER,
    CONF_GUTSCHRIFT_SENSOR,
    CONF_GUTSCHRIFT_START_WERT,
    CONF_GUTSCHRIFT_VERLAUF,
    CONF_SONDERTILGUNGEN,
    CONF_EINSPEISE_SENSOR,
    CONF_EINSPEISE_START_WERT,
    CONF_EINSPEISEVERGUETUNG,
    CONF_EINSPEISUNG_AB,
    CONF_JAHRESABLESUNGEN,
    ABLESUNGEN_MAX,
    CONF_ENDE,
    CONF_ERINNERUNG_MONATE,
    CONF_ERINNERUNG_TEXT,
    CONF_ERINNERUNG_TITEL,
    CONF_ERINNERUNG_UHRZEIT,
    CONF_ERSTE_ZAHLUNG,
    CONF_GAS_EINHEIT,
    CONF_GESAMTVERBRAUCH_SENSOR,
    CONF_GESAMTVERBRAUCH_SENSOR_NT,
    CONF_GRUNDPREIS,
    CONF_GRUPPE,
    CONF_HAUSKOSTENART,
    CONF_HISTORIE,
    CONF_ICON,
    CONF_JAHRESVERBRAUCH,
    CONF_JAHRESVERBRAUCH_HT,
    CONF_JAHRESVERBRAUCH_NACHT,
    CONF_JAHRESVERBRAUCH_NT,
    CONF_JAHRESVERBRAUCH_TAG,
    CONF_KASKO,
    CONF_KENNZEICHEN,
    CONF_KM_AKTUELL,
    CONF_KM_GESAMT,
    CONF_KM_PRO_JAHR,
    CONF_KM_SENSOR,
    CONF_KM_START,
    CONF_KM_TOL_OBEN,
    CONF_KM_TOL_UNTEN,
    CONF_KOSTEN_STATISTIK,
    CONF_KREDIT_SUMME,
    CONF_KUENDIGUNG_BESTAETIGT,
    CONF_KUENDIGUNGSFRIST,
    CONF_KUENDIGUNGSFRIST_TAGE,
    CONF_KUNDENNUMMER,
    CONF_LAUFZEIT_MONATE,
    CONF_MARKTLOKATION,
    CONF_MESSSTELLE_TAG,
    CONF_MINDESTLAUFZEIT,
    CONF_NOTIFY_GESENDET,
    CONF_NOTIFY_TARGET,
    CONF_OEKOSTROM,
    CONF_OHNE_ABSCHLAG,
    CONF_PREIS_AENDERUNG_DATUM,
    CONF_PREIS_MEHRKM,
    CONF_PREIS_MINDERKM,
    CONF_PREISGARANTIE,
    CONF_PREISVERLAUF,
    CONF_PROGNOSE_METHODE,
    CONF_PROGNOSE_PROFIL,
    CONF_PV_AUTARKIE,
    CONF_SALDO_UEBERNEHMEN,
    CONF_SB_TEILKASKO,
    CONF_SB_VOLLKASKO,
    CONF_SF_HAFTPFLICHT,
    CONF_SF_KASKO,
    CONF_SOLLZINS,
    CONF_SPARTE,
    CONF_STUFE_GRENZE_KWP,
    CONF_TARIF,
    CONF_TIER_LIMITS,
    CONF_TIER_PRICES,
    CONF_TIERED,
    CONF_VERBRAUCH_LETZTE_LAUFZEIT,
    CONF_VERBRAUCH_LETZTE_LAUFZEIT_MONATE,
    CONF_VERBRAUCH_SENSOR,
    CONF_VERBRAUCH_SENSOR_NT,
    CONF_VERBRAUCH_START_WERT,
    CONF_VERBRAUCH_START_WERT_NT,
    CONF_VERGUETUNG,
    CONF_VERGUETUNG_2,
    CONF_VERGUETUNG_LETZTER,
    CONF_VERGUETUNG_SENSOR,
    CONF_VERSICHERUNGSART,
    CONF_WASSER_EINHEIT,
    CONF_ZAEHLERNUMMER,
    CONF_ZAEHLERNUMMER_NT,
    CONF_ZAHLWEISE,
    CONF_ZUSTANDSZAHL,
    DEFAULT_ABSCHLAG_WARNUNG_SCHWELLE,
    DEFAULT_ZAHLWEISE,
    EINMALPOSTEN_MAX,
    STEUER_POSTEN_FELDER,
    GAS_SPARTE,
    HISTORIE_MAX,
    MAX_TIERS,
    METERED_SPARTEN,
    NEXT_PREFIX,
    NOTIFY_ID_ABSCHLAG_PREFIX,
    NOTIFY_ID_PREFIX,
    PREISVERLAUF_FELDER,
    PROGNOSE_HISTORIE,
    PROGNOSE_HISTORIE_2,
    PROGNOSE_HISTORIE_3,
    PROGNOSE_LINEAR,
    PROGNOSE_PROFIL,
    SPARTE_ELECTRICITY,
    SPARTE_ELECTRICITY_HT_NT,
    SPARTE_FEED_IN,
    SPARTE_LEASING,
    SPARTE_LOAN,
    SPARTEN_MIGRATION,
    UEBERTRAG_KENNZEICHEN,
    WASSER_SPARTE,
    ZAHLWEISE_MONATE,
)

if TYPE_CHECKING:
    from . import TariffyConfigEntry

_LOGGER = logging.getLogger(__name__)
SCAN_INTERVAL = timedelta(hours=6)


def _tiered_cost(verbrauch: float, limits: list, prices: list) -> float | None:
    """Berechnet gestaffelte Kosten für gegebenen Jahresverbrauch.

    limits: Obergrenzen je Block (letzter Block = unbegrenzt wenn None)
    prices: Preis je Block
    Beispiel: limits=[5,10], prices=[0.5,0.8,1.2]
    → Block1: 0-5, Block2: 5-10, Block3: >10
    """
    if not limits or not prices:
        return None
    total = 0.0
    remaining = verbrauch
    prev = 0.0
    for i, price in enumerate(prices):
        if remaining <= 0:
            break
        if i < len(limits) and limits[i] is not None:
            block_size = min(remaining, limits[i] - prev)
            total += block_size * price
            remaining -= block_size
            prev = limits[i]
        else:
            # Letzter Block: unbegrenzt
            total += remaining * price
            remaining = 0
    return round(total, 2)


def _extract_tiers(data: dict) -> tuple[list, list]:
    """Extrahiert Tier-Listen aus entry.data (tier_limit_0..N, tier_price_0..N)."""
    limits = []
    prices = []
    # Zuerst prüfen ob alte Listen-Form vorhanden
    if data.get(CONF_TIER_LIMITS):
        return list(data[CONF_TIER_LIMITS]), list(data[CONF_TIER_PRICES] or [])
    # Neue Form: einzelne Felder
    for i in range(MAX_TIERS):
        lim = _f(data.get(f"tier_limit_{i}"))
        prc = _f(data.get(f"tier_price_{i}"))
        if prc is None:
            break
        limits.append(lim)  # None = unbegrenzt
        prices.append(prc)
    return limits, prices


def _parse_date(value: Any) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(str(value))
    except (ValueError, TypeError):
        return None


# Unter so vielen Restmonaten ist "Abschlag ab jetzt anpassen" kein sinnvoller Monatsbetrag mehr: die ganze erwartete
# Nachzahlung (oder das Guthaben) faellt auf einen einzigen Monat. Dann gilt der Vorschlag fuer die naechste Laufzeit.
ABSCHLAG_SPAET_MONATE = 2.0


def abschlag_plan(data: dict[str, Any]) -> list[tuple[date, float]]:
    """Der Abschlagsverlauf des Vertrags (siehe const.CONF_ABSCHLAG_VERLAUF): aufsteigend nach Datum, je
    Tag ein Eintrag (der spaetere gilt). Unbrauchbare Eintraege (aus einer Sicherung) werden uebergangen;
    ohne Verlauf eine leere Liste, dann gilt die Rechnung wie bisher."""
    roh = data.get(CONF_ABSCHLAG_VERLAUF)
    if not isinstance(roh, list):
        return []
    je_tag: dict[date, float] = {}
    for eintrag in roh:
        if not isinstance(eintrag, dict):
            continue
        tag = _parse_date(eintrag.get("ab"))
        betrag = _f(eintrag.get("betrag"))
        if tag is None or betrag is None or betrag < 0 or betrag != betrag:
            continue
        je_tag[tag] = betrag
    return sorted(je_tag.items())


def preisverlauf(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Der Preisverlauf des Vertrags (siehe const.CONF_PREISVERLAUF): aufsteigend nach Datum, je Tag eine Zeile mit
    den Preisfeldern der Sparte. Unbrauchbare Zeilen (aus einer Sicherung) werden uebergangen. Stufe 1: nur zur
    Anzeige, keine Rechnung nutzt ihn."""
    roh = data.get(CONF_PREISVERLAUF)
    felder = PREISVERLAUF_FELDER.get(data.get(CONF_SPARTE))
    if not isinstance(roh, list) or not felder:
        return []
    je_tag: dict[date, dict[str, Any]] = {}
    for eintrag in roh:
        if not isinstance(eintrag, dict):
            continue
        tag = _parse_date(eintrag.get("ab"))
        if tag is None:
            continue
        zeile: dict[str, Any] = {"ab": tag.isoformat()}
        for feld in felder:
            preis = _f(eintrag.get(feld))
            if preis is not None and preis >= 0 and preis == preis:
                zeile[feld] = round(preis, 6)
        if len(zeile) > 1:
            je_tag[tag] = zeile
    return [je_tag[tag] for tag in sorted(je_tag)]


def preis_am(zeilen: list[dict[str, Any]], feld: str, tag: date, basis: float | None) -> float | None:
    """Der Preis `feld` am Tag `tag` nach dem Preisverlauf (aufsteigend, siehe preisverlauf()): der Wert der letzten
    Zeile mit `ab` bis zu diesem Tag, die das Feld enthaelt; davor (und ohne Verlauf) der Preis des Vertrags."""
    wert = basis
    for zeile in zeilen:
        if zeile["ab"] > tag.isoformat():
            break
        if feld in zeile:
            wert = zeile[feld]
    return wert


def preis_grenzen(zeilen: list[dict[str, Any]], beginn: date, heute: date) -> list[date]:
    """Die Tage, an denen ein Abschnitt mit neuen Preisen beginnt: der Vertragsbeginn und jeder Tag des Preisverlaufs
    zwischen Beginn und heute (ein Eintrag von heute gilt erst ab heute und ergibt noch keinen Abschnitt)."""
    tage = {beginn}
    for zeile in zeilen:
        tag = _parse_date(zeile["ab"])
        if tag is not None and beginn < tag < heute:
            tage.add(tag)
    return sorted(tage)


def abschnitte_kosten(
    zeilen: list[dict[str, Any]],
    grenzen: list[date],
    heute: date,
    register: list[tuple[list[float], float, list[tuple[str, float | None]]]],
    grundpreis: float | None,
) -> float | None:
    """Kosten bisher nach Abschnitten mit je eigenen Preisen. `register`: je Zaehlerregister (Verbrauch je Abschnitt,
    Faktor auf die Abrechnungseinheit, [(Preisfeld, Preis des Vertrags)]); der Preis eines Abschnitts ist die Summe
    seiner Felder (Wasser: Frischwasser und Abwasser). Der Grundpreis zaehlt je Abschnitt mit seinen Tagen / 30,44, wie
    bei der Rechnung ohne Verlauf. None, wenn ein Preis fehlt."""
    summe = 0.0
    for i, start in enumerate(grenzen):
        ende = grenzen[i + 1] if i + 1 < len(grenzen) else heute
        for verbrauch, faktor, felder in register:
            preis = 0.0
            for feld, basis in felder:
                wert = preis_am(zeilen, feld, start, basis)
                if wert is None:
                    return None
                preis += wert
            summe += verbrauch[i] * faktor * preis
        summe += (preis_am(zeilen, "grundpreis", start, grundpreis) or 0.0) * (ende - start).days / 30.44
    return round(summe, 2)


def abschlag_geplant(data: dict[str, Any]) -> tuple[date, float] | None:
    """Die geplante Abschlagsaenderung (siehe const.CONF_ABSCHLAG_GEPLANT) oder None, wenn keine oder eine
    unbrauchbare eingetragen ist."""
    roh = data.get(CONF_ABSCHLAG_GEPLANT)
    if not isinstance(roh, dict):
        return None
    tag = _parse_date(roh.get("ab"))
    betrag = _f(roh.get("betrag"))
    if tag is None or betrag is None or betrag <= 0 or betrag != betrag:
        return None
    return tag, betrag


def abschlag_geplant_anwenden(data: dict[str, Any], heute: date) -> dict[str, Any] | None:
    """Neue Vertragsdaten, sobald der Stichtag der geplanten Abschlagsaenderung erreicht ist; sonst None.
    Der neue Betrag gilt ab dem Stichtag (auch wenn Home Assistant ihn erst spaeter bemerkt): mit einem
    Abschlagsverlauf als weiterer Eintrag, sonst als Stempel wie bei einer Aenderung von Hand."""
    if CONF_ABSCHLAG_GEPLANT not in data:
        return None
    geplant = abschlag_geplant(data)
    neu = {key: value for key, value in data.items() if key != CONF_ABSCHLAG_GEPLANT}
    if geplant is None:  # unbrauchbar (zum Beispiel aus einer Sicherung): verwerfen
        return neu
    ab, betrag = geplant
    if ab > heute:
        return None
    alt = _f(data.get(CONF_ABSCHLAG))
    beginn = _parse_date(data.get(CONF_BEGINN))
    plan = abschlag_plan(data)
    stempel = _parse_date(data.get(CONF_ABSCHLAG_AB_DATUM))
    vorher = _f(data.get(CONF_ABSCHLAG_VORHERIGER_WERT))
    zeilen: list[tuple[date, float]] | None = None
    if plan:
        zeilen = [(tag, wert) for tag, wert in plan if tag != ab]
        zeilen.append((ab, betrag))
    elif stempel and vorher and alt and beginn and beginn < stempel < ab:
        # eine frueher von Hand geaenderte Zahlung bleibt erhalten: beides als Verlauf
        zeilen = [(beginn, vorher), (stempel, alt), (ab, betrag)]
    elif alt and alt > 0 and beginn and ab > beginn:
        neu[CONF_ABSCHLAG_AB_DATUM] = ab.isoformat()
        neu[CONF_ABSCHLAG_VORHERIGER_WERT] = alt
    if zeilen is not None:
        zeilen.sort()
        neu[CONF_ABSCHLAG_VERLAUF] = [{"ab": tag.isoformat(), "betrag": round(wert, 6)} for tag, wert in zeilen]
        aktuell = zeilen[-1][1]
    else:
        aktuell = betrag
    if not plan or zeilen is None or zeilen[-1][0] == ab:
        neu[CONF_ABSCHLAG] = aktuell
    return neu


def _abschlag_am(plan: list[tuple[date, float]], abschlag: float, tag: date) -> float:
    """Monatlicher Abschlag, der am `tag` galt. Vor dem ersten Eintrag gilt dessen Betrag; ab dem letzten
    Eintrag der aktuelle Abschlag."""
    gueltig = [i for i, (ab, _betrag) in enumerate(plan) if ab <= tag]
    if not gueltig:
        return plan[0][1]
    i = gueltig[-1]
    return abschlag if i == len(plan) - 1 else plan[i][1]


def _abschlag_aus_plan(
    plan: list[tuple[date, float]], abschlag: float, vergangene_monate: float, beginn: date
) -> float:
    """Bis heute gezahlter Abschlag nach dem Abschlagsverlauf: jeder Betrag gilt fuer die Monate (Tage durch
    30,44, wie sonst auch) zwischen seinem Datum und dem naechsten."""
    grenzen = [max(0.0, (ab - beginn).days / 30.44) for ab, _betrag in plan]
    schnitte = sorted({g for g in grenzen if 0.0 < g < vergangene_monate})
    summe = 0.0
    start = 0.0
    for ende in [*schnitte, vergangene_monate]:
        if ende > start:
            gueltig = [i for i, g in enumerate(grenzen) if g <= start]
            i = gueltig[-1] if gueltig else None
            betrag = plan[0][1] if i is None else (abschlag if i == len(plan) - 1 else plan[i][1])
            summe += betrag * (ende - start)
        start = max(start, ende)
    return summe


def _abschlag_bisher_gezahlt(
    abschlag: float, vergangene_monate: float, beginn: date, data: dict[str, Any]
) -> float:
    """Tatsaechlich bis heute gezahlter Abschlag — beruecksichtigt eine
    Abschlags-Aenderung waehrend der laufenden Vertragslaufzeit (siehe
    config_flow.py::_stamp_abschlag_change), damit ein kuerzlich geaenderter
    Abschlag nicht rueckwirkend auf die Zeit VOR der Aenderung angewendet
    wird (sonst wuerden "Guthaben/Nachzahlung (Bisher)" und "Abschlag
    (Anpassung empfohlen)" faelschlich optimistischer/pessimistischer
    ausfallen, als tatsaechlich gezahlt wurde).
    """
    plan = abschlag_plan(data)
    if plan:  # der Abschlagsverlauf, den der Nutzer eingetragen hat, ersetzt die einzelne Aenderung unten
        return _abschlag_aus_plan(plan, abschlag, vergangene_monate, beginn)
    ab_datum = _parse_date(data.get(CONF_ABSCHLAG_AB_DATUM))
    vorheriger_wert = data.get(CONF_ABSCHLAG_VORHERIGER_WERT)
    # Ein vorheriger Wert von 0 heisst: vorher war kein Abschlag eingetragen (aeltere Staende haben
    # so einen Stempel noch); dann gilt der Betrag fuer die ganze Laufzeit.
    if ab_datum is None or not vorheriger_wert or ab_datum <= beginn:
        return abschlag * vergangene_monate
    monate_alt = (ab_datum - beginn).days / 30.44
    if monate_alt >= vergangene_monate:
        # Aenderung liegt (rechnerisch) noch nicht in der Vergangenheit —
        # konservativ den alten Wert fuer die gesamte bisherige Zeit annehmen.
        return vorheriger_wert * vergangene_monate
    monate_neu = vergangene_monate - monate_alt
    return vorheriger_wert * monate_alt + abschlag * monate_neu


# Umrechnung des Gasverbrauchs in kWh: therm, MBtu und kWh haben einen festen Wert, m³/CCF/ft³ brauchen Brennwert
# und Zustandszahl (Rechnung des Versorgers).
GAS_KWH_FAKTOR = {
    "therm": 29.3071,  # 1 therm = 29.3071 kWh
    "MBtu": 293.071,  # 1 MBtu = 293.071 kWh
    "kWh": 1.0,
}


def gas_kwh_faktor(einheit: str | None, brennwert: float | None, zustandszahl: float | None) -> float | None:
    """Faktor, mit dem der Gasverbrauch in der Einheit des Vertrags zu kWh wird (None: nicht zu berechnen).

    Brennwert und Zustandszahl gelten nur fuer Volumen (m³, CCF, ft³). Bei kWh, therm und MBtu wird nicht mit ihnen
    multipliziert, auch wenn sie im Vertrag stehen (das Formular belegt sie mit 11,0 und 0,95 vor)."""
    if einheit in GAS_KWH_FAKTOR:
        return GAS_KWH_FAKTOR[einheit]
    if brennwert and zustandszahl:
        return brennwert * zustandszahl
    return None


def _f(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def _wasser_einheit(hass: HomeAssistant, entity_id: str | None) -> str:
    state = hass.states.get(entity_id) if entity_id else None
    unit = state.attributes.get("unit_of_measurement") if state else None
    return str(unit or "").strip().lower().replace("m3", "m³")


def _in_einheit(wert: float | None, von: str, nach: str) -> float | None:
    """Rechnet einen Wasserverbrauch von Liter in m³ (oder zurueck) um; sonst unveraendert."""
    if wert is None:
        return None
    if von == "l" and nach == "m³":
        return wert / 1000
    if von == "m³" and nach == "l":
        return wert * 1000
    return wert


def _monate_wert(value: Any) -> int:
    """Monate aus einer optionalen Eingabe (leer, 0 oder ungueltig = 0)."""
    zahl = _f(value)
    return int(zahl) if zahl is not None and zahl > 0 else 0


def _tage_wert(value: Any) -> int:
    """Tage aus einer optionalen Eingabe (leer, 0 oder ungueltig = 0)."""
    return _monate_wert(value)


def _uhrzeit_wert(value: Any) -> time | None:
    """Uhrzeit "HH:MM" oder "HH:MM:SS" aus der Eingabe; leer oder ungueltig = None."""
    if not value:
        return None
    try:
        teile = [int(teil) for teil in str(value).split(":")[:2]]
        return time(teile[0], teile[1])
    except (ValueError, IndexError):
        return None


def _erinnerungstext(vorlage: str, **werte: str) -> str:
    """Setzt die Platzhalter [vertrag], [ende] und [kuendigung_bis] in einen eigenen
    Text ein; alles andere bleibt unveraendert stehen."""
    for name, wert in werte.items():
        vorlage = vorlage.replace("[" + name + "]", wert)
    return vorlage


def _kuendigung_bis(ende: date | None, monate: int, tage: int) -> date | None:
    """Letzter Tag, an dem noch gekuendigt werden kann: Vertragsende minus Frist
    (erst die Monate, dann die Tage); None ohne Ende oder ohne Frist."""
    if ende is None or not (monate or tage):
        return None
    return _minus_months(ende, monate) - timedelta(days=tage)


def _minus_months(d: date, months: int) -> date:
    if not months:
        return d
    index = (d.month - 1) - months
    year = d.year + index // 12
    month = index % 12 + 1
    day = min(d.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def _plus_months(d: date, months: int) -> date:
    return _minus_months(d, -months)


def _uebertrag_summe(data: dict[str, Any], beginn: date | None, heute: date) -> float:
    """Summe der Uebertraege aus der Vorlaufzeit (Einmalposten mit Kennzeichen "uebertrag") in der
    laufenden Laufzeit. Sie gehen in die Prognose zum Vertragsende ein, weil sie den Stand der
    Abrechnung fortschreiben; andere Einmalposten (Bonus, Rechnung) bleiben aussen vor."""
    summe = 0.0
    for item in data.get(CONF_EINMALPOSTEN) or []:
        if not isinstance(item, dict) or not item.get(UEBERTRAG_KENNZEICHEN):
            continue
        betrag = _f(item.get("betrag"))
        tag = _parse_date(item.get("datum"))
        if betrag is None or (tag is not None and tag > heute):
            continue
        if tag is None or beginn is None or tag >= beginn:
            summe += betrag
    return round(summe, 2)


def _einmal_summen(
    data: dict[str, Any], beginn: date | None, heute: date
) -> tuple[list[dict[str, Any]], float, float]:
    """Einmalposten des Vertrags: (Liste, Summe bis heute ueber alle Laufzeiten, Summe bis
    heute in der laufenden Laufzeit). Positiv = Gutschrift, negativ = Rechnung. Ein Posten
    mit Datum in der Zukunft zaehlt erst ab diesem Tag; einer ohne Datum zaehlt sofort."""
    posten: list[dict[str, Any]] = []
    gesamt = 0.0
    laufend = 0.0
    for item in data.get(CONF_EINMALPOSTEN) or []:
        betrag = _f(item.get("betrag")) if isinstance(item, dict) else None
        if betrag is None:
            continue
        tag = _parse_date(item.get("datum"))
        posten.append(
            {
                "bezeichnung": str(item.get("bezeichnung") or "")[:100],
                "betrag": round(betrag, 2),
                "datum": tag.isoformat() if tag else None,
            }
        )
        if item.get(UEBERTRAG_KENNZEICHEN):
            posten[-1][UEBERTRAG_KENNZEICHEN] = True
        for feld in STEUER_POSTEN_FELDER:  # freiwillige Steuerfelder (Panel zeigt sie nur Administratoren)
            if item.get(feld) not in (None, ""):
                posten[-1][feld] = item[feld]
        if tag is not None and tag > heute:
            continue
        # ein Uebertrag aus der Vorlaufzeit ist kein Bonus und keine Rechnung: er zaehlt nur im Saldo der
        # laufenden Laufzeit, nicht in den Kosten ueber alle Laufzeiten
        if not item.get(UEBERTRAG_KENNZEICHEN):
            gesamt += betrag
        if tag is None or beginn is None or tag >= beginn:
            laufend += betrag
    return posten, round(gesamt, 2), round(laufend, 2)



def _abschlag_nach_zahlungen(
    abschlag: float,
    intervall: int,
    beginn: date,
    ende: date | None,
    heute: date,
    data: dict[str, Any],
) -> tuple[float, date | None]:
    """Bis heute tatsaechlich abgebuchte Betraege bei nicht monatlicher Zahlweise (zum Beispiel eine
    Versicherung, die jaehrlich im Voraus bezahlt wird): gezaehlt wird jede Zahlung ab der ersten
    Abbuchung (leer = Vertragsbeginn), nicht ein monatlicher Anteil. Bei monatlicher Zahlung zaehlt
    eine Rate, sobald ihr Monat begonnen hat, auch wenn der Tag im Monat noch aussteht. Gibt auch die naechste Zahlung
    zurueck. Eine Preisaenderung gilt fuer Zahlungen ab ihrem Datum."""
    erste = _parse_date(data.get(CONF_ERSTE_ZAHLUNG)) or beginn
    monat_heute = (heute.year, heute.month)
    ab_datum = _parse_date(data.get(CONF_ABSCHLAG_AB_DATUM))
    vorher = _f(data.get(CONF_ABSCHLAG_VORHERIGER_WERT))
    plan = abschlag_plan(data)
    summe = 0.0
    zahlung = 0
    naechste: date | None = None
    while zahlung < 1200:
        termin = _plus_months(erste, zahlung * intervall)
        if ende is not None and termin > ende:
            break
        if termin > heute and naechste is None:
            naechste = termin
        # Monatliche Zahlung: die Rate zaehlt, sobald ihr Monat begonnen hat (egal, an welchem Tag des
        # Monats sie liegt); sonst zaehlt jede Abbuchung am Tag der Zahlung
        if (intervall == 1 and (termin.year, termin.month) > monat_heute) or (
            intervall != 1 and termin > heute
        ):
            break
        if plan:
            monatlich = _abschlag_am(plan, abschlag, termin)
        else:
            monatlich = vorher if (ab_datum is not None and vorher and termin < ab_datum) else abschlag
        summe += round(monatlich * intervall, 2)
        zahlung += 1
    if naechste is None:  # die naechste Abbuchung nach heute, falls der Vertrag dann noch laeuft
        termin = _plus_months(erste, zahlung * intervall)
        if termin > heute and (ende is None or termin <= ende):
            naechste = termin
    return round(summe, 2), naechste


def _entry_sum_state(entry: dict) -> tuple[float | None, float | None]:
    s = entry.get("sum")
    st = entry.get("state")
    return (float(s) if s is not None else None, float(st) if st is not None else None)


def _verbrauch_letzte_laufzeit_aus_historie(
    historie: Any,
) -> tuple[float, float | None] | None:
    """Eigener (manuell eingetragener) Verbrauch der letzten Laufzeit samt Dauer
    in Monaten, oder None, wenn die Historie keinen solchen Wert hat."""
    if not isinstance(historie, list) or not historie:
        return None
    letzte = historie[-1]
    if not isinstance(letzte, dict) or "verbrauch" not in (letzte.get("eigene") or []):
        return None
    verbrauch = _f(letzte.get("verbrauch"))
    if verbrauch is None or verbrauch <= 0:
        return None
    beginn = _parse_date(letzte.get("beginn"))
    ende = _parse_date(letzte.get("ende"))
    monate = None
    if beginn is not None and ende is not None and ende >= beginn:
        monate = round(((ende - beginn).days + 1) / 30.44, 2)
    return verbrauch, monate


async def _get_historic_value(
    hass: HomeAssistant, entity_id: str, at_date: date
) -> tuple[float | None, float | None]:
    """Liest 'sum' UND rohen 'state' zum Vertragsbeginn aus den Long-Term
    Statistics, als (sum, state)-Tupel.

    'sum' ist reset-sicher (wichtig fuer Sensoren, die bei
    state_class: total_increasing erlaubterweise periodisch zurueckspringen,
    z.B. manche Gaszaehler) und daher normalerweise die bevorzugte Basis. Der
    rohe 'state' wird zusaetzlich mitgeliefert, damit der Aufrufer bei einer
    Anomalie in der 'sum'-Statistik selbst (z.B. ein Baseline-Sprung durch
    einen Recorder-Neustart, siehe CHANGELOG) auf die einfache State-Differenz
    ausweichen kann, wenn kein echter Reset vorliegt (siehe
    _pick_verbrauch_delta()).
    """
    try:
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import (
            statistics_during_period,
        )

        tz = dt_util.get_default_time_zone()
        # Suche ab dem Vortag bis 3 Tage danach um den nächsten verfügbaren Wert zu finden
        start_dt = datetime.combine(at_date - timedelta(days=1), datetime.min.time()).replace(tzinfo=tz)
        end_dt = datetime.combine(at_date + timedelta(days=3), datetime.min.time()).replace(tzinfo=tz)

        instance = get_instance(hass)
        stats = await instance.async_add_executor_job(
            lambda: statistics_during_period(
                hass,
                start_dt,
                end_dt,
                statistic_ids={entity_id},
                period="hour",
                units={},
                types={"sum", "state"},
            )
        )

        entries = stats.get(entity_id, [])
        if entries:
            # Ersten Eintrag am oder nach dem Vertragsbeginn nehmen
            # In HA 2026+ liefert statistics_during_period den start-Wert als
            # Unix-Timestamp (float), nicht als datetime — beide Fälle abdecken
            at_ts = datetime.combine(at_date, datetime.min.time()).replace(tzinfo=tz).timestamp()
            for entry in entries:
                entry_start = entry.get("start")
                if entry_start is None:
                    continue
                # Normalisieren: float (Unix-ts) oder datetime → float
                if isinstance(entry_start, (int, float)):
                    entry_ts = float(entry_start)
                else:
                    entry_ts = entry_start.timestamp()
                if entry_ts >= at_ts:
                    sum_val, state_val = _entry_sum_state(entry)
                    if sum_val is not None:
                        _LOGGER.debug(
                            "Tariffy: LTS-Offset (sum) für %s am %s = %.3f (state=%s)",
                            entity_id, at_date, sum_val, state_val,
                        )
                        return sum_val, state_val
            # Fallback: letzten Eintrag vor Vertragsbeginn nehmen
            for entry in reversed(entries):
                sum_val, state_val = _entry_sum_state(entry)
                if sum_val is not None:
                    _LOGGER.debug(
                        "Tariffy: LTS-Offset (sum, vor Beginn) für %s = %.3f (state=%s)",
                        entity_id, sum_val, state_val,
                    )
                    return sum_val, state_val

        # Kein Eintrag im Suchfenster — frühesten verfügbaren LTS-Wert suchen
        # 730 Tage = 2 Jahre, deckt Sensoren ab die erst lange nach Vertragsbeginn
        # existierten (z.B. neu eingerichtete Zähler)
        stats_all = await instance.async_add_executor_job(
            lambda: statistics_during_period(
                hass,
                end_dt,
                end_dt + timedelta(days=730),
                statistic_ids={entity_id},
                period="hour",
                units={},
                types={"sum", "state"},
            )
        )
        early_entries = stats_all.get(entity_id, [])
        for entry in early_entries:
            sum_val, state_val = _entry_sum_state(entry)
            if sum_val is not None:
                _LOGGER.debug(
                    "Tariffy: Frühester LTS-Offset (sum) für %s = %.3f (Sensor existierte "
                    "noch nicht am Vertragsbeginn, state=%s)",
                    entity_id, sum_val, state_val,
                )
                return sum_val, state_val

    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Tariffy: LTS-Abfrage für %s fehlgeschlagen: %s", entity_id, err)
    return None, None


# Prognose-Methoden aus der Historie: Anzahl der Vorjahre, ueber die gemittelt wird
_HISTORIE_JAHRE = {PROGNOSE_HISTORIE: 1, PROGNOSE_HISTORIE_2: 2, PROGNOSE_HISTORIE_3: 3}


async def _get_summe_am_tag(hass: HomeAssistant, entity_id: str, tag: date) -> float | None:
    """'sum' der Langzeitstatistik am Anfang von `tag` (erster Stundeneintrag dieses Tages).

    Strikt: gibt es an diesem Tag keinen Eintrag, kommt None zurueck. Anders als _get_historic_value() wird
    nicht auf einen spaeteren Tag ausgewichen, denn die Prognose aus dem Vorjahr braucht genau diese Tage.
    Wirft nie."""
    try:
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import (
            statistics_during_period,
        )

        tz = dt_util.get_default_time_zone()
        start_dt = datetime.combine(tag, datetime.min.time()).replace(tzinfo=tz)
        end_dt = datetime.combine(tag + timedelta(days=1), datetime.min.time()).replace(tzinfo=tz)
        stats = await get_instance(hass).async_add_executor_job(
            lambda: statistics_during_period(
                hass, start_dt, end_dt, statistic_ids={entity_id}, period="hour", units={}, types={"sum"}
            )
        )
        for entry in stats.get(entity_id, []):
            wert = _entry_sum_state(entry)[0]
            if wert is not None:
                return wert
    except Exception as err:  # noqa: BLE001
        _LOGGER.debug("Tariffy: Statistik-Summe fuer %s am %s nicht lesbar: %s", entity_id, tag, err)
    return None


async def _get_first_stat_day(hass: HomeAssistant, entity_id: str, seit: date) -> date | None:
    """Der erste Tag ab `seit`, fuer den der Zaehler eine Langzeitstatistik (Summe) hat; None ohne. Wirft nie."""
    try:
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import statistics_during_period

        tz = dt_util.get_default_time_zone()
        start = datetime.combine(seit, datetime.min.time()).replace(tzinfo=tz)
        stats = await get_instance(hass).async_add_executor_job(
            lambda: statistics_during_period(
                hass, start, None, statistic_ids={entity_id}, period="day", units={}, types={"sum", "state"}
            )
        )
        for entry in stats.get(entity_id, []):
            s, _t = _entry_sum_state(entry)
            ts = entry.get("start")
            if s is None or ts is None:
                continue
            moment = datetime.fromtimestamp(float(ts), tz) if isinstance(ts, (int, float)) else ts.astimezone(tz)
            return moment.date()
    except Exception:  # noqa: BLE001 - ohne Statistik gibt es nur einen Hinweis
        _LOGGER.debug("Tariffy: keine Statistik fuer %s", entity_id, exc_info=True)
    return None


async def _get_latest_sum(hass: HomeAssistant, entity_id: str) -> tuple[float | None, float | None]:
    """Liest den neuesten verfügbaren kumulierten 'sum'-Wert UND den dazu
    gehörigen rohen 'state' aus den Long-Term Statistics, als (sum, state)-
    Tupel — siehe _get_historic_value() für den Grund, warum beide gebraucht
    werden.
    """
    try:
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import (
            statistics_during_period,
        )

        instance = get_instance(hass)
        end_dt = dt_util.now()
        start_dt = end_dt - timedelta(days=3)
        stats = await instance.async_add_executor_job(
            lambda: statistics_during_period(
                hass,
                start_dt,
                end_dt,
                statistic_ids={entity_id},
                period="hour",
                units={},
                types={"sum", "state"},
            )
        )
        entries = stats.get(entity_id, [])
        for entry in reversed(entries):
            sum_val, state_val = _entry_sum_state(entry)
            if sum_val is not None:
                return sum_val, state_val
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Tariffy: aktueller Sum-Wert für %s fehlgeschlagen: %s", entity_id, err)
    return None, None


# Zaehler, die in Wh oder MWh statt kWh melden (z. B. Tasmota-Lesekopf): der Verbrauch wird in kWh
# gerechnet. Andere Einheiten bleiben unveraendert (Faktor 1).
_ENERGIE_FAKTOR = {"wh": 0.001, "mwh": 1000.0}


async def _einheit_faktor(hass: HomeAssistant, entity_id: str | None) -> float:
    """Faktor, der den Verbrauch eines Zaehlers in kWh umrechnet: 0.001 bei Wh, 1000 bei MWh, sonst 1.
    Die Einheit steht am Live-Zustand; fehlt er (z. B. kurz nach dem Start), gilt die Einheit der
    Langzeitstatistik. Wirft nie."""
    if not entity_id:
        return 1.0
    unit = None
    state = hass.states.get(entity_id)
    if state is not None:
        unit = state.attributes.get("unit_of_measurement")
    if not unit:
        try:
            from homeassistant.components.recorder import get_instance
            from homeassistant.components.recorder.statistics import get_metadata

            instance = get_instance(hass)
            meta = await instance.async_add_executor_job(
                lambda: get_metadata(hass, statistic_ids={entity_id})
            )
            if entity_id in meta:
                unit = meta[entity_id][1].get("statistics_unit_of_measurement")
        except Exception:  # noqa: BLE001 - ohne Einheit bleibt es bei kWh
            unit = None
    return _ENERGIE_FAKTOR.get(str(unit or "").strip().lower(), 1.0)


def _pick_verbrauch_delta(
    aktuell_sum: float | None,
    offset_sum: float | None,
    aktuell_state: float | None,
    offset_state: float | None,
    faktor: float = 1.0,
) -> float | None:
    """Waehlt zwischen dem reset-sicheren 'sum'-Delta und dem einfachen
    rohen State-Delta. Bevorzugt bewusst das State-Delta, sobald der
    aktuelle Zustand nicht unter den Zustand bei Vertragsbeginn gefallen
    ist -- das ist der Normalfall (kein Reset), und macht die Berechnung
    robust gegenueber Anomalien in der Recorder-'sum'-Statistik selbst
    (z.B. ein Baseline-Sprung nach einem HA-Neustart, bei dem der rohe
    Zaehlerstand durchgehend korrekt blieb, die 'sum'-Statistik aber ploetzlich
    einen unplausiblen Sprung machte). Ist der Zustand dagegen gefallen (ein
    echter Reset, z.B. bei manchen Gaszaehlern ueblich), ist das 'sum'-Delta
    weiterhin die einzig korrekte Wahl, da es Resets bereits aufsummiert."""
    # `faktor` rechnet die Einheit des Zaehlers in kWh um (Wh, MWh), vor dem Runden
    if aktuell_state is not None and offset_state is not None and aktuell_state >= offset_state:
        return round((aktuell_state - offset_state) * faktor, 2)
    if aktuell_sum is not None and offset_sum is not None:
        return round((aktuell_sum - offset_sum) * faktor, 2)
    return None


async def _get_average_price(
    hass: HomeAssistant, entity_id: str, start: datetime, end: datetime
) -> float | None:
    """Liest den mittleren Sensorwert (z.B. Boersen-/Spotpreis eines
    dynamischen Stromtarifs) ueber den angegebenen Zeitraum aus den
    Long-Term Statistics ('mean'). Gibt None zurueck, wenn (noch) keine
    Statistik vorliegt — der Aufrufer faellt dann auf den manuell
    eingegebenen Arbeitspreis zurueck."""
    try:
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import (
            statistics_during_period,
        )

        instance = get_instance(hass)
        stats = await instance.async_add_executor_job(
            lambda: statistics_during_period(
                hass, start, end,
                statistic_ids={entity_id},
                period="hour",
                units={},
                types={"mean"},
            )
        )
        means = [
            entry["mean"] for entry in stats.get(entity_id, [])
            if entry.get("mean") is not None
        ]
        if means:
            return sum(means) / len(means)
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning(
            "Tariffy: Durchschnittspreis-Abfrage für %s fehlgeschlagen: %s",
            entity_id, err,
        )
    return None


async def _get_price_stats(
    hass: HomeAssistant,
    price_id: str,
    consumption_id: str | None,
    start: datetime,
    end: datetime,
) -> tuple[float | None, float | None]:
    """Preis eines dynamischen Tarifs aus den stuendlichen Statistiken, als
    (einfacher Mittelwert, verbrauchsgewichteter Mittelwert).

    Der Preis je Stunde ist der Statistik-'mean'; fehlt er (viele Preissensoren
    haben keine state_class 'measurement'), der Stunden-'state'. Gewichtet wird
    mit dem 'change' der Statistik des Verbrauchssensors; ohne Verbrauchsdaten
    ist der zweite Wert None und der Aufrufer nimmt den einfachen Mittelwert."""
    try:
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import (
            statistics_during_period,
        )

        ids = {price_id} | ({consumption_id} if consumption_id else set())
        stats = await get_instance(hass).async_add_executor_job(
            lambda: statistics_during_period(
                hass, start, end,
                statistic_ids=ids,
                period="hour",
                units={},
                types={"mean", "state", "change"},
            )
        )
        preise: dict[Any, float] = {}
        for entry in stats.get(price_id, []):
            wert = entry.get("mean")
            if wert is None:
                wert = entry.get("state")
            if wert is not None and entry.get("start") is not None:
                preise[entry["start"]] = float(wert)
        if not preise:
            return None, None
        einfach = sum(preise.values()) / len(preise)
        gewichtet: float | None = None
        if consumption_id:
            summe = 0.0
            kosten = 0.0
            for entry in stats.get(consumption_id, []):
                menge = entry.get("change")
                preis = preise.get(entry.get("start"))
                if menge is None or preis is None or menge <= 0:
                    continue
                summe += menge
                kosten += menge * preis
            if summe > 0:
                gewichtet = kosten / summe
        return einfach, gewichtet
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning(
            "Tariffy: Preis-Statistik für %s fehlgeschlagen: %s", price_id, err
        )
    return None, None


# Die ersten Tage einer Laufzeit, in denen die Hochrechnung den laufenden Tag anteilig mitzaehlt.
HOCHRECHNUNG_ANFANG_TAGE = 14

# Mindestanteil der Kosten-Stunden des Anbieters, fuer die auch der Zaehler einen Wert hat.
# Darunter (Zaehler erst spaeter eingerichtet, lange Recorder-Luecke) passt der Preis nicht.
KOSTEN_MIN_ABDECKUNG = 0.8
# Spielraum der Plausibilitaetspruefung Monatsverbrauch <= Verbrauch seit Vertragsbeginn
# (beide kommen aus Statistiken mit leicht verschiedenen Zeitpunkten)
MONAT_TOLERANZ_KWH = 0.5
MONAT_TOLERANZ_ANTEIL = 0.01


def _entry_ts(entry: dict[str, Any]) -> float | None:
    """Beginn eines Statistik-Eintrags als Unix-Zeitstempel (HA 2026+: float, aelter: datetime)."""
    start = entry.get("start")
    if start is None:
        return None
    if isinstance(start, (int, float)):
        return float(start)
    return start.timestamp()


def _preis_aus_kosten(
    kosten: list[dict[str, Any]], verbrauch: list[dict[str, Any]]
) -> tuple[float, float] | None:
    """Preis je kWh aus der Kosten-Statistik des Anbieters (z. B. Tibber: was jede Stunde
    wirklich gekostet hat) und dem eigenen Zaehler: Summe(Kosten) / Summe(kWh), nur ueber
    die Stunden, fuer die der Anbieter schon Kosten geliefert hat (Tibber liefert mit
    einigen Stunden Verzoegerung). Das ist genau der Preis der Rechnung, auch bei
    Viertelstundenpreisen. Gibt (Preis, Abdeckung 0..1) zurueck oder None.
    Abdeckung = Anteil der Kosten-Stunden, fuer die auch der Zaehler einen Wert hat."""
    kosten_je_stunde: dict[float, float] = {}
    for entry in kosten:
        ts = _entry_ts(entry)
        change = entry.get("change")
        if ts is not None and change is not None:
            kosten_je_stunde[ts] = float(change)
    if not kosten_je_stunde:
        return None
    summe_kosten = menge = 0.0
    stunden = 0
    for entry in verbrauch:
        ts = _entry_ts(entry)
        change = entry.get("change")
        if ts is None or change is None or ts not in kosten_je_stunde:
            continue
        stunden += 1
        kwh = float(change)
        if kwh <= 0:
            continue
        summe_kosten += kosten_je_stunde[ts]
        menge += kwh
    # Kosten 0 (der Anbieter hat noch nichts geliefert, die Statistik steht auf Nullen) waeren
    # ein Preis von 0: dann lieber Preissensor oder Vertragspreis
    if menge <= 0 or summe_kosten <= 0:
        return None
    return summe_kosten / menge, stunden / len(kosten_je_stunde)


async def _get_price_from_costs(
    hass: HomeAssistant,
    kosten_id: str,
    verbrauch_id: str,
    start: datetime,
    end: datetime,
) -> tuple[float, float] | None:
    """Liest die Kosten-Statistik des Anbieters und den Zaehler stundenweise ('change')
    und bildet daraus den echten Preis je kWh, siehe _preis_aus_kosten(). Gibt None
    zurueck, wenn das nicht geht -- der Aufrufer nimmt dann Preissensor oder Vertragspreis."""
    try:
        from homeassistant.components.recorder import get_instance
        from homeassistant.components.recorder.statistics import (
            statistics_during_period,
        )

        instance = get_instance(hass)
        stats = await instance.async_add_executor_job(
            lambda: statistics_during_period(
                hass, start, end,
                statistic_ids={kosten_id, verbrauch_id},
                period="hour",
                units={},
                types={"change"},
            )
        )
        faktor = await _einheit_faktor(hass, verbrauch_id)
        verbrauch = [
            {**entry, "change": entry["change"] * faktor}
            for entry in stats.get(verbrauch_id, [])
            if entry.get("change") is not None
        ]
        return _preis_aus_kosten(stats.get(kosten_id, []), verbrauch)
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning(
            "Tariffy: Preis aus Kosten-Statistik %s fehlgeschlagen: %s", kosten_id, err,
        )
    return None



def _ablesung_geaendert(eintrag: dict[str, Any], ablesung: Any) -> bool:
    """True, wenn die Jahresablesung eines gebuchten Jahres nicht mehr zu dessen gespeicherter Ablesung passt."""
    if not ablesung:
        return False  # eine entfernte Ablesung rechnet ein gebuchtes Jahr nicht rueckwirkend neu (wie bisher)
    stand = eintrag.get("ablesung_stand")
    return (
        eintrag.get("ablesung_datum") != ablesung[0].isoformat()
        or not isinstance(stand, (int, float))
        or abs(float(stand) - round(float(ablesung[1]), 2)) > 0.005
    )

class TariffyCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Hält Vertragsdaten aktuell, schaltet Tarife und erinnert an Kündigungen."""

    def __init__(self, hass: HomeAssistant, entry: "TariffyConfigEntry") -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=entry.title,
            update_interval=SCAN_INTERVAL,
        )
        self.entry = entry
        self._verbrauch_offset: float | None = None
        self._verbrauch_offset_state: float | None = None
        self._verbrauch_offset_date: date | None = None
        # Niedertarif-Register beim Zweizaehlertarif (SPARTE_ELECTRICITY_HT_NT)
        # -- eigener Cache, unabhaengig vom Hochtarif-Register oben.
        self._verbrauch_offset_nt: float | None = None
        self._verbrauch_offset_state_nt: float | None = None
        self._verbrauch_offset_date_nt: date | None = None
        # Aussenzaehler eines Wasservertrags: Offset je Sensor (Datum, sum, state)
        self._aussen_offsets: dict[str, tuple[date, float, float | None]] = {}
        self._gutschrift_cache: dict[tuple[Any, ...], float] = {}
        # (sum, state) eines Zaehlers an einem vergangenen Tag (Preisverlauf): aendert sich nicht mehr
        self._tag_staende: dict[tuple[str, date], tuple[float, float | None]] = {}
        # Stand des Zaehlers am Beginn des laufenden Monats (Strom ohne Abschlag)
        self._monat_offsets: dict[tuple[str, date], tuple[float | None, float | None]] = {}
        # Statistik-Summen vergangener Tage (aendern sich nicht mehr) fuer die Prognose aus der Historie
        self._summen_vorjahr: dict[tuple[str, date], float] = {}
        # PV-Autarkie: Monatsverbraeuche des Vorjahres je (Sensor, Monatsbeginn); Vergangenes aendert sich nicht
        self._pv_monate: dict[tuple[str, date], float] = {}
        self._pv_mittelwerte: dict[tuple[str, date], float] = {}
        # Fuer den Diagnose-Download und die Warnung im Log: wie der
        # Verbrauch beim letzten Update ermittelt wurde (siehe diagnostics.py).
        self.verbrauch_diag: dict[str, Any] = {}
        self._verbrauch_war_unbekannt = False

        async def _startup_refresh(_event: Any = None) -> None:
            """Refresh nach HA-Start, damit LTS-Daten verfügbar sind."""
            if entry.data.get(CONF_VERBRAUCH_SENSOR):
                await self.async_refresh()

        if hass.is_running:
            # Setup/Reload passiert nach dem eigentlichen HA-Start (z.B. Optionen
            # geaendert, Integration neu geladen) -- EVENT_HOMEASSISTANT_STARTED
            # feuert dann nicht erneut, also direkt refreshen statt zu warten.
            hass.async_create_task(_startup_refresh())
        else:
            # Bewusst NICHT ueber entry.async_on_unload() nachverfolgt: ein
            # "listen_once"-Listener entfernt sich nach dem einmaligen Feuern
            # automatisch selbst. Wuerde man ihn trotzdem in async_on_unload
            # registrieren, versucht ein spaeteres Neuladen/Entladen -- nachdem
            # das Event laengst gefeuert und der Listener sich schon selbst
            # entfernt hat -- ihn ein zweites Mal zu entfernen und wirft
            # "Unable to remove unknown job listener".
            hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, _startup_refresh)

        async def _midnight_refresh(_now: Any) -> None:
            """Prueft den Tarifwechsel exakt bei Datumswechsel, nicht erst
            beim naechsten 6h-Poll."""
            await self.async_refresh()

        entry.async_on_unload(
            async_track_time_change(hass, _midnight_refresh, hour=0, minute=0, second=1)
        )

        # Eigene Uhrzeit der Kuendigungs-Erinnerung: zu dieser Minute neu rechnen, damit
        # sie puenktlich kommt und nicht erst beim naechsten 6h-Poll.
        uhrzeit = _uhrzeit_wert(entry.data.get(CONF_ERINNERUNG_UHRZEIT))
        if uhrzeit is not None:
            entry.async_on_unload(
                async_track_time_change(
                    hass, _midnight_refresh, hour=uhrzeit.hour, minute=uhrzeit.minute, second=5
                )
            )

    @property
    def _notification_id(self) -> str:
        return f"{NOTIFY_ID_PREFIX}{self.entry.entry_id}"

    @property
    def _abschlag_notification_id(self) -> str:
        return f"{NOTIFY_ID_ABSCHLAG_PREFIX}{self.entry.entry_id}"

    # ------------------------------------------------------------- Historie
    def _historie_eintrag(self, heute: date) -> dict[str, Any]:
        """Die auslaufende Laufzeit als Eintrag der Vertragshistorie.

        Nur Werte, die das Panel ohnehin zeigt (keine Kunden- oder
        Zaehlernummern). Die Summen stammen aus der letzten Berechnung."""
        alt = self.entry.data
        d = self.data or {}
        kredit = alt.get(CONF_SPARTE) == SPARTE_LOAN

        def _zahl(wert: Any) -> float | None:
            zahl = _f(wert)
            return round(zahl, 2) if zahl is not None else None

        def _zahl6(wert: Any) -> float | None:
            zahl = _f(wert)
            return round(zahl, 6) if zahl is not None else None

        return {
            "sparte": alt.get(CONF_SPARTE),
            "anbieter": alt.get(CONF_ANBIETER),
            "tarif": alt.get(CONF_TARIF),
            "beginn": alt.get(CONF_BEGINN),
            "ende": alt.get(CONF_ENDE) or heute.isoformat(),
            "arbeitspreis": _f(alt.get(CONF_ARBEITSPREIS)),
            "grundpreis": _f(alt.get(CONF_GRUNDPREIS)),
            # ohne Abschlag (monatliche Abrechnung) gab es keinen Abschlag, auch keine 0
            "abschlag": (
                None
                if alt.get(CONF_OHNE_ABSCHLAG) and alt.get(CONF_SPARTE) == SPARTE_ELECTRICITY
                else _f(alt.get(CONF_ABSCHLAG))
            ),
            "kosten": _zahl(d.get("kredit_gezahlt") if kredit else d.get("kosten_bisher")),
            "abschlag_gezahlt": _zahl(d.get("abschlag_bisher_gezahlt")),
            "saldo": _zahl(d.get("guthaben_bisher")),
            "verbrauch": _zahl(d.get("verbrauch_bisher")),
            "abgeschlossen": heute.isoformat(),
            # weitere Preise je Einheit fuer die Preisentwicklung im Panel (#149): bei Wasser der Abwasserpreis,
            # beim Zweizaehlertarif der Niedertarif-Preis; nur wenn es sie gibt
            **{
                key: preis
                for key, preis in (
                    ("arbeitspreis_abwasser", _zahl6(d.get("arbeitspreis_abwasser")) if alt.get(CONF_SPARTE) == WASSER_SPARTE else None),
                    ("arbeitspreis_nt", _f(alt.get(CONF_ARBEITSPREIS_NT)) if alt.get(CONF_SPARTE) == SPARTE_ELECTRICITY_HT_NT else None),
                )
                if preis is not None
            },
            **(
                {
                    "kredit_summe": _zahl(alt.get(CONF_KREDIT_SUMME)),
                    "sollzins": _f(alt.get(CONF_SOLLZINS)),
                    "effektivzins": _f(alt.get(CONF_EFFEKTIVZINS)),
                    "restschuld": _zahl(d.get("kredit_restschuld")),
                    "zinsen": _zahl(d.get("kredit_zinsen_bisher")),
                }
                if kredit
                else {}
            ),
        }

    def _gesamtkosten(
        self,
        data: dict[str, Any],
        beginn: date | None,
        kosten_bisher: float | None,
        abschlag_bisher: float | None,
        archiviert: bool,
        einmal: float = 0.0,
    ) -> dict[str, Any]:
        """Kosten ueber alle Laufzeiten des Vertrags: die frueheren aus der Historie plus die
        laufende. Bei einem archivierten Vertrag steht die letzte Laufzeit schon in der Historie
        (das Archivieren legt sie dort ab), sie wird nicht doppelt gezaehlt."""
        historie = list(data.get(CONF_HISTORIE) or [])
        summe = 0.0
        vollstaendig = True
        beginne: list[date] = []
        for term in historie:
            kosten = _f(term.get("kosten"))
            if kosten is None:
                kosten = _f(term.get("abschlag_gezahlt"))
            if kosten is None:
                vollstaendig = False
            else:
                summe += kosten
            fruehester = _parse_date(term.get(CONF_BEGINN))
            if fruehester is not None:
                beginne.append(fruehester)
        laufzeiten = len(historie)
        if not archiviert:
            laufzeiten += 1
            laufende = kosten_bisher if kosten_bisher is not None else abschlag_bisher
            if laufende is None:
                vollstaendig = False
            else:
                summe += laufende
            if beginn is not None:
                beginne.append(beginn)
        summe -= einmal  # Bonus (positiv) senkt, Rechnung (negativ) erhoeht die Kosten
        return {
            "kosten_gesamt": round(summe, 2) if (summe or vollstaendig) else None,
            "kosten_gesamt_vollstaendig": vollstaendig,
            "laufzeiten_anzahl": laufzeiten,
            "seit": min(beginne) if beginne else None,
        }

    async def async_archive(self) -> None:
        """Archiviert den abgelaufenen Vertrag: ein Merker plus die letzte Laufzeit
        als Historien-Eintrag. Nichts wird geloescht, alle Entitaeten bleiben."""
        await self._dismiss_notifications()
        heute = dt_util.now().date()
        historie = list(self.entry.data.get(CONF_HISTORIE) or [])
        historie.append({**self._historie_eintrag(heute), "archiviert": True})
        self.hass.config_entries.async_update_entry(
            self.entry,
            data={
                **self.entry.data,
                CONF_ARCHIVIERT: heute.isoformat(),
                CONF_HISTORIE: historie[-HISTORIE_MAX:],
            },
        )
        # sofort neu berechnen (async_request_refresh waere entprellt)
        await self.async_refresh()

    async def async_restore(self) -> None:
        """Holt einen archivierten Vertrag zurueck."""
        data = dict(self.entry.data)
        data.pop(CONF_ARCHIVIERT, None)
        historie = list(data.get(CONF_HISTORIE) or [])
        for position in range(len(historie) - 1, -1, -1):
            if historie[position].get("archiviert"):
                del historie[position]  # der Eintrag, den das Archivieren angelegt hat
                break
        if historie:
            data[CONF_HISTORIE] = historie
        else:
            data.pop(CONF_HISTORIE, None)
        self.hass.config_entries.async_update_entry(self.entry, data=data)
        await self.async_refresh()

    async def _dismiss_notifications(self) -> None:
        for notification_id in (self._notification_id, self._abschlag_notification_id):
            await self.hass.services.async_call(
                "persistent_notification",
                "dismiss",
                {"notification_id": notification_id},
                blocking=True,
            )

    # -------------------------------------------------------------- Wechsel
    def _switch_now(self, verbrauch_letzte: float | None = None) -> None:
        nxt = dict(self.entry.options)
        if not nxt:
            return
        historie = list(self.entry.data.get(CONF_HISTORIE) or [])
        if not self.entry.data.get(CONF_ARCHIVIERT):  # sonst steht die Laufzeit schon drin
            eintrag = self._historie_eintrag(dt_util.now().date())
            # Die alte Laufzeit endet am Tag vor dem Wechsel, auch wenn ihr eingetragenes Vertragsende
            # spaeter liegt (zum Beispiel weil der Folgevertrag frueher beginnt, #140)
            neuer_beginn = _parse_date(nxt.get(NEXT_PREFIX + CONF_BEGINN))
            alt_ende = _parse_date(self.entry.data.get(CONF_ENDE))  # ohne Ende bleibt es beim Wechseltag
            alt_beginn = _parse_date(eintrag.get("beginn"))
            if neuer_beginn is not None and alt_ende is not None and alt_ende >= neuer_beginn:
                gekappt = neuer_beginn - timedelta(days=1)
                if alt_beginn is None or gekappt >= alt_beginn:
                    eintrag["ende"] = gekappt.isoformat()
            historie.append(eintrag)
        new_data: dict[str, Any] = {
            CONF_HISTORIE: historie[-HISTORIE_MAX:],
            CONF_SPARTE: self.entry.data.get(CONF_SPARTE),
            CONF_ERINNERUNG_MONATE: self.entry.data.get(CONF_ERINNERUNG_MONATE, "0"),
            # PV-Autarkie: die Sensoren des Hauses bleiben beim Wechsel angeschlossen
            **{
                key: self.entry.data[key]
                for key in (
                    CONF_PV_AUTARKIE,
                    CONF_PROGNOSE_METHODE,
                    CONF_PROGNOSE_PROFIL,
                    CONF_GESAMTVERBRAUCH_SENSOR,
                    CONF_GESAMTVERBRAUCH_SENSOR_NT,
                    CONF_AUTARKIE_SENSOR,
                    CONF_AUTARKIE_MANUELL,
                )
                if self.entry.data.get(key) not in (None, "")
            },
            # Leasing: Fahrzeug und Kilometerregeln bleiben beim Wechsel; Kilometerstand bei Beginn und von Hand gehoeren zur alten Laufzeit
            **(
                {
                    key: self.entry.data[key]
                    for key in (
                        CONF_KENNZEICHEN,
                        CONF_KM_SENSOR,
                        CONF_KM_PRO_JAHR,
                        CONF_KM_GESAMT,
                        CONF_KM_TOL_OBEN,
                        CONF_KM_TOL_UNTEN,
                        CONF_PREIS_MEHRKM,
                        CONF_PREIS_MINDERKM,
                    )
                    if self.entry.data.get(key) not in (None, "")
                }
                if self.entry.data.get(CONF_SPARTE) == SPARTE_LEASING
                else {}
            ),
            # das eigene Icon gehoert zum Vertrag
            **({CONF_ICON: self.entry.data[CONF_ICON]} if self.entry.data.get(CONF_ICON) else {}),
            # die Gruppe (gemeinsame Kostenuebersicht im Panel) gehoert zum Vertrag und bleibt beim Wechsel
            **({CONF_GRUPPE: self.entry.data[CONF_GRUPPE]} if self.entry.data.get(CONF_GRUPPE) else {}),
            # die Steuer-Markierung (Thema, Prozent) gehoert zum Vertrag und bleibt beim Wechsel
            **({CONF_STEUER: self.entry.data[CONF_STEUER]} if self.entry.data.get(CONF_STEUER) else {}),
            # Einmalposten gehoeren zum Vertrag (auch in die Gesamtkosten ueber alle Laufzeiten)
            **(
                {CONF_EINMALPOSTEN: self.entry.data[CONF_EINMALPOSTEN]}
                if self.entry.data.get(CONF_EINMALPOSTEN)
                else {}
            ),
            # die Aussenzaehler bleiben angeschlossen; ihr Startwert gehoerte zum alten Vertrag
            **(
                {
                    CONF_AUSSENZAEHLER: [
                        {key: value for key, value in zaehler.items() if key != "start_wert"}
                        for zaehler in self.entry.data[CONF_AUSSENZAEHLER]
                    ]
                }
                if self.entry.data.get(CONF_AUSSENZAEHLER)
                else {}
            ),
            # die Erinnerung haengt an der Kuendigungsfrist: sie bleibt beim Wechsel erhalten
            **{
                key: self.entry.data[key]
                for key in (
                    CONF_KUENDIGUNGSFRIST,
                    CONF_KUENDIGUNGSFRIST_TAGE,
                    CONF_ERINNERUNG_TITEL,
                    CONF_ERINNERUNG_TEXT,
                    CONF_ERINNERUNG_UHRZEIT,
                )
                if self.entry.data.get(key) not in (None, "")
            },
            CONF_NOTIFY_TARGET: self.entry.data.get(CONF_NOTIFY_TARGET),
        }
        for feld in BASIS_FELDER:
            wert = nxt.get(NEXT_PREFIX + feld)
            new_data[feld] = wert if wert not in (None, "") else self.entry.data.get(feld)
        if new_data.get(CONF_ZAHLWEISE) is None:  # Verbrauchsvertraege haben keine Zahlweise
            new_data.pop(CONF_ZAHLWEISE, None)
        # Gutschrift je kWh (Issue 215): der Sensor bleibt angeschlossen, der zuletzt geltende Satz gilt ab dem
        # neuen Beginn weiter (der Verlauf und der Startwert gehoerten zur alten Laufzeit)
        if self.entry.data.get(CONF_GUTSCHRIFT_SENSOR):
            new_data[CONF_GUTSCHRIFT_SENSOR] = self.entry.data[CONF_GUTSCHRIFT_SENSOR]
            alte_saetze = gutschrift.zeilen(self.entry.data)
            neuer_beginn = _parse_date(new_data.get(CONF_BEGINN))
            if alte_saetze and neuer_beginn is not None:
                heute = dt_util.now().date()
                geltend = [z for z in alte_saetze if z[0] <= heute] or alte_saetze[:1]
                new_data[CONF_GUTSCHRIFT_VERLAUF] = [{"ab": neuer_beginn.isoformat(), "satz": geltend[-1][1]}]
        # Auf Wunsch den Saldo (Guthaben/Nachzahlung) der Vorlaufzeit mitnehmen: ein Einmalposten "Uebertrag"
        # mit Datum des neuen Beginns. Es ist derselbe Wert, der in der Historie als Saldo steht. Der Posten
        # gleicht sich aus, wenn die Jahres- oder Endrechnung als Einmalposten erfasst wird.
        if nxt.get(NEXT_PREFIX + CONF_SALDO_UEBERNEHMEN):
            saldo = _f((self.data or {}).get("guthaben_bisher"))
            neuer_beginn = _parse_date(new_data.get(CONF_BEGINN))
            if saldo is not None and abs(saldo) >= 0.005 and neuer_beginn is not None:
                englisch = str(getattr(self.hass.config, "language", "") or "").lower().startswith("en")
                new_data[CONF_EINMALPOSTEN] = [
                    *(new_data.get(CONF_EINMALPOSTEN) or []),
                    {
                        "bezeichnung": "Carry-over from the previous term" if englisch else "Übertrag aus der Vorlaufzeit",
                        "betrag": round(saldo, 2),
                        "datum": neuer_beginn.isoformat(),
                        UEBERTRAG_KENNZEICHEN: True,
                    },
                ]
        # Verbrauch der letzten Laufzeit einfrieren — inkl. ihrer tatsächlichen
        # Dauer in Monaten, damit empfohlener_abschlag nicht von einem festen
        # 12-Monats-Jahr ausgehen muss.
        alte_laufzeit_monate: float | None = None
        alte_beginn = _parse_date(self.entry.data.get(CONF_BEGINN))
        if alte_beginn is not None:
            heute = dt_util.now().date()
            alte_laufzeit_monate = round((heute - alte_beginn).days / 30.44, 2)
        if verbrauch_letzte is not None:
            new_data[CONF_VERBRAUCH_LETZTE_LAUFZEIT] = verbrauch_letzte
            if alte_laufzeit_monate is not None:
                new_data[CONF_VERBRAUCH_LETZTE_LAUFZEIT_MONATE] = alte_laufzeit_monate
        elif self.entry.data.get(CONF_VERBRAUCH_LETZTE_LAUFZEIT) is not None:
            new_data[CONF_VERBRAUCH_LETZTE_LAUFZEIT] = self.entry.data[CONF_VERBRAUCH_LETZTE_LAUFZEIT]
            if self.entry.data.get(CONF_VERBRAUCH_LETZTE_LAUFZEIT_MONATE) is not None:
                new_data[CONF_VERBRAUCH_LETZTE_LAUFZEIT_MONATE] = self.entry.data[CONF_VERBRAUCH_LETZTE_LAUFZEIT_MONATE]
        _LOGGER.info(
            "Tariffy '%s': automatischer Wechsel zu '%s' (%s) — Verbrauch letzte Laufzeit: %s",
            self.entry.title,
            new_data.get(CONF_ANBIETER),
            new_data.get(CONF_TARIF),
            verbrauch_letzte,
        )
        # Offset zurücksetzen — neuer Vertrag, neuer Startpunkt
        self._verbrauch_offset = None
        self._verbrauch_offset_state = None
        self._verbrauch_offset_date = None
        self._verbrauch_offset_nt = None
        self._verbrauch_offset_state_nt = None
        self._verbrauch_offset_date_nt = None
        self._aussen_offsets = {}
        self._gutschrift_cache = {}
        self._tag_staende = {}
        self.hass.config_entries.async_update_entry(
            self.entry, data=new_data, options={}
        )
        # Which sensors exist (night rate, tiered, ...) is decided once when the
        # entry is set up, so the new contract may need a different set. Reload
        # like the removed update listener did on every entry change.
        self.hass.config_entries.async_schedule_reload(self.entry.entry_id)

    async def async_force_switch(self) -> None:
        verbrauch_letzte = await self._verbrauch_letzte_laufzeit_jetzt()
        self._switch_now(verbrauch_letzte)

    # ------------------------------------------------------------ Kündigung
    async def async_confirm_kuendigung(self) -> None:
        await self.hass.services.async_call(
            "persistent_notification",
            "dismiss",
            {"notification_id": self._notification_id},
            blocking=True,
        )
        self.hass.config_entries.async_update_entry(
            self.entry,
            data={**self.entry.data, CONF_KUENDIGUNG_BESTAETIGT: True},
        )
        await self.async_request_refresh()

    async def _send_notify(self, title: str, message: str) -> None:
        target = self.entry.data.get(CONF_NOTIFY_TARGET)
        if not target:
            return
        try:
            await self.hass.services.async_call(
                "notify", target, {"title": title, "message": message}
            )
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("notify.%s nicht erreichbar (%s)", target, err)

    async def _handle_reminder(
        self, aktiv: bool, ende: date | None, data: dict[str, Any]
    ) -> None:
        if not aktiv:
            return
        # Eigene Uhrzeit: vorher bleibt die Erinnerung stumm (und wird zu dieser Zeit
        # durch eine Aktualisierung ausgeloest, siehe __init__).
        uhrzeit = _uhrzeit_wert(data.get(CONF_ERINNERUNG_UHRZEIT))
        if uhrzeit is not None and dt_util.now().time() < uhrzeit:
            return
        frist = _monate_wert(data.get(CONF_KUENDIGUNGSFRIST))
        tage = _tage_wert(data.get(CONF_KUENDIGUNGSFRIST_TAGE))
        kuendigung_bis = _kuendigung_bis(ende, frist, tage)
        ende_str = ende.isoformat() if ende else "?"
        bis_str = kuendigung_bis.isoformat() if kuendigung_bis else ""
        title = f"Kündigung: {self.entry.title}"
        eigener_titel = str(data.get(CONF_ERINNERUNG_TITEL) or "").strip()
        eigener_text = str(data.get(CONF_ERINNERUNG_TEXT) or "").strip()
        if eigener_titel:
            title = _erinnerungstext(
                eigener_titel, vertrag=self.entry.title, ende=ende_str, kuendigung_bis=bis_str
            )
        if eigener_text:
            message = _erinnerungstext(
                eigener_text, vertrag=self.entry.title, ende=ende_str, kuendigung_bis=bis_str
            )
        else:
            if frist and tage:
                frist_str = f"{frist} Monat(e) und {tage} Tag(e)"
            elif tage:
                frist_str = f"{tage} Tag(e)"
            else:
                frist_str = f"{frist} Monat(e)"
            message = (
                f"Vertrag **{data.get(CONF_ANBIETER) or ''}** "
                f"({data.get(CONF_TARIF) or ''}) läuft am **{ende_str}** aus.\n\n"
                + (
                    f"Kündigungsfrist {frist_str}: Die Kündigung muss **bis {bis_str}** "
                    f"vorliegen. Erinnerung {data.get(CONF_ERINNERUNG_MONATE)} Monat(e) vorher. "
                    if (frist or tage) and kuendigung_bis
                    else f"Erinnerung {data.get(CONF_ERINNERUNG_MONATE)} Monat(e) vorher. "
                )
                + "Bitte rechtzeitig kündigen oder den Folgevertrag eintragen.\n\n"
                "_Diese Meldung bleibt bestehen, bis du sie über den Button "
                "'Kündigung bestätigen' quittierst._"
            )
        await self.hass.services.async_call(
            "persistent_notification",
            "create",
            {
                "notification_id": self._notification_id,
                "title": title,
                "message": message,
            },
        )
        if not data.get(CONF_NOTIFY_GESENDET):
            await self._send_notify(title, message)
            self.hass.config_entries.async_update_entry(
                self.entry, data={**self.entry.data, CONF_NOTIFY_GESENDET: True}
            )

    # ------------------------------------------------------ Abschlag-Warnung
    async def async_confirm_abschlag_warnung(self) -> None:
        await self.hass.services.async_call(
            "persistent_notification",
            "dismiss",
            {"notification_id": self._abschlag_notification_id},
            blocking=True,
        )
        self.hass.config_entries.async_update_entry(
            self.entry,
            data={**self.entry.data, CONF_ABSCHLAG_WARNUNG_BESTAETIGT: True},
        )
        await self.async_request_refresh()

    async def _handle_abschlag_warnung(
        self,
        aktiv: bool,
        prognose_real: float | None,
        abschlag_empfehlung: float | None,
        data: dict[str, Any],
        *,
        kurz_vor_ende: bool = False,
        naechste_laufzeit: float | None = None,
    ) -> None:
        if not aktiv:
            # Bestaetigt-/Gesendet-Flags zuruecksetzen, damit eine kuenftige
            # neue Nachzahlungs-Warnung (z.B. nach Tarifwechsel oder
            # Abschlagserhoehung und erneuter Verschlechterung) wieder frisch
            # ausgeloest wird, statt dauerhaft unterdrueckt zu bleiben.
            if data.get(CONF_ABSCHLAG_WARNUNG_BESTAETIGT) or data.get(
                CONF_ABSCHLAG_WARNUNG_NOTIFY_GESENDET
            ):
                self.hass.config_entries.async_update_entry(
                    self.entry,
                    data={
                        **self.entry.data,
                        CONF_ABSCHLAG_WARNUNG_BESTAETIGT: False,
                        CONF_ABSCHLAG_WARNUNG_NOTIFY_GESENDET: False,
                    },
                )
            return
        if data.get(CONF_ABSCHLAG_WARNUNG_BESTAETIGT):
            return
        title = f"Abschlag zu niedrig: {self.entry.title}"
        if kurz_vor_ende:
            # Wenige Wochen vor dem Ende ist ein Monatsbetrag fuer den Rest unsinnig hoch: die Nachzahlung kommt
            # mit der Schlussrechnung, geplant wird der Abschlag der naechsten Laufzeit
            empfehlung_zeile = (
                "Das Vertragsende ist nah, die Nachzahlung kommt mit der Schlussrechnung."
                + (
                    f" Für die nächste Laufzeit passt ein Abschlag von ca. **{naechste_laufzeit:.2f} €/Monat**."
                    if naechste_laufzeit
                    else ""
                )
                + "\n\n"
            )
        else:
            empfehlung_zeile = (
                f"Empfehlung: Abschlag für die restliche Laufzeit auf ca. "
                f"**{abschlag_empfehlung:.2f} €/Monat** anpassen.\n\n"
                if abschlag_empfehlung is not None
                else ""
            )
        message = (
            f"Beim aktuellen Verbrauch ist am Vertragsende eine Nachzahlung "
            f"von ca. **{abs(prognose_real):.2f} €** zu erwarten.\n\n"
            f"{empfehlung_zeile}"
            "_Diese Meldung bleibt bestehen, bis du sie über den Button "
            "'Abschlag-Warnung bestätigen' quittierst._"
        )
        await self.hass.services.async_call(
            "persistent_notification",
            "create",
            {
                "notification_id": self._abschlag_notification_id,
                "title": title,
                "message": message,
            },
        )
        if not data.get(CONF_ABSCHLAG_WARNUNG_NOTIFY_GESENDET):
            await self._send_notify(title, message)
            self.hass.config_entries.async_update_entry(
                self.entry,
                data={**self.entry.data, CONF_ABSCHLAG_WARNUNG_NOTIFY_GESENDET: True},
            )

    # ------------------------------------------------- Verbrauch Hochrechnung
    async def _get_verbrauch_offset(
        self, entity_id: str, beginn: date
    ) -> tuple[float | None, float | None]:
        """Holt (sum, state) zum Vertragsbeginn (einmalig, dann gecacht)."""
        if (
            self._verbrauch_offset is not None
            and self._verbrauch_offset_date == beginn
        ):
            return self._verbrauch_offset, self._verbrauch_offset_state

        sum_val, state_val = await _get_historic_value(self.hass, entity_id, beginn)
        if sum_val is not None:
            self._verbrauch_offset = sum_val
            self._verbrauch_offset_state = state_val
            self._verbrauch_offset_date = beginn
            _LOGGER.debug(
                "Tariffy '%s': Verbrauch-Offset zum %s = %.2f (state=%s)",
                self.entry.title, beginn, sum_val, state_val,
            )
        return sum_val, state_val

    async def _get_verbrauch_offset_nt(
        self, entity_id: str, beginn: date
    ) -> tuple[float | None, float | None]:
        """Wie _get_verbrauch_offset(), aber fuer das Niedertarif-Register
        beim Zweizaehlertarif — eigener Cache, da Hoch- und Niedertarif
        unabhaengige Sensoren mit potenziell unterschiedlicher LTS-Historie
        sind."""
        if (
            self._verbrauch_offset_nt is not None
            and self._verbrauch_offset_date_nt == beginn
        ):
            return self._verbrauch_offset_nt, self._verbrauch_offset_state_nt

        sum_val, state_val = await _get_historic_value(self.hass, entity_id, beginn)
        if sum_val is not None:
            self._verbrauch_offset_nt = sum_val
            self._verbrauch_offset_state_nt = state_val
            self._verbrauch_offset_date_nt = beginn
            _LOGGER.debug(
                "Tariffy '%s': Verbrauch-Offset (NT) zum %s = %.2f (state=%s)",
                self.entry.title, beginn, sum_val, state_val,
            )
        return sum_val, state_val

    async def _aktueller_zaehlerstand(self, sensor_id: str) -> float | None:
        """Aktueller roher Zaehlerstand fuer die Berechnung mit manuellem
        Startwert. Bevorzugt den Live-Zustand; ist der Sensor gerade
        unavailable/unknown (z.B. Funk-Zaehler kurz offline), wird der
        zuletzt aufgezeichnete Statistik-'state' verwendet, statt alle
        abgeleiteten Sensoren auf 'unbekannt' fallen zu lassen."""
        state = self.hass.states.get(sensor_id)
        live = _f(state.state) if state else None
        if live is not None:
            return live
        _sum, last_state = await _get_latest_sum(self.hass, sensor_id)
        return last_state

    async def _kosten_nach_preisverlauf(
        self,
        data: dict[str, Any],
        zeilen: list[dict[str, Any]],
        beginn: date,
        heute: date,
        register: list[tuple[str, Callable[[str, date], Any], float | None, float, list[tuple[str, float | None]]]],
        grundpreis: float | None,
    ) -> float | None:
        """Kosten bisher mit dem Preisverlauf (Stufe 2): die Laufzeit wird an jedem Tag des Verlaufs geteilt, der
        Verbrauch je Abschnitt kommt aus den Statistiken des Zaehlers (Stand am Tag, wie am Vertragsbeginn), der Rest
        des Verbrauchs bis heute aus `verbrauch_bisher`. `register`: (Sensor, Offset-Getter, Verbrauch bisher, Faktor,
        [(Preisfeld, Preis des Vertrags)]). None, wenn irgendetwas nicht eindeutig ist (kein Sensor, kein Stand an
        einem Tag, ein Verbrauch der rueckwaerts laeuft): dann gilt die Rechnung ohne Verlauf, wie bisher."""
        grenzen = preis_grenzen(zeilen, beginn, heute)
        verbraeuche: list[tuple[list[float], float, list[tuple[str, float | None]]]] = []
        for sensor, offset_getter, gesamt, faktor, felder in register:
            if not sensor or gesamt is None:
                return None
            if len(grenzen) == 1:
                verbraeuche.append(([gesamt], faktor, felder))
                continue
            offset_sum, offset_state = await offset_getter(sensor, beginn)
            einheit = await _einheit_faktor(self.hass, sensor)
            kumuliert = [0.0]
            for tag in grenzen[1:]:
                stand = self._tag_staende.get((sensor, tag))
                if stand is None:
                    summe, zustand = await _get_historic_value(self.hass, sensor, tag)
                    if summe is None:
                        return None
                    stand = (summe, zustand)
                    self._tag_staende[(sensor, tag)] = stand
                wert = _pick_verbrauch_delta(stand[0], offset_sum, stand[1], offset_state, einheit)
                if wert is None or wert < kumuliert[-1] - 0.005:
                    return None
                kumuliert.append(wert)
            if gesamt < kumuliert[-1] - 0.005:
                return None
            kumuliert.append(gesamt)
            verbraeuche.append(([kumuliert[i + 1] - kumuliert[i] for i in range(len(grenzen))], faktor, felder))
        return abschnitte_kosten(zeilen, grenzen, heute, verbraeuche, grundpreis)

    async def _kosten_mit_verlauf(
        self,
        data: dict[str, Any],
        zeilen: list[dict[str, Any]],
        sparte: str | None,
        beginn: date,
        heute: date,
        gas_faktor: float | None,
        grundpreis: float | None,
        arbeitspreis: float | None,
        verbrauch_bisher: float | None,
        verbrauch_ht: float | None,
        verbrauch_nt: float | None,
        aussen: dict[str, Any],
        arbeitspreis_abrechnung: float | None,
    ) -> float | None:
        """Kosten bisher mit dem Preisverlauf fuer Strom, Strom HT/NT, Gas und Wasser (Preis je Einheit). Alles, was
        schon einen eigenen Preis rechnet (Boersenpreis, Preis aus der Kosten-Statistik, Staffel, Tag/Nacht, Wasser mit
        Aussenzaehler oder ohne festen Abwasserpreis) oder keinen Zaehler-Verlauf hat (manueller Startwert), bleibt
        bei der Rechnung ohne Verlauf (None)."""
        if (
            data.get(CONF_ARBEITSPREIS_SENSOR)
            or arbeitspreis_abrechnung is not None
            or data.get(CONF_KOSTEN_STATISTIK)
            or data.get(CONF_TIERED)
            or _f(data.get(CONF_ARBEITSPREIS_NACHT)) is not None
            or _f(data.get(CONF_VERBRAUCH_START_WERT)) is not None
            or _f(data.get(CONF_VERBRAUCH_START_WERT_NT)) is not None
            or data.get(CONF_AUSSENZAEHLER)
            or aussen
            or arbeitspreis is None
        ):
            return None
        sensor = data.get(CONF_VERBRAUCH_SENSOR)
        if sparte in (SPARTE_ELECTRICITY, GAS_SPARTE):
            register = [(sensor, self._get_verbrauch_offset, verbrauch_bisher, gas_faktor or 1.0, [("arbeitspreis", arbeitspreis)])]
        elif sparte == SPARTE_ELECTRICITY_HT_NT:
            preis_nt = _f(data.get(CONF_ARBEITSPREIS_NT))
            if preis_nt is None:
                return None
            register = [
                (sensor, self._get_verbrauch_offset, verbrauch_ht, 1.0, [("arbeitspreis", arbeitspreis)]),
                (data.get(CONF_VERBRAUCH_SENSOR_NT), self._get_verbrauch_offset_nt, verbrauch_nt, 1.0, [("arbeitspreis_nt", preis_nt)]),
            ]
        elif sparte == WASSER_SPARTE:
            abwasser = _f(data.get(CONF_ARBEITSPREIS_ABWASSER))
            if data.get(CONF_ABWASSER_TYP, ABWASSER_TYP_PREIS) != ABWASSER_TYP_PREIS or abwasser is None:
                return None
            register = [(sensor, self._get_verbrauch_offset, verbrauch_bisher, 1.0, [("arbeitspreis", arbeitspreis), ("arbeitspreis_abwasser", abwasser)])]
        else:
            return None
        try:
            return await self._kosten_nach_preisverlauf(data, zeilen, beginn, heute, register, grundpreis)
        except Exception as err:  # noqa: BLE001 - die Zahl ohne Verlauf bleibt immer moeglich
            _LOGGER.debug("Tariffy '%s': Preisverlauf nicht berechnet (%s)", self.entry.title, err)
            return None

    async def _verlauf_vorbereiten(
        self,
        data: dict[str, Any],
        sparte: str | None,
        beginn: date,
        heute: date,
        ende_prognose: date,
        gas_faktor: float | None,
        grundpreis: float | None,
        arbeitspreis: float | None,
        arbeitspreis_roh: float | None,
        verbrauch_bisher: float | None,
        verbrauch_ht: float | None,
        verbrauch_nt: float | None,
        aussen: dict[str, Any],
        arbeitspreis_abrechnung: float | None,
        wechsel: date | None,
        preis_neu: float | None,
    ) -> dict[str, Any] | None:
        """Der Preisverlauf fuer Prognose und Abschlag-Empfehlung (Stufe 3). Ergebnis: die Tage, an denen sich der Rest
        der Laufzeit teilt, der Preis je Abrechnungseinheit und der Grundpreis je Tag, dazu die Kosten bisher. None,
        wenn der Verlauf nicht eindeutig anwendbar ist (dieselben Faelle wie bei Kosten bisher, Stufe 2) oder keinen
        Eintrag vor dem Ende der Laufzeit hat: dann bleibt die Prognose genau wie vorher. Ein angekuendigter Preiswechsel
        (`wechsel`, `preis_neu`) zaehlt wie ein Eintrag des Verlaufs, sofern dort fuer den Tag keiner steht."""
        zeilen = preisverlauf(data)
        if not zeilen or beginn is None or not heute < ende_prognose:
            return None
        if not [z for z in zeilen if z["ab"] < ende_prognose.isoformat()]:
            return None
        if (
            data.get(CONF_ARBEITSPREIS_SENSOR)
            or arbeitspreis_abrechnung is not None
            or data.get(CONF_KOSTEN_STATISTIK)
            or data.get(CONF_TIERED)
            or _f(data.get(CONF_ARBEITSPREIS_NACHT)) is not None
            or _f(data.get(CONF_VERBRAUCH_START_WERT)) is not None
            or _f(data.get(CONF_VERBRAUCH_START_WERT_NT)) is not None
            or data.get(CONF_AUSSENZAEHLER)
            or aussen
            or arbeitspreis_roh is None
            or arbeitspreis != arbeitspreis_roh  # kein Statistik- oder Mischpreis
            or verbrauch_bisher is None
        ):
            return None
        gewichte: list[tuple[float, list[tuple[str, float | None]]]]
        plain: float
        if sparte in (SPARTE_ELECTRICITY, GAS_SPARTE):
            gewichte = [(1.0, [("arbeitspreis", arbeitspreis_roh)])]
            plain = verbrauch_bisher * (gas_faktor or 1.0) * arbeitspreis_roh
        elif sparte == SPARTE_ELECTRICITY_HT_NT:
            preis_nt = _f(data.get(CONF_ARBEITSPREIS_NT))
            if preis_nt is None or verbrauch_ht is None or verbrauch_nt is None or verbrauch_ht + verbrauch_nt <= 0:
                return None
            summe = verbrauch_ht + verbrauch_nt
            gewichte = [
                (verbrauch_ht / summe, [("arbeitspreis", arbeitspreis_roh)]),
                (verbrauch_nt / summe, [("arbeitspreis_nt", preis_nt)]),
            ]
            plain = verbrauch_ht * arbeitspreis_roh + verbrauch_nt * preis_nt
        elif sparte == WASSER_SPARTE:
            abwasser = _f(data.get(CONF_ARBEITSPREIS_ABWASSER))
            if data.get(CONF_ABWASSER_TYP, ABWASSER_TYP_PREIS) != ABWASSER_TYP_PREIS or abwasser is None:
                return None
            gewichte = [(1.0, [("arbeitspreis", arbeitspreis_roh), ("arbeitspreis_abwasser", abwasser)])]
            plain = verbrauch_bisher * (arbeitspreis_roh + abwasser)
        else:
            return None
        if (
            wechsel is not None
            and preis_neu is not None
            and sparte in (SPARTE_ELECTRICITY, GAS_SPARTE)
            and heute < wechsel < ende_prognose
            and not any(z["ab"] == wechsel.isoformat() for z in zeilen)
        ):
            zeilen_prognose = sorted(
                [*zeilen, {"ab": wechsel.isoformat(), "arbeitspreis": preis_neu}], key=lambda z: z["ab"]
            )
        else:
            zeilen_prognose = zeilen
        # Kosten bisher: mit Eintraegen bis heute je Abschnitt (Stufe 2), sonst der Preis des Vertrags
        if any(z["ab"] <= heute.isoformat() for z in zeilen):
            kosten_bisher = await self._kosten_mit_verlauf(
                data, zeilen, sparte, beginn, heute, gas_faktor, grundpreis, arbeitspreis_roh,
                verbrauch_bisher, verbrauch_ht, verbrauch_nt, aussen, arbeitspreis_abrechnung,
            )
        else:
            kosten_bisher = round(plain + (grundpreis or 0) * (heute - beginn).days / 30.44, 2)
        if kosten_bisher is None:
            return None

        def preis_fn(tag: date) -> float | None:
            gesamt = 0.0
            for gewicht, felder in gewichte:
                for feld, basis in felder:
                    wert = preis_am(zeilen_prognose, feld, tag, basis)
                    if wert is None:
                        return None
                    gesamt += gewicht * wert
            return gesamt

        def grund_fn(tag: date) -> float:
            return preis_am(zeilen_prognose, "grundpreis", tag, grundpreis) or 0.0

        tage = [d for d in (_parse_date(z["ab"]) for z in zeilen_prognose) if d is not None and heute < d < ende_prognose]
        return {"tage": tage, "preis_fn": preis_fn, "grund_fn": grund_fn, "kosten_bisher": kosten_bisher}

    @staticmethod
    def _verlauf_gesamtkosten(
        vorbereitet: dict[str, Any],
        monate: dict[str, Any],
        kwh_faktor: float,
        laufzeit_monate: float,
        vergangene_tage: int,
    ) -> float | None:
        """Kosten der ganzen Laufzeit mit dem Preisverlauf: Kosten bisher plus der Rest der Laufzeit je Stueck mit
        dem Preis des Tages (Verbrauch nach der gewaehlten Prognose-Methode), der Grundpreis fuer die Restmonate nach
        Tagen verteilt. Ohne Preiswechsel ergibt das genau die Rechnung ohne Verlauf."""
        stuecke = monate.get("stuecke") or []
        verbrauch = monate.get("verbrauch") or []
        tage_gesamt = sum((b - v).days for v, b in stuecke)
        if not stuecke or tage_gesamt <= 0:
            return None
        rest_monate = max(0.0, laufzeit_monate - vergangene_tage / 30.44)
        summe = float(vorbereitet["kosten_bisher"])
        for (von, bis), menge in zip(stuecke, verbrauch):
            preis = vorbereitet["preis_fn"](von)
            if preis is None:
                return None
            summe += menge * kwh_faktor * preis
            summe += vorbereitet["grund_fn"](von) * rest_monate * (bis - von).days / tage_gesamt
        return round(summe, 2)

    async def _get_aussen_offset(
        self, entity_id: str, beginn: date
    ) -> tuple[float | None, float | None]:
        """(sum, state) eines Aussenzaehlers zum Vertragsbeginn (je Sensor einmal, dann gecacht)."""
        cached = self._aussen_offsets.get(entity_id)
        if cached is not None and cached[0] == beginn:
            return cached[1], cached[2]
        sum_val, state_val = await _get_historic_value(self.hass, entity_id, beginn)
        if sum_val is not None:
            self._aussen_offsets[entity_id] = (beginn, sum_val, state_val)
        return sum_val, state_val

    async def _gutschrift_kumuliert(
        self, sensor: str, start_wert: float | None, beginn: date, tag: date, faktor: float
    ) -> float | None:
        """Die Menge des Gutschrift-Sensors vom Vertragsbeginn bis `tag` (kWh), aus der Statistik; None, wenn sie
        fuer den Tag fehlt. Wie der Verbrauch: ein von Hand eingetragener Startwert hat Vorrang, sonst die
        reset-sichere Summe mit Absicherung durch den rohen Zustand."""
        if tag <= beginn:
            return 0.0
        schluessel = (sensor, tag, beginn, start_wert)
        if schluessel in self._gutschrift_cache:
            return self._gutschrift_cache[schluessel]
        summe, zustand = await _get_historic_value(self.hass, sensor, tag)
        if start_wert is not None:
            wert = None if zustand is None else round((zustand - start_wert) * faktor, 2)
        else:
            off_summe, off_zustand = await self._get_aussen_offset(sensor, beginn)
            wert = _pick_verbrauch_delta(summe, off_summe, zustand, off_zustand, faktor)
        if wert is not None:
            self._gutschrift_cache[schluessel] = wert
        return wert

    async def _gutschrift_rechnen(
        self, data: dict[str, Any], beginn: date | None, heute: date, verbrauch_bisher: float | None
    ) -> dict[str, Any]:
        """Die Gutschrift je kWh (Issue 215): Menge aus dem Sensor mal der Satz, der im jeweiligen Zeitraum galt, nie
        mehr Menge als Verbrauch. `aktiv` zeigt, dass ein Sensor eingetragen ist; Menge und Betrag sind None, solange
        sie sich nicht rechnen lassen (kein Satz bis heute, Sensor ohne Wert). Ohne Sensor ist alles leer und nichts
        aendert sich."""
        sensor = data.get(CONF_GUTSCHRIFT_SENSOR)
        rows = gutschrift.zeilen(data)
        leer: dict[str, Any] = {
            "aktiv": False, "menge": None, "betrag": None, "gekappt": False, "satz": None, "ergebnis": None, "rows": rows,
        }
        if not sensor or beginn is None:
            return leer
        ergebnis_leer = {**leer, "aktiv": True, "satz": gutschrift.satz_am(rows, heute)}
        start_wert = _f(data.get(CONF_GUTSCHRIFT_START_WERT))
        gesamt = await self._verbrauch_bisher_fuer_sensor(sensor, start_wert, beginn, self._get_aussen_offset)
        if gesamt is None or not rows:
            return ergebnis_leer
        faktor = await _einheit_faktor(self.hass, sensor)
        kumuliert: dict[date, float | None] = {}
        for tag in gutschrift.schnitte(rows, beginn, heute + timedelta(days=1)):
            if tag > beginn:
                kumuliert[tag] = await self._gutschrift_kumuliert(sensor, start_wert, beginn, tag, faktor)
        ergebnis = gutschrift.bisher(rows, beginn, heute, kumuliert, gesamt, verbrauch_bisher)
        if ergebnis is None:
            return ergebnis_leer
        return {
            **ergebnis_leer, "menge": ergebnis["menge"], "betrag": ergebnis["betrag"], "gekappt": ergebnis["gekappt"],
            "ergebnis": ergebnis,
        }

    @staticmethod
    def _gutschrift_saetze(data: dict[str, Any]) -> list[dict[str, Any]]:
        """Die Saetze fuer die Oberflaeche in der gespeicherten Reihenfolge (der Index gehoert zu den Befehlen zum
        Aendern und Loeschen)."""
        zeilen: list[dict[str, Any]] = []
        for eintrag in data.get(CONF_GUTSCHRIFT_VERLAUF) or []:
            if isinstance(eintrag, dict):
                zeilen.append({"ab": eintrag.get("ab"), "satz": _f(eintrag.get("satz"))})
        return zeilen

    async def _aussenzaehler(
        self,
        zaehler_liste: list[dict[str, Any]],
        beginn: date | None,
        verbrauch_bisher: float | None,
        hauptsensor: str | None,
        frischwasserpreis: float | None,
        gesamtpreis: float | None,
    ) -> dict[str, Any]:
        """Aussenzaehler (Garten, Pool, ...) eines Wasservertrags: ihr Verbrauch steckt im Hauptzaehler,
        ist aber nicht abwasserpflichtig. Rechnet je Zaehler Verbrauch und Kosten und gibt zurueck, welcher
        durchschnittliche Preis je Einheit des Hauptzaehlers daraus folgt (`preis`: None = unveraendert)."""
        ergebnis: dict[str, Any] = {
            "liste": [],
            "garten_verbrauch": None,
            "garten_kosten": None,
            "abwasserpflichtig": None,
            "abwasser_kosten": None,
            "preis": None,
        }
        haupt_einheit = _wasser_einheit(self.hass, hauptsensor)
        verbrauch_summe = 0.0
        for zaehler in zaehler_liste:
            sensor = zaehler.get("sensor")
            start = _f(zaehler.get("start_wert"))
            verbrauch = await self._verbrauch_bisher_fuer_sensor(
                sensor, start, beginn, self._get_aussen_offset
            )
            verbrauch = _in_einheit(verbrauch, _wasser_einheit(self.hass, sensor), haupt_einheit)
            if verbrauch is not None and verbrauch < 0:
                verbrauch = None
            ergebnis["liste"].append(
                {
                    "name": zaehler.get("name"),
                    "sensor": sensor,
                    "start_wert": start,
                    "preis": _f(zaehler.get("preis")),
                    "verbrauch": verbrauch,
                    "kosten": None,
                }
            )
            if verbrauch is not None:
                verbrauch_summe += verbrauch
        if verbrauch_bisher is None or verbrauch_bisher <= 0 or frischwasserpreis is None:
            return ergebnis
        # mehr als der Hauptzaehler gezaehlt hat kann nicht ausserhalb des Abwassers liegen
        anteil = min(1.0, verbrauch_bisher / verbrauch_summe) if verbrauch_summe > 0 else 0.0
        garten_kosten = 0.0
        for eintrag in ergebnis["liste"]:
            if eintrag["verbrauch"] is None:
                continue
            preis = eintrag["preis"] if eintrag["preis"] is not None else frischwasserpreis
            eintrag["kosten"] = round(eintrag["verbrauch"] * anteil * preis, 2)
            garten_kosten += eintrag["verbrauch"] * anteil * preis
        garten_verbrauch = verbrauch_summe * anteil
        abwasserpflichtig = verbrauch_bisher - garten_verbrauch
        voll = gesamtpreis if gesamtpreis is not None else frischwasserpreis
        ergebnis.update(
            {
                "garten_verbrauch": round(garten_verbrauch, 2),
                "garten_kosten": round(garten_kosten, 2),
                "abwasserpflichtig": round(abwasserpflichtig, 2),
                "abwasser_kosten": round(abwasserpflichtig * (voll - frischwasserpreis), 2),
                # Hauptzaehler-Verbrauch: der abwasserpflichtige Teil zum vollen Preis, der Rest zum Gartenpreis
                "preis": round((abwasserpflichtig * voll + garten_kosten) / verbrauch_bisher, 6)
                if verbrauch_summe > 0
                else None,
            }
        )
        return ergebnis

    async def _pv_monatsverbrauch(self, sensor: str, start: date, ende: date, heute: date) -> float | None:
        """Verbrauch eines Sensors zwischen zwei Tagen aus den Langzeitstatistiken (in kWh), gecacht."""
        key = (sensor, start)
        if key in self._pv_monate:
            return self._pv_monate[key]
        beginn_wert = await _get_historic_value(self.hass, sensor, start)
        ende_wert = await _get_historic_value(self.hass, sensor, ende)
        delta = _pick_verbrauch_delta(
            ende_wert[0], beginn_wert[0], ende_wert[1], beginn_wert[1], await _einheit_faktor(self.hass, sensor)
        )
        if delta is None or delta < 0:
            return None
        if ende <= heute:  # a month that is over does not change any more
            self._pv_monate[key] = delta
        return delta

    async def _pv_mittel(self, sensor: str, start: date, ende: date, heute: date) -> float | None:
        """Mittlere Autarkie (Anteil 0..1) eines Autarkie-Sensors in % zwischen zwei Tagen aus den
        Langzeitstatistiken (Mittelwert, nicht Median: der Wert ist ein Momentanwert und im Tagesverlauf
        zweigipflig). Vergangene Monate werden gecacht."""
        key = (sensor, start)
        if key in self._pv_mittelwerte:
            return self._pv_mittelwerte[key]
        zone = dt_util.get_default_time_zone()
        mittel = await _get_average_price(
            self.hass,
            sensor,
            datetime.combine(start, datetime.min.time()).replace(tzinfo=zone),
            datetime.combine(ende, datetime.min.time()).replace(tzinfo=zone),
        )
        if mittel is None:
            return None
        anteil = min(1.0, max(0.0, mittel / 100.0))
        if ende <= heute:
            self._pv_mittelwerte[key] = anteil
        return anteil

    def _km_stand(self, sensor_id: Any) -> float | None:
        """Kilometerstand aus dem Sensor des Fahrzeugs (Meilen werden umgerechnet); None ohne gueltigen Wert."""
        if not sensor_id:
            return None
        state = self.hass.states.get(str(sensor_id))
        wert = _f(state.state) if state else None
        if wert is None:
            return None
        einheit = str(state.attributes.get("unit_of_measurement") or "").strip().lower()
        return round(wert * 1.609344, 1) if einheit in ("mi", "mile", "miles") else wert

    async def _pv_autarkie(
        self,
        data: dict[str, Any],
        beginn: date,
        heute: date,
        vergangene_tage: int,
        vertrag_gesamttage: int,
        register: list[dict[str, Any]],
    ) -> dict[str, Any] | None:
        """Prognose des Netzbezugs der Restlaufzeit mit der PV-Autarkie (siehe autarkie.py).

        Quelle der Autarkie je Monat: der Gesamtverbrauchs-Sensor (Variante 1, aus den Energiesummen des
        Vorjahres), sonst der Autarkie-Sensor in % (Variante 2, Monatsmittel des Vorjahres); fehlt fuer einen
        Monat der Wert, gilt der manuelle (Variante 3), sonst keine Anpassung. Nur manuelle Werte reichen auch.

        `register`: je Tarif Bezugssensor, bisheriger Bezug und Preis (ein Eintrag; beim Zweizaehlertarif
        Hoch- und Niedertarif). None, wenn die Autarkie nicht zu berechnen ist (dann bleibt es bei der
        linearen Hochrechnung)."""
        gesamt_ht = data.get(CONF_GESAMTVERBRAUCH_SENSOR)
        gesamt_nt = data.get(CONF_GESAMTVERBRAUCH_SENSOR_NT) if len(register) > 1 else None
        autarkie_sensor = data.get(CONF_AUTARKIE_SENSOR)
        manuell, _fehler = pv.parse_manuell(data.get(CONF_AUTARKIE_MANUELL))
        if gesamt_ht:
            variante = "gesamtverbrauch"
        elif autarkie_sensor:
            variante = "entitaet"
        elif manuell:
            variante = "manuell"
        else:
            return None
        if any(r["bisher"] is None for r in register):
            return None
        monate = pv.restmonate(heute, vertrag_gesamttage - vergangene_tage)
        if not monate:
            return None
        # Gruppen, die sich einen Gesamtverbrauchs-Sensor teilen: ein Tarif je Sensor, oder beide zusammen
        # (nur ein Gesamtverbrauchs-Sensor: die Autarkie ueber beide Tarife, eine Naeherung). Die Autarkie
        # eines Sensors in % oder manuelle Werte sind nicht tarifspezifisch und gelten fuer alle Tarife.
        naeherung = False
        if variante != "gesamtverbrauch":
            gruppen: list[tuple[str | None, list[int]]] = [(None, list(range(len(register))))]
        elif len(register) > 1 and not gesamt_nt:
            gruppen = [(gesamt_ht, [0, 1])]
            naeherung = True
        elif len(register) > 1:
            gruppen = [(gesamt_ht, [0]), (gesamt_nt, [1])]
        else:
            gruppen = [(gesamt_ht, [0])]

        faktoren: list[list[float]] = [[1.0] * len(monate) for _ in register]
        a_monate: list[list[float | None]] = [[None] * len(monate) for _ in register]
        quellen: list[list[str | None]] = [[None] * len(monate) for _ in register]
        a_bisher_liste: list[float | None] = [None] * len(register)
        gesamt_teile: list[float | None] = []  # Gesamtverbrauch bisher je Gruppe (nur Variante 1), fuer die Anzeige
        for gesamt_sensor, indizes in gruppen:
            # Autarkie im gemessenen Zeitraum
            a_bisher = None
            if variante == "gesamtverbrauch":
                gesamt_bisher = await self._verbrauch_bisher_fuer_sensor(
                    gesamt_sensor, None, beginn, self._get_aussen_offset
                )
                a_bisher = pv.autarkie(sum(register[i]["bisher"] for i in indizes), gesamt_bisher)
                gesamt_teile.append(gesamt_bisher)
            elif variante == "entitaet":
                a_bisher = await self._pv_mittel(autarkie_sensor, beginn, heute, heute)
            if a_bisher is None and manuell:
                a_bisher = pv.manuell_zeitraum(manuell, beginn, heute)
            for lauf, (jahr, monat, _tage) in enumerate(monate):
                start, ende = pv.vorjahresmonat(jahr, monat)
                a_monat = None
                quelle = None
                if variante == "gesamtverbrauch":
                    gesamt = await self._pv_monatsverbrauch(gesamt_sensor, start, ende, heute)
                    bezug_teile = [
                        await self._pv_monatsverbrauch(register[i]["bezug"], start, ende, heute) for i in indizes
                    ]
                    bezug = None if any(t is None for t in bezug_teile) else sum(bezug_teile)
                    a_monat = pv.autarkie(bezug, gesamt)
                    quelle = "statistik"
                elif variante == "entitaet":
                    a_monat = await self._pv_mittel(autarkie_sensor, start, ende, heute)
                    quelle = "statistik"
                if a_monat is None and manuell:
                    a_monat = manuell[monat - 1] / 100.0
                    quelle = "manuell"
                for i in indizes:
                    a_monate[i][lauf] = a_monat
                    quellen[i][lauf] = quelle if a_monat is not None else None
                    faktoren[i][lauf] = pv.faktor(a_monat, a_bisher)
            for i in indizes:
                a_bisher_liste[i] = a_bisher
        if all(f == 1.0 for reihe in faktoren for f in reihe):
            return None  # no usable history: the linear extrapolation stays

        gesamt_hoch = 0.0
        gewichtet = 0.0
        for i, eintrag in enumerate(register):
            hoch = eintrag["bisher"] + pv.rest_verbrauch(eintrag["bisher"], vergangene_tage, monate, faktoren[i])
            gesamt_hoch += hoch
            gewichtet += hoch * (eintrag["preis"] or 0.0)
        monatswerte = []
        for lauf, (jahr, monat, tage) in enumerate(monate):
            zeile: dict[str, Any] = {
                "monat": f"{jahr}-{monat:02d}",
                "tage": tage,
                "autarkie": None if a_monate[0][lauf] is None else round(a_monate[0][lauf] * 100, 1),
                "faktor": round(faktoren[0][lauf], 3),
                "quelle": quellen[0][lauf],
            }
            if len(register) > 1:
                zeile["autarkie_nt"] = None if a_monate[1][lauf] is None else round(a_monate[1][lauf] * 100, 1)
                zeile["faktor_nt"] = round(faktoren[1][lauf], 3)
            monatswerte.append(zeile)
        # Anzeige (Variante 1): Gesamtverbrauch des Hauses und der Teil, den die PV deckt. Der Gesamtverbrauch wird
        # linear fortgeschrieben (die Saison steckt nur im Netzbezug); bei HT/NT die Summe beider Tarife.
        gesamt_bisher_summe: float | None = None
        gesamt_hoch_summe: float | None = None
        pv_bisher: float | None = None
        pv_hoch: float | None = None
        netz_bisher = sum(r["bisher"] for r in register)
        if (
            variante == "gesamtverbrauch"
            and gesamt_teile
            and all(t is not None and t >= 0 for t in gesamt_teile)
            and vergangene_tage > 0
        ):
            gesamt_bisher_summe = round(sum(gesamt_teile), 1)  # type: ignore[arg-type]
            gesamt_hoch_summe = round(sum(gesamt_teile) / vergangene_tage * vertrag_gesamttage, 1)  # type: ignore[arg-type]
            pv_bisher = round(max(gesamt_bisher_summe - netz_bisher, 0.0), 1)
            pv_hoch = round(max(gesamt_hoch_summe - gesamt_hoch, 0.0), 1)
        return {
            "variante": variante,
            "gesamt_bisher": gesamt_bisher_summe,
            "gesamt_hochgerechnet": gesamt_hoch_summe,
            "pv_bisher": pv_bisher,
            "pv_hochgerechnet": pv_hoch,
            "verbrauch_hochgerechnet": round(gesamt_hoch, 1),
            "preis": round(gewichtet / gesamt_hoch, 6) if gesamt_hoch > 0 else None,
            "monate": monatswerte,
            "bisher": None if a_bisher_liste[0] is None else round(a_bisher_liste[0] * 100, 1),
            "bisher_nt": None if len(register) < 2 or a_bisher_liste[1] is None else round(a_bisher_liste[1] * 100, 1),
            "naeherung": naeherung,
        }

    async def _prognose_historie(
        self,
        sensor_id: str,
        beginn: date,
        heute: date,
        ende: date | None,
        bisher: float,
        skala: float = 1.0,
        jahre: int = 1,
    ) -> dict[str, Any] | None:
        """Prognose des Verbrauchs der ganzen Laufzeit aus demselben Zeitraum der Vorjahre (forecast.py).
        `skala` rechnet die Statistik des Sensors in die Einheit von `bisher` um (Liter nach m3).
        Bei `jahre` > 1 wird ueber die Vorjahre gemittelt, die vollstaendige Statistik haben (mindestens eines).

        None, wenn sie sich nicht rechnen laesst (kein Ende, Fenster nicht vollstaendig in der
        Vergangenheit, fehlende Statistik); der Aufrufer bleibt dann bei der linearen Hochrechnung."""
        ende_eff = ende if ende is not None else beginn + timedelta(days=365)
        faktor = await _einheit_faktor(self.hass, sensor_id) * skala
        paare: list[tuple[float, float]] = []
        erstes: tuple[date, date] | None = None
        for jahr in range(1, max(1, jahre) + 1):
            fenster = forecast.referenzfenster(beginn, heute, ende_eff, jahre=jahr)
            if fenster is None:
                return None
            (von, mitte), (_, bis) = fenster
            if bis >= heute:  # die Referenz muss ganz in der Vergangenheit liegen
                return None
            summen: dict[date, float] = {}
            for tag in (von, mitte, bis):
                schluessel = (sensor_id, tag)
                if schluessel not in self._summen_vorjahr:
                    wert = await _get_summe_am_tag(self.hass, sensor_id, tag)
                    if wert is None:
                        break
                    self._summen_vorjahr[schluessel] = wert
                summen[tag] = self._summen_vorjahr[schluessel]
            if len(summen) < 3:
                continue  # dieses Jahr hat keine vollstaendige Statistik
            ref_bisher = (summen[mitte] - summen[von]) * faktor
            ref_rest = (summen[bis] - summen[mitte]) * faktor
            if ref_bisher <= 0 or ref_rest < 0:
                continue  # in diesem Jahr nichts gezaehlt (oder Zaehlertausch)
            paare.append((ref_bisher, ref_rest))
            if erstes is None:
                erstes = (von, bis)
        mw = forecast.mittel(paare)
        if mw is None or erstes is None:
            return None
        ref_bisher, ref_rest = mw
        ergebnis = forecast.historie(bisher, ref_bisher, ref_rest)
        if ergebnis is None:
            return None
        return {
            **ergebnis,
            "ref_bisher": round(ref_bisher, 1),
            "ref_rest": round(ref_rest, 1),
            "referenz_von": erstes[0].isoformat(),
            "referenz_bis": erstes[1].isoformat(),
            "jahre": len(paare),
        }

    async def _prognose_vertrag(
        self,
        data: dict[str, Any],
        sparte: str | None,
        beginn: date,
        heute: date,
        ende: date | None,
        verbrauch_sensor: str,
        verbrauch_bisher: float,
        *,
        bisher_ht: float | None,
        bisher_nt: float | None,
        preis_ht: float | None,
        preis_nt: float | None,
        aussen: dict[str, Any],
        frischpreis: float | None,
        vollpreis: float | None,
        jahre: int = 1,
    ) -> dict[str, Any] | None:
        """Prognose aus der Historie fuer einen Vertrag: `verbrauch` der ganzen Laufzeit und, wenn sich der
        Mischpreis dadurch verschiebt (Hoch-/Niedertarif, Wasser mit Aussenzaehler), der neue `preis`.

        Strom (ein Zaehler), Gas und Wasser ohne Aussenzaehler: ein Zaehler. Strom mit Hoch-/Niedertarif: beide
        Register einzeln. Wasser mit Aussenzaehler: Hauptzaehler und Aussenzaehler einzeln, der abwasserpflichtige
        Teil bleibt der Rest. Fehlt etwas, kommt None und der Aufrufer bleibt bei der linearen Hochrechnung."""
        if sparte == SPARTE_ELECTRICITY_HT_NT:
            sensor_nt = data.get(CONF_VERBRAUCH_SENSOR_NT)
            if not sensor_nt or bisher_ht is None or bisher_nt is None or preis_ht is None or preis_nt is None:
                return None
            ht = await self._prognose_historie(verbrauch_sensor, beginn, heute, ende, bisher_ht, jahre=jahre)
            nt = await self._prognose_historie(sensor_nt, beginn, heute, ende, bisher_nt, jahre=jahre)
            if ht is None or nt is None:
                return None
            summe = ht["verbrauch"] + nt["verbrauch"]
            if summe <= 0:
                return None
            return {
                "verbrauch": round(summe, 1),
                "preis": round((ht["verbrauch"] * preis_ht + nt["verbrauch"] * preis_nt) / summe, 6),
                "ht": ht,
                "nt": nt,
            }
        if sparte == WASSER_SPARTE and data.get(CONF_AUSSENZAEHLER):
            liste = aussen.get("liste") or []
            if aussen.get("preis") is None or frischpreis is None or not liste:
                return None
            haupt = await self._prognose_historie(verbrauch_sensor, beginn, heute, ende, verbrauch_bisher, jahre=jahre)
            if haupt is None:
                return None
            gesamt_tage = ((ende - beginn).days if ende is not None else 365) or 1
            tage = max((heute - beginn).days, 1)
            haupt_einheit = _wasser_einheit(self.hass, verbrauch_sensor)
            teile: list[tuple[float, float]] = []  # (Verbrauch der Laufzeit, Preis) je Aussenzaehler
            for eintrag in liste:
                if eintrag.get("verbrauch") is None:
                    continue
                skala = _in_einheit(1.0, _wasser_einheit(self.hass, eintrag.get("sensor")), haupt_einheit) or 1.0
                zaehler = await self._prognose_historie(
                    eintrag["sensor"], beginn, heute, ende, eintrag["verbrauch"], skala, jahre
                )
                # ohne Statistik des Aussenzaehlers: dessen Verbrauch linear hochrechnen
                hoch = zaehler["verbrauch"] if zaehler is not None else eintrag["verbrauch"] / tage * gesamt_tage
                teile.append((hoch, eintrag["preis"] if eintrag["preis"] is not None else frischpreis))
            garten = sum(h for h, _ in teile)
            haupt_hoch = haupt["verbrauch"]
            if haupt_hoch <= 0:
                return None
            anteil = min(1.0, haupt_hoch / garten) if garten > 0 else 0.0
            garten_kosten = sum(h * anteil * pr for h, pr in teile)
            abwasserpflichtig = haupt_hoch - garten * anteil
            voll = vollpreis if vollpreis is not None else frischpreis
            return {
                **haupt,
                "preis": round((abwasserpflichtig * voll + garten_kosten) / haupt_hoch, 6),
                "garten_verbrauch": round(garten * anteil, 1),
            }
        return await self._prognose_historie(verbrauch_sensor, beginn, heute, ende, verbrauch_bisher, jahre=jahre)

    async def _historie_anteile(
        self,
        sensoren: list[str],
        stuecke: list[tuple[date, date]],
        jahre: int,
    ) -> list[float] | None:
        """Verteilung des Restverbrauchs auf die Stuecke nach der Statistik der Vorjahre (Mittel der Jahre mit
        vollstaendiger Statistik). None, wenn kein Jahr vollstaendig ist."""
        if not stuecke:
            return None
        grenzen = sorted({stuecke[0][0], *(bis for _, bis in stuecke)})
        je_jahr: list[list[float]] = []
        for jahr in range(1, max(1, jahre) + 1):
            werte = [0.0] * len(stuecke)
            vollstaendig = True
            for sensor in sensoren:
                faktor = await _einheit_faktor(self.hass, sensor)
                summen: dict[date, float] = {}
                for tag in grenzen:
                    ref = forecast.jahre_zurueck(tag, jahr)
                    schluessel = (sensor, ref)
                    if schluessel not in self._summen_vorjahr:
                        wert = await _get_summe_am_tag(self.hass, sensor, ref)
                        if wert is None:
                            vollstaendig = False
                            break
                        self._summen_vorjahr[schluessel] = wert
                    summen[tag] = self._summen_vorjahr[schluessel]
                if not vollstaendig:
                    break
                for i, (von, bis) in enumerate(stuecke):
                    werte[i] += (summen[bis] - summen[von]) * faktor
            if vollstaendig and all(w >= 0 for w in werte) and sum(werte) > 0:
                je_jahr.append(werte)
        if not je_jahr:
            return None
        return forecast.anteile([sum(j[i] for j in je_jahr) / len(je_jahr) for i in range(len(stuecke))])

    async def _prognose_monate(
        self,
        data: dict[str, Any],
        beginn: date,
        heute: date,
        ende: date | None,
        sensoren: list[str],
        bisher: float,
        hoch: float,
        verwendet: str,
        profil: list[float] | None,
        preis: float | None,
        wechsel: date | list[date] | None,
        preis_neu: float | None,
        kwh_faktor: float,
        preis_fn: Callable[[date], float | None] | None = None,
    ) -> dict[str, Any] | None:
        """Der Rest der Laufzeit je Monat: erwarteter Verbrauch und Arbeitskosten, verteilt nach der gewaehlten
        Methode (Historie, Profil, sonst nach Tagen). Mit einer Preisaenderung innerhalb der Laufzeit teilt sich
        der Monat am Wechseltag; `preis_gemischt` ist der Durchschnittspreis ueber die ganze Laufzeit. Mit dem
        Preisverlauf (Stufe 3) teilt sich der Rest an jedem Tag des Verlaufs (`wechsel` als Liste) und `preis_fn`
        liefert den Preis je Abrechnungseinheit eines Tages."""
        ende_eff = ende if ende is not None else beginn + timedelta(days=365)
        stuecke = forecast.segmente(heute, ende_eff, wechsel)
        rest = hoch - bisher
        if not stuecke or rest < 0:
            return None
        verteilung = "linear"
        anteil = None
        if verwendet == PROGNOSE_PROFIL and profil:
            anteil = forecast.anteile([forecast.profil_anteil(profil, v, b) for v, b in stuecke])
            verteilung = "profil" if anteil else "linear"
        elif verwendet == PROGNOSE_HISTORIE and sensoren:
            jahre = _HISTORIE_JAHRE.get(data.get(CONF_PROGNOSE_METHODE), 1)
            anteil = await self._historie_anteile(sensoren, stuecke, jahre)
            verteilung = "historie" if anteil else "linear"
        if anteil is None:
            anteil = forecast.anteile([float((b - v).days) for v, b in stuecke]) or []
        if not anteil:
            return None
        verbrauch = [rest * a for a in anteil]
        if preis_fn is not None:
            preise: list[float | None] = [preis_fn(v) for v, _b in stuecke]
        else:
            preise = [
                preis_neu if (isinstance(wechsel, date) and preis_neu is not None and v >= wechsel) else preis
                for v, _b in stuecke
            ]
        monate = forecast.monatsliste(
            stuecke, [v * kwh_faktor for v in verbrauch], preise
        )
        # die Verbrauchsspalte bleibt in der Einheit des Zaehlers; nur die Kosten rechnen in kWh
        for eintrag, roh in zip(monate, forecast.monatsliste(stuecke, verbrauch, [None] * len(stuecke))):
            eintrag["verbrauch"] = roh["verbrauch"]
        gemischt = None
        if isinstance(wechsel, date) and preis_neu is not None and preis is not None and hoch > 0:
            neu = sum(v for v, (s, _b) in zip(verbrauch, stuecke) if s >= wechsel)
            gemischt = round(preis + (preis_neu - preis) * neu / hoch, 6)
        return {
            "monate": monate, "verteilung": verteilung, "preis_gemischt": gemischt,
            "stuecke": stuecke, "verbrauch": verbrauch,
        }

    async def _verbrauch_letzte_12_monate(self, sensoren: list[str], heute: date) -> float | None:
        """Verbrauch der letzten 365 Tage (bis gestern) aus der Langzeitstatistik, ueber alle Zaehler summiert.
        None, wenn fuer einen Zaehler die Statistik fehlt oder nichts gezaehlt wurde (Zaehlertausch)."""
        bis = heute - timedelta(days=1)  # bis gestern: der heutige Tag hat nach Mitternacht noch keinen Eintrag
        von = bis - timedelta(days=365)
        gesamt = 0.0
        for sensor in sensoren:
            summen: list[float] = []
            for tag in (von, bis):
                schluessel = (sensor, tag)
                if schluessel not in self._summen_vorjahr:
                    wert = await _get_summe_am_tag(self.hass, sensor, tag)
                    if wert is None:
                        return None
                    self._summen_vorjahr[schluessel] = wert
                summen.append(self._summen_vorjahr[schluessel])
            delta = (summen[1] - summen[0]) * await _einheit_faktor(self.hass, sensor)
            if delta <= 0:
                return None
            gesamt += delta
        return round(gesamt, 1)

    async def _verbrauch_seit(self, sensor_id: str, tag: date) -> float | None:
        """Verbrauch (kWh) eines Zaehlers seit Tagesbeginn von `tag`, aus den Langzeitstatistiken
        wie der Verbrauch seit Vertragsbeginn (siehe _pick_verbrauch_delta()). Der Stand am
        Monatsbeginn aendert sich nicht mehr und wird gecacht."""
        key = (sensor_id, tag)
        if key not in self._monat_offsets:
            offset = await _get_historic_value(self.hass, sensor_id, tag)
            if offset[0] is None:
                return None
            self._monat_offsets = {key: offset}  # nur der laufende Monat
        offset_sum, offset_state = self._monat_offsets[key]
        aktuell_sum, aktuell_state = await _get_latest_sum(self.hass, sensor_id)
        live_state = self.hass.states.get(sensor_id)
        live_val = _f(live_state.state) if live_state else None
        if aktuell_sum is None:
            aktuell_sum = live_val
        if live_val is not None:
            aktuell_state = live_val
        return _pick_verbrauch_delta(
            aktuell_sum, offset_sum, aktuell_state, offset_state,
            await _einheit_faktor(self.hass, sensor_id),
        )

    async def _monatsrechnung(
        self,
        data: dict[str, Any],
        beginn: date | None,
        ende: date | None,
        arbeitspreis: float | None,
        grundpreis: float | None,
        aufschlag: float,
        verbrauch_gesamt: float | None = None,
    ) -> dict[str, Any]:
        """Kosten des laufenden Kalendermonats und Prognose der Monatsrechnung, fuer Strom ohne
        Abschlag (der Anbieter rechnet jeden Monat den Verbrauch ab).

        Kosten = Verbrauch seit Monatsbeginn x Preis des Monats + Grundpreis anteilig bis jetzt.
        Prognose = Verbrauch auf den ganzen Monat hochgerechnet x Preis + voller Grundpreis.
        Preis: aus der Kosten-Statistik des Anbieters, wenn eingetragen und genug Stunden da sind
        ("abrechnung"); sonst beim dynamischen Tarif der verbrauchsgewichtete Preis dieses Monats
        (sonst der Mittelwert dieses Monats, sonst der Arbeitspreis des Vertrags).
        Beginnt oder endet der Vertrag in diesem Monat, zaehlt nur der Teil mit Vertrag."""
        sensor_id = data.get(CONF_VERBRAUCH_SENSOR)
        jetzt = dt_util.now()
        heute = jetzt.date()
        if not sensor_id or (beginn is not None and beginn > heute):
            return {}
        monatsanfang = heute.replace(day=1)
        tage_im_monat = calendar.monthrange(heute.year, heute.month)[1]
        monatsende = monatsanfang + timedelta(days=tage_im_monat)  # erster Tag des Folgemonats
        start = max(monatsanfang, beginn) if beginn else monatsanfang
        stop = min(monatsende, ende + timedelta(days=1)) if ende else monatsende
        tz = dt_util.get_default_time_zone()
        start_dt = datetime.combine(start, datetime.min.time()).replace(tzinfo=tz)
        stop_dt = datetime.combine(stop, datetime.min.time()).replace(tzinfo=tz)
        vergangen = (min(jetzt, stop_dt) - start_dt).total_seconds() / 86400
        gesamt = (stop_dt - start_dt).total_seconds() / 86400
        if vergangen <= 0 or gesamt <= 0:
            return {}

        verbrauch = await self._verbrauch_seit(sensor_id, start)
        if verbrauch is None:
            return {}
        # Plausibilitaet (wie #126): der Monat kann nicht mehr verbraucht haben als die ganze
        # Laufzeit. Sonst lieferte die Statistik einen falschen Startwert (z. B. 0 und damit den
        # ganzen Zaehlerstand), und lieber "unbekannt" als eine riesige Monatsrechnung.
        if verbrauch_gesamt is not None and verbrauch > verbrauch_gesamt + max(
            MONAT_TOLERANZ_KWH, verbrauch_gesamt * MONAT_TOLERANZ_ANTEIL
        ):
            return {}

        preis, methode = arbeitspreis, "vertrag"
        preis_sensor = data.get(CONF_ARBEITSPREIS_SENSOR)
        if preis_sensor:
            einfach, gewichtet = await _get_price_stats(
                self.hass, preis_sensor, sensor_id, start_dt, jetzt
            )
            if gewichtet is not None:
                preis, methode = gewichtet + aufschlag, "verbrauchsgewichtet"
            elif einfach is not None:
                preis, methode = einfach + aufschlag, "mittelwert"
        kosten_id = data.get(CONF_KOSTEN_STATISTIK)
        if kosten_id:
            # die echten Kosten des Anbieters fuer diesen Monat haben Vorrang (siehe
            # _get_price_from_costs); erst ab genug abgedeckten Stunden, sonst wie oben
            aus_kosten = await _get_price_from_costs(
                self.hass, kosten_id, sensor_id, start_dt, jetzt
            )
            if aus_kosten is not None and aus_kosten[1] >= KOSTEN_MIN_ABDECKUNG:
                preis, methode = aus_kosten[0], "abrechnung"
        if preis is None:
            return {}

        grund_monat = (grundpreis or 0.0) * gesamt / tage_im_monat
        grund_bisher = (grundpreis or 0.0) * vergangen / tage_im_monat
        # in den ersten Stunden des Monats waere die Hochrechnung reiner Zufall
        verbrauch_prognose = verbrauch * gesamt / vergangen if vergangen >= 0.5 else None
        return {
            "kosten": round(verbrauch * preis + grund_bisher, 2),
            "prognose": (
                round(verbrauch_prognose * preis + grund_monat, 2)
                if verbrauch_prognose is not None
                else None
            ),
            "details": {
                "monat_ab": start.isoformat(),
                "verbrauch_monat": round(verbrauch, 2),
                "verbrauch_prognose": (
                    round(verbrauch_prognose, 1) if verbrauch_prognose is not None else None
                ),
                "preis_monat": round(preis, 6),
                "preis_methode": methode,
                "grundpreis_bisher": round(grund_bisher, 2),
                "grundpreis_monat": round(grund_monat, 2),
                "tage_vergangen": round(vergangen, 2),
                "tage_gesamt": round(gesamt, 2),
            },
        }

    async def _verbrauch_bisher_fuer_sensor(
        self,
        sensor_id: str | None,
        manueller_start_wert: float | None,
        beginn: date | None,
        offset_getter: Callable[[str, date], Any],
    ) -> float | None:
        """Verbrauch seit Vertragsbeginn fuer EIN Register (Hoch- oder
        Niedertarif-Sensor beim Zweizaehlertarif) — dieselbe Logik wie der
        Hochtarif/Einzelzaehler-Block in _async_update_data() (manueller
        Override hat Vorrang, sonst reset-sichere 'sum'-Statistik mit
        State-Delta-Absicherung, siehe _pick_verbrauch_delta()), nur als
        wiederverwendbare Methode fuer das zweite Register. `offset_getter`
        ist _get_verbrauch_offset oder _get_verbrauch_offset_nt, je nach
        Register."""
        if not sensor_id or beginn is None:
            return None
        if manueller_start_wert is not None:
            aktuell = await self._aktueller_zaehlerstand(sensor_id)
            if aktuell is None:
                return None
            return round((aktuell - manueller_start_wert) * await _einheit_faktor(self.hass, sensor_id), 2)

        aktuell_sum, aktuell_state = await _get_latest_sum(self.hass, sensor_id)
        live_state = self.hass.states.get(sensor_id)
        live_val = _f(live_state.state) if live_state else None
        if aktuell_sum is None:
            aktuell_sum = live_val
        if live_val is not None:
            aktuell_state = live_val
        if aktuell_sum is None:
            return None
        offset_sum, offset_state = await offset_getter(sensor_id, beginn)
        return _pick_verbrauch_delta(
            aktuell_sum, offset_sum, aktuell_state, offset_state, await _einheit_faktor(self.hass, sensor_id)
        )

    def _log_verbrauch_status(
        self, sensor_id: str, verbrauch_bisher: float | None, diag: dict[str, Any]
    ) -> None:
        """Merkt sich, wie der Verbrauch ermittelt wurde, und schreibt genau
        eine Zeile ins Log, wenn er unbekannt wird (und eine, wenn er wieder
        da ist) -- ohne dass der Nutzer die Debug-Protokollierung einschalten
        muss. Kein Log bei jedem Update, damit das Protokoll nicht volllaeuft."""
        self.verbrauch_diag = {
            **diag,
            "sensor": sensor_id,
            "zeitpunkt": dt_util.now().isoformat(),
        }
        unbekannt = verbrauch_bisher is None
        if unbekannt and not self._verbrauch_war_unbekannt:
            _LOGGER.warning(
                "Tariffy '%s': Verbrauch bisher ist unbekannt (Sensor %s). Details: %s",
                self.entry.title, sensor_id, diag,
            )
        elif not unbekannt and self._verbrauch_war_unbekannt:
            _LOGGER.info(
                "Tariffy '%s': Verbrauch bisher ist wieder bekannt (%s).",
                self.entry.title, verbrauch_bisher,
            )
        self._verbrauch_war_unbekannt = unbekannt

    # --------------------------------------------------------------- Update
    async def _verbrauch_letzte_laufzeit_jetzt(self) -> float | None:
        """Verbrauch der (noch) laufenden Laufzeit bis jetzt, zum Einfrieren
        beim Wechsel — automatisch wie manuell identisch berechnet. Beim
        Zweizaehlertarif wird Hoch- + Niedertarif-Register kombiniert."""
        sensor_id = self.entry.data.get(CONF_VERBRAUCH_SENSOR)
        if not sensor_id:
            return None
        beginn = _parse_date(self.entry.data.get(CONF_BEGINN))
        if self._verbrauch_offset is None:
            # Cold start: the switch can fall into the very first refresh after
            # a Home Assistant start, before the contract-start meter value was
            # cached. Read it now, as the regular update does. A manually
            # entered start value keeps the previous behaviour (nothing frozen).
            if (
                beginn is None
                or _f(self.entry.data.get(CONF_VERBRAUCH_START_WERT)) is not None
            ):
                return None
            await self._get_verbrauch_offset(sensor_id, beginn)
            if self._verbrauch_offset is None:
                return None
        aktuell_sum, aktuell_state = await _get_latest_sum(self.hass, sensor_id)
        if aktuell_sum is None:
            state = self.hass.states.get(sensor_id)
            aktuell_sum = _f(state.state) if state else None
            aktuell_state = aktuell_sum
        if aktuell_sum is None:
            return None
        verbrauch_ht = _pick_verbrauch_delta(
            aktuell_sum, self._verbrauch_offset, aktuell_state, self._verbrauch_offset_state,
            await _einheit_faktor(self.hass, sensor_id),
        )
        if self.entry.data.get(CONF_SPARTE) != SPARTE_ELECTRICITY_HT_NT:
            return verbrauch_ht

        sensor_id_nt = self.entry.data.get(CONF_VERBRAUCH_SENSOR_NT)
        if (
            sensor_id_nt
            and self._verbrauch_offset_nt is None
            and beginn is not None
            and _f(self.entry.data.get(CONF_VERBRAUCH_START_WERT_NT)) is None
        ):
            await self._get_verbrauch_offset_nt(sensor_id_nt, beginn)
        if not sensor_id_nt or self._verbrauch_offset_nt is None:
            return verbrauch_ht
        aktuell_sum_nt, aktuell_state_nt = await _get_latest_sum(self.hass, sensor_id_nt)
        if aktuell_sum_nt is None:
            state_nt = self.hass.states.get(sensor_id_nt)
            aktuell_sum_nt = _f(state_nt.state) if state_nt else None
            aktuell_state_nt = aktuell_sum_nt
        if aktuell_sum_nt is None:
            return verbrauch_ht
        verbrauch_nt = _pick_verbrauch_delta(
            aktuell_sum_nt, self._verbrauch_offset_nt, aktuell_state_nt, self._verbrauch_offset_state_nt,
            await _einheit_faktor(self.hass, sensor_id_nt),
        )
        if verbrauch_ht is None and verbrauch_nt is None:
            return None
        return round((verbrauch_ht or 0.0) + (verbrauch_nt or 0.0), 2)

    # ---------- Einspeisung (Issue 200) ----------

    async def _einspeisung_zwischen(self, sensor_id: str, von: date, bis: date) -> float | None:
        """Eingespeiste kWh zwischen dem Anfang von `von` und dem Anfang von `bis` aus den Langzeitstatistiken
        (reset-sicher wie sonst, siehe _pick_verbrauch_delta). None, wenn die Statistik fehlt."""
        sum_a, state_a = await _get_historic_value(self.hass, sensor_id, von)
        sum_b, state_b = await _get_historic_value(self.hass, sensor_id, bis)
        if sum_a is None or sum_b is None:
            return None
        return _pick_verbrauch_delta(sum_b, sum_a, state_b, state_a, await _einheit_faktor(self.hass, sensor_id))

    async def _einspeisung_vorjahr_anteil(
        self, sensor_id: str, beginn: date, von: date, heute: date
    ) -> float | None:
        """Anteil der Jahresmenge des Vorjahres, der bis zum selben Tag eingespeist war (None ohne Vorjahr)."""
        von_vj = einspeisung._plus_jahre(von, -1)
        if von_vj < beginn:
            return None
        gesamt = await self._einspeisung_zwischen(sensor_id, von_vj, von)
        bis_heute = await self._einspeisung_zwischen(sensor_id, von_vj, einspeisung._plus_jahre(heute, -1))
        if gesamt is None or bis_heute is None or gesamt <= 0 or bis_heute <= 0 or bis_heute > gesamt:
            return None
        return bis_heute / gesamt

    async def _einspeisung_bisher(
        self, data: dict[str, Any], beginn: date, von: date, heute: date
    ) -> tuple[float | None, bool]:
        """Eingespeiste kWh im Abrechnungsjahr seit `von` und ob der Wert unplausibel war (dann None)."""
        sensor = data.get(CONF_EINSPEISE_SENSOR)
        if not sensor:
            return None, False
        start = _f(data.get(CONF_EINSPEISE_START_WERT)) if von == beginn else None
        wert = await self._verbrauch_bisher_fuer_sensor(sensor, start, von, self._get_verbrauch_offset)
        if wert is not None and not einspeisung.plausibel(wert, data, einspeisung.tage(von, heute)):
            return None, True
        return wert, False

    def _einspeisung_satz(self, data: dict[str, Any]) -> tuple[float | None, str | None, bool]:
        """Der Satz je kWh, seine Quelle und ob er ein Ersatzwert ist. Der gueltige Wert des Satz-Sensors gilt (und
        wird als letzter gueltiger gemerkt), sonst der letzte gueltige Wert, sonst der feste Satz."""
        fest = einspeisung.satz_gewichtet(data)
        sensor_id = data.get(CONF_VERGUETUNG_SENSOR)
        letzter = einspeisung.satz_pruefen(data.get(CONF_VERGUETUNG_LETZTER))
        if not sensor_id:
            return fest, (einspeisung.QUELLE_FEST if fest is not None else None), False
        state = self.hass.states.get(sensor_id)
        live = einspeisung.satz_pruefen(state.state) if state is not None else None
        if live is not None and live != letzter:
            self.hass.config_entries.async_update_entry(
                self.entry, data={**self.entry.data, CONF_VERGUETUNG_LETZTER: live}
            )
        satz, quelle = einspeisung.satz_bestimmen(state.state if state is not None else None, letzter, fest)
        return satz, quelle, quelle in (einspeisung.QUELLE_LETZTER, einspeisung.QUELLE_FEST)

    def _einspeisung_ausgezahlt(self, data: dict[str, Any], von: date, bis: date) -> float:
        """Bis `bis` ausgezahlte Abschlaege im Abrechnungsjahr ab `von` (rechnerisch, wie bei den anderen Vertraegen)."""
        if data.get(CONF_OHNE_ABSCHLAG):
            return 0.0
        abschlag = _f(data.get(CONF_ABSCHLAG))
        if abschlag is None or abschlag <= 0:
            return 0.0
        return round(_abschlag_bisher_gezahlt(abschlag, einspeisung.monate(von, bis), von, data), 2)

    def _ausgezahlt_jahr(self, data: dict[str, Any], von: date, bis: date, berechnet: bool = False) -> float:
        """Ausgezahlte Abschlaege eines Abrechnungsjahres. Ein aus der Sensor-Historie berechnetes Jahr kennt den damals
        gezahlten Abschlag nur aus dem Abschlagsverlauf; ohne Verlauf ist er unbekannt (0), nie der heutige Abschlag."""
        if berechnet and not abschlag_plan(data):
            return 0.0
        return self._einspeisung_ausgezahlt(data, von, bis)

    async def _start_paar(
        self, sensor: str, effs: list[dict[str, Any]], i: int
    ) -> tuple[float | None, float | None]:
        """(Summe, Stand) des Zaehlers am Anfang des Abrechnungsjahres `i`. Nach einer Jahresablesung beginnt das Jahr
        beim abgelesenen Stand (in der Summe des Zaehlers ausgedrueckt)."""
        if i > 0 and effs[i - 1]["ablesung"]:
            s0, t0 = await self._start_paar(sensor, effs, i - 1)
            if s0 is None or t0 is None:
                return None, None
            stand = effs[i - 1]["ablesung"][1] / await _einheit_faktor(self.hass, sensor)
            return s0 + (stand - t0), stand
        return await _get_historic_value(self.hass, sensor, effs[i].get("von_stat") or effs[i]["von"])

    def _ablese_betroffen(self, effs: list[dict[str, Any]], i: int) -> bool:
        return effs[i]["ablesung"] is not None or (i > 0 and effs[i - 1]["ablesung"] is not None)

    async def _einspeisung_ablese_menge(
        self, sensor: str, effs: list[dict[str, Any]], i: int, offen: bool
    ) -> float | None:
        """Eingespeiste kWh eines Abrechnungsjahres, das mit einer Jahresablesung beginnt oder endet."""
        p = effs[i]
        s0, t0 = await self._start_paar(sensor, effs, i)
        if s0 is None or t0 is None:
            return None
        faktor = await _einheit_faktor(self.hass, sensor)
        if p["ablesung"]:
            return max(0.0, (p["ablesung"][1] / faktor - t0) * faktor)
        if offen:
            s1, t1 = await _get_latest_sum(self.hass, sensor)
        else:
            s1, t1 = await _get_historic_value(self.hass, sensor, p["bis"] + timedelta(days=1))
        if s1 is None:
            return None
        return _pick_verbrauch_delta(s1, s0, t1, t0, faktor)

    async def _einspeisung_menge_jahr(
        self, data: dict[str, Any], beginn: date, effs: list[dict[str, Any]], i: int, heute: date, offen: bool
    ) -> tuple[float | None, bool]:
        """Eingespeiste kWh eines Abrechnungsjahres und ob der Wert unplausibel war (dann None)."""
        menge, unplausibel, _hinweis = await self._einspeisung_menge_jahr_h(data, beginn, effs, i, heute, offen)
        return menge, unplausibel

    async def _einspeisung_menge_jahr_h(
        self, data: dict[str, Any], beginn: date, effs: list[dict[str, Any]], i: int, heute: date, offen: bool
    ) -> tuple[float | None, bool, str | None]:
        """Wie _einspeisung_menge_jahr, dazu ein Hinweis (\"statistik_weicht_ab\"). Beginnt die Statistik des Zaehlers erst
        spaeter als drei Tage nach dem Jahresanfang, zaehlt das Jahr erst ab dem ersten Statistiktag (`von_stat` wird in
        der Periode gesetzt), nie ab einem spaeteren Wert, der fuer den Jahresanfang ausgegeben wird. Hat der Vertrag
        einen Startwert des Zaehlers und beginnt in diesem Jahr, gilt: Stand am Jahresende minus Startwert."""
        sensor = data.get(CONF_EINSPEISE_SENSOR)
        if not sensor:
            return None, False, None
        p = effs[i]
        if self._ablese_betroffen(effs, i):
            wert = await self._einspeisung_ablese_menge(sensor, effs, i, offen)
            bis = heute if offen else p["bis"]
            if wert is not None and not einspeisung.plausibel(wert, data, einspeisung.tage(p.get("von_stat") or p["von"], bis)):
                return None, True, None
            return wert, False, None
        if offen:
            wert, unplausibel = await self._einspeisung_bisher(data, beginn, p["von"], heute)
            return wert, unplausibel, None
        erster = await _get_first_stat_day(self.hass, sensor, p["von"])
        start_wert = _f(data.get(CONF_EINSPEISE_START_WERT))
        if start_wert is not None and p["von"] == beginn and (erster is None or erster <= p["bis"] + timedelta(days=4)):
            _s, stand_ende = await _get_historic_value(self.hass, sensor, p["bis"] + timedelta(days=1))
            if stand_ende is not None and stand_ende >= start_wert:
                menge_sw = round((stand_ende - start_wert) * await _einheit_faktor(self.hass, sensor), 2)
                if not einspeisung.plausibel(menge_sw, data, einspeisung.tage(p["von"], p["bis"])):
                    return None, True, None
                # Gegenprobe aus der Statistik (ein Jahr, das sie nicht deckt, zaehlt nur ab ihrem ersten Tag)
                gegen = dict(p)
                gegen.pop("von_stat", None)
                if erster is not None and erster > p["von"] + timedelta(days=3):
                    gegen["von_stat"] = erster
                roh = await self._einspeisung_zwischen(sensor, gegen.get("von_stat") or p["von"], p["bis"] + timedelta(days=1))
                hinweis = None
                if roh is not None and abs(roh - menge_sw) > max(50.0, 0.05 * menge_sw):
                    hinweis = "statistik_weicht_ab"
                p.pop("von_stat", None)
                return menge_sw, False, hinweis
        if not p.get("von_stat") and erster is not None and erster > p["von"] + timedelta(days=3):
            if erster > p["bis"]:
                return None, False, None
            p["von_stat"] = erster
        start = p.get("von_stat") or p["von"]
        roh = await self._einspeisung_zwischen(sensor, start, p["bis"] + timedelta(days=1))
        if roh is not None and not einspeisung.plausibel(roh, data, einspeisung.tage(start, p["bis"])):
            return None, True, None
        return roh, False, None

    async def _einspeisung_jahreswechsel(
        self, data: dict[str, Any], beginn: date | None, ende: date | None, heute: date, satz: float | None
    ) -> dict[str, Any]:
        """Schliesst fertige Abrechnungsjahre ab: sie kommen (einmal) in die Historie, mit dem Saldo als Uebertrag
        ins neue Jahr, wenn gewuenscht. Holt versaeumte Jahre nach (Home Assistant war offline) und legt nie ein
        Jahr zweimal an. Eine Jahresablesung, die erst nach dem Abschluss eingetragen wird, korrigiert den
        gebuchten Eintrag (gleicher Schluessel, andere Grenzen). Gibt die (neuen) Vertragsdaten zurueck."""
        modus = data.get(CONF_ABRECHNUNGSJAHR) or ABRECHNUNG_KALENDERJAHR
        # Jahre vor dem ersten Lauf werden nicht nachgebucht (ein alter Vertrag bekommt keine erfundenen Jahre)
        ab = _parse_date(data.get(CONF_EINSPEISUNG_AB))
        if ab is None:
            ab = heute
            self.hass.config_entries.async_update_entry(
                self.entry, data={**self.entry.data, CONF_EINSPEISUNG_AB: heute.isoformat()}
            )
            data = dict(self.entry.data)
        effs = einspeisung.perioden_effektiv(beginn, ende, heute, modus, einspeisung.ablesungen(data))
        aktuell = einspeisung.aktuelle_effektiv(effs, heute)
        historie = list(data.get(CONF_HISTORIE) or [])
        index = {
            str(e.get("feed_in_jahr")): n for n, e in enumerate(historie) if isinstance(e, dict) and e.get("feed_in_jahr")
        }
        # ein schon gebuchtes Jahr (auch ein berechnetes vor dem ersten Lauf) bleibt bei einer neuen Ablesung korrigierbar
        faellig = [
            i for i, p in enumerate(effs)
            if aktuell is not None and i < aktuell and (p["bis"] >= ab or p["key"].isoformat() in index)
        ]
        for i in faellig:  # ein berechnetes erstes Jahr zaehlt erst ab dem ersten Statistikpunkt
            n = index.get(effs[i]["key"].isoformat())
            teil = _parse_date(historie[n].get("teil_ab")) if n is not None else None
            if teil is not None:
                effs[i]["von_stat"] = teil
        neu = []
        angepasst = False
        for i in faellig:
            p = effs[i]
            n = index.get(p["key"].isoformat())
            if n is not None and historie[n].get("abrechnung") and not historie[n].get("neu_rechnen"):
                # Werte laut Abrechnung des Netzbetreibers werden nie ueberschrieben; nur Grenzen und Ablesung ziehen nach
                e = dict(historie[n])
                e["beginn"], e["ende"] = p["von"].isoformat(), p["bis"].isoformat()
                if p["ablesung"]:
                    e["ablesung_datum"], e["ablesung_stand"] = p["ablesung"][0].isoformat(), round(p["ablesung"][1], 2)
                else:
                    e.pop("ablesung_datum", None)
                    e.pop("ablesung_stand", None)
                if e != historie[n]:
                    historie[n] = e
                    angepasst = True
                continue
            if (
                n is None
                or historie[n].get("neu_rechnen")
                or historie[n].get("beginn") != p["von"].isoformat()
                or historie[n].get("ende") != p["bis"].isoformat()
                or _ablesung_geaendert(historie[n], p["ablesung"])
            ):
                neu.append(i)
        if angepasst and not neu:
            self.hass.config_entries.async_update_entry(self.entry, data={**self.entry.data, CONF_HISTORIE: historie})
            return dict(self.entry.data)
        if not neu:
            return data
        einmal = list(data.get(CONF_EINMALPOSTEN) or [])
        messstelle_tag = einspeisung.messstelle_aus(data)
        englisch = str(getattr(self.hass.config, "language", "") or "").lower().startswith("en")
        for i in neu:
            p = effs[i]
            von, bis = p["von"], p["bis"]
            alt = index.get(p["key"].isoformat())
            if alt is not None:  # Korrektur: der alte Uebertrag ins Folgejahr entfaellt
                try:
                    alt_ende = date.fromisoformat(str(historie[alt].get("ende")))
                except ValueError:
                    alt_ende = None
                if alt_ende is not None:
                    einmal = [
                        e for e in einmal
                        if not (isinstance(e, dict) and e.get(UEBERTRAG_KENNZEICHEN)
                                and str(e.get("datum"))[:10] == (alt_ende + timedelta(days=1)).isoformat())
                    ]
            eingespeist, _ = await self._einspeisung_menge_jahr(data, beginn, effs, i, heute, False)
            tage_n = einspeisung.tage(p.get("von_stat") or von, bis)
            war_berechnet = alt is not None and bool(historie[alt].get("berechnet"))
            ausgezahlt = self._ausgezahlt_jahr(data, von, bis, war_berechnet)
            uebertrag = _uebertrag_summe({CONF_EINMALPOSTEN: einmal}, von, bis)
            werte = einspeisung.abrechnung(eingespeist, satz, messstelle_tag, tage_n, ausgezahlt, uebertrag)
            eintrag = {
                "sparte": SPARTE_FEED_IN,
                "anbieter": data.get(CONF_ANBIETER),
                "tarif": data.get(CONF_TARIF),
                "beginn": von.isoformat(),
                "ende": bis.isoformat(),
                "arbeitspreis": round(satz, 6) if satz is not None else None,
                "abschlag": None if data.get(CONF_OHNE_ABSCHLAG) else _f(data.get(CONF_ABSCHLAG)),
                "eingespeist": round(eingespeist, 2) if eingespeist is not None else None,
                "verguetung": werte["verguetung"],
                "messstelle": werte["messstelle"],
                "ausgezahlt": ausgezahlt,
                "saldo": werte["saldo"],
                "abgeschlossen": heute.isoformat(),
                "automatisch": True,
                "feed_in_jahr": p["key"].isoformat(),
            }
            if p.get("von_stat"):
                eintrag["teil_ab"] = p["von_stat"].isoformat()
            if war_berechnet and not p["ablesung"]:  # ein berechnetes Jahr bleibt berechnet (etwa nach "Zuruecksetzen")
                eintrag["berechnet"] = True
                eintrag["automatisch"] = False
            if p["ablesung"]:
                eintrag["ablesung_datum"] = p["ablesung"][0].isoformat()
                eintrag["ablesung_stand"] = round(p["ablesung"][1], 2)
            if alt is not None:
                historie[alt] = eintrag
            else:
                index[p["key"].isoformat()] = len(historie)
                historie.append(eintrag)
            saldo = werte["saldo"]
            if data.get(CONF_SALDO_UEBERNEHMEN) and saldo is not None and abs(saldo) >= 0.005:
                einmal.append(
                    {
                        "bezeichnung": "Carry-over from the previous year" if englisch else "Übertrag aus dem Vorjahr",
                        "betrag": saldo,
                        "datum": (bis + timedelta(days=1)).isoformat(),
                        UEBERTRAG_KENNZEICHEN: True,
                    }
                )
        neue_daten = {**self.entry.data, CONF_HISTORIE: historie[-HISTORIE_MAX:], CONF_EINMALPOSTEN: einmal[-EINMALPOSTEN_MAX:]}
        if not einmal:
            neue_daten.pop(CONF_EINMALPOSTEN, None)
        self.hass.config_entries.async_update_entry(self.entry, data=neue_daten)
        return dict(self.entry.data)

    @staticmethod
    def _letzte_ablesung(data: dict[str, Any], heute: date) -> dict[str, Any] | None:
        gueltig = [(d, jahr, s) for jahr, (d, s) in einspeisung.ablesungen(data).items() if d <= heute]
        if not gueltig:
            return None
        d, jahr, s = max(gueltig)
        return {"jahr": jahr.isoformat(), "datum": d.isoformat(), "stand": round(s, 2)}

    async def _einspeisung_zaehlerstand(self, sensor_id: str | None) -> float | None:
        """Der aktuelle Stand des Einspeisezaehlers in kWh (nur ein gueltiger Wert), zum Vorfuellen der Jahresablesung."""
        if not sensor_id:
            return None
        state = self.hass.states.get(sensor_id)
        wert = einspeisung.zahl(state.state) if state is not None else None
        if wert is None or wert < 0:
            return None
        return round(wert * await _einheit_faktor(self.hass, sensor_id), 2)

    async def _ablesung_mit_sensor(self, abl: dict[str, Any] | None) -> dict[str, Any] | None:
        """Die letzte Jahresablesung samt Sensorstand am selben Tag (nur Anzeige; fehlt, wenn der Sensor am Tag keinen Wert hat)."""
        if abl is None:
            return None
        tag = _parse_date(abl.get("datum"))
        sensor = await self.async_ablesung_vorschlag(tag) if tag is not None else None
        return {**abl, "sensor_stand": sensor} if sensor is not None else abl

    async def _historie_mit_sensor(self, historie: list[Any]) -> list[Any]:
        """Die Historie fuer die Anzeige: je Jahr mit Ablesung der Sensorstand am Ablesetag und, bei zwei aufeinander
        folgenden Ablesungen, Zaehler- und Sensormenge des Jahres. Nur Anzeige, die Rechnung bleibt unveraendert."""
        if not self.entry.data.get(CONF_EINSPEISE_SENSOR):
            return historie
        ergebnis: list[Any] = []
        vorher: dict[str, Any] | None = None
        for e in historie:
            if not isinstance(e, dict) or not e.get("feed_in_jahr") or not e.get("ablesung_datum"):
                ergebnis.append(e)
                vorher = e if isinstance(e, dict) and e.get("feed_in_jahr") else None
                continue
            tag, stand = _parse_date(e.get("ablesung_datum")), _f(e.get("ablesung_stand"))
            sensor = await self.async_ablesung_vorschlag(tag) if tag is not None else None
            neu = dict(e)
            if sensor is not None:
                neu["sensor_stand"] = sensor
                if vorher and vorher.get("sensor_stand") is not None and stand is not None and _f(vorher.get("ablesung_stand")) is not None:
                    neu["zaehler_menge"] = round(stand - _f(vorher["ablesung_stand"]), 2)
                    neu["sensor_menge"] = round(sensor - vorher["sensor_stand"], 2)
            ergebnis.append(neu)
            vorher = neu
        return ergebnis

    async def _ablesung_gegenprobe(
        self, data: dict[str, Any], sensor: str, effs: list[dict[str, Any]], i: int, datum: date, stand: float, heute: date
    ) -> dict[str, Any] | None:
        """Gegenprobe der Jahresablesung gegen den Sensor. Der Netzzaehler und die Messung des Wechselrichters weichen
        leicht voneinander ab, deshalb gilt eine Toleranz von max(50 kWh, 3 % des Sensorstands). None, wenn der Stand
        passt oder der Sensor keine Werte hat; sonst die Zahlen fuer die Rueckfrage."""
        _s0, t0 = await self._start_paar(sensor, effs, i)
        if t0 is None:
            return None
        faktor = await _einheit_faktor(self.hass, sensor)
        anfang = round(t0 * faktor, 2)
        toleranz = max(50.0, 0.03 * abs(anfang))
        menge = stand - anfang
        tage_n = einspeisung.tage(effs[i]["von"], datum)
        anlage = einspeisung.zahl(data.get(CONF_ANLAGE_KWP))
        grenze = round(anlage * 24.0 * tage_n, 2) if anlage and anlage > 0 and tage_n > 0 else None
        gruende: list[str] = []
        if menge < -toleranz:
            gruende.append("unter_anfang")
        if grenze is not None and menge - toleranz > grenze:
            gruende.append("zu_viel")
        # nicht mehr als der Zaehler am Ende des Abrechnungsjahres (bzw. heute) hatte
        nach = effs[i]["nominal_bis"] + timedelta(days=1)
        if nach <= heute:
            _s1, t1 = await _get_historic_value(self.hass, sensor, nach)
        else:
            _s1, t1 = await _get_latest_sum(self.hass, sensor)
        ende = round(t1 * faktor, 2) if (t1 is not None and t1 >= t0) else None
        if ende is not None and stand > ende + max(50.0, 0.03 * abs(ende)):
            gruende.append("ueber_ende")
        if not gruende:
            return None
        return {
            "gruende": gruende,
            "stand": round(float(stand), 2),
            "anfang_datum": effs[i]["von"].isoformat(),
            "anfang": anfang,
            "ende_datum": nach.isoformat() if nach <= heute else heute.isoformat(),
            "ende": ende,
            "max_menge": grenze,
            "toleranz": round(toleranz, 2),
        }

    async def async_jahresablesung_setzen(
        self, datum: date | None, stand: float | None, bestaetigt: bool = False
    ) -> str | dict[str, Any] | None:
        """Traegt die Jahresablesung ein (Tag und Zaehlerstand in kWh) oder loescht die letzte (`datum` None). Gibt
        None bei Erfolg zurueck, sonst den Fehlercode (invalid_date, invalid_stand, not_available). Der gemeldete
        Stand des Netzbetreibers ist massgeblich, der Sensor nur eine Gegenprobe: Kleine Abweichungen (Wechselrichter
        gegen Netzzaehler) sind in Ordnung, bei groesseren kommt `{"rueckfrage": {...}}` mit den Zahlen, und mit
        `bestaetigt` wird trotzdem gespeichert."""
        data = dict(self.entry.data)
        if data.get(CONF_SPARTE) != SPARTE_FEED_IN:
            return "not_available"
        heute = dt_util.now().date()
        beginn = _parse_date(data.get(CONF_BEGINN))
        ende = _parse_date(data.get(CONF_ENDE))
        modus = data.get(CONF_ABRECHNUNGSJAHR) or ABRECHNUNG_KALENDERJAHR
        liste = [dict(e) for e in (data.get(CONF_JAHRESABLESUNGEN) or []) if isinstance(e, dict)]
        if datum is None:
            letzte = self._letzte_ablesung(data, heute)
            if letzte is None:
                return "invalid_date"
            liste = [e for e in liste if str(e.get("jahr")) != letzte["jahr"]]
        else:
            if stand is None or not math.isfinite(stand) or stand < 0 or datum > heute or beginn is None:
                return "invalid_stand" if datum <= heute else "invalid_date"
            effs = einspeisung.perioden_effektiv(beginn, ende, heute, modus, einspeisung.ablesungen(data))
            i = next((n for n, p in enumerate(effs) if p["von"] <= datum <= p["nominal_bis"]), None)
            if i is None:
                return "invalid_date"
            sensor = data.get(CONF_EINSPEISE_SENSOR)
            if sensor and not bestaetigt:
                rueckfrage = await self._ablesung_gegenprobe(data, sensor, effs, i, datum, stand, heute)
                if rueckfrage is not None:
                    return {"rueckfrage": rueckfrage}
            key = effs[i]["key"].isoformat()
            liste = [e for e in liste if str(e.get("jahr")) != key]
            liste.append({"jahr": key, "datum": datum.isoformat(), "stand": round(float(stand), 2)})
        neu = {**self.entry.data, CONF_JAHRESABLESUNGEN: liste[-ABLESUNGEN_MAX:]}
        if not liste:
            neu.pop(CONF_JAHRESABLESUNGEN, None)
        self.hass.config_entries.async_update_entry(self.entry, data=neu)
        return None

    async def _vorjahre_zeilen(self, data: dict[str, Any], heute: date) -> dict[str, Any]:
        """Die Vorjahre einer Einspeisung aus der Sensor-Historie (nichts wird gespeichert): je Abrechnungsjahr vom
        Vertragsbeginn bis vor das laufende die eingespeisten kWh aus der Langzeitstatistik, die Verguetung mit dem
        heutigen Satz und der Messstellenbetrieb. Nur Jahre, die die Statistik deckt; ein Anfangsjahr zaehlt ab dem
        ersten Statistikpunkt ("ab"). Bereits gebuchte Jahre stehen als "vorhanden" da und werden nie neu gerechnet."""
        beginn = _parse_date(data.get(CONF_BEGINN))
        ende = _parse_date(data.get(CONF_ENDE))
        modus = data.get(CONF_ABRECHNUNGSJAHR) or ABRECHNUNG_KALENDERJAHR
        sensor = data.get(CONF_EINSPEISE_SENSOR)
        satz, quelle, _ersatz = self._einspeisung_satz(data)
        tag = einspeisung.messstelle_aus(data)
        effs = einspeisung.perioden_effektiv(beginn, ende, heute, modus, einspeisung.ablesungen(data))
        aktuell = einspeisung.aktuelle_effektiv(effs, heute)
        historie = [e for e in (data.get(CONF_HISTORIE) or []) if isinstance(e, dict) and e.get("feed_in_jahr")]
        vorhanden = {str(e["feed_in_jahr"]): e for e in historie}
        erster = await _get_first_stat_day(self.hass, sensor, beginn) if (sensor and beginn) else None
        plan = [] if data.get(CONF_OHNE_ABSCHLAG) else abschlag_plan(data)
        zeilen: list[dict[str, Any]] = []
        for i, p in enumerate(effs if aktuell is not None else []):
            if i >= aktuell:
                break
            key = p["key"].isoformat()
            zeile: dict[str, Any] = {
                "key": key, "von": p["von"].isoformat(), "bis": p["bis"].isoformat(), "ab": None,
                "eingespeist": None, "verguetung": None, "messstelle": None, "ausgezahlt": None, "saldo": None,
                "hinweis": None,
            }
            if key in vorhanden:
                e = vorhanden[key]
                art = (
                    "abrechnung" if e.get("abrechnung") else "abgelesen" if e.get("ablesung_datum")
                    else "berechnet" if e.get("berechnet") else "automatisch"
                )
                zeile.update(status="vorhanden", art=art, eingespeist=e.get("eingespeist"), verguetung=e.get("verguetung"),
                             messstelle=e.get("messstelle"), ausgezahlt=e.get("ausgezahlt"), saldo=e.get("saldo"))
                zeilen.append(zeile)
                continue
            zeile.update(status="keine_statistik", art=None)
            if sensor:
                q = dict(p)
                effs2 = list(effs)
                effs2[i] = q
                if self._ablese_betroffen(effs, i):
                    s0, _t0 = await self._start_paar(sensor, effs, i)
                    if erster is not None and erster > p["von"] + timedelta(days=3):
                        s0 = None  # eine spaete Statistik gilt nie als Jahresanfang
                    menge, unplausibel, hinweis = (None, False, None)
                    if s0 is not None:
                        menge, unplausibel, hinweis = await self._einspeisung_menge_jahr_h(data, beginn, effs2, i, heute, False)
                else:
                    menge, unplausibel, hinweis = await self._einspeisung_menge_jahr_h(data, beginn, effs2, i, heute, False)
                if unplausibel:
                    zeile["status"] = "unplausibel"
                elif menge is not None:
                    start = q.get("von_stat") or p["von"]
                    if q.get("von_stat"):
                        zeile["ab"] = q["von_stat"].isoformat()
                    ausgezahlt = self._einspeisung_ausgezahlt(data, p["von"], p["bis"]) if plan else 0.0
                    w = einspeisung.abrechnung(menge, satz, tag, einspeisung.tage(start, p["bis"]), ausgezahlt, 0.0)
                    zeile.update(status="neu", eingespeist=round(menge, 2), verguetung=w["verguetung"],
                                 messstelle=w["messstelle"], ausgezahlt=ausgezahlt if plan else None, saldo=w["saldo"],
                                 hinweis=hinweis)
            zeilen.append(zeile)
        return {
            "jahre": zeilen, "satz": satz, "satz_quelle": quelle, "messstelle_tag": tag,
            "statistik_ab": erster.isoformat() if erster else None, "sensor": sensor,
            "abschlaege": bool(plan),
            "hinweis": next((z["hinweis"] for z in zeilen if z.get("hinweis")), None),
        }

    async def async_vorjahre_vorschau(self) -> dict[str, Any] | str:
        """Die Vorschau der berechenbaren Vorjahre (siehe _vorjahre_zeilen) oder ein Fehlercode."""
        data = dict(self.entry.data)
        if data.get(CONF_SPARTE) != SPARTE_FEED_IN:
            return "not_available"
        if not data.get(CONF_EINSPEISE_SENSOR) or _parse_date(data.get(CONF_BEGINN)) is None:
            return "no_sensor"
        return await self._vorjahre_zeilen(data, dt_util.now().date())

    async def async_vorjahre_uebernehmen(self, keys: list[str]) -> int | str:
        """Speichert die gewaehlten berechneten Vorjahre in der Historie (gekennzeichnet \"berechnet\"). Gebuchte Jahre
        werden nie ueberschrieben oder doppelt angelegt. Gibt die Zahl der neuen Eintraege oder einen Fehlercode zurueck."""
        vorschau = await self.async_vorjahre_vorschau()
        if isinstance(vorschau, str):
            return vorschau
        heute = dt_util.now().date()
        satz = vorschau["satz"]
        historie = list(self.entry.data.get(CONF_HISTORIE) or [])
        schon = {str(e.get("feed_in_jahr")) for e in historie if isinstance(e, dict)}
        neu = 0
        for z in vorschau["jahre"]:
            if z["key"] not in keys or z["status"] != "neu" or z["key"] in schon:
                continue
            eintrag = {
                "sparte": SPARTE_FEED_IN,
                "anbieter": self.entry.data.get(CONF_ANBIETER),
                "tarif": self.entry.data.get(CONF_TARIF),
                "beginn": z["von"],
                "ende": z["bis"],
                "arbeitspreis": round(satz, 6) if satz is not None else None,
                "abschlag": None,
                "eingespeist": z["eingespeist"],
                "verguetung": z["verguetung"],
                "messstelle": z["messstelle"],
                "ausgezahlt": z["ausgezahlt"] or 0.0,
                "saldo": z["saldo"],
                "abgeschlossen": heute.isoformat(),
                "automatisch": False,
                "berechnet": True,
                "feed_in_jahr": z["key"],
            }
            if z["ab"]:
                eintrag["teil_ab"] = z["ab"]
            historie.append(eintrag)
            neu += 1
        if neu:
            historie.sort(key=lambda e: str(e.get("beginn") or "") if isinstance(e, dict) else "")
            self.hass.config_entries.async_update_entry(
                self.entry, data={**self.entry.data, CONF_HISTORIE: historie[-HISTORIE_MAX:]}
            )
        return neu

    async def async_ablesung_vorschlag(self, datum: date) -> float | None:
        """Der Zaehlerstand (kWh) am Ende des Tages `datum` aus der Sensor-Historie, zum Vorschlagen im Dialog."""
        sensor = self.entry.data.get(CONF_EINSPEISE_SENSOR)
        if not sensor or self.entry.data.get(CONF_SPARTE) != SPARTE_FEED_IN:
            return None
        heute = dt_util.now().date()
        if datum >= heute:
            return await self._einspeisung_zaehlerstand(sensor)
        erster = await _get_first_stat_day(self.hass, sensor, datum)
        if erster is not None and erster > datum + timedelta(days=4):
            return None  # eine spaete Statistik gilt nie als Stand dieses Tages
        _s, t = await _get_historic_value(self.hass, sensor, datum + timedelta(days=1))
        if t is None:
            return None
        return round(t * await _einheit_faktor(self.hass, sensor), 2)

    @staticmethod
    def _sondertilgungen_liste(data: dict[str, Any]) -> list[dict[str, Any]]:
        """Die Sondertilgungen des Kredits fuer die Oberflaeche, in der gespeicherten Reihenfolge (der Index gehoert
        zu den Befehlen zum Aendern und Loeschen), je mit der Rate, ab der sie wirkt."""
        zeilen: list[dict[str, Any]] = []
        for eintrag in data.get(CONF_SONDERTILGUNGEN) or []:
            if not isinstance(eintrag, dict):
                continue
            tag = _parse_date(eintrag.get("datum"))
            zeilen.append(
                {
                    "datum": eintrag.get("datum"),
                    "betrag": _f(eintrag.get("betrag")),
                    "wirkt_ab": loan.sonder_wirkt_ab(data, tag) if tag else None,
                }
            )
        return zeilen

    def _saldo_kette(self, data: dict[str, Any], historie: list[dict[str, Any]], einmal: list[dict[str, Any]], ab: int) -> list[dict[str, Any]]:
        """Rechnet den Saldo des Jahres `ab` und aller folgenden gebuchten Jahre neu (Vergütung − Messstelle − ausgezahlt
        + Übertrag) und fuehrt den Uebertrag ins jeweils naechste Jahr nach (nur mit \"Saldo uebernehmen\"). Aendert die
        Liste `einmal` und gibt sie zurueck."""
        englisch = str(getattr(self.hass.config, "language", "") or "").lower().startswith("en")
        for n in range(ab, len(historie)):
            e = historie[n]
            if not isinstance(e, dict) or not e.get("feed_in_jahr"):
                continue
            von, bis = _parse_date(e.get("beginn")), _parse_date(e.get("ende"))
            if von is None or bis is None:
                continue
            verguetung = _f(e.get("verguetung"))
            if verguetung is not None:
                uebertrag = _uebertrag_summe({CONF_EINMALPOSTEN: einmal}, von, bis)
                e["saldo"] = round(
                    verguetung - (_f(e.get("messstelle")) or 0.0) - (_f(e.get("ausgezahlt")) or 0.0) + uebertrag, 2
                )
            if not data.get(CONF_SALDO_UEBERNEHMEN):
                continue
            tag = (bis + timedelta(days=1)).isoformat()
            einmal = [
                x for x in einmal
                if not (isinstance(x, dict) and x.get(UEBERTRAG_KENNZEICHEN) and str(x.get("datum"))[:10] == tag)
            ]
            saldo = _f(e.get("saldo"))
            if saldo is not None and abs(saldo) >= 0.005:
                einmal.append({
                    "bezeichnung": "Carry-over from the previous year" if englisch else "Übertrag aus dem Vorjahr",
                    "betrag": saldo, "datum": tag, UEBERTRAG_KENNZEICHEN: True,
                })
        return einmal

    async def async_jahr_abrechnung_setzen(
        self, key: str, werte: dict[str, Any] | None, zuruecksetzen: bool = False
    ) -> str | dict[str, Any]:
        """Uebernimmt die Werte der Jahresabrechnung des Netzbetreibers fuer ein gebuchtes Abrechnungsjahr (eingespeist,
        Verguetung, Messstellenbetrieb, ausgezahlt; leere Felder bleiben wie berechnet). Der Saldo wird neu gerechnet,
        das Jahr bekommt das Kennzeichen `abrechnung` und wird nie wieder automatisch ueberschrieben. Mit
        `zuruecksetzen` wird das Jahr wieder wie sonst berechnet. Gibt {} oder {\"warnung\": ...} zurueck, sonst einen
        Fehlercode (not_available, invalid_date, invalid_value)."""
        data = dict(self.entry.data)
        if data.get(CONF_SPARTE) != SPARTE_FEED_IN:
            return "not_available"
        historie = [dict(e) if isinstance(e, dict) else e for e in (data.get(CONF_HISTORIE) or [])]
        n = next((i for i, e in enumerate(historie) if isinstance(e, dict) and str(e.get("feed_in_jahr")) == str(key)), None)
        if n is None:
            return "invalid_date"
        e = historie[n]
        if zuruecksetzen:
            e["neu_rechnen"] = True
            self.hass.config_entries.async_update_entry(self.entry, data={**data, CONF_HISTORIE: historie})
            return {}
        clean: dict[str, float] = {}
        for feld in ("eingespeist", "verguetung", "messstelle", "ausgezahlt"):
            roh = (werte or {}).get(feld)
            if roh in (None, ""):
                continue
            try:
                zahl = float(roh)
            except (TypeError, ValueError):
                return "invalid_value"
            if not math.isfinite(zahl) or zahl < 0:
                return "invalid_value"
            clean[feld] = round(zahl, 2)
        if not clean:
            return "invalid_value"
        e.update(clean)
        if "eingespeist" in clean and "verguetung" not in clean and _f(e.get("arbeitspreis")) is not None:
            e["verguetung"] = round(clean["eingespeist"] * _f(e.get("arbeitspreis")), 2)
        e["abrechnung"] = True
        e.pop("neu_rechnen", None)
        einmal = [x for x in (data.get(CONF_EINMALPOSTEN) or []) if isinstance(x, dict)]
        einmal = self._saldo_kette(data, historie, einmal, n)
        neu = {**data, CONF_HISTORIE: historie, CONF_EINMALPOSTEN: einmal[-EINMALPOSTEN_MAX:]}
        if not einmal:
            neu.pop(CONF_EINMALPOSTEN, None)
        self.hass.config_entries.async_update_entry(self.entry, data=neu)
        von, bis = _parse_date(e.get("beginn")), _parse_date(e.get("ende"))
        menge = clean.get("eingespeist")
        if menge is not None and von is not None and bis is not None and not einspeisung.plausibel(menge, data, einspeisung.tage(von, bis)):
            return {"warnung": "menge_unplausibel"}
        return {}

    async def _update_einspeisung(self, data: dict[str, Any], heute: date) -> dict[str, Any]:
        """Alle Werte eines Einspeisevertrags (Sparte feed_in), siehe einspeisung.py."""
        beginn = _parse_date(data.get(CONF_BEGINN))
        ende = _parse_date(data.get(CONF_ENDE))
        modus = data.get(CONF_ABRECHNUNGSJAHR) or ABRECHNUNG_KALENDERJAHR
        satz, quelle, ersatz = self._einspeisung_satz(data)
        data = await self._einspeisung_jahreswechsel(data, beginn, ende, heute, satz)
        effs = einspeisung.perioden_effektiv(beginn, ende, heute, modus, einspeisung.ablesungen(data))
        i_aktuell = einspeisung.aktuelle_effektiv(effs, heute)
        periode = (effs[i_aktuell]["von"], effs[i_aktuell]["bis"]) if i_aktuell is not None else None
        messstelle_tag = einspeisung.messstelle_aus(data)
        ohne_abschlag = bool(data.get(CONF_OHNE_ABSCHLAG))
        abschlag = None if ohne_abschlag else _f(data.get(CONF_ABSCHLAG))

        werte: dict[str, Any] = {}
        unplausibel = False
        if beginn is not None and periode is not None:
            von, bis = periode
            bis_heute = min(max(heute, von), bis)
            tage_vergangen = einspeisung.tage(von, bis_heute) if heute >= von else 0
            tage_gesamt = einspeisung.tage(von, bis)
            bisher, unplausibel = await self._einspeisung_menge_jahr(
                data, beginn, effs, i_aktuell, heute, effs[i_aktuell]["ablesung"] is None
            )
            anteil = None
            if bisher is not None and data.get(CONF_EINSPEISE_SENSOR) and heute <= bis:
                anteil = await self._einspeisung_vorjahr_anteil(data[CONF_EINSPEISE_SENSOR], beginn, von, heute)
            prognose, methode = einspeisung.hochrechnen(bisher, tage_vergangen, tage_gesamt, anteil)
            ausgezahlt = self._einspeisung_ausgezahlt(data, von, bis_heute)
            uebertrag = _uebertrag_summe(data, von, heute)
            jetzt = einspeisung.abrechnung(bisher, satz, messstelle_tag, tage_vergangen, ausgezahlt, uebertrag)
            monate_gesamt = einspeisung.monate(von, bis)
            ausgezahlt_ende = self._einspeisung_ausgezahlt(data, von, bis)
            ende_werte = einspeisung.abrechnung(prognose, satz, messstelle_tag, tage_gesamt, ausgezahlt_ende, uebertrag)
            empfehlung = None
            if abschlag is not None and ende_werte["verguetung"] is not None and monate_gesamt > 0:
                netto = ende_werte["verguetung"] - ende_werte["messstelle"] + uebertrag
                empfehlung = round(max(netto, 0.0) / monate_gesamt, 2)
            werte = {
                "einspeisung_bisher": bisher,
                "einspeisung_hochgerechnet": prognose,
                "einspeisung_methode": methode,
                "verguetung_bisher": jetzt["verguetung"],
                "messstelle_bisher": jetzt["messstelle"],
                "ausgezahlt_bisher": ausgezahlt,
                "einspeisung_saldo": jetzt["saldo"],
                "verguetung_prognose": ende_werte["verguetung"],
                "messstelle_prognose": ende_werte["messstelle"],
                "einspeisung_saldo_prognose": ende_werte["saldo"],
                "einspeisung_abschlag_empfohlen": empfehlung,
                "abrechnungsjahr_von": von,
                "abrechnungsjahr_bis": bis,
                "abrechnungsjahr_tage": tage_vergangen,
                "uebertrag": uebertrag or None,
            }

        laufend = (
            {"eingespeist": werte.get("einspeisung_bisher"), "verguetung": werte.get("verguetung_bisher"),
             "messstelle": werte.get("messstelle_bisher"), "ausgezahlt": werte.get("ausgezahlt_bisher")}
            if werte else None
        )
        gesamt = einspeisung.gesamt(data.get(CONF_HISTORIE), laufend)
        restlaufzeit = (ende - heute).days if ende is not None else None
        monate = int(data.get(CONF_ERINNERUNG_MONATE) or 0)
        bestaetigt = bool(data.get(CONF_KUENDIGUNG_BESTAETIGT))
        frist = _monate_wert(data.get(CONF_KUENDIGUNGSFRIST))
        frist_tage = _tage_wert(data.get(CONF_KUENDIGUNGSFRIST_TAGE))
        mindest = _monate_wert(data.get(CONF_MINDESTLAUFZEIT))
        kuendigung_bis = _kuendigung_bis(ende, frist, frist_tage)
        erinnerung_datum = (
            _minus_months(ende, monate + frist) - timedelta(days=frist_tage) if (ende is not None and monate) else None
        )
        archiviert_am = _parse_date(data.get(CONF_ARCHIVIERT))
        archiviert = archiviert_am is not None
        aktiv = bool(
            erinnerung_datum is not None
            and ende is not None
            and erinnerung_datum <= heute <= ende
            and not bestaetigt
            and not archiviert
        )
        await self._handle_reminder(aktiv, ende, data)
        historie = list(data.get(CONF_HISTORIE) or [])
        hinweis = None
        if unplausibel:
            hinweis = "implausible_meter"
        elif ersatz and data.get(CONF_VERGUETUNG_SENSOR):
            hinweis = "satz_ersatz"
        elif satz is None:
            hinweis = "satz_unbekannt"
        return {
            "currency": self.hass.config.currency or "EUR",
            CONF_SPARTE: SPARTE_FEED_IN,
            CONF_ANBIETER: data.get(CONF_ANBIETER),
            CONF_TARIF: data.get(CONF_TARIF),
            CONF_ICON: data.get(CONF_ICON) or None,
            CONF_GRUPPE: str(data.get(CONF_GRUPPE) or "").strip()[:60] or None,
            CONF_BEGINN: beginn,
            CONF_ENDE: ende,
            "restlaufzeit": restlaufzeit,
            CONF_ABRECHNUNGSJAHR: modus,
            CONF_EINSPEISE_SENSOR: data.get(CONF_EINSPEISE_SENSOR),
            CONF_VERGUETUNG_SENSOR: data.get(CONF_VERGUETUNG_SENSOR),
            "verguetung_satz": satz,
            "verguetung_quelle": quelle,
            "verguetung_hinweis": hinweis,
            "verguetung_stufen": bool(
                _f(data.get(CONF_ANLAGE_KWP)) and _f(data.get(CONF_VERGUETUNG_2)) is not None
            ),
            CONF_VERGUETUNG: _f(data.get(CONF_VERGUETUNG)),
            CONF_VERGUETUNG_2: _f(data.get(CONF_VERGUETUNG_2)),
            CONF_ANLAGE_KWP: _f(data.get(CONF_ANLAGE_KWP)),
            CONF_STUFE_GRENZE_KWP: _f(data.get(CONF_STUFE_GRENZE_KWP)),
            CONF_MESSSTELLE_TAG: messstelle_tag,
            CONF_OHNE_ABSCHLAG: ohne_abschlag,
            CONF_ABSCHLAG: abschlag,
            "zahlweise": "monthly",
            "abschlag_je_zahlung": abschlag,
            "abschlag_geplant": (
                {"ab": geplant[0].isoformat(), "betrag_je_zahlung": round(geplant[1], 2)}
                if (geplant := abschlag_geplant(data)) and not ohne_abschlag
                else None
            ),
            CONF_SALDO_UEBERNEHMEN: bool(data.get(CONF_SALDO_UEBERNEHMEN)),
            **werte,
            **gesamt,
            "ablesung_faellig": bool(i_aktuell is not None and einspeisung.ablesung_faellig(effs[i_aktuell], heute)),
            "jahresablesung": await self._ablesung_mit_sensor(self._letzte_ablesung(data, heute)),
            "einspeisung_zaehlerstand": await self._einspeisung_zaehlerstand(data.get(CONF_EINSPEISE_SENSOR)),
            # die Einnahmen zaehlen nicht in die Kosten der anderen Vertraege
            "kosten_bisher": None,
            "guthaben_bisher": werte.get("einspeisung_saldo"),
            "kosten_gesamt": None,
            "kosten_gesamt_vollstaendig": True,
            "laufzeiten_anzahl": len(historie) + (0 if archiviert else 1),
            "seit": beginn,
            "erinnerung_datum": erinnerung_datum,
            "erinnerung_aktiv": aktiv,
            "erinnerung_bestaetigt": bestaetigt,
            "erinnerung_monate": monate,
            "kuendigungsfrist": frist or None,
            "kuendigungsfrist_tage": frist_tage or None,
            "erinnerung_uhrzeit": (
                _uhrzeit_wert(data.get(CONF_ERINNERUNG_UHRZEIT)).strftime("%H:%M")
                if _uhrzeit_wert(data.get(CONF_ERINNERUNG_UHRZEIT)) is not None
                else None
            ),
            "kuendigung_bis": kuendigung_bis,
            "mindestlaufzeit": mindest or None,
            "abschlag_warnung_aktiv": False,
            "abschlag_warnung_zu_bestaetigen": False,
            "wechsel": None,
            "next": {},
            "archiviert": archiviert,
            "archiviert_am": archiviert_am,
            "archivierbar": bool(ende is not None and ende < heute and not archiviert),
            "historie": await self._historie_mit_sensor(historie),
            "verlaengerbar": False,
            "einmalposten": [e for e in (data.get(CONF_EINMALPOSTEN) or []) if isinstance(e, dict)],
            "abschlagsverlauf": [
                {"ab": tag.isoformat(), "betrag": round(betrag, 6), "betrag_je_zahlung": round(betrag, 2)}
                for tag, betrag in ([] if ohne_abschlag else abschlag_plan(data))
            ],
        }

    async def _async_update_data(self) -> dict[str, Any]:
        heute = dt_util.now().date()

        nxt = dict(self.entry.options)
        wechsel = _parse_date(nxt.get(NEXT_PREFIX + CONF_BEGINN)) if nxt else None
        if wechsel is not None and wechsel <= heute:
            # Verbrauch der letzten Laufzeit vor dem Wechsel einfrieren
            _vll = await self._verbrauch_letzte_laufzeit_jetzt()
            self._switch_now(_vll)
            nxt = {}

        # Geplante Abschlagsaenderung: am Stichtag in den Vertrag uebernehmen
        uebernommen = abschlag_geplant_anwenden(dict(self.entry.data), heute)
        if uebernommen is not None:
            self.hass.config_entries.async_update_entry(self.entry, data=uebernommen)

        data = dict(self.entry.data)

        # Rueckwaertskompatibilitaet: alte Sparten-Werte migrieren
        if data.get(CONF_SPARTE) in SPARTEN_MIGRATION:
            migrated_sparte = SPARTEN_MIGRATION[data[CONF_SPARTE]]
            _LOGGER.debug(
                "Tariffy '%s': Sparte migriert von '%s' zu '%s'",
                self.entry.title, data[CONF_SPARTE], migrated_sparte,
            )
            data = {**data, CONF_SPARTE: migrated_sparte}
            # Entry dauerhaft aktualisieren
            self.hass.config_entries.async_update_entry(
                self.entry, data=data
            )

        if data.get(CONF_SPARTE) == SPARTE_FEED_IN:
            return await self._update_einspeisung(data, heute)

        ende = _parse_date(data.get(CONF_ENDE))
        beginn = _parse_date(data.get(CONF_BEGINN))
        # Kredit / Finanzierung: Tilgungsplan; das Ende ergibt sich aus Beginn und Laufzeit
        ist_kredit = data.get(CONF_SPARTE) == SPARTE_LOAN
        kredit: dict[str, Any] = loan.berechne(data, heute) if ist_kredit else {}
        if ist_kredit and kredit.get("ende") is not None:
            ende = kredit["ende"]
        restlaufzeit = (ende - heute).days if ende is not None else None
        # Leasing: Kilometerstand (Sensor vor Handeingabe) gegen die erlaubten Kilometer
        ist_leasing = data.get(CONF_SPARTE) == SPARTE_LEASING
        leasing_werte: dict[str, Any] = (
            leasing.berechne(data, heute, self._km_stand(data.get(CONF_KM_SENSOR))) if ist_leasing else {}
        )
        laufzeit_monate = (ende - beginn).days / 30.44 if (beginn and ende) else 12.0

        arbeitspreis = _f(data.get(CONF_ARBEITSPREIS))
        arbeitspreis_roh = arbeitspreis  # der Preis des Vertrags, vor Statistik-Preisen und gewichteten Mischpreisen

        # ---- Dynamischer Tarif (Boersen-/Spotpreis, z.B. Tibber/aWATTar) ----
        # Der Arbeitspreis wird hier durch den Statistik-Mittelwert des
        # referenzierten Preissensors (+ fester Aufschlag) ueber den
        # bisherigen Vertragszeitraum ERSETZT — alle nachfolgenden Formeln
        # (kosten_bisher, geschaetzte_kosten_real, abschlag_anpassung_empfohlen,
        # jahreskosten, ...) bleiben dadurch unveraendert und rechnen einfach
        # mit dem effektiven Durchschnittspreis statt einem fixen Wert.
        # Liegt (noch) keine Statistik vor, bleibt der manuell eingegebene
        # arbeitspreis als Fallback erhalten.
        arbeitspreis_sensor = data.get(CONF_ARBEITSPREIS_SENSOR)
        arbeitspreis_aufschlag = _f(data.get(CONF_ARBEITSPREIS_AUFSCHLAG)) or 0.0
        arbeitspreis_aktuell: float | None = None
        arbeitspreis_mittelwert: float | None = None
        arbeitspreis_gewichtet: float | None = None
        if arbeitspreis_sensor:
            state = self.hass.states.get(arbeitspreis_sensor)
            live = _f(state.state) if state else None
            if live is not None:
                arbeitspreis_aktuell = round(live + arbeitspreis_aufschlag, 6)
            if beginn is not None:
                tz = dt_util.get_default_time_zone()
                start_dt = datetime.combine(beginn, datetime.min.time()).replace(tzinfo=tz)
                jetzt = dt_util.now()
                avg = await _get_average_price(
                    self.hass, arbeitspreis_sensor, start_dt, jetzt
                )
                # Verbrauchsgewichtet (#130): jede Stunde zaehlt so viel, wie in ihr
                # verbraucht wurde -- wie die Abrechnung eines dynamischen Tarifs.
                # Ohne Verbrauchsdaten (und beim Zweizaehlertarif) bleibt es beim
                # einfachen Mittelwert; fehlt der 'mean' des Preissensors, dient
                # der Stunden-'state' als Ersatz.
                verbrauch_id = (
                    data.get(CONF_VERBRAUCH_SENSOR)
                    if data.get(CONF_SPARTE) != SPARTE_ELECTRICITY_HT_NT
                    else None
                )
                einfach, gewichtet = await _get_price_stats(
                    self.hass, arbeitspreis_sensor, verbrauch_id, start_dt, jetzt
                )
                if avg is None:
                    avg = einfach
                if avg is not None:
                    arbeitspreis_mittelwert = round(avg + arbeitspreis_aufschlag, 6)
                    if gewichtet is not None:
                        arbeitspreis_gewichtet = round(gewichtet + arbeitspreis_aufschlag, 6)
                    arbeitspreis = (
                        arbeitspreis_gewichtet
                        if arbeitspreis_gewichtet is not None
                        else arbeitspreis_mittelwert
                    )

        # Kosten-Statistik des Anbieters (z. B. Tibber): der echte Preis der Abrechnung schlaegt
        # jeden Preissensor. Braucht den Zaehler, um die Kosten auf kWh umzulegen. Ohne das
        # Feld (Standard) aendert sich nichts.
        arbeitspreis_abrechnung: float | None = None
        kosten_id = data.get(CONF_KOSTEN_STATISTIK)
        verbrauch_id = data.get(CONF_VERBRAUCH_SENSOR)
        if kosten_id and verbrauch_id and beginn is not None and data.get(CONF_SPARTE) == SPARTE_ELECTRICITY:
            tz = dt_util.get_default_time_zone()
            start_dt = datetime.combine(beginn, datetime.min.time()).replace(tzinfo=tz)
            aus_kosten = await _get_price_from_costs(
                self.hass, kosten_id, verbrauch_id, start_dt, dt_util.now()
            )
            if aus_kosten is not None and aus_kosten[1] >= KOSTEN_MIN_ABDECKUNG:
                arbeitspreis_abrechnung = round(aus_kosten[0], 6)
                arbeitspreis = arbeitspreis_abrechnung

        grundpreis = _f(data.get(CONF_GRUNDPREIS))
        abschlag = _f(data.get(CONF_ABSCHLAG))
        # Strom ohne Abschlag (monatliche Abrechnung nach Verbrauch, z. B. Tibber): ohne Abschlag
        # gibt es kein Guthaben, keine Nachzahlung und keine Abschlag-Empfehlung. Ein Abschlag von
        # 0 wuerde sonst jeden Monat die vollen Kosten als "Nachzahlung" zeigen.
        ohne_abschlag = bool(data.get(CONF_OHNE_ABSCHLAG)) and data.get(CONF_SPARTE) == SPARTE_ELECTRICITY
        if ohne_abschlag:
            abschlag = None
        verbrauch = _f(data.get(CONF_JAHRESVERBRAUCH))
        # Zweitarif: Jahresverbrauch je Tarif (freiwillig). Ohne Gesamtwert gilt ihre Summe; ein
        # eingetragener Gesamtwert bleibt wie bisher unveraendert.
        verbrauch_ht = _f(data.get(CONF_JAHRESVERBRAUCH_HT))
        verbrauch_nt = _f(data.get(CONF_JAHRESVERBRAUCH_NT))
        if (
            data.get(CONF_SPARTE) == SPARTE_ELECTRICITY_HT_NT
            and verbrauch is None
            and verbrauch_ht is not None
            and verbrauch_nt is not None
        ):
            verbrauch = round(verbrauch_ht + verbrauch_nt, 2)
        brennwert = _f(data.get(CONF_BRENNWERT))
        zustandszahl = _f(data.get(CONF_ZUSTANDSZAHL))
        sparte = data.get(CONF_SPARTE)

        # Gasverbrauch -> kWh (einheitenabhängig)
        gas_einheit = data.get(CONF_GAS_EINHEIT, "m³")
        # Faktor des Gasverbrauchs zu kWh (nur Gas; None: nicht zu berechnen)
        gas_faktor = (
            gas_kwh_faktor(gas_einheit, brennwert, zustandszahl) if sparte == GAS_SPARTE else None
        )
        # Wasser direkt in Einheit (keine kWh-Umrechnung nötig)
        if sparte == WASSER_SPARTE:
            verbrauch_kwh = verbrauch  # bleibt in Wasser-Einheit (m³, L, gal, …)
        elif sparte == GAS_SPARTE:
            if gas_einheit in GAS_KWH_FAKTOR:
                verbrauch_kwh = (
                    round(verbrauch * GAS_KWH_FAKTOR[gas_einheit], 1)
                    if verbrauch else None
                )
            else:
                # m³, CCF, ft³ → brauchen Brennwert × Zustandszahl
                verbrauch_kwh = (
                    round(verbrauch * brennwert * (zustandszahl or 1.0), 1)
                    if (verbrauch and brennwert)
                    else None
                )
        else:
            verbrauch_kwh = verbrauch

        # Währung aus HA-Konfiguration (ISO-4217-Code, z.B. "EUR")
        currency = self.hass.config.currency or "EUR"

        # Wasser: Abwasser-Berechnung je nach Typ
        arbeitspreis_abwasser_raw = _f(data.get(CONF_ARBEITSPREIS_ABWASSER))
        abwasser_typ = data.get(CONF_ABWASSER_TYP, ABWASSER_TYP_PREIS)
        wasser_einheit = data.get(CONF_WASSER_EINHEIT, "m³")
        arbeitspreis_abwasser = arbeitspreis_abwasser_raw
        arbeitspreis_gesamt_wasser: float | None = None
        abwasser_pauschal_monat: float | None = None

        if sparte == WASSER_SPARTE and arbeitspreis is not None:
            if abwasser_typ == ABWASSER_TYP_PREIS and arbeitspreis_abwasser_raw is not None:
                # Fixer Preis/Einheit (DE/AT/CH): einfach addieren
                arbeitspreis_gesamt_wasser = round(arbeitspreis + arbeitspreis_abwasser_raw, 6)

            elif abwasser_typ == ABWASSER_TYP_PROZENT and arbeitspreis_abwasser_raw is not None:
                # % des Frischwasserpreises (US/UK/AU)
                # arbeitspreis_abwasser_raw = Prozentsatz (z.B. 80 = 80%)
                abwasser_preis_berechnet = round(arbeitspreis * arbeitspreis_abwasser_raw / 100, 6)
                arbeitspreis_gesamt_wasser = round(arbeitspreis + abwasser_preis_berechnet, 6)
                arbeitspreis_abwasser = abwasser_preis_berechnet  # für Sensor-Anzeige

            elif abwasser_typ == ABWASSER_TYP_PAUSCHAL and arbeitspreis_abwasser_raw is not None:
                # Pauschal pro Monat (FR/BE)
                abwasser_pauschal_monat = arbeitspreis_abwasser_raw
                arbeitspreis_gesamt_wasser = arbeitspreis  # Arbeitspreis bleibt gleich

        abschlagssumme = round(abschlag * laufzeit_monate, 2) if abschlag is not None else None

        # Jahreswerte und Zahlweise (nur Anzeige im Panel, keine neuen Sensoren): `abschlag` ist
        # immer der Betrag pro Monat, die Zahlweise sagt nur, wie er bezahlt wird.
        zahlweise = data.get(CONF_ZAHLWEISE)
        if zahlweise not in ZAHLWEISE_MONATE:
            zahlweise = DEFAULT_ZAHLWEISE
        abschlag_jahr = round(abschlag * 12, 2) if abschlag is not None else None
        abschlag_je_zahlung = (
            round(abschlag * ZAHLWEISE_MONATE[zahlweise], 2) if abschlag is not None else None
        )
        kosten_jahr = (
            round((abschlag + (grundpreis or 0)) * 12, 2) if abschlag is not None else None
        )

        # Bis heute faellige Abschlaege. Bei Pauschalvertraegen (Internet, Mobilfunk, ...)
        # sind das die Kosten bisher. Bewusst nur ein Datenwert, kein Sensor: bestehende
        # Installationen bekommen dadurch keine neuen Entitaeten.
        abschlag_bisher_gezahlt_wert: float | None = None
        naechste_zahlung: date | None = None
        if abschlag is not None and beginn is not None:
            if sparte not in METERED_SPARTEN:
                # Pauschalvertrag: gezaehlt werden die Abbuchungen (jede Rate am Tag der Zahlung, bei
                # monatlicher Zahlung also am Monatstag des Beginns), nicht ein tagesgenauer Anteil
                # Beginnt am Tag einer Abbuchung ein Folgevertrag, gehoert diese Abbuchung schon zu ihm: die
                # laufende Laufzeit zaehlt nur bis zum Tag davor (sonst stuende sie in beiden Laufzeiten)
                ende_zahlungen = ende
                if wechsel is not None and wechsel > heute and (ende is None or ende >= wechsel):
                    ende_zahlungen = wechsel - timedelta(days=1)
                abschlag_bisher_gezahlt_wert, naechste_zahlung = _abschlag_nach_zahlungen(
                    abschlag, ZAHLWEISE_MONATE[zahlweise], beginn, ende_zahlungen, heute, data
                )
                if zahlweise == DEFAULT_ZAHLWEISE:
                    naechste_zahlung = None  # bei monatlicher Zahlung gibt es dazu keine Anzeige
            else:
                monate_bisher = max(0, (heute - beginn).days) / 30.44
                if ende is not None:
                    monate_bisher = min(monate_bisher, laufzeit_monate)
                abschlag_bisher_gezahlt_wert = round(
                    _abschlag_bisher_gezahlt(abschlag, monate_bisher, beginn, data), 2
                )

        # ---- Echte Verbrauchsmessung via Sensor ----
        verbrauch_sensor = data.get(CONF_VERBRAUCH_SENSOR)
        verbrauch_bisher: float | None = None
        verbrauch_hochgerechnet: float | None = None
        prognose_real: float | None = None
        prognose_ohne_autarkie: float | None = None
        autark: dict[str, Any] | None = None
        prognose_linear: float | None = None  # die lineare Hochrechnung, wenn eine andere Methode gilt
        verbrauch_rollierend = False  # offener Vertrag ueber ein Jahr: "hochgerechnet" ist der Verbrauch der letzten 12 Monate
        prognose_historie: dict[str, Any] | None = None
        prognose_profil: dict[str, Any] | None = None
        profil_liste: list[float] | None = None
        prognose_monate: dict[str, Any] | None = None
        prognose_wechsel: dict[str, Any] | None = None
        verlauf_kosten: float | None = None  # Kosten der ganzen Laufzeit mit dem Preisverlauf (Stufe 3)
        prognose_preis: float | None = None  # der Mischpreis der Prognose, wenn er sich verschiebt
        prognose_verwendet = PROGNOSE_LINEAR
        abschlag_anpassung_empfohlen: float | None = None
        abschlag_kurz_vor_ende = False  # unter ABSCHLAG_SPAET_MONATE Restmonaten: keine Anpassung des Monatsbetrags mehr
        abschlag_naechste_laufzeit: float | None = None  # was ein Abschlag fuer eine ganze Laufzeit kosten muesste

        diag: dict[str, Any] = {}
        if verbrauch_sensor and beginn:
            manueller_start_wert = _f(data.get(CONF_VERBRAUCH_START_WERT))
            if manueller_start_wert is not None:
                # Manueller Override hat Vorrang vor der automatischen
                # LTS-Erkennung -- deckt den Fall ab, dass die Recorder-
                # Statistik des Sensors nicht bis zum Vertragsbeginn
                # zurueckreicht (z.B. nach einem Rename/Neuanlegen des
                # Sensors). WICHTIG: der Nutzer traegt hier den ECHTEN,
                # rohen Zaehlerstand ein -- das muss gegen den ECHTEN
                # aktuellen Zaehlerstand gerechnet werden, nicht gegen die
                # reset-sichere 'sum'-Statistik, deren Baseline ein
                # beliebiger, unbekannter Punkt in der Vergangenheit ist
                # (sum und roher Zustand unterscheiden sich sonst um genau
                # diese Baseline, was das Ergebnis unbrauchbar macht).
                _live = self.hass.states.get(verbrauch_sensor)
                aktuell = await self._aktueller_zaehlerstand(verbrauch_sensor)
                diag = {
                    "pfad": "manueller_startwert",
                    "startwert": manueller_start_wert,
                    "live_zustand": _live.state if _live else "fehlt",
                    "aktueller_zaehlerstand": aktuell,
                }
                if aktuell is not None:
                    verbrauch_bisher = round(
                        (aktuell - manueller_start_wert) * await _einheit_faktor(self.hass, verbrauch_sensor), 2
                    )
            else:
                # Aktuellen kumulierten Wert lesen (reset-sicher über 'sum', s.o.),
                # PLUS den dazugehoerigen rohen state -- als Absicherung gegen
                # Anomalien in der 'sum'-Statistik selbst (siehe
                # _pick_verbrauch_delta()). Fallback auf den rohen Live-Zustand,
                # falls die Statistik (noch) keinen Sum-Wert liefert (z.B.
                # brandneuer Sensor).
                aktuell_sum, aktuell_state = await _get_latest_sum(self.hass, verbrauch_sensor)
                live_state = self.hass.states.get(verbrauch_sensor)
                live_val = _f(live_state.state) if live_state else None
                if aktuell_sum is None:
                    aktuell_sum = live_val
                # Der aktuelle Live-Zustand ist praeziser/aktueller als der
                # ggf. etwas verzoegerte Statistik-state-Wert.
                if live_val is not None:
                    aktuell_state = live_val

                diag = {
                    "pfad": "statistik",
                    "live_zustand": live_state.state if live_state else "fehlt",
                    "aktuell_sum": aktuell_sum,
                    "aktuell_state": aktuell_state,
                }
                if aktuell_sum is not None:
                    offset_sum, offset_state = await self._get_verbrauch_offset(verbrauch_sensor, beginn)
                    diag["offset_sum"] = offset_sum
                    diag["offset_state"] = offset_state
                    verbrauch_bisher = _pick_verbrauch_delta(
                        aktuell_sum, offset_sum, aktuell_state, offset_state,
                        await _einheit_faktor(self.hass, verbrauch_sensor),
                    )

                if verbrauch_bisher is None:
                    # LTS für Vertragsbeginn nicht verfügbar — Sensor bleibt unbekannt.
                    # Kein Fallback-Offset setzen: beim nächsten Refresh erneut abfragen.
                    _LOGGER.debug(
                        "Tariffy '%s': Kein LTS-Offset für %s am %s — "
                        "verbrauch_bisher unbekannt.",
                        self.entry.title, verbrauch_sensor, beginn,
                    )

        if verbrauch_sensor and beginn:
            diag["ergebnis"] = verbrauch_bisher
            self._log_verbrauch_status(verbrauch_sensor, verbrauch_bisher, diag)

        # ---- Zweizaehlertarif: Niedertarif-Register dazu addieren ----
        # verbrauch_bisher (oben) ist an dieser Stelle das Hochtarif-Register
        # (verbrauch_sensor wird beim Zweizaehlertarif implizit als HT
        # verwendet, siehe const.py). Wird zu einem kombinierten Wert
        # aufaddiert; arbeitspreis wird auf den gewichteten Durchschnitt
        # beider Register umgestellt, damit Hochrechnung/kosten_bisher/
        # Prognose/Abschlag-Empfehlung unten UNVERAENDERT weiterrechnen
        # koennen, einfach mit diesem effektiven Preis statt einem festen.
        verbrauch_bisher_ht: float | None = None
        verbrauch_bisher_nt: float | None = None
        arbeitspreis_nt = _f(data.get(CONF_ARBEITSPREIS_NT))
        arbeitspreis_ht = arbeitspreis  # unvermischter HT-Preis, fuer kosten_ht_bisher unten
        kosten_ht_bisher: float | None = None
        kosten_nt_bisher: float | None = None
        if sparte == SPARTE_ELECTRICITY_HT_NT:
            verbrauch_bisher_ht = verbrauch_bisher
            verbrauch_sensor_nt = data.get(CONF_VERBRAUCH_SENSOR_NT)
            manueller_start_wert_nt = _f(data.get(CONF_VERBRAUCH_START_WERT_NT))
            verbrauch_bisher_nt = await self._verbrauch_bisher_fuer_sensor(
                verbrauch_sensor_nt, manueller_start_wert_nt, beginn, self._get_verbrauch_offset_nt
            )
            if verbrauch_bisher_ht is not None and arbeitspreis_ht is not None:
                kosten_ht_bisher = round(verbrauch_bisher_ht * arbeitspreis_ht, 2)
            if verbrauch_bisher_nt is not None and arbeitspreis_nt is not None:
                kosten_nt_bisher = round(verbrauch_bisher_nt * arbeitspreis_nt, 2)
            if verbrauch_bisher_ht is not None or verbrauch_bisher_nt is not None:
                verbrauch_bisher = round((verbrauch_bisher_ht or 0.0) + (verbrauch_bisher_nt or 0.0), 2)
                if (
                    arbeitspreis is not None
                    and arbeitspreis_nt is not None
                    and verbrauch_bisher > 0
                ):
                    arbeitspreis = round(
                        (
                            (verbrauch_bisher_ht or 0.0) * arbeitspreis
                            + (verbrauch_bisher_nt or 0.0) * arbeitspreis_nt
                        )
                        / verbrauch_bisher,
                        6,
                    )

        # Gutschrift je kWh (Strom und Strom HT/NT): ohne Sensor ist alles leer und nichts aendert sich
        gut: dict[str, Any] = {"aktiv": False, "menge": None, "betrag": None, "gekappt": False, "satz": None, "ergebnis": None, "rows": []}
        gut_prognose: dict[str, Any] | None = None
        if sparte in (SPARTE_ELECTRICITY, SPARTE_ELECTRICITY_HT_NT) and data.get(CONF_GUTSCHRIFT_SENSOR):
            gut = await self._gutschrift_rechnen(data, beginn, heute, verbrauch_bisher)

        aussen: dict[str, Any] = {}
        wasserpreis_voll: float | None = None  # nur mit Aussenzaehler: der Preis, ohne den Gartenanteil gewichtet
        if sparte == WASSER_SPARTE and data.get(CONF_AUSSENZAEHLER):
            aussen = await self._aussenzaehler(
                list(data[CONF_AUSSENZAEHLER]), beginn, verbrauch_bisher, verbrauch_sensor,
                arbeitspreis, arbeitspreis_gesamt_wasser,
            )
            if aussen["preis"] is not None:
                # der volle Preis (Frischwasser + Abwasser) bleibt fuer die Anzeige erhalten
                wasserpreis_voll = arbeitspreis_gesamt_wasser
                # wie beim Zweizaehlertarif: ab hier rechnet alles mit dem gewichteten Preis weiter
                arbeitspreis_gesamt_wasser = aussen["preis"]

        if verbrauch_bisher is not None and verbrauch_bisher > 0:
            vergangene_tage = (heute - beginn).days
            if vergangene_tage > 0:
                # Hochrechnung auf die tatsächliche Vertragslaufzeit,
                # nicht auf ein festes Kalenderjahr — ein Vertrag kann
                # auch mitten im Jahr beginnen/enden.
                vertrag_gesamttage = (ende - beginn).days if ende is not None else 365
                # Der Verbrauch reicht bis jetzt. In den ersten Tagen einer Laufzeit zaehlt deshalb der
                # laufende Tag anteilig mit: nur ganze Tage zu teilen ueberschaetzt die Hochrechnung dort
                # stark und laesst sie im Lauf des Tages ansteigen (#141). Danach bleibt es bei den ganzen
                # Tagen wie bisher, die Zahlen laufender Vertraege aendern sich also nicht.
                tage_zaehler = float(vergangene_tage)
                if vergangene_tage <= HOCHRECHNUNG_ANFANG_TAGE:
                    jetzt_lokal = dt_util.now()
                    tage_zaehler += (
                        jetzt_lokal.hour * 3600 + jetzt_lokal.minute * 60 + jetzt_lokal.second
                    ) / 86400
                verbrauch_hochgerechnet = round(
                    verbrauch_bisher / tage_zaehler * vertrag_gesamttage, 1
                )
                # Ein Vertrag ohne Ende, der laenger als ein Jahr laeuft, hat keine Laufzeit von 365 Tagen mehr: der
                # Verbrauch bisher reicht ueber ein Jahr, das Mittel seit Vertragsbeginn verzerrt die Jahreszeiten
                # (#141). Dann zaehlt der echte Verbrauch der letzten 12 Monate; ohne Statistik bleibt es bei der
                # bisherigen Rechnung. Mit PV-Autarkie bleibt alles wie bisher.
                if (
                    ende is None
                    and vergangene_tage > 365
                    and verbrauch_sensor
                    and not data.get(CONF_PV_AUTARKIE)
                    and sparte in (SPARTE_ELECTRICITY, SPARTE_ELECTRICITY_HT_NT, GAS_SPARTE, WASSER_SPARTE)
                ):
                    sensoren_jahr = [verbrauch_sensor]
                    if sparte == SPARTE_ELECTRICITY_HT_NT and data.get(CONF_VERBRAUCH_SENSOR_NT):
                        sensoren_jahr.append(data[CONF_VERBRAUCH_SENSOR_NT])
                    jahr = await self._verbrauch_letzte_12_monate(sensoren_jahr, heute)
                    if jahr is not None:
                        verbrauch_hochgerechnet = jahr
                        verbrauch_rollierend = True
                # PV-Autarkie (optional, nur Strom): den Netzbezug der Restlaufzeit saisonal normalisieren
                verbrauch_linear = verbrauch_hochgerechnet
                autark = None
                if data.get(CONF_PV_AUTARKIE) and sparte in ("electricity", SPARTE_ELECTRICITY_HT_NT):
                    if sparte == SPARTE_ELECTRICITY_HT_NT:
                        register = [
                            {"bezug": verbrauch_sensor, "bisher": verbrauch_bisher_ht, "preis": arbeitspreis_ht},
                            {"bezug": data.get(CONF_VERBRAUCH_SENSOR_NT), "bisher": verbrauch_bisher_nt, "preis": arbeitspreis_nt},
                        ]
                        if not register[1]["bezug"]:
                            register = []
                    else:
                        register = [{"bezug": verbrauch_sensor, "bisher": verbrauch_bisher, "preis": arbeitspreis}]
                    if register and all(r["bezug"] for r in register):
                        autark = await self._pv_autarkie(data, beginn, heute, vergangene_tage, vertrag_gesamttage, register)
                if autark is not None:
                    verbrauch_hochgerechnet = autark["verbrauch_hochgerechnet"]
                # Prognose aus der Historie (optional, nur Strom und Gas ohne PV-Autarkie): der Rest der Laufzeit
                # aus demselben Zeitraum des Vorjahres. Ohne die Option bleibt es bei der linearen Hochrechnung.
                elif (
                    data.get(CONF_PROGNOSE_METHODE) in _HISTORIE_JAHRE
                    and not data.get(CONF_PV_AUTARKIE)  # die PV-Autarkie hat Vorrang, auch ohne nutzbare Daten
                    and sparte in (SPARTE_ELECTRICITY, SPARTE_ELECTRICITY_HT_NT, GAS_SPARTE, WASSER_SPARTE)
                    and verbrauch_sensor
                ):
                    prognose_historie = await self._prognose_vertrag(
                        data, sparte, beginn, heute, ende, verbrauch_sensor, verbrauch_bisher,
                        bisher_ht=verbrauch_bisher_ht, bisher_nt=verbrauch_bisher_nt,
                        preis_ht=arbeitspreis_ht, preis_nt=arbeitspreis_nt,
                        aussen=aussen, frischpreis=arbeitspreis,
                        vollpreis=wasserpreis_voll if wasserpreis_voll is not None else arbeitspreis_gesamt_wasser,
                        jahre=_HISTORIE_JAHRE[data.get(CONF_PROGNOSE_METHODE)],
                    )
                    if prognose_historie is not None:
                        prognose_linear = verbrauch_hochgerechnet
                        verbrauch_hochgerechnet = prognose_historie["verbrauch"]
                        prognose_preis = prognose_historie.get("preis")
                        prognose_verwendet = PROGNOSE_HISTORIE
                # Prognose aus dem Jahresverbrauch und einem Monatsprofil (optional, fuer Nutzer ohne Statistik)
                elif (
                    data.get(CONF_PROGNOSE_METHODE) == PROGNOSE_PROFIL
                    and not data.get(CONF_PV_AUTARKIE)
                    and sparte in (SPARTE_ELECTRICITY, GAS_SPARTE, WASSER_SPARTE)
                    and verbrauch_sensor
                    and not (sparte == WASSER_SPARTE and data.get(CONF_AUSSENZAEHLER))
                ):
                    eigenes, _fehler = forecast.parse_profil(data.get(CONF_PROGNOSE_PROFIL))
                    prognose_profil = forecast.profil_prognose(
                        verbrauch_bisher,
                        _f(data.get(CONF_JAHRESVERBRAUCH)),
                        eigenes or forecast.STANDARDPROFILE[sparte],
                        beginn,
                        heute,
                        ende if ende is not None else beginn + timedelta(days=365),
                    )
                    if prognose_profil is not None:
                        prognose_profil["profil"] = "eigen" if eigenes else "standard"
                        profil_liste = eigenes or forecast.STANDARDPROFILE[sparte]
                        prognose_linear = verbrauch_hochgerechnet
                        verbrauch_hochgerechnet = prognose_profil["verbrauch"]
                        prognose_verwendet = PROGNOSE_PROFIL
                # Ist eine Methode gewaehlt, griff aber nicht (fehlende Statistik, zu junger Zaehler ...), ist die
                # verwendete Hochrechnung die lineare: sie steht dann auch in `prognose_linear`, damit sich die
                # Methoden immer vergleichen lassen
                if (
                    prognose_linear is None
                    and autark is None
                    and verbrauch_hochgerechnet is not None
                    and data.get(CONF_PROGNOSE_METHODE) not in (None, "", PROGNOSE_LINEAR)
                ):
                    prognose_linear = verbrauch_hochgerechnet
                # Monatsliste der Restlaufzeit und Preisaenderung innerhalb der Laufzeit (beides freiwillig: nur mit
                # einer gewaehlten Prognose-Methode oder einem eingetragenen Preiswechsel)
                wechsel = _parse_date(data.get(CONF_PREIS_AENDERUNG_DATUM))
                preis_neu = _f(data.get(CONF_ARBEITSPREIS_NEU))
                ende_prognose = ende if ende is not None else beginn + timedelta(days=365)
                wechsel_ok = bool(
                    wechsel is not None
                    and preis_neu is not None
                    and sparte in (SPARTE_ELECTRICITY, GAS_SPARTE)
                    and not data.get(CONF_TIERED)
                    and autark is None
                    and prognose_preis is None
                    and arbeitspreis is not None
                    and arbeitspreis == _f(data.get(CONF_ARBEITSPREIS))  # kein dynamischer Tarif
                    and heute < wechsel < ende_prognose
                )
                # Preisverlauf (Stufe 3): Prognose und Abschlag-Empfehlung mit dem Preis, der in jedem Stueck der
                # Restlaufzeit gilt. Geht das nicht eindeutig, bleibt alles wie vorher; ein angekuendigter
                # Preiswechsel ist dann Teil des Verlaufs.
                verlauf_vorb: dict[str, Any] | None = None
                if (
                    autark is None
                    and prognose_preis is None
                    and verbrauch_sensor
                    and verbrauch_bisher is not None
                    and verbrauch_hochgerechnet is not None
                ):
                    verlauf_vorb = await self._verlauf_vorbereiten(
                        data, sparte, beginn, heute, ende_prognose, gas_faktor, grundpreis, arbeitspreis,
                        arbeitspreis_roh, verbrauch_bisher, verbrauch_bisher_ht, verbrauch_bisher_nt,
                        aussen, arbeitspreis_abrechnung, wechsel, preis_neu,
                    )
                if verlauf_vorb is not None:
                    wechsel_ok = False
                if (
                    (data.get(CONF_PROGNOSE_METHODE) not in (None, "", PROGNOSE_LINEAR) or wechsel_ok or verlauf_vorb is not None)
                    and autark is None
                    and verbrauch_sensor
                    and verbrauch_bisher is not None
                    and verbrauch_hochgerechnet is not None
                ):
                    preis_basis = (
                        prognose_preis
                        if prognose_preis is not None
                        else (arbeitspreis_gesamt_wasser if sparte == WASSER_SPARTE and arbeitspreis_gesamt_wasser is not None else arbeitspreis)
                    )
                    sensoren = [verbrauch_sensor]
                    if sparte == SPARTE_ELECTRICITY_HT_NT and data.get(CONF_VERBRAUCH_SENSOR_NT):
                        sensoren.append(data[CONF_VERBRAUCH_SENSOR_NT])
                    if sparte == WASSER_SPARTE and data.get(CONF_AUSSENZAEHLER):
                        sensoren = []  # Garten und Pool verteilen sich anders als der Hauptzaehler: nach Tagen
                    prognose_monate = await self._prognose_monate(
                        data, beginn, heute, ende, sensoren, verbrauch_bisher, verbrauch_hochgerechnet,
                        prognose_verwendet, profil_liste, preis_basis,
                        verlauf_vorb["tage"] if verlauf_vorb is not None else (wechsel if wechsel_ok else None),
                        preis_neu if wechsel_ok else None,
                        gas_faktor or 1.0,
                        preis_fn=verlauf_vorb["preis_fn"] if verlauf_vorb is not None else None,
                    )
                    if prognose_monate is not None and verlauf_vorb is not None:
                        verlauf_kosten = self._verlauf_gesamtkosten(
                            verlauf_vorb, prognose_monate, gas_faktor or 1.0, laufzeit_monate, vergangene_tage
                        )
                    if prognose_monate is not None and wechsel_ok and prognose_monate["preis_gemischt"] is not None:
                        prognose_preis = prognose_monate["preis_gemischt"]
                        prognose_wechsel = {
                            "datum": wechsel.isoformat(),
                            "arbeitspreis_neu": preis_neu,
                            "arbeitspreis_gemischt": prognose_preis,
                        }
                # Bei Gas: m³ hochgerechnet → kWh
                if gas_faktor:
                    verbrauch_kwh_real = round(verbrauch_hochgerechnet * gas_faktor, 1)
                else:
                    verbrauch_kwh_real = verbrauch_hochgerechnet

                ap_real = (
                    arbeitspreis_gesamt_wasser
                    if sparte == WASSER_SPARTE and arbeitspreis_gesamt_wasser is not None
                    else arbeitspreis
                )
                ap_linear = ap_real
                if autark is not None and autark["preis"] is not None:
                    ap_real = autark["preis"]  # the mix of the tariffs shifts with the season
                if prognose_preis is not None:
                    ap_real = prognose_preis  # Prognose aus der Historie: der Mischpreis verschiebt sich mit der Saison
                if ap_real is not None:
                    # verbrauch_kwh_real ist bereits auf die gesamte
                    # Vertragslaufzeit hochgerechnet (s.o.), braucht
                    # hier keinen weiteren laufzeit_faktor mehr.
                    geschaetzte_kosten_real = round(
                        verbrauch_kwh_real * ap_real
                        + (grundpreis or 0) * laufzeit_monate,
                        2,
                    )
                    if verlauf_kosten is not None:
                        geschaetzte_kosten_real = verlauf_kosten
                    # Gutschrift je kWh: senkt die Kosten der ganzen Laufzeit um die erwartete Gutschrift
                    if gut["ergebnis"] is not None:
                        gut_prognose = gutschrift.prognose(
                            gut["rows"], heute, ende_prognose, gut["ergebnis"], verbrauch_kwh_real
                        )
                        if gut_prognose is not None:
                            geschaetzte_kosten_real = round(geschaetzte_kosten_real - gut_prognose["betrag"], 2)
                    if abschlag is not None:
                        # Abschlaege ueber die gesamte Laufzeit: das, was bis
                        # heute wirklich gezahlt wurde (eine Abschlags-Aenderung
                        # zaehlt erst ab ihrem Datum, siehe
                        # _abschlag_bisher_gezahlt) plus der aktuelle Abschlag
                        # fuer die Restlaufzeit. Ohne Aenderung ergibt das genau
                        # abschlag x Laufzeit, wie bisher.
                        _monate_bisher = vergangene_tage / 30.44
                        abschlag_gesamt = round(
                            _abschlag_bisher_gezahlt(
                                abschlag, _monate_bisher, beginn, data
                            )
                            + abschlag * (laufzeit_monate - _monate_bisher),
                            2,
                        )
                        # ein Uebertrag aus der Vorlaufzeit (Saldo mitgenommen) schreibt den Stand fort
                        uebertrag = _uebertrag_summe(data, beginn, heute)
                        prognose_real = round(
                            abschlag_gesamt - geschaetzte_kosten_real + uebertrag, 2
                        )
                        if autark is not None and ap_linear is not None:
                            prognose_ohne_autarkie = round(
                                abschlag_gesamt - (verbrauch_linear * ap_linear + (grundpreis or 0) * laufzeit_monate) + uebertrag, 2
                            )
                    # Abschlags-Anpassung fuer den REST des laufenden
                    # Vertrags: was muesste der Abschlag ab jetzt sein,
                    # um unter Beruecksichtigung des bereits gezahlten
                    # Abschlags bis Vertragsende exakt auszugleichen?
                    if abschlag is not None:
                        vergangene_monate_hier = vergangene_tage / 30.44
                        restlaufzeit_monate = laufzeit_monate - vergangene_monate_hier
                        if restlaufzeit_monate > 0:
                            abschlag_bisher_gezahlt = _abschlag_bisher_gezahlt(
                                abschlag, vergangene_monate_hier, beginn, data
                            )
                            abschlag_anpassung_empfohlen = round(
                                (geschaetzte_kosten_real - abschlag_bisher_gezahlt - _uebertrag_summe(data, beginn, heute))
                                / restlaufzeit_monate,
                                2,
                            )
                            abschlag_kurz_vor_ende = restlaufzeit_monate < ABSCHLAG_SPAET_MONATE
                    if laufzeit_monate and laufzeit_monate > 0 and geschaetzte_kosten_real is not None:
                        abschlag_naechste_laufzeit = round(max(0.0, geschaetzte_kosten_real / laufzeit_monate), 2)
                    # Vertrag ohne Ende, das erste Jahr ist vorbei: es gibt keine Restlaufzeit mehr, auf die sich der
                    # Abschlag verteilen liesse, der Vertrag laeuft aber weiter. Empfohlen wird dann der Abschlag,
                    # der zu den Kosten eines Jahres passt (rollierendes Jahr).
                    if (
                        abschlag is not None
                        and ende is None
                        and abschlag_anpassung_empfohlen is None
                        and abschlag_naechste_laufzeit is not None
                        and vergangene_tage / 30.44 >= laufzeit_monate
                    ):
                        abschlag_anpassung_empfohlen = abschlag_naechste_laufzeit

        einmal_liste, einmal_gesamt, einmal_laufend = _einmal_summen(data, beginn, heute)

        # Tatsächliche Kosten bisher (auf Basis realer Messung)
        kosten_bisher: float | None = None
        preisverlauf_wirksam = False
        guthaben_bisher: float | None = None
        if verbrauch_bisher is not None and beginn is not None:
            _vergangene_tage_kb = (heute - beginn).days
            if _vergangene_tage_kb >= 0:
                _vergangene_monate_kb = _vergangene_tage_kb / 30.44
                if gas_faktor:
                    _vb_abr = verbrauch_bisher * gas_faktor
                else:
                    _vb_abr = verbrauch_bisher
                _ap_kb = (
                    arbeitspreis_gesamt_wasser
                    if sparte == WASSER_SPARTE and arbeitspreis_gesamt_wasser is not None
                    else arbeitspreis
                )
                if _ap_kb is not None:
                    kosten_bisher = round(
                        _vb_abr * _ap_kb + (grundpreis or 0) * _vergangene_monate_kb,
                        2,
                    )
                    # Preisverlauf (Stufe 2): mit Eintraegen zwischen Beginn und heute rechnet "Kosten bisher" je
                    # Abschnitt mit dem damals geltenden Preis. Geht das nicht eindeutig, bleibt es bei der Zahl oben.
                    _verlauf = preisverlauf(data)
                    if _verlauf and _vergangene_tage_kb > 0 and any(z["ab"] <= heute.isoformat() for z in _verlauf):
                        _mit_verlauf = await self._kosten_mit_verlauf(
                            data, _verlauf, sparte, beginn, heute, gas_faktor, grundpreis,
                            arbeitspreis_roh, verbrauch_bisher, verbrauch_bisher_ht, verbrauch_bisher_nt,
                            aussen, arbeitspreis_abrechnung,
                        )
                        if _mit_verlauf is not None:
                            kosten_bisher = _mit_verlauf
                            preisverlauf_wirksam = True
                    # Gutschrift je kWh: die bisher gutgeschriebene Summe senkt die Kosten bisher
                    if gut["betrag"]:
                        kosten_bisher = round(kosten_bisher - gut["betrag"], 2)
                    # Guthaben/Nachzahlung bisher: Abschlag, der bis heute
                    # tatsaechlich faellig war, gegen die echten Kosten bisher —
                    # anders als prognose_real KEINE Hochrechnung auf die
                    # gesamte Vertragslaufzeit, sondern der Stand von heute.
                    if abschlag is not None:
                        guthaben_bisher = round(
                            _abschlag_bisher_gezahlt(
                                abschlag, _vergangene_monate_kb, beginn, data
                            )
                            - kosten_bisher,
                            2,
                        )

        monat: dict[str, Any] = {}
        if ohne_abschlag:
            monat = await self._monatsrechnung(
                data, beginn, ende, arbeitspreis, grundpreis, arbeitspreis_aufschlag,
                verbrauch_gesamt=verbrauch_bisher,
            )

        # Tag/Nacht-Tarif (Economy 7 / TOU)
        arbeitspreis_nacht = _f(data.get(CONF_ARBEITSPREIS_NACHT))
        verbrauch_tag = _f(data.get(CONF_JAHRESVERBRAUCH_TAG))
        verbrauch_nacht = _f(data.get(CONF_JAHRESVERBRAUCH_NACHT))
        hat_tag_nacht = (
            arbeitspreis_nacht is not None
            and arbeitspreis is not None
            and verbrauch_tag is not None
            and verbrauch_nacht is not None
        )
        if hat_tag_nacht:
            tou_jahreskosten: float | None = round(
                verbrauch_tag * arbeitspreis + verbrauch_nacht * arbeitspreis_nacht, 2
            )
            # Effektiver Durchschnittspreis
            gesamt_verbrauch = (verbrauch_tag or 0) + (verbrauch_nacht or 0)
            if gesamt_verbrauch > 0:
                verbrauch_kwh = gesamt_verbrauch
        else:
            tou_jahreskosten = None

        # Zweitarif (HT/NT): Energiekosten eines Jahres aus den beiden Jahresverbraeuchen und Preisen, ohne
        # Zaehler. Wie tou_jahreskosten ohne Grundpreis; nur mit beiden Verbraeuchen und beiden Preisen.
        ht_nt_jahreskosten: float | None = None
        if (
            sparte == SPARTE_ELECTRICITY_HT_NT
            and verbrauch_ht is not None
            and verbrauch_nt is not None
            and arbeitspreis_ht is not None
            and arbeitspreis_nt is not None
        ):
            ht_nt_jahreskosten = round(verbrauch_ht * arbeitspreis_ht + verbrauch_nt * arbeitspreis_nt, 2)

        # Tiered / Staffelpreise
        ist_tiered = bool(data.get(CONF_TIERED))
        tier_limits, tier_prices = _extract_tiers(data)
        tiered_jahreskosten: float | None = None
        effektiver_arbeitspreis: float | None = None  # Durchschnittspreis für Anzeige

        if ist_tiered and tier_prices and verbrauch_kwh:
            tiered_jahreskosten = _tiered_cost(verbrauch_kwh, tier_limits, tier_prices)
            if tiered_jahreskosten is not None and verbrauch_kwh > 0:
                effektiver_arbeitspreis = round(tiered_jahreskosten / verbrauch_kwh, 6)

        # Einspeiseverguetung — nur als Eingabewert gespeichert, keine Berechnung
        einspeiseverguetung = _f(data.get(CONF_EINSPEISEVERGUETUNG))

        # Verbrauch letzte Laufzeit (eingefroren beim Tarifwechsel)
        verbrauch_letzte_laufzeit = _f(data.get(CONF_VERBRAUCH_LETZTE_LAUFZEIT))
        verbrauch_letzte_laufzeit_monate = _f(data.get(CONF_VERBRAUCH_LETZTE_LAUFZEIT_MONATE))
        # Hat der Nutzer fuer die letzte Laufzeit in der Historie einen eigenen
        # Verbrauch eingetragen, gilt dieser Wert (er ist verlaesslicher als der
        # beim Wechsel aus den Statistiken eingefrorene, siehe #126).
        _eigen = _verbrauch_letzte_laufzeit_aus_historie(data.get(CONF_HISTORIE))
        if _eigen is not None:
            verbrauch_letzte_laufzeit, verbrauch_letzte_laufzeit_monate = _eigen

        # Empfohlener Abschlag auf Basis der letzten Vertragslaufzeit
        empfohlener_abschlag: float | None = None
        if verbrauch_letzte_laufzeit is not None and verbrauch_letzte_laufzeit > 0:
            # Gas: m³ → kWh
            if gas_faktor:
                _vll_kwh = verbrauch_letzte_laufzeit * gas_faktor
            else:
                _vll_kwh = verbrauch_letzte_laufzeit
            _ap = (
                arbeitspreis_gesamt_wasser
                if sparte == WASSER_SPARTE and arbeitspreis_gesamt_wasser is not None
                else arbeitspreis
            )
            # Tatsächliche Dauer der letzten Laufzeit verwenden, nicht fest 12
            # Monate — nur als Fallback für vor diesem Fix eingefrorene Werte.
            _monate_alt = (
                verbrauch_letzte_laufzeit_monate
                if verbrauch_letzte_laufzeit_monate and verbrauch_letzte_laufzeit_monate > 0
                else 12.0
            )
            if _ap is not None:
                empfohlener_abschlag = round(
                    (_vll_kwh * _ap + (grundpreis or 0) * _monate_alt) / _monate_alt, 2
                )

        monate = int(data.get(CONF_ERINNERUNG_MONATE) or 0)
        bestaetigt = bool(data.get(CONF_KUENDIGUNG_BESTAETIGT))
        frist = _monate_wert(data.get(CONF_KUENDIGUNGSFRIST))
        frist_tage = _tage_wert(data.get(CONF_KUENDIGUNGSFRIST_TAGE))
        mindest = _monate_wert(data.get(CONF_MINDESTLAUFZEIT))
        # letzter Tag, an dem noch gekuendigt werden kann; die Erinnerung kommt `monate` davor
        kuendigung_bis = _kuendigung_bis(ende, frist, frist_tage)
        erinnerung_datum = (
            _minus_months(ende, monate + frist) - timedelta(days=frist_tage)
            if (ende is not None and monate)
            else None
        )
        mindestlaufzeit_bis = _plus_months(beginn, mindest) if (beginn is not None and mindest) else None
        archiviert_am = _parse_date(data.get(CONF_ARCHIVIERT))
        archiviert = archiviert_am is not None
        aktiv = bool(
            erinnerung_datum is not None
            and ende is not None
            and erinnerung_datum <= heute <= ende
            and not bestaetigt
            and not archiviert
        )
        await self._handle_reminder(aktiv, ende, data)

        warnung_schwelle = float(
            data.get(CONF_ABSCHLAG_WARNUNG_SCHWELLE) or DEFAULT_ABSCHLAG_WARNUNG_SCHWELLE
        )
        warnung_aktiv = bool(
            data.get(CONF_ABSCHLAG_WARNUNG)
            and prognose_real is not None
            and prognose_real < -warnung_schwelle
            and not archiviert
        )
        await self._handle_abschlag_warnung(
            warnung_aktiv, prognose_real, abschlag_anpassung_empfohlen, data,
            kurz_vor_ende=abschlag_kurz_vor_ende, naechste_laufzeit=abschlag_naechste_laufzeit,
        )
        # warnung_aktiv bleibt bewusst unabhaengig von "bestaetigt" (siehe
        # _handle_abschlag_warnung), damit sich eine erneut verschlechterte
        # Prognose spaeter wieder frisch meldet. Fuer die Button-Sichtbarkeit
        # (soll nach Bestaetigen verschwinden) daher ein separates Flag.
        warnung_zu_bestaetigen = bool(
            warnung_aktiv and not data.get(CONF_ABSCHLAG_WARNUNG_BESTAETIGT)
        )

        return {
            "currency": currency,
            "gas_einheit": gas_einheit,
            "wasser_einheit": wasser_einheit,
            CONF_ARBEITSPREIS_ABWASSER: arbeitspreis_abwasser,
            CONF_ABWASSER_TYP: abwasser_typ,
            "arbeitspreis_gesamt_wasser": arbeitspreis_gesamt_wasser,
            # mit Aussenzaehler ist das der gewichtete Preis des Hauptzaehlers (Garten- und Abwasserwasser zusammen),
            # der volle Preis aus Frischwasser und Abwasser steht hier
            "wasserpreis_voll": round(wasserpreis_voll, 6) if wasserpreis_voll is not None else None,
            "abwasser_pauschal_monat": abwasser_pauschal_monat,
            "autarkie_aktiv": autark is not None,
            "autarkie_variante": autark["variante"] if autark is not None else None,
            "autarkie_monatswerte": autark["monate"] if autark is not None else [],
            "autarkie_bisher": autark["bisher"] if autark is not None else None,
            "autarkie_bisher_nt": autark["bisher_nt"] if autark is not None else None,
            "autarkie_naeherung": autark["naeherung"] if autark is not None else None,
            "verbrauch_gesamt_bisher": autark["gesamt_bisher"] if autark is not None else None,
            "verbrauch_gesamt_hochgerechnet": autark["gesamt_hochgerechnet"] if autark is not None else None,
            "verbrauch_pv_gedeckt_bisher": autark["pv_bisher"] if autark is not None else None,
            "verbrauch_pv_gedeckt_hochgerechnet": autark["pv_hochgerechnet"] if autark is not None else None,
            "prognose_ohne_autarkie": prognose_ohne_autarkie,
            # Prognose-Methode: die gewaehlte, die tatsaechlich verwendete (Rueckfall auf linear) und was dazu gehoert
            "prognose_methode": data.get(CONF_PROGNOSE_METHODE) or PROGNOSE_LINEAR,
            "prognose_methode_verwendet": prognose_verwendet,
            "prognose_linear": prognose_linear,
            "verbrauch_rollierend": verbrauch_rollierend,
            "prognose_historie": prognose_historie,
            "prognose_profil": prognose_profil,
            "prognose_monate": prognose_monate["monate"] if prognose_monate else None,
            "prognose_verteilung": prognose_monate["verteilung"] if prognose_monate else None,
            "prognose_preiswechsel": prognose_wechsel,
            "aussenzaehler": aussen.get("liste") or [],
            "garten_verbrauch": aussen.get("garten_verbrauch"),
            "garten_kosten": aussen.get("garten_kosten"),
            "abwasserpflichtiger_verbrauch": aussen.get("abwasserpflichtig"),
            "abwasser_kosten": aussen.get("abwasser_kosten"),
            "hat_tag_nacht": hat_tag_nacht,
            CONF_EINSPEISEVERGUETUNG: einspeiseverguetung,
            CONF_ARBEITSPREIS_NACHT: arbeitspreis_nacht,
            CONF_JAHRESVERBRAUCH_TAG: verbrauch_tag,
            CONF_JAHRESVERBRAUCH_NACHT: verbrauch_nacht,
            "tou_jahreskosten": tou_jahreskosten,
            CONF_JAHRESVERBRAUCH_HT: verbrauch_ht,
            CONF_JAHRESVERBRAUCH_NT: verbrauch_nt,
            "ht_nt_jahreskosten": ht_nt_jahreskosten,
            "ist_tiered": ist_tiered,
            "tier_limits": tier_limits,
            "tier_prices": tier_prices,
            "tiered_jahreskosten": tiered_jahreskosten,
            "effektiver_arbeitspreis": effektiver_arbeitspreis,
            CONF_SPARTE: sparte,
            CONF_ANBIETER: data.get(CONF_ANBIETER),
            CONF_KUNDENNUMMER: data.get(CONF_KUNDENNUMMER),
            CONF_TARIF: data.get(CONF_TARIF),
            CONF_ICON: data.get(CONF_ICON) or None,
            CONF_GRUPPE: str(data.get(CONF_GRUPPE) or "").strip()[:60] or None,
            CONF_ARBEITSPREIS: arbeitspreis,
            CONF_ARBEITSPREIS_SENSOR: arbeitspreis_sensor,
            CONF_ARBEITSPREIS_AUFSCHLAG: arbeitspreis_aufschlag,
            "arbeitspreis_aktuell": arbeitspreis_aktuell,
            "arbeitspreis_mittelwert": arbeitspreis_mittelwert,
            "arbeitspreis_gewichtet": arbeitspreis_gewichtet,
            "arbeitspreis_abrechnung": arbeitspreis_abrechnung,
            CONF_KOSTEN_STATISTIK: data.get(CONF_KOSTEN_STATISTIK),
            CONF_OHNE_ABSCHLAG: ohne_abschlag,
            "kosten_monat": monat.get("kosten"),
            "prognose_monat": monat.get("prognose"),
            "monat_details": monat.get("details"),
            CONF_GRUNDPREIS: grundpreis,
            CONF_ABSCHLAG: abschlag,
            CONF_JAHRESVERBRAUCH: verbrauch,
            CONF_BRENNWERT: brennwert,
            CONF_ZUSTANDSZAHL: zustandszahl,
            "verbrauch_kwh": verbrauch_kwh,
            CONF_ZAEHLERNUMMER: data.get(CONF_ZAEHLERNUMMER),
            CONF_VERSICHERUNGSART: data.get(CONF_VERSICHERUNGSART),
            CONF_HAUSKOSTENART: data.get(CONF_HAUSKOSTENART),
            CONF_KENNZEICHEN: data.get(CONF_KENNZEICHEN),
            CONF_KM_START: _f(data.get(CONF_KM_START)),
            CONF_KM_PRO_JAHR: _f(data.get(CONF_KM_PRO_JAHR)),
            CONF_SF_HAFTPFLICHT: data.get(CONF_SF_HAFTPFLICHT) or None,
            CONF_KASKO: data.get(CONF_KASKO) or None,
            CONF_SF_KASKO: data.get(CONF_SF_KASKO) or None,
            CONF_SB_TEILKASKO: _f(data.get(CONF_SB_TEILKASKO)),
            CONF_SB_VOLLKASKO: _f(data.get(CONF_SB_VOLLKASKO)),
            CONF_KM_SENSOR: data.get(CONF_KM_SENSOR),
            CONF_KM_AKTUELL: _f(data.get(CONF_KM_AKTUELL)),
            CONF_KM_GESAMT: _f(data.get(CONF_KM_GESAMT)),
            CONF_KM_TOL_OBEN: _f(data.get(CONF_KM_TOL_OBEN)),
            CONF_KM_TOL_UNTEN: _f(data.get(CONF_KM_TOL_UNTEN)),
            CONF_PREIS_MEHRKM: _f(data.get(CONF_PREIS_MEHRKM)),
            CONF_PREIS_MINDERKM: _f(data.get(CONF_PREIS_MINDERKM)),
            **leasing_werte,
            CONF_MARKTLOKATION: data.get(CONF_MARKTLOKATION),
            CONF_PREISGARANTIE: _parse_date(data.get(CONF_PREISGARANTIE)),
            CONF_BONUS: _f(data.get(CONF_BONUS)),
            CONF_OEKOSTROM: bool(data.get(CONF_OEKOSTROM)),
            CONF_BEGINN: beginn,
            CONF_ENDE: ende,
            "restlaufzeit": restlaufzeit,
            "jahreskosten": abschlagssumme,
            "zahlweise": zahlweise,
            "abschlag_jahr": abschlag_jahr,
            "abschlag_je_zahlung": abschlag_je_zahlung,
            "kosten_jahr": kosten_jahr,
            "erste_zahlung": _parse_date(data.get(CONF_ERSTE_ZAHLUNG)),
            "naechste_zahlung": naechste_zahlung,
            "abschlag_bisher_gezahlt": abschlag_bisher_gezahlt_wert,
            "verbrauch_bisher": verbrauch_bisher,
            "verbrauch_hochgerechnet": verbrauch_hochgerechnet,
            "prognose_real": prognose_real,
            "abschlag_anpassung_empfohlen": abschlag_anpassung_empfohlen,
            "abschlag_kurz_vor_ende": abschlag_kurz_vor_ende,
            "abschlag_naechste_laufzeit": abschlag_naechste_laufzeit,
            "kosten_bisher": kosten_bisher,
            "guthaben_bisher": (
                round(guthaben_bisher + einmal_laufend, 2) if guthaben_bisher is not None else None
            ),
            "abschlagsverlauf": [
                {"ab": tag.isoformat(), "betrag": round(betrag, 6), "betrag_je_zahlung": round(betrag * ZAHLWEISE_MONATE[zahlweise], 2)}
                for tag, betrag in ([] if ohne_abschlag else abschlag_plan(data))
            ],
            "abschlag_geplant": (
                {"ab": geplant[0].isoformat(), "betrag_je_zahlung": round(geplant[1] * ZAHLWEISE_MONATE[zahlweise], 2)}
                if (geplant := abschlag_geplant(data)) and not ohne_abschlag
                else None
            ),
            "preisverlauf": preisverlauf(data),
            "preisverlauf_wirksam": preisverlauf_wirksam,
            "preisverlauf_startwert": _f(data.get(CONF_VERBRAUCH_START_WERT)) is not None
            or _f(data.get(CONF_VERBRAUCH_START_WERT_NT)) is not None,
            "preisverlauf_prognose": verlauf_kosten is not None,
            "einmalposten": einmal_liste,
            "einmal_summe": einmal_gesamt,
            "sondertilgungen": self._sondertilgungen_liste(data) if ist_kredit else [],
            "gutschrift_aktiv": gut["aktiv"],
            "gutschrift_bisher": gut["betrag"],
            "gutschrift_menge": gut["menge"],
            "gutschrift_gekappt": gut["gekappt"],
            "gutschrift_satz": gut["satz"],
            "gutschrift_prognose": gut_prognose["betrag"] if gut_prognose else None,
            "gutschrift_menge_prognose": gut_prognose["menge"] if gut_prognose else None,
            "gutschrift_saetze": self._gutschrift_saetze(data),
            "verbrauch_letzte_laufzeit": verbrauch_letzte_laufzeit,
            "verbrauch_letzte_laufzeit_monate": verbrauch_letzte_laufzeit_monate,
            "empfohlener_abschlag": empfohlener_abschlag,
            "erinnerung_datum": erinnerung_datum,
            "erinnerung_aktiv": aktiv,
            "erinnerung_bestaetigt": bestaetigt,
            "erinnerung_monate": monate,
            "kuendigungsfrist": frist or None,
            "kuendigungsfrist_tage": frist_tage or None,
            "erinnerung_uhrzeit": (
                _uhrzeit_wert(data.get(CONF_ERINNERUNG_UHRZEIT)).strftime("%H:%M")
                if _uhrzeit_wert(data.get(CONF_ERINNERUNG_UHRZEIT)) is not None
                else None
            ),
            "kuendigung_bis": kuendigung_bis,
            "mindestlaufzeit": mindest or None,
            "mindestlaufzeit_bis": mindestlaufzeit_bis,
            "abschlag_warnung_aktiv": warnung_aktiv,
            "abschlag_warnung_zu_bestaetigen": warnung_zu_bestaetigen,
            "wechsel": _parse_date(nxt.get(NEXT_PREFIX + CONF_BEGINN)) if nxt else None,
            "next": nxt,
            "archiviert": archiviert,
            "archiviert_am": archiviert_am,
            # abgelaufen, kein Folgevertrag geplant, noch nicht archiviert
            "archivierbar": bool(
                ende is not None and ende < heute and not nxt and not archiviert
            ),
            "historie": list(data.get(CONF_HISTORIE) or []),
            **self._gesamtkosten(
                data,
                beginn,
                kredit.get("kredit_gezahlt") if ist_kredit else kosten_bisher,
                abschlag_bisher_gezahlt_wert,
                archiviert,
                einmal_gesamt,
            ),
            **{key: value for key, value in kredit.items() if key != "ende"},
            **(
                {
                    "naechste_zahlung": kredit.get("kredit_naechste_zahlung"),
                    "erste_zahlung": kredit.get("kredit_erste_zahlung"),
                    "laufzeit_monate": _f(data.get(CONF_LAUFZEIT_MONATE)),
                }
                if ist_kredit
                else {}
            ),
            # Pauschalvertrag, nicht archiviert: laesst sich verlaengern (neuer Beginn, Betrag, optional neues
            # Ende); auch ohne Vertragsende (Issue 103: Preisanpassung bei einem unbefristeten Vertrag)
            "verlaengerbar": bool(sparte not in METERED_SPARTEN and not archiviert),
            CONF_ARBEITSPREIS_NT: arbeitspreis_nt,
            "arbeitspreis_ht": arbeitspreis_ht,
            CONF_ZAEHLERNUMMER_NT: data.get(CONF_ZAEHLERNUMMER_NT),
            "verbrauch_bisher_ht": verbrauch_bisher_ht,
            "verbrauch_bisher_nt": verbrauch_bisher_nt,
            "kosten_ht_bisher": kosten_ht_bisher,
            "kosten_nt_bisher": kosten_nt_bisher,
        }
