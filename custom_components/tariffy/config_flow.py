"""Config- und Options-Flow der Tariffy-Integration (sparten-abhängig)."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
    OptionsFlowWithReload,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector
from homeassistant.util import dt as dt_util

from . import autarkie as pv
from . import forecast, gutschrift
from .backup import BackupError, sanitize_contract
from .const import (
    ABRECHNUNG_KALENDERJAHR,
    ABRECHNUNGSJAHRE,
    ABWASSER_TYP_PAUSCHAL,
    ABWASSER_TYP_PREIS,
    ABWASSER_TYP_PROZENT,
    ABWASSER_TYPEN,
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
    CONF_EINSPEISE_SENSOR,
    CONF_EINSPEISE_START_WERT,
    CONF_EINSPEISEVERGUETUNG,
    CONF_EINSPEISUNG_AB,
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
    CONF_KREDIT_RATE,
    CONF_KREDIT_SUMME,
    CONF_KUENDIGUNG_BESTAETIGT,
    CONF_KUENDIGUNG_EMAIL,
    CONF_KUENDIGUNG_POST,
    CONF_KUENDIGUNGSFRIST,
    CONF_KUENDIGUNGSFRIST_TAGE,
    CONF_KUNDENNUMMER,
    CONF_LAUFZEIT_MONATE,
    CONF_MARKTLOKATION,
    CONF_MESSSTELLE_TAG,
    CONF_MINDESTLAUFZEIT,
    CONF_NOTIFY_GESENDET,
    CONF_NOTIFY_TARGET,
    CONF_NOTIZ,
    CONF_OEKOSTROM,
    CONF_OHNE_ABSCHLAG,
    CONF_PORTAL_URL,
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
    CONF_SCHLUSSRATE,
    CONF_SONDER_GEPLANT,
    CONF_SONDER_STICHTAG,
    CONF_SONDERTILGUNGEN,
    CONF_ZINSBINDUNG_ENDE,
    CONF_SF_HAFTPFLICHT,
    CONF_SF_KASKO,
    CONF_SOLLZINS,
    CONF_SPARTE,
    CONF_STUFE_GRENZE_KWP,
    CONF_TARIF,
    CONF_TELEFON,
    CONF_TIER_LIMITS,
    CONF_TIER_PRICES,
    CONF_TIERED,
    CONF_VERBRAUCH_LETZTE_LAUFZEIT,
    CONF_VERBRAUCH_LETZTE_LAUFZEIT_MONATE,
    CONF_VERBRAUCH_SENSOR,
    CONF_VERBRAUCH_SENSOR_NT,
    CONF_GUTSCHRIFT_AB,
    CONF_GUTSCHRIFT_SATZ,
    CONF_GUTSCHRIFT_SENSOR,
    CONF_GUTSCHRIFT_START_WERT,
    CONF_GUTSCHRIFT_VERLAUF,
    GUTSCHRIFT_SATZ_MAX,
    GUTSCHRIFT_VERLAUF_MAX,
    CONF_VERBRAUCH_START_WERT,
    CONF_VERBRAUCH_START_WERT_NT,
    CONF_VERGUETUNG,
    CONF_VERGUETUNG_2,
    CONF_VERGUETUNG_LETZTER,
    CONF_VERGUETUNG_SENSOR,
    CONF_VERSICHERUNGSART,
    CONF_VERTRAGSNUMMER,
    CONF_WASSER_EINHEIT,
    CONF_ZAEHLERNUMMER,
    CONF_ZAEHLERNUMMER_NT,
    CONF_ZAHLWEISE,
    CONF_ZUSTANDSZAHL,
    DEFAULT_ABSCHLAG_WARNUNG_SCHWELLE,
    DEFAULT_ZAHLWEISE,
    DOMAIN,
    ENERGIE_SPARTEN,
    ERINNERUNG_OPTIONS,
    GAS_EINHEITEN,
    GAS_SPARTE,
    HAUSKOSTENARTEN,
    KASKO_ARTEN,
    LAENDER_ABWASSER_PAUSCHAL,
    LAENDER_ABWASSER_PROZENT,
    LAENDER_TAG_NACHT,
    LAENDER_TIERED,
    MAX_TIERS,
    NEXT_PREFIX,
    PROGNOSE_HISTORIE,
    PROGNOSE_HISTORIE_2,
    PROGNOSE_HISTORIE_3,
    PROGNOSE_LINEAR,
    PROGNOSE_PROFIL,
    SPARTE_ELECTRICITY_HT_NT,
    SPARTE_FEED_IN,
    SPARTE_HAUSKOSTEN,
    SPARTE_INSURANCE,
    SPARTE_LEASING,
    SPARTE_LOAN,
    SPARTE_STREAMING,
    SPARTEN,
    STUFE_GRENZE_STANDARD,
    VERBRAUCH_EINHEIT,
    VERBRAUCH_M3_EINHEIT,
    VERGUETUNG_MAX,
    VERSICHERUNGSART_KFZ,
    VERSICHERUNGSARTEN,
    WASSER_EINHEITEN,
    WASSER_SPARTE,
    ZAHLWEISE_MONATE,
)
from .kontakt import kontakt_bereinigen, kontakt_fehler


# --------------------------------------------------------------------- helpers
def _opt(key: str, default: Any = None) -> vol.Optional:
    if default in (None, ""):
        return vol.Optional(key)
    return vol.Optional(key, description={"suggested_value": default})


def _parse_dezimal(value: Any) -> float | None:
    """Wandelt Texteingabe in float um — akzeptiert Dezimalkomma (11,2) und
    Dezimalpunkt (11.2). HTML5-Zahlenfelder (NumberSelector) behandeln das
    Komma je nach Browser/Locale nicht zuverlässig, daher als Textfeld mit
    eigener Normalisierung, die NACH der Formularvalidierung im jeweiligen
    async_step_* angewendet wird (nicht im Schema selbst — voluptuous_serialize
    kann keine eigenen Funktionen in vol.All zu JSON fürs Frontend konvertieren).
    Gibt None bei ungültiger Eingabe zurück, statt zu werfen.
    """
    if value in (None, ""):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return None


def _validiere_dezimal_felder(
    user_input: dict[str, Any],
    keys: tuple[str, str] = (CONF_BRENNWERT, CONF_ZUSTANDSZAHL),
) -> dict[str, str]:
    """Parst Brennwert/Zustandszahl (oder deren next_-Varianten) im user_input
    in-place (Komma->Punkt).

    Gibt ein errors-dict im Format von async_show_form(errors=...) zurück
    (leer, wenn alles geparst werden konnte).
    """
    errors: dict[str, str] = {}
    for key in keys:
        if user_input.get(key):
            parsed = _parse_dezimal(user_input[key])
            if parsed is None:
                errors[key] = "invalid_number"
            else:
                user_input[key] = parsed
    return errors


def _stamp_abschlag_change(alt: dict[str, Any], neu: dict[str, Any]) -> dict[str, Any]:
    """Merkt Datum + vorherigen Wert, wenn sich der Abschlag beim Bearbeiten
    aendert — sonst wuerden "Guthaben/Nachzahlung (Bisher)" und "Abschlag
    (Anpassung empfohlen)" faelschlich den NEUEN Abschlag auf die Zeit VOR
    der Aenderung anwenden (rueckwirkende Neuberechnung).

    Mehrere Aenderungen am SELBEN Tag zaehlen als eine einzige Korrektur
    (kein neuer Stempel) — sonst wuerde z.B. ein Tippfehler, der noch am
    selben Tag korrigiert wird, faelschlich so behandelt, als haette der
    Zwischenwert die ganze bisherige Vertragslaufzeit gegolten.
    """
    alter_abschlag = alt.get(CONF_ABSCHLAG)
    neuer_abschlag = neu.get(CONF_ABSCHLAG)
    heute = dt_util.now().date().isoformat()
    verlauf = alt.get(CONF_ABSCHLAG_VERLAUF)
    if isinstance(verlauf, list) and verlauf:
        # Hat der Vertrag einen Abschlagsverlauf, haengt eine Aenderung des Abschlags einen Eintrag an
        # (am selben Tag ersetzt sie den letzten) statt den einzelnen Stempel zu setzen.
        if neuer_abschlag is None or alter_abschlag is None or round(float(alter_abschlag), 6) == round(float(neuer_abschlag), 6):
            return neu
        liste = [dict(e) for e in verlauf if isinstance(e, dict)]
        if liste and liste[-1].get("ab") == heute:
            liste[-1]["betrag"] = round(float(neuer_abschlag), 6)
        else:
            liste.append({"ab": heute, "betrag": round(float(neuer_abschlag), 6)})
        return {**neu, CONF_ABSCHLAG_VERLAUF: liste}
    bereits_heute_gestempelt = alt.get(CONF_ABSCHLAG_AB_DATUM) == heute
    if (
        alter_abschlag is not None
        # War vorher kein Abschlag eingetragen (0 ist der Vorgabewert beim Anlegen), ist das Eintragen
        # keine Preisaenderung: der Betrag gilt dann fuer die ganze Laufzeit.
        and float(alter_abschlag) > 0
        and neuer_abschlag is not None
        and round(float(alter_abschlag), 2) != round(float(neuer_abschlag), 2)
        and not bereits_heute_gestempelt
    ):
        return {
            **neu,
            CONF_ABSCHLAG_AB_DATUM: heute,
            CONF_ABSCHLAG_VORHERIGER_WERT: float(alter_abschlag),
        }
    if (
        bereits_heute_gestempelt
        and neuer_abschlag is not None
        and alt.get(CONF_ABSCHLAG_VORHERIGER_WERT) is not None
        and round(float(neuer_abschlag), 2) == round(float(alt[CONF_ABSCHLAG_VORHERIGER_WERT]), 2)
    ):
        # Korrektur am selben Tag landet exakt wieder beim urspruenglichen
        # Wert (Netto-Aenderung heute = keine) - Historie sauber entfernen
        # statt einen wirkungslosen Stempel stehen zu lassen.
        ergebnis = {
            k: v for k, v in neu.items()
            if k not in (CONF_ABSCHLAG_AB_DATUM, CONF_ABSCHLAG_VORHERIGER_WERT)
        }
        return ergebnis
    # Kein NEUER Wechsel (gleicher Wert oder Korrektur eines Wechsels von
    # heute) - vorhandene Historie beibehalten, falls neu sie (z.B. weil das
    # Formular sie nicht mitfuehrt) nicht schon enthaelt.
    ergebnis = dict(neu)
    for key in (CONF_ABSCHLAG_AB_DATUM, CONF_ABSCHLAG_VORHERIGER_WERT):
        if key in alt and key not in ergebnis:
            ergebnis[key] = alt[key]
    return ergebnis


# Werte, die der Coordinator selbst in entry.data ablegt und die in keinem Formular
# vorkommen. Beim Neukonfigurieren ersetzt Home Assistant entry.data komplett durch
# das, was die Formulare liefern; ohne diese Rueckgabe gingen sie dabei verloren
# (bestaetigte Kuendigung/Warnung kaeme zurueck, "Benachrichtigung gesendet" wuerde
# vergessen, der Verbrauch der letzten Laufzeit ginge verloren).
_INTERNER_ZUSTAND = (
    CONF_KUENDIGUNG_BESTAETIGT,
    CONF_NOTIFY_GESENDET,
    CONF_ABSCHLAG_WARNUNG_BESTAETIGT,
    CONF_ABSCHLAG_WARNUNG_NOTIFY_GESENDET,
    CONF_VERBRAUCH_LETZTE_LAUFZEIT,
    CONF_VERBRAUCH_LETZTE_LAUFZEIT_MONATE,
    CONF_HISTORIE,
    CONF_ARCHIVIERT,
    CONF_EINMALPOSTEN,
    CONF_STEUER,
    CONF_SONDERTILGUNGEN,
    CONF_AUSSENZAEHLER,
    CONF_ABSCHLAG_VERLAUF,
    CONF_ABSCHLAG_GEPLANT,
    CONF_PREISVERLAUF,
    CONF_VERGUETUNG_LETZTER,
    CONF_EINSPEISUNG_AB,
    CONF_GUTSCHRIFT_VERLAUF,
)


def _keep_internal_state(alt: dict[str, Any], neu: dict[str, Any]) -> dict[str, Any]:
    """Uebernimmt den internen Zustand des Coordinators in die neuen Vertragsdaten.

    Die Kuendigungs-Erinnerung gehoert zu Vertragsende und Vorlaufzeit: aendert
    sich eines von beiden, beginnt sie neu (Bestaetigung und "Benachrichtigung
    gesendet" werden verworfen), sonst bleibt sie wie sie war."""
    ergebnis = dict(neu)
    for key in _INTERNER_ZUSTAND:
        if key in alt and key not in ergebnis:
            ergebnis[key] = alt[key]
    def _monate(daten: dict[str, Any], key: str) -> str:
        return str(int(_parse_dezimal(daten.get(key)) or 0))

    if (
        alt.get(CONF_ENDE) != ergebnis.get(CONF_ENDE)
        or str(alt.get(CONF_ERINNERUNG_MONATE, "")) != str(ergebnis.get(CONF_ERINNERUNG_MONATE, ""))
        or _monate(alt, CONF_KUENDIGUNGSFRIST) != _monate(ergebnis, CONF_KUENDIGUNGSFRIST)
        or _monate(alt, CONF_KUENDIGUNGSFRIST_TAGE) != _monate(ergebnis, CONF_KUENDIGUNGSFRIST_TAGE)
    ):
        ergebnis.pop(CONF_KUENDIGUNG_BESTAETIGT, None)
        ergebnis.pop(CONF_NOTIFY_GESENDET, None)
    return ergebnis


def _monate_feld() -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(min=0, max=120, step=1, mode=selector.NumberSelectorMode.BOX)
    )


def _dezimal_feld() -> selector.TextSelector:
    # Reines Textfeld im Schema (muss JSON-serialisierbar bleiben fürs
    # Frontend) — die Komma/Punkt-Normalisierung passiert in der jeweiligen
    # async_step_*-Funktion, siehe _parse_dezimal.
    return selector.TextSelector()


def _dezimal_default(value: Any) -> str:
    # TextSelector verlangt zwingend einen str-Default. Wird hier ein float
    # durchgereicht (z.B. beim Bearbeiten eines bestehenden Vertrags, dessen
    # Brennwert/Zustandszahl bereits als float gespeichert ist) und vom Nutzer
    # unveraendert abgeschickt, kommt der rohe float statt eines Strings an —
    # vol.Schema wirft dann "expected str", bevor _parse_dezimal ueberhaupt
    # laeuft. Deshalb hier IMMER zu str normalisieren.
    return "" if value in (None, "") else str(value)


def _preis(step=None) -> selector.NumberSelector:
    # HA's NumberSelectorConfig lehnt jeden numerischen step < 0.001 hart ab
    # (vol.Range(min=1e-3) in homeassistant/helpers/selector.py) -- ein Preis-
    # Aufruf mit 0.0001 (Arbeitspreise) wuerde also nicht bloss ungenau, sondern
    # mit MultipleInvalid abstuerzen, sobald das Formular gerendert wird. Fuer
    # jeden Wunsch-step unterhalb dieser Grenze bleibt "any" der einzig gueltige
    # Fallback -- eine feinere Eingabe-Praezision laesst sich ueber step ohnehin
    # nicht erzwingen (der Feldwert selbst wird nur per vol.Coerce(float)
    # validiert, nicht gerundet).
    valid_step = step if (step is not None and step >= 0.001) else "any"
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=0, step=valid_step, mode=selector.NumberSelectorMode.BOX
        )
    )


def _abschlag_warnung_fields(d: dict[str, Any]) -> dict[Any, Any]:
    """Optionale Warnung, wenn die Prognose zum Vertragsende eine Nachzahlung
    ueber der Schwelle erwarten laesst. Nur sinnvoll fuer Sparten mit echter
    Verbrauchsmessung (Energie/Wasser), daher hier statt in _common_schema."""
    return {
        vol.Optional(
            CONF_ABSCHLAG_WARNUNG, default=bool(d.get(CONF_ABSCHLAG_WARNUNG, False))
        ): selector.BooleanSelector(),
        vol.Optional(
            CONF_ABSCHLAG_WARNUNG_SCHWELLE,
            default=d.get(CONF_ABSCHLAG_WARNUNG_SCHWELLE, DEFAULT_ABSCHLAG_WARNUNG_SCHWELLE),
        ): _preis(1.0),
    }


def _verbrauch() -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(min=0, step="any",
            mode=selector.NumberSelectorMode.BOX,
            unit_of_measurement=VERBRAUCH_EINHEIT,
        )
    )


def _verbrauch_m3() -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(min=0, step="any",
            mode=selector.NumberSelectorMode.BOX,
            unit_of_measurement=VERBRAUCH_M3_EINHEIT,
        )
    )


def _verbrauch_start_wert_field(
    d: dict[str, Any], key: str = CONF_VERBRAUCH_START_WERT
) -> dict[Any, Any]:
    """Optionaler manueller Zaehlerstand bei Vertragsbeginn -- Fallback/
    Override fuer die automatische Offset-Ermittlung ueber Recorder-
    Statistiken (siehe coordinator.py). Wird verwendet, sobald gesetzt,
    unabhaengig davon ob die Statistik verfuegbar waere, da der Nutzer den
    wahren Wert oft besser kennt (z.B. vom Zaehler oder der Abrechnung
    abgelesen). `key` erlaubt Wiederverwendung fuer das Niedertarif-Register
    (CONF_VERBRAUCH_START_WERT_NT) beim Zweizaehlertarif."""
    return {
        _opt(key, d.get(key)): selector.NumberSelector(
            selector.NumberSelectorConfig(min=0, step="any", mode=selector.NumberSelectorMode.BOX)
        ),
    }


def _select(options, translation_key=None, custom=False) -> selector.SelectSelector:
    cfg: dict = dict(
        options=options,
        mode=selector.SelectSelectorMode.DROPDOWN,
        custom_value=custom,
    )
    if translation_key is not None:
        cfg["translation_key"] = translation_key
    return selector.SelectSelector(selector.SelectSelectorConfig(**cfg))


def _notify_options(hass: HomeAssistant) -> list:
    dienste = sorted(hass.services.async_services().get("notify", {}))
    return [
        selector.SelectOptionDict(value=n, label=f"notify.{n}") for n in dienste
    ]


def _country_features(hass) -> dict:
    """Gibt länderspezifische Feature-Flags zurück."""
    country = (hass.config.country or "").upper()
    return {
        "hat_tag_nacht": country in LAENDER_TAG_NACHT,
        "hat_tiered": country in LAENDER_TIERED,
        "hat_abwasser_prozent": country in LAENDER_ABWASSER_PROZENT,
        "hat_abwasser_pauschal": country in LAENDER_ABWASSER_PAUSCHAL,
        "hat_einspeisung": True,  # feed-in tariff available worldwide
        "country": country,
    }


def _einspeisung_fields(d: dict, enabled: bool = True) -> dict:
    """Einspeiseverguetung-Felder — nur Eingabewert, keine Berechnung."""
    if not enabled:
        return {}
    return {
        _opt(CONF_EINSPEISEVERGUETUNG, d.get(CONF_EINSPEISEVERGUETUNG)): _preis(None),
    }


def _tiered_fields(d: dict, enabled: bool = True) -> dict:
    """Gibt Staffelpreis-Felder zurück — nur wenn im Land verfügbar."""
    if not enabled:
        return {}
    fields: dict = {}
    fields[vol.Required(CONF_TIERED, default=bool(d.get(CONF_TIERED, False)))] = (
        selector.BooleanSelector()
    )
    limits = d.get(CONF_TIER_LIMITS) or []
    prices = d.get(CONF_TIER_PRICES) or []
    for i in range(MAX_TIERS):
        limit_key = f"tier_limit_{i}"
        price_key = f"tier_price_{i}"
        default_limit = limits[i] if i < len(limits) else None
        default_price = prices[i] if i < len(prices) else None
        fields[_opt(limit_key, default_limit)] = selector.NumberSelector(
            selector.NumberSelectorConfig(min=0, step="any", mode=selector.NumberSelectorMode.BOX)
        )
        fields[_opt(price_key, default_price)] = selector.NumberSelector(
            selector.NumberSelectorConfig(min=0, step="any", mode=selector.NumberSelectorMode.BOX)
        )
    return fields


def _dynamischer_tarif_fields(d: dict[str, Any]) -> dict:
    """Dynamischer Tarif (Boersen-/Spotpreis): externer Preissensor + Aufschlag.

    Der manuell eingegebene Arbeitspreis bleibt als Fallback erhalten, falls
    fuer den Sensor noch keine ausreichende Statistik-Historie vorliegt."""
    return {
        _opt(CONF_ARBEITSPREIS_SENSOR, d.get(CONF_ARBEITSPREIS_SENSOR)): selector.EntitySelector(
            selector.EntitySelectorConfig(domain="sensor")
        ),
        _opt(CONF_ARBEITSPREIS_AUFSCHLAG, d.get(CONF_ARBEITSPREIS_AUFSCHLAG)): _preis(0.0001),
    }


def _tag_nacht_fields(d: dict, enabled: bool = True) -> dict:
    """Tag/Nacht-Felder (Economy 7, TOU) — nur wenn im Land verfügbar."""
    if not enabled:
        return {}
    return {
        _opt(CONF_ARBEITSPREIS_NACHT, d.get(CONF_ARBEITSPREIS_NACHT)): _preis(None),
        _opt(CONF_JAHRESVERBRAUCH_TAG, d.get(CONF_JAHRESVERBRAUCH_TAG)): selector.NumberSelector(
            selector.NumberSelectorConfig(min=0, step="any", mode=selector.NumberSelectorMode.BOX)
        ),
        _opt(CONF_JAHRESVERBRAUCH_NACHT, d.get(CONF_JAHRESVERBRAUCH_NACHT)): selector.NumberSelector(
            selector.NumberSelectorConfig(min=0, step="any", mode=selector.NumberSelectorMode.BOX)
        ),
    }


# ------------------------------------------------------------------- schemas
def _common_schema(
    hass: HomeAssistant,
    d: dict[str, Any],
    *,
    mit_name: bool,
    name: str | None = None,
) -> vol.Schema:
    """Schritt 1: für alle Sparten gleich. `name` ist der bisherige Name beim Bearbeiten."""
    fields: dict[Any, Any] = {}
    if mit_name:
        # FIX: vol.Required mit leerem String-Default → vol.Optional ohne Default
        # verhindert den 400-Fehler beim Laden des Config-Flows
        if name:
            fields[vol.Required("name", default=name)] = selector.TextSelector()
        else:
            fields[vol.Required("name")] = selector.TextSelector()
    fields[vol.Required(CONF_SPARTE, default=d.get(CONF_SPARTE, "electricity"))] = _select(
        SPARTEN, translation_key="sparte"
    )
    # FIX: leerer String-Default durch vol.Optional ersetzt
    if d.get(CONF_ANBIETER):
        fields[vol.Required(CONF_ANBIETER, default=d[CONF_ANBIETER])] = selector.TextSelector()
    else:
        fields[vol.Required(CONF_ANBIETER)] = selector.TextSelector()
    fields[_opt(CONF_KUNDENNUMMER, d.get(CONF_KUNDENNUMMER))] = selector.TextSelector()
    fields[_opt(CONF_VERTRAGSNUMMER, d.get(CONF_VERTRAGSNUMMER))] = selector.TextSelector()
    fields[_opt(CONF_TARIF, d.get(CONF_TARIF))] = selector.TextSelector()
    # Kontaktdaten des Anbieters (freiwillig, nur zur Dokumentation)
    fields[_opt(CONF_PORTAL_URL, d.get(CONF_PORTAL_URL))] = selector.TextSelector(
        selector.TextSelectorConfig(type=selector.TextSelectorType.URL)
    )
    fields[_opt(CONF_KUENDIGUNG_EMAIL, d.get(CONF_KUENDIGUNG_EMAIL))] = selector.TextSelector(
        selector.TextSelectorConfig(type=selector.TextSelectorType.EMAIL)
    )
    fields[_opt(CONF_KUENDIGUNG_POST, d.get(CONF_KUENDIGUNG_POST))] = selector.TextSelector(
        selector.TextSelectorConfig(multiline=True)
    )
    fields[_opt(CONF_TELEFON, d.get(CONF_TELEFON))] = selector.TextSelector(
        selector.TextSelectorConfig(type=selector.TextSelectorType.TEL)
    )
    fields[_opt(CONF_NOTIZ, d.get(CONF_NOTIZ))] = selector.TextSelector(
        selector.TextSelectorConfig(multiline=True)
    )
    fields[_opt(CONF_ICON, d.get(CONF_ICON))] = selector.IconSelector()
    fields[_opt(CONF_GRUPPE, d.get(CONF_GRUPPE))] = selector.TextSelector()
    fields[_opt(CONF_BEGINN, d.get(CONF_BEGINN))] = selector.DateSelector()
    fields[_opt(CONF_ENDE, d.get(CONF_ENDE))] = selector.DateSelector()
    fields[_opt(CONF_MINDESTLAUFZEIT, d.get(CONF_MINDESTLAUFZEIT))] = _monate_feld()
    fields[_opt(CONF_KUENDIGUNGSFRIST, d.get(CONF_KUENDIGUNGSFRIST))] = _monate_feld()
    fields[_opt(CONF_KUENDIGUNGSFRIST_TAGE, d.get(CONF_KUENDIGUNGSFRIST_TAGE))] = selector.NumberSelector(
        selector.NumberSelectorConfig(min=0, max=365, step=1, mode=selector.NumberSelectorMode.BOX)
    )
    fields[
        vol.Required(
            CONF_ERINNERUNG_MONATE, default=d.get(CONF_ERINNERUNG_MONATE, "3")
        )
    ] = _select(ERINNERUNG_OPTIONS, translation_key="erinnerung")
    fields[_opt(CONF_ERINNERUNG_UHRZEIT, d.get(CONF_ERINNERUNG_UHRZEIT))] = selector.TimeSelector()
    fields[_opt(CONF_ERINNERUNG_TITEL, d.get(CONF_ERINNERUNG_TITEL))] = selector.TextSelector()
    fields[_opt(CONF_ERINNERUNG_TEXT, d.get(CONF_ERINNERUNG_TEXT))] = selector.TextSelector(
        selector.TextSelectorConfig(multiline=True)
    )
    notify_options = _notify_options(hass)
    if notify_options:
        fields[_opt(CONF_NOTIFY_TARGET, d.get(CONF_NOTIFY_TARGET))] = _select(notify_options, custom=True)
    return vol.Schema(fields)


def _pv_autarkie_fields(d: dict[str, Any], ht_nt: bool = False) -> dict[Any, Any]:
    """Optionale PV-Autarkie fuer die Prognose: Gesamtverbrauchs-Sensor(en) des Hauses."""
    fields: dict[Any, Any] = {
        vol.Required(CONF_PV_AUTARKIE, default=bool(d.get(CONF_PV_AUTARKIE, False))): selector.BooleanSelector(),
        _opt(CONF_GESAMTVERBRAUCH_SENSOR, d.get(CONF_GESAMTVERBRAUCH_SENSOR)): selector.EntitySelector(
            selector.EntitySelectorConfig(domain="sensor")
        ),
    }
    fields[_opt(CONF_AUTARKIE_SENSOR, d.get(CONF_AUTARKIE_SENSOR))] = selector.EntitySelector(
        selector.EntitySelectorConfig(domain="sensor")
    )
    fields[_opt(CONF_AUTARKIE_MANUELL, d.get(CONF_AUTARKIE_MANUELL))] = selector.TextSelector()
    if ht_nt:
        fields[_opt(CONF_GESAMTVERBRAUCH_SENSOR_NT, d.get(CONF_GESAMTVERBRAUCH_SENSOR_NT))] = selector.EntitySelector(
            selector.EntitySelectorConfig(domain="sensor")
        )
    return fields


def _prognose_methode_field(d: dict[str, Any]) -> dict[Any, Any]:
    """Prognose-Methode fuer Strom und Gas (Issue 155): linear wie bisher oder aus dem Vorjahr."""
    return {
        vol.Optional(
            CONF_PROGNOSE_METHODE, default=d.get(CONF_PROGNOSE_METHODE) or PROGNOSE_LINEAR
        ): _select(
            [PROGNOSE_LINEAR, PROGNOSE_HISTORIE, PROGNOSE_HISTORIE_2, PROGNOSE_HISTORIE_3, PROGNOSE_PROFIL],
            translation_key="prognose_methode",
        ),
        _opt(CONF_PROGNOSE_PROFIL, d.get(CONF_PROGNOSE_PROFIL)): selector.TextSelector(),
    }


def _preis_wechsel_fields(d: dict[str, Any]) -> dict[Any, Any]:
    """Preisaenderung innerhalb der Laufzeit (nur Strom und Gas): ab diesem Tag gilt der neue Arbeitspreis."""
    return {
        _opt(CONF_PREIS_AENDERUNG_DATUM, d.get(CONF_PREIS_AENDERUNG_DATUM)): selector.DateSelector(),
        _opt(CONF_ARBEITSPREIS_NEU, d.get(CONF_ARBEITSPREIS_NEU)): _preis(0.0001),
    }


def _prognose_fehler(user_input: dict[str, Any]) -> dict[str, str]:
    """Eigene Monatsanteile und Preiswechsel pruefen; ein Preiswechsel braucht Datum UND neuen Preis."""
    fehler = _profil_fehler(user_input)
    if fehler:
        return fehler
    hat_datum = user_input.get(CONF_PREIS_AENDERUNG_DATUM) not in (None, "")
    hat_preis = user_input.get(CONF_ARBEITSPREIS_NEU) not in (None, "")
    if hat_datum != hat_preis:
        return {CONF_ARBEITSPREIS_NEU if hat_datum else CONF_PREIS_AENDERUNG_DATUM: "preis_wechsel"}
    return {}


def _profil_fehler(user_input: dict[str, Any]) -> dict[str, str]:
    """Die eigenen Monatsanteile muessen leer oder zwoelf Zahlen sein (Summe groesser 0)."""
    _werte, fehler = forecast.parse_profil(user_input.get(CONF_PROGNOSE_PROFIL))
    return {CONF_PROGNOSE_PROFIL: "prognose_profil"} if fehler else {}


def _pv_fehler(user_input: dict[str, Any]) -> dict[str, str]:
    """Die manuellen Autarkie-Werte muessen leer, ein Wert oder zwoelf Werte von 0 bis 100 sein.

    Sind sie die einzige Quelle und alle gleich, aendern sie die Prognose nie (der Saison-Faktor ist
    dann immer 1): das Formular verlangt dann unterschiedliche Monatswerte oder einen Sensor."""
    fehler_profil = _prognose_fehler(user_input)
    if fehler_profil:
        return fehler_profil
    werte, fehler = pv.parse_manuell(user_input.get(CONF_AUTARKIE_MANUELL))
    if fehler:
        return {CONF_AUTARKIE_MANUELL: "pv_manuell"}
    if (
        user_input.get(CONF_PV_AUTARKIE)
        and werte
        and len(set(werte)) == 1
        and not user_input.get(CONF_GESAMTVERBRAUCH_SENSOR)
        and not user_input.get(CONF_AUTARKIE_SENSOR)
    ):
        return {CONF_AUTARKIE_MANUELL: "pv_manuell_gleich"}
    return {}


def _gutschrift_fields(d: dict[str, Any]) -> dict[Any, Any]:
    """Gutschrift je kWh aus einem Sensor (Issue 215): Satz ab Datum, Menge-Sensor, Startwert.

    Satz und Datum sind nur Eingabe fuer eine Zeile des Verlaufs (`_gutschrift_verlauf`) und werden nicht
    gespeichert; beim Umkonfigurieren zeigen sie den zuletzt geltenden Satz."""
    satz, ab = d.get(CONF_GUTSCHRIFT_SATZ), d.get(CONF_GUTSCHRIFT_AB)
    if satz is None and ab is None:
        heute = dt_util.now().date()
        zeilen = [z for z in gutschrift.zeilen(d) if z[0] <= heute] or gutschrift.zeilen(d)[:1]
        if zeilen:
            ab, satz = zeilen[-1][0].isoformat(), zeilen[-1][1]
    return {
        _opt(CONF_GUTSCHRIFT_SATZ, satz): _preis(0.0001),
        _opt(CONF_GUTSCHRIFT_AB, ab): selector.DateSelector(),
        _opt(CONF_GUTSCHRIFT_SENSOR, d.get(CONF_GUTSCHRIFT_SENSOR)): selector.EntitySelector(
            selector.EntitySelectorConfig(domain="sensor")
        ),
        **_verbrauch_start_wert_field(d, key=CONF_GUTSCHRIFT_START_WERT),
    }


def _gutschrift_fehler(user_input: dict[str, Any]) -> dict[str, str]:
    """Der Satz der Gutschrift liegt zwischen 0 und 1 EUR/kWh."""
    satz = _parse_dezimal(user_input.get(CONF_GUTSCHRIFT_SATZ))
    if satz is not None and not 0 <= satz <= GUTSCHRIFT_SATZ_MAX:
        return {CONF_GUTSCHRIFT_SATZ: "gutschrift_satz"}
    return {}


def _strom_fehler(user_input: dict[str, Any]) -> dict[str, str]:
    return _pv_fehler(user_input) or _gutschrift_fehler(user_input)


def _gutschrift_uebernehmen(alt: dict[str, Any], neu: dict[str, Any]) -> dict[str, Any]:
    """Macht aus Satz und Datum des Formulars eine Zeile des Verlaufs (ohne Datum: ab Vertragsbeginn).

    Dieselbe Zeile (gleiches Datum) wird ersetzt, sonst kommt eine dazu. Ohne Satz bleibt der Verlauf, wie er war."""
    ergebnis = dict(neu)
    satz = _parse_dezimal(ergebnis.pop(CONF_GUTSCHRIFT_SATZ, None))
    ab = ergebnis.pop(CONF_GUTSCHRIFT_AB, None)
    if satz is None:
        return ergebnis
    tag = str(ab or ergebnis.get(CONF_BEGINN) or alt.get(CONF_BEGINN) or dt_util.now().date().isoformat())[:10]
    vorhanden = [
        {"ab": t.isoformat(), "satz": s}
        for t, s in gutschrift.zeilen({CONF_GUTSCHRIFT_VERLAUF: alt.get(CONF_GUTSCHRIFT_VERLAUF)})
    ]
    zeilen = [z for z in vorhanden if z["ab"] != tag] + [{"ab": tag, "satz": round(satz, 4)}]
    zeilen.sort(key=lambda z: z["ab"])
    ergebnis[CONF_GUTSCHRIFT_VERLAUF] = zeilen[-GUTSCHRIFT_VERLAUF_MAX:]
    return ergebnis


def _energie_schema(d: dict[str, Any], features: dict | None = None) -> vol.Schema:
    """Schritt 2 für Strom."""
    f = features or {}
    return vol.Schema(
        {
            vol.Required(
                CONF_ARBEITSPREIS, default=d.get(CONF_ARBEITSPREIS, 0.0)
            ): _preis(0.0001),
            **_dynamischer_tarif_fields(d),
            _opt(CONF_KOSTEN_STATISTIK, d.get(CONF_KOSTEN_STATISTIK)): selector.StatisticSelector(
                selector.StatisticSelectorConfig()
            ),
            vol.Required(
                CONF_GRUNDPREIS, default=d.get(CONF_GRUNDPREIS, 0.0)
            ): _preis(0.01),
            vol.Required(
                CONF_ABSCHLAG, default=d.get(CONF_ABSCHLAG, 0.0)
            ): _preis(0.01),
            vol.Optional(
                CONF_OHNE_ABSCHLAG, default=bool(d.get(CONF_OHNE_ABSCHLAG, False))
            ): selector.BooleanSelector(),
            _opt(CONF_JAHRESVERBRAUCH, d.get(CONF_JAHRESVERBRAUCH)): _verbrauch(),
            _opt(CONF_VERBRAUCH_SENSOR, d.get(CONF_VERBRAUCH_SENSOR)): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor")
            ),
            **_verbrauch_start_wert_field(d),
            **_abschlag_warnung_fields(d),
            **_prognose_methode_field(d),
            **_preis_wechsel_fields(d),
            **_pv_autarkie_fields(d),
            **_einspeisung_fields(d),
            **_gutschrift_fields(d),
            _opt(CONF_BONUS, d.get(CONF_BONUS)): _preis(0.01),
            vol.Required(
                CONF_OEKOSTROM, default=bool(d.get(CONF_OEKOSTROM, False))
            ): selector.BooleanSelector(),
            _opt(CONF_ZAEHLERNUMMER, d.get(CONF_ZAEHLERNUMMER)): selector.TextSelector(),
            _opt(
                CONF_MARKTLOKATION, d.get(CONF_MARKTLOKATION)
            ): selector.TextSelector(),
            _opt(CONF_PREISGARANTIE, d.get(CONF_PREISGARANTIE)): selector.DateSelector(),
            **_tiered_fields(d, enabled=f.get("hat_tiered", False)),
            **_tag_nacht_fields(d, enabled=f.get("hat_tag_nacht", False)),
        }
    )


def _energie_ht_nt_schema(d: dict[str, Any], features: dict | None = None) -> vol.Schema:
    """Schritt 2 für Strom mit Zweizählertarif (Hoch-/Niedertarif).

    Identisch zu _energie_schema(), zusätzlich ein zweites Register
    (Arbeitspreis/Verbrauchssensor/manueller Zählerstand-Fallback/
    Zählernummer) für den Niedertarif. CONF_ARBEITSPREIS/CONF_VERBRAUCH_SENSOR/
    CONF_ZAEHLERNUMMER (ohne Suffix) bleiben dabei implizit der Hochtarif."""
    f = features or {}
    return vol.Schema(
        {
            vol.Required(
                CONF_ARBEITSPREIS, default=d.get(CONF_ARBEITSPREIS, 0.0)
            ): _preis(0.0001),
            vol.Required(
                CONF_ARBEITSPREIS_NT, default=d.get(CONF_ARBEITSPREIS_NT, 0.0)
            ): _preis(0.0001),
            **_dynamischer_tarif_fields(d),
            vol.Required(
                CONF_GRUNDPREIS, default=d.get(CONF_GRUNDPREIS, 0.0)
            ): _preis(0.01),
            vol.Required(
                CONF_ABSCHLAG, default=d.get(CONF_ABSCHLAG, 0.0)
            ): _preis(0.01),
            _opt(CONF_JAHRESVERBRAUCH, d.get(CONF_JAHRESVERBRAUCH)): _verbrauch(),
            _opt(CONF_JAHRESVERBRAUCH_HT, d.get(CONF_JAHRESVERBRAUCH_HT)): _verbrauch(),
            _opt(CONF_JAHRESVERBRAUCH_NT, d.get(CONF_JAHRESVERBRAUCH_NT)): _verbrauch(),
            _opt(CONF_VERBRAUCH_SENSOR, d.get(CONF_VERBRAUCH_SENSOR)): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor")
            ),
            **_verbrauch_start_wert_field(d),
            _opt(CONF_VERBRAUCH_SENSOR_NT, d.get(CONF_VERBRAUCH_SENSOR_NT)): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor")
            ),
            **_verbrauch_start_wert_field(d, key=CONF_VERBRAUCH_START_WERT_NT),
            **_abschlag_warnung_fields(d),
            **_prognose_methode_field(d),
            **_pv_autarkie_fields(d, ht_nt=True),
            **_einspeisung_fields(d),
            **_gutschrift_fields(d),
            _opt(CONF_BONUS, d.get(CONF_BONUS)): _preis(0.01),
            vol.Required(
                CONF_OEKOSTROM, default=bool(d.get(CONF_OEKOSTROM, False))
            ): selector.BooleanSelector(),
            _opt(CONF_ZAEHLERNUMMER, d.get(CONF_ZAEHLERNUMMER)): selector.TextSelector(),
            _opt(CONF_ZAEHLERNUMMER_NT, d.get(CONF_ZAEHLERNUMMER_NT)): selector.TextSelector(),
            _opt(
                CONF_MARKTLOKATION, d.get(CONF_MARKTLOKATION)
            ): selector.TextSelector(),
            _opt(CONF_PREISGARANTIE, d.get(CONF_PREISGARANTIE)): selector.DateSelector(),
            **_tiered_fields(d, enabled=f.get("hat_tiered", False)),
        }
    )


def _gas_schema(d: dict[str, Any], features: dict | None = None) -> vol.Schema:
    """Schritt 2 für Gas."""
    f = features or {}
    return vol.Schema(
        {
            vol.Required(
                CONF_GAS_EINHEIT, default=d.get(CONF_GAS_EINHEIT, "m³")
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=GAS_EINHEITEN,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Required(
                CONF_ARBEITSPREIS, default=d.get(CONF_ARBEITSPREIS, 0.0)
            ): _preis(0.0001),
            vol.Required(
                CONF_GRUNDPREIS, default=d.get(CONF_GRUNDPREIS, 0.0)
            ): _preis(0.01),
            vol.Required(
                CONF_ABSCHLAG, default=d.get(CONF_ABSCHLAG, 0.0)
            ): _preis(0.01),
            _opt(CONF_JAHRESVERBRAUCH, d.get(CONF_JAHRESVERBRAUCH)): _verbrauch_m3(),
            _opt(CONF_VERBRAUCH_SENSOR, d.get(CONF_VERBRAUCH_SENSOR)): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor")
            ),
            **_verbrauch_start_wert_field(d),
            **_prognose_methode_field(d),
            **_preis_wechsel_fields(d),
            vol.Required(
                CONF_BRENNWERT, default=_dezimal_default(d.get(CONF_BRENNWERT, 11.0))
            ): _dezimal_feld(),
            vol.Required(
                CONF_ZUSTANDSZAHL, default=_dezimal_default(d.get(CONF_ZUSTANDSZAHL, 0.95))
            ): _dezimal_feld(),
            **_abschlag_warnung_fields(d),
            _opt(CONF_BONUS, d.get(CONF_BONUS)): _preis(0.01),
            vol.Required(
                CONF_OEKOSTROM, default=bool(d.get(CONF_OEKOSTROM, False))
            ): selector.BooleanSelector(),
            _opt(CONF_ZAEHLERNUMMER, d.get(CONF_ZAEHLERNUMMER)): selector.TextSelector(),
            _opt(
                CONF_MARKTLOKATION, d.get(CONF_MARKTLOKATION)
            ): selector.TextSelector(),
            _opt(CONF_PREISGARANTIE, d.get(CONF_PREISGARANTIE)): selector.DateSelector(),
            **_tiered_fields(d, enabled=f.get("hat_tiered", True)),
            **_tag_nacht_fields(d, enabled=f.get("hat_tag_nacht", False)),
        }
    )


def _zahlweise_von(d: dict[str, Any]) -> str:
    zahlweise = d.get(CONF_ZAHLWEISE)
    return zahlweise if zahlweise in ZAHLWEISE_MONATE else DEFAULT_ZAHLWEISE


def _versicherungsart_schema(d: dict[str, Any]) -> vol.Schema:
    """Eigener Schritt einer Versicherung: was sie versichert (optional, nur zur Dokumentation)."""
    return vol.Schema(
        {
            _opt(CONF_VERSICHERUNGSART, d.get(CONF_VERSICHERUNGSART)): _select(
                VERSICHERUNGSARTEN, translation_key=CONF_VERSICHERUNGSART
            ),
        }
    )


def _hauskostenart_schema(d: dict[str, Any]) -> vol.Schema:
    """Eigener Schritt der Hauskosten: um welche Kosten es geht (optional). Eine feste Liste, aber auch frei
    tippbar (z. B. "Gartenabfall")."""
    return vol.Schema(
        {
            _opt(CONF_HAUSKOSTENART, d.get(CONF_HAUSKOSTENART)): _select(
                HAUSKOSTENARTEN, translation_key=CONF_HAUSKOSTENART, custom=True
            ),
        }
    )


def _kfz_schema(d: dict[str, Any]) -> vol.Schema:
    """Schritt nur fuer eine Kfz-Versicherung: Kennzeichen, Kilometerstand bei Vertragsbeginn, Kilometer pro Jahr,
    Schadenfreiheitsklassen, Kasko und Selbstbeteiligung. Alles optional und nur zur Dokumentation."""
    km = selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=0, step=1, mode=selector.NumberSelectorMode.BOX, unit_of_measurement="km"
        )
    )
    euro = selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=0, step=1, mode=selector.NumberSelectorMode.BOX, unit_of_measurement="€"
        )
    )
    return vol.Schema(
        {
            _opt(CONF_KENNZEICHEN, d.get(CONF_KENNZEICHEN)): selector.TextSelector(),
            _opt(CONF_KM_START, d.get(CONF_KM_START)): km,
            _opt(CONF_KM_PRO_JAHR, d.get(CONF_KM_PRO_JAHR)): km,
            _opt(CONF_SF_HAFTPFLICHT, d.get(CONF_SF_HAFTPFLICHT)): selector.TextSelector(),
            _opt(CONF_KASKO, d.get(CONF_KASKO)): _select(KASKO_ARTEN, translation_key=CONF_KASKO),
            _opt(CONF_SF_KASKO, d.get(CONF_SF_KASKO)): selector.TextSelector(),
            _opt(CONF_SB_TEILKASKO, d.get(CONF_SB_TEILKASKO)): euro,
            _opt(CONF_SB_VOLLKASKO, d.get(CONF_SB_VOLLKASKO)): euro,
        }
    )


def _leasing_schema(d: dict[str, Any]) -> vol.Schema:
    """Leasing: Kilometer. Alles optional. Die Rate steht im Kosten-Schritt danach, Beginn und Ende
    (= Rueckgabe) im ersten Schritt. Die erlaubten Kilometer ergeben sich aus Kilometern pro Jahr und
    Laufzeit, oder aus dem Gesamtwert, wenn er eingetragen ist."""
    km = selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=0, step=1, mode=selector.NumberSelectorMode.BOX, unit_of_measurement="km"
        )
    )
    return vol.Schema(
        {
            _opt(CONF_KENNZEICHEN, d.get(CONF_KENNZEICHEN)): selector.TextSelector(),
            _opt(CONF_KM_SENSOR, d.get(CONF_KM_SENSOR)): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor")
            ),
            _opt(CONF_KM_AKTUELL, d.get(CONF_KM_AKTUELL)): km,
            _opt(CONF_KM_START, d.get(CONF_KM_START)): km,
            _opt(CONF_KM_PRO_JAHR, d.get(CONF_KM_PRO_JAHR)): km,
            _opt(CONF_KM_GESAMT, d.get(CONF_KM_GESAMT)): km,
            _opt(CONF_KM_TOL_OBEN, d.get(CONF_KM_TOL_OBEN)): km,
            _opt(CONF_KM_TOL_UNTEN, d.get(CONF_KM_TOL_UNTEN)): km,
            _opt(CONF_PREIS_MEHRKM, d.get(CONF_PREIS_MEHRKM)): _preis(0.001),
            _opt(CONF_PREIS_MINDERKM, d.get(CONF_PREIS_MINDERKM)): _preis(0.001),
        }
    )


def _einspeisung_schema(d: dict[str, Any], vorschlag: float | None = None) -> vol.Schema:
    """Schritt 2 der Einspeisung (Issue 200): Zaehler, Verguetung, optionale zwei Stufen, Messstellenbetrieb, Abschlag.
    `vorschlag` ist ein vorgefuellter Satz aus dem Strom-Vertrag (nur eine Kopie des Werts)."""
    kwp = selector.NumberSelector(
        selector.NumberSelectorConfig(min=0, step="any", mode=selector.NumberSelectorMode.BOX, unit_of_measurement="kWp")
    )
    kwh = selector.NumberSelector(
        selector.NumberSelectorConfig(min=0, step="any", mode=selector.NumberSelectorMode.BOX, unit_of_measurement="kWh")
    )
    satz_vorgabe = d.get(CONF_VERGUETUNG)
    if satz_vorgabe in (None, "") and vorschlag is not None:
        satz_vorgabe = vorschlag
    return vol.Schema(
        {
            vol.Required(CONF_EINSPEISE_SENSOR, default=d.get(CONF_EINSPEISE_SENSOR) or vol.UNDEFINED): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor")
            ),
            _opt(CONF_VERGUETUNG, satz_vorgabe): _preis(0.0001),
            _opt(CONF_VERGUETUNG_SENSOR, d.get(CONF_VERGUETUNG_SENSOR)): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor")
            ),
            _opt(CONF_ANLAGE_KWP, d.get(CONF_ANLAGE_KWP)): kwp,
            _opt(CONF_STUFE_GRENZE_KWP, d.get(CONF_STUFE_GRENZE_KWP, STUFE_GRENZE_STANDARD)): kwp,
            _opt(CONF_VERGUETUNG_2, d.get(CONF_VERGUETUNG_2)): _preis(0.0001),
            _opt(CONF_EINSPEISE_START_WERT, d.get(CONF_EINSPEISE_START_WERT)): kwh,
            _opt(CONF_MESSSTELLE_TAG, d.get(CONF_MESSSTELLE_TAG)): _preis(0.0001),
            _opt(CONF_ZAEHLERNUMMER, d.get(CONF_ZAEHLERNUMMER)): selector.TextSelector(),
            _opt(CONF_MARKTLOKATION, d.get(CONF_MARKTLOKATION)): selector.TextSelector(),
            vol.Required(
                CONF_ABRECHNUNGSJAHR, default=d.get(CONF_ABRECHNUNGSJAHR) or ABRECHNUNG_KALENDERJAHR
            ): _select(ABRECHNUNGSJAHRE, translation_key="abrechnungsjahr"),
            vol.Optional(
                CONF_OHNE_ABSCHLAG, default=bool(d.get(CONF_OHNE_ABSCHLAG, False))
            ): selector.BooleanSelector(),
            _opt(CONF_ABSCHLAG, d.get(CONF_ABSCHLAG)): _preis(0.01),
            vol.Optional(
                CONF_SALDO_UEBERNEHMEN, default=bool(d.get(CONF_SALDO_UEBERNEHMEN, False))
            ): selector.BooleanSelector(),
        }
    )


def _einspeisung_fehler(user_input: dict[str, Any]) -> dict[str, str]:
    """Pruefung der Einspeisung: ein Satz (fest oder aus einem Sensor), Saetze im plausiblen Bereich, Stufen vollstaendig."""
    fehler: dict[str, str] = {}
    satz = user_input.get(CONF_VERGUETUNG)
    if satz in (None, "") and not user_input.get(CONF_VERGUETUNG_SENSOR):
        fehler[CONF_VERGUETUNG] = "verguetung_fehlt"
    for key in (CONF_VERGUETUNG, CONF_VERGUETUNG_2):
        wert = user_input.get(key)
        if wert in (None, ""):
            continue
        try:
            zahl = float(wert)
        except (TypeError, ValueError):
            fehler[key] = "verguetung_ungueltig"
            continue
        if not (0 <= zahl <= VERGUETUNG_MAX):
            fehler[key] = "verguetung_ungueltig"
    if user_input.get(CONF_VERGUETUNG_2) not in (None, "") and not user_input.get(CONF_ANLAGE_KWP):
        fehler[CONF_ANLAGE_KWP] = "stufen_unvollstaendig"
    return fehler


def _verguetung_vorschlag(hass: HomeAssistant) -> float | None:
    """Der Satz aus dem Strom-Vertrag (Feld Einspeiseverguetung), wenn es genau einen gibt: nur als Vorgabe, eine Kopie."""
    werte = {
        round(float(e.data[CONF_EINSPEISEVERGUETUNG]), 6)
        for e in hass.config_entries.async_entries(DOMAIN)
        if e.data.get(CONF_EINSPEISEVERGUETUNG) not in (None, "")
        and e.data.get(CONF_SPARTE) in ENERGIE_SPARTEN
        and 0 < float(e.data[CONF_EINSPEISEVERGUETUNG]) <= VERGUETUNG_MAX
    }
    return werte.pop() if len(werte) == 1 else None


def _pauschal_schema(d: dict[str, Any]) -> vol.Schema:
    """Kosten-Schritt für Pauschalverträge (Internet, Mobilfunk, Versicherung, …); bei einer
    Versicherung kommen die Versicherungsangaben in eigenen Schritten davor.

    Der Betrag wird pro Zahlung eingegeben (monatlich, vierteljährlich, halbjährlich,
    jährlich); gespeichert wird weiter der Betrag pro Monat (siehe _pauschal_monatlich)."""
    zahlweise = _zahlweise_von(d)
    betrag = round(float(d.get(CONF_ABSCHLAG) or 0.0) * ZAHLWEISE_MONATE[zahlweise], 2)
    felder: dict[Any, Any] = {
        vol.Required(CONF_ZAHLWEISE, default=zahlweise): _select(
            list(ZAHLWEISE_MONATE), translation_key="zahlweise"
        ),
        vol.Required(CONF_ABSCHLAG, default=betrag): _preis(0.01),
        _opt(CONF_ERSTE_ZAHLUNG, d.get(CONF_ERSTE_ZAHLUNG)): selector.DateSelector(),
    }
    # Ein Pauschalvertrag hat meist nur einen Betrag. Das Feld Grundpreis gibt es nur noch bei einem Vertrag, der
    # schon einen hat (dessen Kosten rechnen damit): so geht nichts verloren, und es laesst sich leeren.
    if float(d.get(CONF_GRUNDPREIS) or 0.0) > 0:
        felder[_opt(CONF_GRUNDPREIS, d.get(CONF_GRUNDPREIS))] = _preis(0.01)
    return vol.Schema(felder)


def _prozent() -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(min=0, max=100, step="any", mode=selector.NumberSelectorMode.BOX)
    )


def _kredit_schema(d: dict[str, Any]) -> vol.Schema:
    """Kredit / Finanzierung: Summe, Zinsen, Laufzeit und Zahlweise; die Rate ist freiwillig
    (ohne sie rechnet die Integration die Annuitaet aus)."""
    zahlweise = _zahlweise_von(d)
    return vol.Schema(
        {
            vol.Required(CONF_KREDIT_SUMME, default=d.get(CONF_KREDIT_SUMME) or 0.0): _preis(0.01),
            _opt(CONF_SOLLZINS, d.get(CONF_SOLLZINS)): _prozent(),
            _opt(CONF_EFFEKTIVZINS, d.get(CONF_EFFEKTIVZINS)): _prozent(),
            vol.Required(CONF_LAUFZEIT_MONATE, default=d.get(CONF_LAUFZEIT_MONATE) or 12): selector.NumberSelector(
                selector.NumberSelectorConfig(min=1, max=600, step=1, mode=selector.NumberSelectorMode.BOX)
            ),
            vol.Required(CONF_ZAHLWEISE, default=zahlweise): _select(
                list(ZAHLWEISE_MONATE), translation_key="zahlweise"
            ),
            _opt(CONF_KREDIT_RATE, d.get(CONF_KREDIT_RATE)): _preis(0.01),
            _opt(CONF_SCHLUSSRATE, d.get(CONF_SCHLUSSRATE)): _preis(0.01),
            _opt(CONF_ERSTE_ZAHLUNG, d.get(CONF_ERSTE_ZAHLUNG)): selector.DateSelector(),
            _opt(CONF_ZINSBINDUNG_ENDE, d.get(CONF_ZINSBINDUNG_ENDE)): selector.DateSelector(),
            _opt(CONF_SONDER_GEPLANT, d.get(CONF_SONDER_GEPLANT)): _preis(0.01),
            _opt(CONF_SONDER_STICHTAG, d.get(CONF_SONDER_STICHTAG)): selector.DateSelector(),
        }
    )


def _kredit_fehler(user_input: dict[str, Any]) -> dict[str, str]:
    """Angaben, mit denen sich kein Tilgungsplan rechnen laesst."""
    fehler: dict[str, str] = {}
    if float(user_input.get(CONF_KREDIT_SUMME) or 0) <= 0:
        fehler[CONF_KREDIT_SUMME] = "kredit_summe"
    if user_input.get(CONF_SOLLZINS) is None and user_input.get(CONF_EFFEKTIVZINS) is None:
        fehler["base"] = "kredit_zins"
    if (user_input.get(CONF_SONDER_GEPLANT) in (None, "", 0)) != (user_input.get(CONF_SONDER_STICHTAG) in (None, "")):
        fehler["base"] = fehler.get("base") or "kredit_sonder"  # nur zusammen: Betrag und Datum
    return fehler


def _kredit_daten(user_input: dict[str, Any]) -> dict[str, Any]:
    daten = dict(user_input)
    if daten.get(CONF_LAUFZEIT_MONATE) is not None:
        daten[CONF_LAUFZEIT_MONATE] = max(1, int(float(daten[CONF_LAUFZEIT_MONATE])))
    return daten


def _pauschal_monatlich(user_input: dict[str, Any]) -> dict[str, Any]:
    """Rechnet den Betrag pro Zahlung in den Monatsbetrag um, den die Integration speichert."""
    daten = dict(user_input)
    zahlweise = _zahlweise_von(daten)
    daten[CONF_ZAHLWEISE] = zahlweise
    if daten.get(CONF_ABSCHLAG) is not None:
        daten[CONF_ABSCHLAG] = round(float(daten[CONF_ABSCHLAG]) / ZAHLWEISE_MONATE[zahlweise], 6)
    return daten


def _wasser_schema(d: dict[str, Any], features: dict | None = None) -> vol.Schema:
    """Schritt 2 für Wasser (Frischwasser + optionales Abwasser, international)."""
    f = features or {}
    # Abwasser-Typ: länderspezifisch vorauswählen
    if not d.get(CONF_ABWASSER_TYP):
        if f.get("hat_abwasser_prozent"):
            default_typ = ABWASSER_TYP_PROZENT
        elif f.get("hat_abwasser_pauschal"):
            default_typ = ABWASSER_TYP_PAUSCHAL
        else:
            default_typ = ABWASSER_TYP_PREIS
    else:
        default_typ = d[CONF_ABWASSER_TYP]
    return vol.Schema(
        {
            vol.Required(
                CONF_WASSER_EINHEIT, default=d.get(CONF_WASSER_EINHEIT, "m³")
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=WASSER_EINHEITEN,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Required(
                CONF_ARBEITSPREIS, default=d.get(CONF_ARBEITSPREIS, 0.0)
            ): _preis(None),
            vol.Required(
                CONF_GRUNDPREIS, default=d.get(CONF_GRUNDPREIS, 0.0)
            ): _preis(None),
            vol.Required(
                CONF_ABSCHLAG, default=d.get(CONF_ABSCHLAG, 0.0)
            ): _preis(None),
            # Abwasser-Typ wählen
            vol.Required(
                CONF_ABWASSER_TYP, default=default_typ
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=ABWASSER_TYPEN,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            # Abwasser-Wert: Bedeutung abhängig vom Typ
            # price_per_unit: Preis/Einheit | percentage: % | flat_rate: €/Monat
            _opt(CONF_ARBEITSPREIS_ABWASSER, d.get(CONF_ARBEITSPREIS_ABWASSER)): _preis(None),
            _opt(CONF_JAHRESVERBRAUCH, d.get(CONF_JAHRESVERBRAUCH)): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0, step="any", mode=selector.NumberSelectorMode.BOX
                )
            ),
            _opt(CONF_VERBRAUCH_SENSOR, d.get(CONF_VERBRAUCH_SENSOR)): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor")
            ),
            **_verbrauch_start_wert_field(d),
            **_prognose_methode_field(d),
            **_abschlag_warnung_fields(d),
            _opt(CONF_ZAEHLERNUMMER, d.get(CONF_ZAEHLERNUMMER)): selector.TextSelector(),
            **_tiered_fields(d, enabled=f.get("hat_tiered", True)),
        }
    )


def _next_schema(
    d: dict[str, Any], *, energie: bool, gas: bool = False, ht_nt: bool = False, ohne_abschlag: bool = False,
    kfz: bool = False,
) -> vol.Schema:
    def k(b: str) -> str:
        return NEXT_PREFIX + b

    fields: dict[Any, Any] = {
        _opt(k(CONF_BEGINN), d.get(k(CONF_BEGINN))): selector.DateSelector(),
        _opt(k(CONF_ANBIETER), d.get(k(CONF_ANBIETER))): selector.TextSelector(),
        _opt(
            k(CONF_KUNDENNUMMER), d.get(k(CONF_KUNDENNUMMER))
        ): selector.TextSelector(),
        _opt(k(CONF_TARIF), d.get(k(CONF_TARIF))): selector.TextSelector(),
    }
    if energie:
        fields[_opt(k(CONF_ARBEITSPREIS), d.get(k(CONF_ARBEITSPREIS)))] = _preis(0.0001)
        if ht_nt:
            fields[_opt(k(CONF_ARBEITSPREIS_NT), d.get(k(CONF_ARBEITSPREIS_NT)))] = _preis(0.0001)
            fields[_opt(k(CONF_VERBRAUCH_SENSOR_NT), d.get(k(CONF_VERBRAUCH_SENSOR_NT)))] = (
                selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor"))
            )
            fields[_opt(k(CONF_ZAEHLERNUMMER_NT), d.get(k(CONF_ZAEHLERNUMMER_NT)))] = (
                selector.TextSelector()
            )
        if not gas:
            fields[_opt(k(CONF_ARBEITSPREIS_SENSOR), d.get(k(CONF_ARBEITSPREIS_SENSOR)))] = (
                selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor"))
            )
            fields[_opt(k(CONF_ARBEITSPREIS_AUFSCHLAG), d.get(k(CONF_ARBEITSPREIS_AUFSCHLAG)))] = (
                _preis(0.0001)
            )
            if not ht_nt:
                fields[_opt(k(CONF_KOSTEN_STATISTIK), d.get(k(CONF_KOSTEN_STATISTIK)))] = (
                    selector.StatisticSelector(selector.StatisticSelectorConfig())
                )
        fields[_opt(k(CONF_GRUNDPREIS), d.get(k(CONF_GRUNDPREIS)))] = _preis(0.01)
        fields[_opt(k(CONF_ABSCHLAG), d.get(k(CONF_ABSCHLAG)))] = _preis(0.01)
        if not gas and not ht_nt:
            # Strom ohne Abschlag: startet mit dem Wert des laufenden Vertrags, damit der Wechsel
            # ihn nicht stillschweigend abschaltet (ein Haken ist nie "leer")
            fields[
                vol.Optional(k(CONF_OHNE_ABSCHLAG), default=bool(d.get(k(CONF_OHNE_ABSCHLAG), ohne_abschlag)))
            ] = selector.BooleanSelector()
        fields[_opt(k(CONF_JAHRESVERBRAUCH), d.get(k(CONF_JAHRESVERBRAUCH)))] = (
            _verbrauch()
        )
        if gas:
            # Neuer Gasanbieter/-mix kann einen anderen Brennwert/Zustandszahl
            # haben — bisher fehlten diese Felder hier komplett, wodurch der
            # alte Wert unveraendert in den neuen Vertrag uebernommen wurde.
            fields[
                vol.Optional(
                    k(CONF_GAS_EINHEIT), default=d.get(k(CONF_GAS_EINHEIT), "m³")
                )
            ] = selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=GAS_EINHEITEN, mode=selector.SelectSelectorMode.DROPDOWN,
                )
            )
            fields[
                vol.Optional(k(CONF_BRENNWERT), default=_dezimal_default(d.get(k(CONF_BRENNWERT), "")))
            ] = _dezimal_feld()
            fields[
                vol.Optional(k(CONF_ZUSTANDSZAHL), default=_dezimal_default(d.get(k(CONF_ZUSTANDSZAHL), "")))
            ] = _dezimal_feld()
    else:
        fields[_opt(k(CONF_ABSCHLAG), d.get(k(CONF_ABSCHLAG)))] = _preis(0.01)
        fields[_opt(k(CONF_GRUNDPREIS), d.get(k(CONF_GRUNDPREIS)))] = _preis(0.01)
    if kfz:
        # Kfz-Versicherung: die Angaben des Fahrzeugs, die sich zum neuen Vertrag aendern koennen (zum Beispiel die
        # Schadenfreiheitsklasse); leere Felder behalten den Wert des laufenden Vertrags
        km = selector.NumberSelector(
            selector.NumberSelectorConfig(min=0, step=1, mode=selector.NumberSelectorMode.BOX, unit_of_measurement="km")
        )
        euro = selector.NumberSelector(
            selector.NumberSelectorConfig(min=0, step=1, mode=selector.NumberSelectorMode.BOX, unit_of_measurement="€")
        )
        fields[_opt(k(CONF_KENNZEICHEN), d.get(k(CONF_KENNZEICHEN)))] = selector.TextSelector()
        fields[_opt(k(CONF_KM_PRO_JAHR), d.get(k(CONF_KM_PRO_JAHR)))] = km
        fields[_opt(k(CONF_SF_HAFTPFLICHT), d.get(k(CONF_SF_HAFTPFLICHT)))] = selector.TextSelector()
        fields[_opt(k(CONF_KASKO), d.get(k(CONF_KASKO)))] = _select(KASKO_ARTEN, translation_key=CONF_KASKO)
        fields[_opt(k(CONF_SF_KASKO), d.get(k(CONF_SF_KASKO)))] = selector.TextSelector()
        fields[_opt(k(CONF_SB_TEILKASKO), d.get(k(CONF_SB_TEILKASKO)))] = euro
        fields[_opt(k(CONF_SB_VOLLKASKO), d.get(k(CONF_SB_VOLLKASKO)))] = euro
    fields[_opt(k(CONF_ENDE), d.get(k(CONF_ENDE)))] = selector.DateSelector()
    if energie:
        # Saldo (Guthaben/Nachzahlung) der Vorlaufzeit als Einmalposten "Uebertrag" mitnehmen; standardmaessig aus
        fields[
            vol.Optional(k(CONF_SALDO_UEBERNEHMEN), default=bool(d.get(k(CONF_SALDO_UEBERNEHMEN), False)))
        ] = selector.BooleanSelector()
    return vol.Schema(fields)


def _next_streaming_schema(
    d: dict[str, Any], *, ende: str | None, zahlweise: str, aus_optionen: bool
) -> vol.Schema:
    """Folgevertrag der Sparte Streaming: Beginn (ohne eigene Angabe der Tag
    nach dem Ende des laufenden Vertrags), Tarifname, Zahlweise und ein Betrag je Zahlung, dazu das Ende. Anbieter,
    Kundennummer und Grundpreis gibt es nur noch, wenn der geplante Vertrag sie schon hat."""

    def k(b: str) -> str:
        return NEXT_PREFIX + b

    gewaehlt = d.get(k(CONF_ZAHLWEISE)) if d.get(k(CONF_ZAHLWEISE)) in ZAHLWEISE_MONATE else zahlweise
    beginn = d.get(k(CONF_BEGINN))
    if not beginn and ende:
        try:
            beginn = (date.fromisoformat(str(ende)) + timedelta(days=1)).isoformat()
        except ValueError:
            beginn = None
    betrag = d.get(k(CONF_ABSCHLAG))
    if aus_optionen and betrag not in (None, ""):  # gespeichert wird der Monatsbetrag, gezeigt der Betrag je Zahlung
        betrag = round(float(betrag) * ZAHLWEISE_MONATE[gewaehlt], 2)
    fields: dict[Any, Any] = {
        _opt(k(CONF_BEGINN), beginn): selector.DateSelector(),
        _opt(k(CONF_TARIF), d.get(k(CONF_TARIF))): selector.TextSelector(),
        vol.Optional(k(CONF_ZAHLWEISE), default=gewaehlt): _select(list(ZAHLWEISE_MONATE), translation_key="zahlweise"),
        _opt(k(CONF_ABSCHLAG), betrag): _preis(0.01),
    }
    for geerbt, selektor in (
        (CONF_ANBIETER, selector.TextSelector()),
        (CONF_KUNDENNUMMER, selector.TextSelector()),
        (CONF_GRUNDPREIS, _preis(0.01)),
    ):
        if d.get(k(geerbt)) not in (None, ""):
            fields[_opt(k(geerbt), d.get(k(geerbt)))] = selektor
    fields[_opt(k(CONF_ENDE), d.get(k(CONF_ENDE)))] = selector.DateSelector()
    return vol.Schema(fields)


# ------------------------------------------------------------------- flows
class TariffyConfigFlow(ConfigFlow, domain=DOMAIN):
    """Anlegen eines Vertrags in zwei Schritten."""

    VERSION = 1

    def __init__(self) -> None:
        self._data: dict[str, Any] = {}
        self._entry_title: str = ""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors = kontakt_fehler(user_input) if user_input is not None else {}
        if user_input is not None and not errors:
            self._data = kontakt_bereinigen(user_input)
            self._entry_title = self._data.pop("name", "")
            if user_input[CONF_SPARTE] == GAS_SPARTE:
                return await self.async_step_gas()
            if user_input[CONF_SPARTE] == WASSER_SPARTE:
                return await self.async_step_wasser()
            if user_input[CONF_SPARTE] == SPARTE_ELECTRICITY_HT_NT:
                return await self.async_step_energie_ht_nt()
            if user_input[CONF_SPARTE] in ENERGIE_SPARTEN:
                return await self.async_step_energie()
            if user_input[CONF_SPARTE] == SPARTE_INSURANCE:
                return await self.async_step_versicherung()
            if user_input[CONF_SPARTE] == SPARTE_HAUSKOSTEN:
                return await self.async_step_hauskosten()
            if user_input[CONF_SPARTE] == SPARTE_LOAN:
                return await self.async_step_kredit()
            if user_input[CONF_SPARTE] == SPARTE_LEASING:
                return await self.async_step_leasing()
            if user_input[CONF_SPARTE] == SPARTE_FEED_IN:
                return await self.async_step_einspeisung()
            return await self.async_step_pauschal()
        return self.async_show_form(
            step_id="user",
            data_schema=_common_schema(self.hass, dict(user_input or {}), mit_name=True),
            errors=errors,
        )

    async def async_step_import(self, import_data: dict[str, Any]) -> ConfigFlowResult:
        """Legt einen Vertrag aus einer Sicherung an (Name, Daten, Folgevertrag)."""
        try:
            contract = sanitize_contract(import_data)
        except BackupError:
            return self.async_abort(reason="invalid_backup")
        return self.async_create_entry(
            title=contract["title"], data=contract["data"], options=contract["options"]
        )

    async def async_step_energie(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors = _strom_fehler(user_input) if user_input is not None else {}
        if user_input is not None and not errors:
            data = _gutschrift_uebernehmen({}, {**self._data, **user_input})
            return self.async_create_entry(title=self._entry_title, data=data)
        return self.async_show_form(
            step_id="energie",
            data_schema=_energie_schema(dict(user_input or {}), _country_features(self.hass)),
            errors=errors,
        )

    async def async_step_energie_ht_nt(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors = _strom_fehler(user_input) if user_input is not None else {}
        if user_input is not None and not errors:
            data = _gutschrift_uebernehmen({}, {**self._data, **user_input})
            return self.async_create_entry(title=self._entry_title, data=data)
        return self.async_show_form(
            step_id="energie_ht_nt",
            data_schema=_energie_ht_nt_schema(dict(user_input or {}), _country_features(self.hass)),
            errors=errors,
        )

    async def async_step_einspeisung(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Einspeisung: Zaehler, Verguetung, Messstellenbetrieb und Abschlag in einem Schritt (Issue 200)."""
        errors = _einspeisung_fehler(user_input) if user_input is not None else {}
        if user_input is not None and not errors:
            data = {**self._data, **user_input}
            return self.async_create_entry(title=self._entry_title, data=data)
        return self.async_show_form(
            step_id="einspeisung",
            data_schema=_einspeisung_schema(dict(user_input or {}), _verguetung_vorschlag(self.hass)),
            errors=errors,
        )

    async def async_step_pauschal(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            data = {**self._data, **_pauschal_monatlich(user_input)}
            return self.async_create_entry(title=self._entry_title, data=data)
        return self.async_show_form(step_id="pauschal", data_schema=_pauschal_schema({}))

    async def async_step_leasing(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Kilometer eines Leasingvertrags; danach der Kosten-Schritt wie bei jedem Pauschalvertrag."""
        if user_input is not None:
            self._data.update(user_input)
            return await self.async_step_pauschal()
        return self.async_show_form(
            step_id="leasing", data_schema=_leasing_schema({}), last_step=False
        )

    async def async_step_kredit(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _kredit_fehler(user_input)
            if not errors:
                data = {**self._data, **_kredit_daten(user_input)}
                return self.async_create_entry(title=self._entry_title, data=data)
        return self.async_show_form(
            step_id="kredit", data_schema=_kredit_schema(dict(user_input or {})), errors=errors
        )

    async def async_step_versicherung(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Was versichert der Vertrag? Nur eine Kfz-Versicherung fragt danach weiter."""
        if user_input is not None:
            self._data.update(user_input)
            if user_input.get(CONF_VERSICHERUNGSART) == VERSICHERUNGSART_KFZ:
                return await self.async_step_versicherung_kfz()
            return await self.async_step_pauschal()
        return self.async_show_form(
            step_id="versicherung", data_schema=_versicherungsart_schema({}), last_step=False
        )

    async def async_step_hauskosten(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Um welche Hauskosten geht es? Danach das Formular der Pauschalvertraege."""
        if user_input is not None:
            self._data.update(user_input)
            return await self.async_step_pauschal()
        return self.async_show_form(
            step_id="hauskosten", data_schema=_hauskostenart_schema({}), last_step=False
        )

    async def async_step_versicherung_kfz(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            self._data.update(user_input)
            return await self.async_step_pauschal()
        return self.async_show_form(
            step_id="versicherung_kfz", data_schema=_kfz_schema({}), last_step=False
        )

    async def async_step_gas(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validiere_dezimal_felder(user_input) or _prognose_fehler(user_input)
            if not errors:
                data = {**self._data, **user_input}
                return self.async_create_entry(title=self._entry_title, data=data)
        return self.async_show_form(
            step_id="gas",
            data_schema=_gas_schema(user_input or {}, _country_features(self.hass)),
            errors=errors,
        )

    async def async_step_wasser(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors = _prognose_fehler(user_input) if user_input is not None else {}
        if user_input is not None and not errors:
            data = {**self._data, **user_input}
            return self.async_create_entry(title=self._entry_title, data=data)
        return self.async_show_form(
            step_id="wasser",
            data_schema=_wasser_schema(dict(user_input or {}), _country_features(self.hass)),
            errors=errors,
        )

    # ---- Reconfigure (gleiche Zwei-Schritt-Logik) ----
    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors = kontakt_fehler(user_input) if user_input is not None else {}
        if user_input is not None and not errors:
            self._data = kontakt_bereinigen(user_input)
            # der Name ist der Titel des Vertrags, kein Vertragsdatum; leer = bleibt wie er ist
            self._entry_title = str(self._data.pop("name", "") or "").strip() or entry.title
            if user_input[CONF_SPARTE] == GAS_SPARTE:
                return await self.async_step_reconfigure_gas()
            if user_input[CONF_SPARTE] == WASSER_SPARTE:
                return await self.async_step_reconfigure_wasser()
            if user_input[CONF_SPARTE] == SPARTE_ELECTRICITY_HT_NT:
                return await self.async_step_reconfigure_energie_ht_nt()
            if user_input[CONF_SPARTE] in ENERGIE_SPARTEN:
                return await self.async_step_reconfigure_energie()
            if user_input[CONF_SPARTE] == SPARTE_INSURANCE:
                return await self.async_step_reconfigure_versicherung()
            if user_input[CONF_SPARTE] == SPARTE_HAUSKOSTEN:
                return await self.async_step_reconfigure_hauskosten()
            if user_input[CONF_SPARTE] == SPARTE_LOAN:
                return await self.async_step_reconfigure_kredit()
            if user_input[CONF_SPARTE] == SPARTE_LEASING:
                return await self.async_step_reconfigure_leasing()
            if user_input[CONF_SPARTE] == SPARTE_FEED_IN:
                return await self.async_step_reconfigure_einspeisung()
            return await self.async_step_reconfigure_pauschal()
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=_common_schema(
                self.hass, dict(user_input or entry.data), mit_name=True, name=entry.title
            ),
            errors=errors,
        )

    async def async_step_reconfigure_energie(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors = _strom_fehler(user_input) if user_input is not None else {}
        if user_input is not None and not errors:
            neu = _keep_internal_state(
                entry.data,
                _stamp_abschlag_change(
                    entry.data, _gutschrift_uebernehmen(entry.data, {**self._data, **user_input})
                ),
            )
            return self.async_update_reload_and_abort(
                entry, title=self._entry_title or entry.title, data=neu
            )
        return self.async_show_form(
            step_id="reconfigure_energie",
            data_schema=_energie_schema(dict(user_input or entry.data), _country_features(self.hass)),
            errors=errors,
        )

    async def async_step_reconfigure_energie_ht_nt(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors = _strom_fehler(user_input) if user_input is not None else {}
        if user_input is not None and not errors:
            neu = _keep_internal_state(
                entry.data,
                _stamp_abschlag_change(
                    entry.data, _gutschrift_uebernehmen(entry.data, {**self._data, **user_input})
                ),
            )
            return self.async_update_reload_and_abort(
                entry, title=self._entry_title or entry.title, data=neu
            )
        return self.async_show_form(
            step_id="reconfigure_energie_ht_nt",
            data_schema=_energie_ht_nt_schema(dict(user_input or entry.data), _country_features(self.hass)),
            errors=errors,
        )

    async def async_step_reconfigure_pauschal(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            neu = _keep_internal_state(
                entry.data,
                _stamp_abschlag_change(
                    entry.data, {**self._data, **_pauschal_monatlich(user_input)}
                ),
            )
            return self.async_update_reload_and_abort(
                entry, title=self._entry_title or entry.title, data=neu
            )
        return self.async_show_form(
            step_id="reconfigure_pauschal", data_schema=_pauschal_schema(dict(entry.data))
        )

    async def async_step_reconfigure_kredit(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _kredit_fehler(user_input)
            if not errors:
                neu = _keep_internal_state(entry.data, {**self._data, **_kredit_daten(user_input)})
                return self.async_update_reload_and_abort(
                    entry, title=self._entry_title or entry.title, data=neu
                )
        return self.async_show_form(
            step_id="reconfigure_kredit",
            data_schema=_kredit_schema(dict(user_input or entry.data)),
            errors=errors,
        )

    async def async_step_reconfigure_versicherung(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            self._data.update(user_input)
            if user_input.get(CONF_VERSICHERUNGSART) == VERSICHERUNGSART_KFZ:
                return await self.async_step_reconfigure_versicherung_kfz()
            return await self.async_step_reconfigure_pauschal()
        return self.async_show_form(
            step_id="reconfigure_versicherung",
            data_schema=_versicherungsart_schema(dict(entry.data)),
            last_step=False,
        )

    async def async_step_reconfigure_hauskosten(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            self._data.update(user_input)
            return await self.async_step_reconfigure_pauschal()
        return self.async_show_form(
            step_id="reconfigure_hauskosten",
            data_schema=_hauskostenart_schema(dict(entry.data)),
            last_step=False,
        )

    async def async_step_reconfigure_versicherung_kfz(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            self._data.update(user_input)
            return await self.async_step_reconfigure_pauschal()
        return self.async_show_form(
            step_id="reconfigure_versicherung_kfz",
            data_schema=_kfz_schema(dict(entry.data)),
            last_step=False,
        )

    async def async_step_reconfigure_einspeisung(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors = _einspeisung_fehler(user_input) if user_input is not None else {}
        if user_input is not None and not errors:
            neu = _keep_internal_state(
                entry.data, _stamp_abschlag_change(entry.data, {**self._data, **user_input})
            )
            return self.async_update_reload_and_abort(
                entry, title=self._entry_title or entry.title, data=neu
            )
        return self.async_show_form(
            step_id="reconfigure_einspeisung",
            data_schema=_einspeisung_schema(dict(user_input or entry.data)),
            errors=errors,
        )

    async def async_step_reconfigure_leasing(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            self._data.update(user_input)
            return await self.async_step_reconfigure_pauschal()
        return self.async_show_form(
            step_id="reconfigure_leasing",
            data_schema=_leasing_schema(dict(entry.data)),
            last_step=False,
        )

    async def async_step_reconfigure_gas(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validiere_dezimal_felder(user_input) or _prognose_fehler(user_input)
            if not errors:
                neu = _keep_internal_state(
                entry.data, _stamp_abschlag_change(entry.data, {**self._data, **user_input})
            )
                return self.async_update_reload_and_abort(
                entry, title=self._entry_title or entry.title, data=neu
            )
        return self.async_show_form(
            step_id="reconfigure_gas",
            data_schema=_gas_schema(user_input or dict(entry.data), _country_features(self.hass)),
            errors=errors,
        )

    async def async_step_reconfigure_wasser(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors = _prognose_fehler(user_input) if user_input is not None else {}
        if user_input is not None and not errors:
            neu = _keep_internal_state(
                entry.data, _stamp_abschlag_change(entry.data, {**self._data, **user_input})
            )
            return self.async_update_reload_and_abort(
                entry, title=self._entry_title or entry.title, data=neu
            )
        return self.async_show_form(
            step_id="reconfigure_wasser",
            data_schema=_wasser_schema(user_input or dict(entry.data), _country_features(self.hass)),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry) -> OptionsFlow:
        return TariffyOptionsFlow()


class TariffyOptionsFlow(OptionsFlowWithReload):
    """Den nächsten/zukünftigen Vertrag pflegen."""

    async def async_step_init_streaming(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        return await self._async_step_streaming(user_input)

    async def _async_step_streaming(self, user_input: dict[str, Any] | None) -> ConfigFlowResult:
        """Folgevertrag der Sparte Streaming: ein Betrag je Zahlung und die Zahlweise (siehe _next_streaming_schema)."""
        aktuell = _zahlweise_von(self.config_entry.data)
        if user_input is not None:
            if not user_input.get(NEXT_PREFIX + CONF_BEGINN):
                return self.async_create_entry(title="", data={})
            cleaned = {key: val for key, val in user_input.items() if val not in (None, "")}
            zahlweise = cleaned.get(NEXT_PREFIX + CONF_ZAHLWEISE, aktuell)
            if NEXT_PREFIX + CONF_ABSCHLAG in cleaned:  # der Betrag je Zahlung wird als Monatsbetrag gespeichert
                cleaned[NEXT_PREFIX + CONF_ABSCHLAG] = round(
                    float(cleaned[NEXT_PREFIX + CONF_ABSCHLAG]) / ZAHLWEISE_MONATE[zahlweise], 6
                )
            return self.async_create_entry(title="", data=cleaned)
        return self.async_show_form(
            step_id="init_streaming",
            data_schema=_next_streaming_schema(
                dict(self.config_entry.options),
                ende=self.config_entry.data.get(CONF_ENDE),
                zahlweise=aktuell,
                aus_optionen=True,
            ),
        )

    async def async_step_jahresablesung(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Einspeisung: die Jahresablesung des Netzbetreibers (Tag und Zaehlerstand) eintragen."""
        coordinator = self.config_entry.runtime_data
        errors: dict[str, str] = {}
        if user_input is not None:
            datum = user_input.get("ablese_datum")
            stand = user_input.get("ablese_stand")
            try:
                tag = date.fromisoformat(str(datum)[:10]) if datum else None
            except ValueError:
                tag = None
            if tag is None:
                errors["ablese_datum"] = "invalid_date"
            else:
                zahl = float(stand) if stand not in (None, "") else None
                # nach einer Rueckfrage (Sensor weicht ab) genuegt es, dieselben Werte noch einmal abzuschicken
                code = await coordinator.async_jahresablesung_setzen(
                    tag, zahl, bestaetigt=getattr(self, "_ablese_rueckfrage", None) == (tag, zahl)
                )
                if isinstance(code, dict):
                    self._ablese_rueckfrage = (tag, zahl)
                    errors["ablese_stand"] = "stand_abweichung"
                elif code:
                    errors["ablese_stand" if code == "invalid_stand" else "ablese_datum"] = code
                else:
                    await coordinator.async_refresh()
                    return self.async_create_entry(title="", data=dict(self.config_entry.options))
        vorschlag = (coordinator.data or {}).get("einspeisung_zaehlerstand")
        return self.async_show_form(
            step_id="jahresablesung",
            data_schema=vol.Schema(
                {
                    vol.Required("ablese_datum", default=dt_util.now().date().isoformat()): selector.DateSelector(),
                    vol.Required(
                        "ablese_stand",
                        **({"default": vorschlag} if vorschlag is not None else {}),
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=0, step="any", mode=selector.NumberSelectorMode.BOX, unit_of_measurement="kWh"
                        )
                    ),
                }
            ),
            errors=errors,
        )

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if self.config_entry.data.get(CONF_SPARTE) == SPARTE_FEED_IN:
            return await self.async_step_jahresablesung(user_input)  # kein Folgevertrag: der Vertrag laeuft durch
        gas = self.config_entry.data.get(CONF_SPARTE) == GAS_SPARTE
        if self.config_entry.data.get(CONF_SPARTE) == SPARTE_STREAMING:
            return await self._async_step_streaming(user_input)
        errors: dict[str, str] = {}
        if user_input is not None:
            if gas:
                errors = _validiere_dezimal_felder(
                    user_input,
                    keys=(NEXT_PREFIX + CONF_BRENNWERT, NEXT_PREFIX + CONF_ZUSTANDSZAHL),
                )
            if not errors:
                if not user_input.get(NEXT_PREFIX + CONF_BEGINN):
                    return self.async_create_entry(title="", data={})
                cleaned = {
                    key: val for key, val in user_input.items() if val not in (None, "")
                }
                # der Haken "ohne Abschlag" wird nur gespeichert, wenn er sich aendert; sonst
                # behaelt der Wechsel den Wert des laufenden Vertrags (bestehende Vertraege
                # bekommen so keine neue Option)
                if cleaned.get(NEXT_PREFIX + CONF_OHNE_ABSCHLAG) is not None and bool(
                    cleaned[NEXT_PREFIX + CONF_OHNE_ABSCHLAG]
                ) == bool(self.config_entry.data.get(CONF_OHNE_ABSCHLAG)):
                    cleaned.pop(NEXT_PREFIX + CONF_OHNE_ABSCHLAG)
                # der Haken "Saldo uebernehmen" wird nur gespeichert, wenn er gesetzt ist
                if not cleaned.get(NEXT_PREFIX + CONF_SALDO_UEBERNEHMEN):
                    cleaned.pop(NEXT_PREFIX + CONF_SALDO_UEBERNEHMEN, None)
                return self.async_create_entry(title="", data=cleaned)
        energie = self.config_entry.data.get(CONF_SPARTE) in ENERGIE_SPARTEN
        ht_nt = self.config_entry.data.get(CONF_SPARTE) == SPARTE_ELECTRICITY_HT_NT
        return self.async_show_form(
            step_id="init",
            data_schema=_next_schema(
                user_input or dict(self.config_entry.options), energie=energie, gas=gas, ht_nt=ht_nt,
                ohne_abschlag=bool(self.config_entry.data.get(CONF_OHNE_ABSCHLAG)),
                kfz=self.config_entry.data.get(CONF_SPARTE) == SPARTE_INSURANCE
                and self.config_entry.data.get(CONF_VERSICHERUNGSART) == VERSICHERUNGSART_KFZ,
            ),
            errors=errors,
        )
