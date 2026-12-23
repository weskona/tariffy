"""Sensoren der Tariffy-Integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING, Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_ABSCHLAG,
    CONF_ANBIETER,
    CONF_ARBEITSPREIS,
    CONF_ARBEITSPREIS_ABWASSER,
    CONF_ARBEITSPREIS_NT,
    CONF_ARBEITSPREIS_SENSOR,
    CONF_BEGINN,
    CONF_BONUS,
    CONF_BRENNWERT,
    CONF_EINSPEISEVERGUETUNG,
    CONF_ENDE,
    CONF_GRUNDPREIS,
    CONF_ICON,
    CONF_JAHRESVERBRAUCH,
    CONF_KM_PRO_JAHR,
    CONF_KM_START,
    CONF_OEKOSTROM,
    CONF_OHNE_ABSCHLAG,
    CONF_PREISGARANTIE,
    CONF_SPARTE,
    CONF_TARIF,
    CONF_VERBRAUCH_SENSOR,
    CONF_VERSICHERUNGSART,
    CONF_ZUSTANDSZAHL,
    DOMAIN,
    ENERGIE_SPARTEN,
    GAS_SPARTE,
    NEXT_PREFIX,
    SPARTE_ELECTRICITY_HT_NT,
    SPARTE_FEED_IN,
    SPARTE_INSURANCE,
    SPARTE_LEASING,
    SPARTE_LOAN,
    VERBRAUCH_KWH_EINHEIT,
    VERSICHERUNGSARTEN,
    WASSER_SPARTE,
)
from .coordinator import TariffyCoordinator

if TYPE_CHECKING:
    from . import TariffyConfigEntry


_CURRENCY_ICON: dict[str, str] = {
    "EUR": "mdi:currency-eur",
    "USD": "mdi:currency-usd",
    "GBP": "mdi:currency-gbp",
    "JPY": "mdi:currency-jpy",
    "CNY": "mdi:currency-cny",
    "KRW": "mdi:currency-krw",
    "INR": "mdi:currency-inr",
    "RUB": "mdi:currency-rub",
    "BRL": "mdi:currency-brl",
    "TRY": "mdi:currency-try",
    "ILS": "mdi:currency-ils",
    "MYR": "mdi:currency-myr",
    "NGN": "mdi:currency-ngn",
    "PHP": "mdi:currency-php",
    "THB": "mdi:currency-thb",
    "TWD": "mdi:currency-twd",
    "VND": "mdi:currency-vnd",
}

# Sensoren fruherer Versionen, die Vertragskennungen trugen (Review von HACS): Schluessel der unique_id
ENTFERNTE_SENSOREN = ("kundennummer", "kennzeichen", "zaehlernummer", "zaehlernummer_nt")


def _fmt_date(d: date | None) -> str | None:
    return d.strftime("%d.%m.%Y") if d else None


def _next_attrs(nxt: dict[str, Any]) -> dict[str, Any]:
    if not nxt:
        return {}
    return {
        "anbieter": nxt.get(NEXT_PREFIX + CONF_ANBIETER),
        "tarif": nxt.get(NEXT_PREFIX + CONF_TARIF),
        "arbeitspreis": nxt.get(NEXT_PREFIX + CONF_ARBEITSPREIS),
        "grundpreis": nxt.get(NEXT_PREFIX + CONF_GRUNDPREIS),
        "abschlag": nxt.get(NEXT_PREFIX + CONF_ABSCHLAG),
        "jahresverbrauch": nxt.get(NEXT_PREFIX + CONF_JAHRESVERBRAUCH),
        "ende": nxt.get(NEXT_PREFIX + CONF_ENDE),
    }


def _arbeitspreis_attrs(d: dict[str, Any]) -> dict[str, Any]:
    return {
        "anbieter": d.get(CONF_ANBIETER),
        "tarif": d.get(CONF_TARIF),
        "sparte": d.get(CONF_SPARTE),
        "jahresverbrauch": d.get(CONF_JAHRESVERBRAUCH),
        "oekostrom": d.get(CONF_OEKOSTROM),
        "bonus": d.get(CONF_BONUS),
        "preisgarantie_bis": (
            d.get(CONF_PREISGARANTIE).isoformat()
            if d.get(CONF_PREISGARANTIE)
            else None
        ),
        "dynamischer_tarif": bool(d.get(CONF_ARBEITSPREIS_SENSOR)),
        "arbeitspreis_aktuell": d.get("arbeitspreis_aktuell"),
        "arbeitspreis_mittelwert": d.get("arbeitspreis_mittelwert"),
        "arbeitspreis_gewichtet": d.get("arbeitspreis_gewichtet"),
        "arbeitspreis_abrechnung": d.get("arbeitspreis_abrechnung"),
    }


def _arbeitspreis_icon(d: dict[str, Any]) -> str:
    """Eigenes Icon fuer dynamische (Boersen-/Spot-)Tarife, damit sie sich
    auf einen Blick vom festen Arbeitspreis unterscheiden."""
    return "mdi:chart-line" if d.get(CONF_ARBEITSPREIS_SENSOR) else "mdi:lightning-bolt"



@dataclass(frozen=True, kw_only=True)
class VertragSensorDescription(SensorEntityDescription):
    value_fn: Callable[[dict[str, Any]], Any]
    attr_fn: Callable[[dict[str, Any]], dict[str, Any]] | None = None
    icon_fn: Callable[[dict[str, Any]], str] | None = None
    energie_only: bool = False
    gas_only: bool = False
    wasser_only: bool = False
    strom_only: bool = False
    tag_nacht_only: bool = False
    tiered_only: bool = False
    ht_nt_only: bool = False
    versicherung_only: bool = False
    aussen_only: bool = False
    loan_only: bool = False
    zinsbindung_only: bool = False  # Kredit mit eingetragenem Ende der Zinsbindung (Issue 214)
    gutschrift_only: bool = False  # Strom mit Gutschrift je kWh aus einem Sensor (Issue 215)
    leasing_only: bool = False
    feed_in_only: bool = False  # Einspeisung (Issue 200)
    leasing_too: bool = False  # Fahrzeugsensor der Versicherung, den auch ein Leasingvertrag bekommt
    currency_icon: bool = False
    # Strom ohne Abschlag (monatliche Abrechnung nach Verbrauch): die Abschlag-Sensoren
    # entfallen, dafuer gibt es die Kosten des laufenden Monats
    mit_abschlag_only: bool = False
    ohne_abschlag_only: bool = False


def _guthaben_icon_fn(key: str) -> Callable[[dict[str, Any]], str]:
    """Icon-Funktion fuer Guthaben/Nachzahlung-Sensoren (Daumen hoch/runter)."""
    def _icon(d: dict[str, Any]) -> str:
        wert = d.get(key)
        if wert is None:
            return "mdi:calculator-variant"
        return "mdi:thumb-up" if wert >= 0 else "mdi:thumb-down"
    return _icon


def _abschlag_anpassung_icon(d: dict[str, Any]) -> str:
    """Daumen runter, wenn eine Erhoehung empfohlen wird (droht Nachzahlung),
    Daumen hoch, wenn der aktuelle Abschlag ausreicht oder zu hoch ist."""
    empfehlung = d.get("abschlag_anpassung_empfohlen")
    aktuell = d.get(CONF_ABSCHLAG)
    if empfehlung is None or aktuell is None:
        return "mdi:cash-sync"
    return "mdi:thumb-down" if empfehlung > aktuell else "mdi:thumb-up"


# Sensoren, die auch eine Einspeisung bekommt (alle anderen Sensoren der anderen Sparten gibt es dort nicht)
FEED_IN_ALLGEMEIN = frozenset({"restlaufzeit", CONF_BEGINN, CONF_ENDE, CONF_ANBIETER, CONF_TARIF, "kuendigung_erinnerung"})

SENSOREN: tuple[VertragSensorDescription, ...] = (
    VertragSensorDescription(
        key=CONF_ARBEITSPREIS,
        translation_key="arbeitspreis",
        state_class=SensorStateClass.MEASUREMENT,
        energie_only=True,
        value_fn=lambda d: d.get(CONF_ARBEITSPREIS),
        attr_fn=_arbeitspreis_attrs,
        icon_fn=_arbeitspreis_icon,
    ),
    VertragSensorDescription(
        key=CONF_GRUNDPREIS,
        translation_key="grundpreis",
        icon="mdi:calendar-month",
        state_class=SensorStateClass.MEASUREMENT,
        energie_only=True,
        value_fn=lambda d: d.get(CONF_GRUNDPREIS),
    ),
    VertragSensorDescription(
        key=CONF_ABSCHLAG,
        translation_key="abschlag",
        state_class=SensorStateClass.MEASUREMENT,
        currency_icon=True,
        mit_abschlag_only=True,
        value_fn=lambda d: d.get(CONF_ABSCHLAG),
    ),
    VertragSensorDescription(
        key="jahreskosten",
        translation_key="jahreskosten",
        mit_abschlag_only=True,
        icon="mdi:cash-multiple",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("jahreskosten"),
    ),
    VertragSensorDescription(
        key="verbrauch_kwh",
        translation_key="verbrauch_kwh",
        icon="mdi:fire",
        native_unit_of_measurement=VERBRAUCH_KWH_EINHEIT,
        state_class=SensorStateClass.MEASUREMENT,
        gas_only=True,
        value_fn=lambda d: d.get("verbrauch_kwh"),
        attr_fn=lambda d: {
            "jahresverbrauch_m3": d.get(CONF_JAHRESVERBRAUCH),
            "brennwert": d.get(CONF_BRENNWERT),
            "zustandszahl": d.get(CONF_ZUSTANDSZAHL),
        },
    ),
    VertragSensorDescription(
        key="restlaufzeit",
        translation_key="restlaufzeit",
        icon="mdi:calendar-clock",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.DAYS,
        value_fn=lambda d: d.get("restlaufzeit"),
    ),
    VertragSensorDescription(
        key=CONF_BEGINN,
        translation_key="beginn",
        icon="mdi:calendar-start",
        value_fn=lambda d: _fmt_date(d.get(CONF_BEGINN)),
    ),
    VertragSensorDescription(
        key=CONF_ENDE,
        translation_key="ende",
        icon="mdi:calendar-end",
        value_fn=lambda d: _fmt_date(d.get(CONF_ENDE)),
    ),
    VertragSensorDescription(
        key=CONF_ANBIETER,
        translation_key="anbieter",
        icon="mdi:domain",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.get(CONF_ANBIETER),
    ),
    VertragSensorDescription(
        key=CONF_VERSICHERUNGSART,
        translation_key="versicherungsart",
        icon="mdi:shield-check",
        device_class=SensorDeviceClass.ENUM,
        options=VERSICHERUNGSARTEN,
        versicherung_only=True,
        value_fn=lambda d: d.get(CONF_VERSICHERUNGSART) or None,
    ),
    VertragSensorDescription(
        key=CONF_KM_START,
        translation_key="km_start",
        icon="mdi:counter",
        native_unit_of_measurement="km",
        versicherung_only=True,
        leasing_too=True,
        value_fn=lambda d: d.get(CONF_KM_START),
    ),
    VertragSensorDescription(
        key=CONF_KM_PRO_JAHR,
        translation_key="km_pro_jahr",
        icon="mdi:road-variant",
        native_unit_of_measurement="km",
        versicherung_only=True,
        leasing_too=True,
        value_fn=lambda d: d.get(CONF_KM_PRO_JAHR),
    ),
    VertragSensorDescription(
        key=CONF_TARIF,
        translation_key="tarif",
        icon="mdi:tag-text",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.get(CONF_TARIF),
    ),
    VertragSensorDescription(
        key="naechster_wechsel",
        translation_key="naechster_wechsel",
        icon="mdi:calendar-arrow-right",
        value_fn=lambda d: _fmt_date(d.get("wechsel")),
        attr_fn=lambda d: _next_attrs(d.get("next") or {}),
    ),
    VertragSensorDescription(
        key="kuendigung_erinnerung",
        translation_key="kuendigung_erinnerung",
        icon="mdi:bell-alert",
        value_fn=lambda d: _fmt_date(d.get("erinnerung_datum")),
        attr_fn=lambda d: {
            "aktiv": d.get("erinnerung_aktiv"),
            "bestaetigt": d.get("erinnerung_bestaetigt"),
            "monate_vorher": d.get("erinnerung_monate"),
            "kuendigungsfrist_monate": d.get("kuendigungsfrist"),
            "kuendigungsfrist_tage": d.get("kuendigungsfrist_tage"),
            "uhrzeit": d.get("erinnerung_uhrzeit"),
            "kuendigung_bis": _fmt_date(d.get("kuendigung_bis")),
        },
    ),
    VertragSensorDescription(
        key="arbeitspreis_abwasser",
        translation_key="arbeitspreis_abwasser",
        icon="mdi:water-minus",
        state_class=SensorStateClass.MEASUREMENT,
        wasser_only=True,
        value_fn=lambda d: d.get(CONF_ARBEITSPREIS_ABWASSER),
        attr_fn=lambda d: {
            "typ": d.get("abwasser_typ"),
            "pauschal_monat": d.get("abwasser_pauschal_monat"),
        },
    ),
    VertragSensorDescription(
        key="arbeitspreis_gesamt_wasser",
        translation_key="arbeitspreis_gesamt_wasser",
        icon="mdi:water-plus",
        state_class=SensorStateClass.MEASUREMENT,
        wasser_only=True,
        value_fn=lambda d: d.get("arbeitspreis_gesamt_wasser"),
    ),
    VertragSensorDescription(
        key="garten_verbrauch",
        translation_key="garten_verbrauch",
        icon="mdi:sprinkler",
        state_class=SensorStateClass.TOTAL_INCREASING,
        wasser_only=True,
        aussen_only=True,
        value_fn=lambda d: d.get("garten_verbrauch"),
    ),
    VertragSensorDescription(
        key="garten_kosten",
        translation_key="garten_kosten",
        icon="mdi:cash-multiple",
        wasser_only=True,
        aussen_only=True,
        value_fn=lambda d: d.get("garten_kosten"),
    ),
    VertragSensorDescription(
        key="abwasserpflichtiger_verbrauch",
        translation_key="abwasserpflichtiger_verbrauch",
        icon="mdi:water-minus",
        state_class=SensorStateClass.TOTAL_INCREASING,
        wasser_only=True,
        aussen_only=True,
        value_fn=lambda d: d.get("abwasserpflichtiger_verbrauch"),
    ),
    VertragSensorDescription(
        key="abwasser_kosten",
        translation_key="abwasser_kosten",
        icon="mdi:cash-multiple",
        wasser_only=True,
        aussen_only=True,
        value_fn=lambda d: d.get("abwasser_kosten"),
    ),
    VertragSensorDescription(
        key="kredit_restschuld",
        translation_key="kredit_restschuld",
        icon="mdi:bank",
        loan_only=True,
        value_fn=lambda d: d.get("kredit_restschuld"),
        attr_fn=lambda d: {
            "tilgung_prozent": d.get("kredit_tilgung_prozent"),
            "rate": d.get("kredit_rate"),
            "naechste_zahlung": _fmt_date(d.get("kredit_naechste_zahlung")),
            "zins_anteil": d.get("kredit_zins_anteil"),
            "tilgung_anteil": d.get("kredit_tilgung_anteil"),
        },
    ),
    VertragSensorDescription(
        key="kredit_gezahlt",
        translation_key="kredit_gezahlt",
        icon="mdi:cash-check",
        loan_only=True,
        value_fn=lambda d: d.get("kredit_gezahlt"),
        attr_fn=lambda d: {
            "zinsen": d.get("kredit_zinsen_bisher"),
            "tilgung": d.get("kredit_tilgung_bisher"),
            "zahlungen": d.get("kredit_zahlungen_geleistet"),
        },
    ),
    VertragSensorDescription(
        key="kredit_restsumme",
        translation_key="kredit_restsumme",
        icon="mdi:cash-clock",
        loan_only=True,
        value_fn=lambda d: d.get("kredit_restsumme"),
        attr_fn=lambda d: {"zahlungen_offen": (d.get("kredit_zahlungen_gesamt") or 0) - (d.get("kredit_zahlungen_geleistet") or 0)},
    ),
    VertragSensorDescription(
        key="kredit_zinsen_bisher",
        translation_key="kredit_zinsen_bisher",
        icon="mdi:percent",
        loan_only=True,
        value_fn=lambda d: d.get("kredit_zinsen_bisher"),
        attr_fn=lambda d: {"zinsen_gesamt": d.get("kredit_zinsen_gesamt")},
    ),
    VertragSensorDescription(
        key="kredit_getilgt",
        translation_key="kredit_getilgt",
        icon="mdi:cash-minus",
        loan_only=True,
        value_fn=lambda d: d.get("kredit_tilgung_bisher"),
        attr_fn=lambda d: {"sondertilgungen": d.get("kredit_sondertilgung_summe")},
    ),
    VertragSensorDescription(
        key="kredit_fortschritt",
        translation_key="kredit_fortschritt",
        icon="mdi:progress-check",
        loan_only=True,
        value_fn=lambda d: d.get("kredit_tilgung_prozent"),
    ),
    VertragSensorDescription(
        key="kredit_tilgungsende",
        translation_key="kredit_tilgungsende",
        icon="mdi:calendar-check",
        loan_only=True,
        value_fn=lambda d: _fmt_date(d.get("kredit_tilgungsende")),
        attr_fn=lambda d: {
            "ohne_sondertilgung": _fmt_date(d.get("kredit_tilgungsende_ohne_sonder")),
            "monate_frueher": d.get("kredit_tilgungsende_frueher_monate"),
            "prognose_mit_geplanter_sondertilgung": _fmt_date(d.get("kredit_tilgungsende_prognose")),
        },
    ),
    VertragSensorDescription(
        key="kredit_restschuld_zinsbindung",
        translation_key="kredit_restschuld_zinsbindung",
        icon="mdi:calendar-clock",
        loan_only=True,
        zinsbindung_only=True,
        value_fn=lambda d: d.get("kredit_restschuld_zinsbindung"),
        attr_fn=lambda d: {"zinsbindung_ende": _fmt_date(d.get("kredit_zinsbindung_ende"))},
    ),
    VertragSensorDescription(
        key="gutschrift_bisher",
        translation_key="gutschrift_bisher",
        icon="mdi:cash-plus",
        gutschrift_only=True,
        value_fn=lambda d: d.get("gutschrift_bisher"),
        attr_fn=lambda d: {
            "satz": d.get("gutschrift_satz"),
            "prognose_vertragsende": d.get("gutschrift_prognose"),
            "menge_gekappt": d.get("gutschrift_gekappt"),
        },
    ),
    VertragSensorDescription(
        key="gutschrift_menge",
        translation_key="gutschrift_menge",
        icon="mdi:ev-station",
        gutschrift_only=True,
        value_fn=lambda d: d.get("gutschrift_menge"),
        attr_fn=lambda d: {"prognose_vertragsende": d.get("gutschrift_menge_prognose")},
    ),
    VertragSensorDescription(
        key="leasing_km_gefahren",
        translation_key="leasing_km_gefahren",
        icon="mdi:car-speed-limiter",
        native_unit_of_measurement="km",
        leasing_only=True,
        value_fn=lambda d: d.get("leasing_km_gefahren"),
        attr_fn=lambda d: {
            "km_stand": d.get("leasing_km_stand"),
            "km_erlaubt": d.get("leasing_km_erlaubt"),
            "km_soll": d.get("leasing_km_soll"),
            "abweichung_soll": d.get("leasing_km_abweichung"),
            "km_rest": d.get("leasing_km_rest"),
            "km_rest_je_tag": d.get("leasing_km_rest_je_tag"),
            "km_je_tag": d.get("leasing_km_je_tag"),
            "prozent_der_erlaubten": d.get("leasing_km_prozent"),
        },
    ),
    VertragSensorDescription(
        key="leasing_km_hochgerechnet",
        translation_key="leasing_km_hochgerechnet",
        icon="mdi:chart-line",
        native_unit_of_measurement="km",
        leasing_only=True,
        value_fn=lambda d: d.get("leasing_km_hochgerechnet"),
        attr_fn=lambda d: {
            "abweichung_ende": d.get("leasing_km_abweichung_ende"),
            "mehr_km": d.get("leasing_mehr_km"),
            "minder_km": d.get("leasing_minder_km"),
        },
    ),
    VertragSensorDescription(
        key="leasing_km_kosten",
        translation_key="leasing_km_kosten",
        icon="mdi:cash-plus",
        leasing_only=True,
        value_fn=lambda d: d.get("leasing_km_kosten"),
        attr_fn=lambda d: {
            "nachzahlung": d.get("leasing_nachzahlung"),
            "gutschrift": d.get("leasing_gutschrift"),
            "mehr_km": d.get("leasing_mehr_km"),
            "minder_km": d.get("leasing_minder_km"),
        },
    ),
    VertragSensorDescription(
        key="einspeiseverguetung",
        translation_key="einspeiseverguetung",
        icon="mdi:transmission-tower-export",
        state_class=SensorStateClass.MEASUREMENT,
        strom_only=True,
        value_fn=lambda d: d.get(CONF_EINSPEISEVERGUETUNG),
    ),
    VertragSensorDescription(
        key="arbeitspreis_nacht",
        translation_key="arbeitspreis_nacht",
        icon="mdi:weather-night",
        state_class=SensorStateClass.MEASUREMENT,
        energie_only=True,
        tag_nacht_only=True,
        value_fn=lambda d: d.get("arbeitspreis_nacht"),
        attr_fn=lambda d: {
            "verbrauch_tag": d.get("jahresverbrauch_tag"),
            "verbrauch_nacht": d.get("jahresverbrauch_nacht"),
            "tou_jahreskosten": d.get("tou_jahreskosten"),
        },
    ),
    VertragSensorDescription(
        key=CONF_ARBEITSPREIS_NT,
        translation_key="arbeitspreis_nt",
        icon="mdi:weather-night",
        state_class=SensorStateClass.MEASUREMENT,
        ht_nt_only=True,
        value_fn=lambda d: d.get(CONF_ARBEITSPREIS_NT),
        attr_fn=lambda d: {
            "verbrauch_ht": d.get("jahresverbrauch_ht"),
            "verbrauch_nt": d.get("jahresverbrauch_nt"),
            "ht_nt_jahreskosten": d.get("ht_nt_jahreskosten"),
        },
    ),
    VertragSensorDescription(
        key="effektiver_arbeitspreis",
        translation_key="effektiver_arbeitspreis",
        icon="mdi:stairs-up",
        state_class=SensorStateClass.MEASUREMENT,
        energie_only=True,
        tiered_only=True,
        value_fn=lambda d: d.get("effektiver_arbeitspreis"),
        attr_fn=lambda d: {
            "tier_limits": d.get("tier_limits"),
            "tier_prices": d.get("tier_prices"),
            "tiered_jahreskosten": d.get("tiered_jahreskosten"),
            "aktiv": d.get("ist_tiered"),
        },
    ),
    VertragSensorDescription(
        key="verbrauch_bisher",
        translation_key="verbrauch_bisher",
        icon="mdi:counter",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("verbrauch_bisher"),
        attr_fn=lambda d: {
            "verbrauch_hochgerechnet": d.get("verbrauch_hochgerechnet"),
            "verbrauch_bisher_ht": d.get("verbrauch_bisher_ht"),
            "verbrauch_bisher_nt": d.get("verbrauch_bisher_nt"),
        },
    ),
    VertragSensorDescription(
        key="verbrauch_ht_bisher",
        translation_key="verbrauch_ht_bisher",
        icon="mdi:counter",
        native_unit_of_measurement=VERBRAUCH_KWH_EINHEIT,
        state_class=SensorStateClass.MEASUREMENT,
        ht_nt_only=True,
        value_fn=lambda d: d.get("verbrauch_bisher_ht"),
    ),
    VertragSensorDescription(
        key="verbrauch_nt_bisher",
        translation_key="verbrauch_nt_bisher",
        icon="mdi:weather-night",
        native_unit_of_measurement=VERBRAUCH_KWH_EINHEIT,
        state_class=SensorStateClass.MEASUREMENT,
        ht_nt_only=True,
        value_fn=lambda d: d.get("verbrauch_bisher_nt"),
    ),
    VertragSensorDescription(
        key="verbrauch_hochgerechnet",
        translation_key="verbrauch_hochgerechnet",
        icon="mdi:chart-bell-curve",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("verbrauch_hochgerechnet"),
    ),
    VertragSensorDescription(
        key="prognose_real",
        translation_key="prognose_real",
        mit_abschlag_only=True,
        icon="mdi:calculator-variant",
        icon_fn=_guthaben_icon_fn("prognose_real"),
        value_fn=lambda d: d.get("prognose_real"),
        attr_fn=lambda d: {
            "tendenz": None if d.get("prognose_real") is None else (
                "Guthaben" if d.get("prognose_real", 0) >= 0 else "Nachzahlung"
            ),
            "verbrauch_hochgerechnet": d.get("verbrauch_hochgerechnet"),
            "abschlag_warnung_aktiv": d.get("abschlag_warnung_aktiv"),
            # Prognose aus der Historie (optional): die Attribute erscheinen nur, wenn die Methode gewaehlt ist
            **(
                {
                    "prognose_methode_verwendet": d.get("prognose_methode_verwendet"),
                    "prognose_linear": d.get("prognose_linear"),
                    "prognose_historie": d.get("prognose_historie"),
                    "prognose_profil": d.get("prognose_profil"),
                }
                if d.get("prognose_methode") not in (None, "linear")
                else {}
            ),
            **(
                {
                    "prognose_monate": d.get("prognose_monate"),
                    "prognose_verteilung": d.get("prognose_verteilung"),
                    "prognose_preiswechsel": d.get("prognose_preiswechsel"),
                }
                if d.get("prognose_monate")
                else {}
            ),
            # PV-Autarkie (optional): nur wenn sie die Prognose bestimmt, bleiben die Attribute sonst wie bisher
            **(
                {
                    "autarkie_variante": d.get("autarkie_variante"),
                    "autarkie_monatswerte": d.get("autarkie_monatswerte"),
                    "autarkie_bisher": d.get("autarkie_bisher"),
                    "autarkie_bisher_nt": d.get("autarkie_bisher_nt"),
                    "autarkie_naeherung": d.get("autarkie_naeherung"),
                    "prognose_ohne_autarkie": d.get("prognose_ohne_autarkie"),
                    # Gesamtverbrauch des Hauses und was die PV deckt (nur mit einem Gesamtverbrauchs-Sensor)
                    **(
                        {
                            "verbrauch_gesamt_bisher": d.get("verbrauch_gesamt_bisher"),
                            "verbrauch_gesamt_hochgerechnet": d.get("verbrauch_gesamt_hochgerechnet"),
                            "verbrauch_pv_gedeckt_bisher": d.get("verbrauch_pv_gedeckt_bisher"),
                            "verbrauch_pv_gedeckt_hochgerechnet": d.get("verbrauch_pv_gedeckt_hochgerechnet"),
                        }
                        if d.get("verbrauch_gesamt_bisher") is not None
                        else {}
                    ),
                }
                if d.get("autarkie_aktiv")
                else {}
            ),
        },
    ),
    VertragSensorDescription(
        key="kosten_bisher",
        translation_key="kosten_bisher",
        currency_icon=True,
        state_class=SensorStateClass.MEASUREMENT,
        energie_only=True,
        value_fn=lambda d: d.get("kosten_bisher"),
        attr_fn=lambda d: {
            "verbrauch_bisher": d.get("verbrauch_bisher"),
            "kosten_ht_bisher": d.get("kosten_ht_bisher"),
            "kosten_nt_bisher": d.get("kosten_nt_bisher"),
        },
    ),
    VertragSensorDescription(
        key="kosten_monat",
        translation_key="kosten_monat",
        icon="mdi:calendar-month-outline",
        state_class=SensorStateClass.MEASUREMENT,
        ohne_abschlag_only=True,
        value_fn=lambda d: d.get("kosten_monat"),
        attr_fn=lambda d: dict(d.get("monat_details") or {}),
    ),
    VertragSensorDescription(
        key="prognose_monat",
        translation_key="prognose_monat",
        icon="mdi:calendar-clock",
        state_class=SensorStateClass.MEASUREMENT,
        ohne_abschlag_only=True,
        value_fn=lambda d: d.get("prognose_monat"),
        attr_fn=lambda d: dict(d.get("monat_details") or {}),
    ),
    VertragSensorDescription(
        key="kosten_ht_bisher",
        translation_key="kosten_ht_bisher",
        currency_icon=True,
        state_class=SensorStateClass.MEASUREMENT,
        ht_nt_only=True,
        value_fn=lambda d: d.get("kosten_ht_bisher"),
        attr_fn=lambda d: {
            "verbrauch_bisher_ht": d.get("verbrauch_bisher_ht"),
        },
    ),
    VertragSensorDescription(
        key="kosten_nt_bisher",
        translation_key="kosten_nt_bisher",
        icon="mdi:weather-night",
        currency_icon=True,
        state_class=SensorStateClass.MEASUREMENT,
        ht_nt_only=True,
        value_fn=lambda d: d.get("kosten_nt_bisher"),
        attr_fn=lambda d: {
            "verbrauch_bisher_nt": d.get("verbrauch_bisher_nt"),
        },
    ),
    VertragSensorDescription(
        key="guthaben_bisher",
        translation_key="guthaben_bisher",
        mit_abschlag_only=True,
        icon="mdi:calculator-variant",
        icon_fn=_guthaben_icon_fn("guthaben_bisher"),
        state_class=SensorStateClass.MEASUREMENT,
        energie_only=True,
        value_fn=lambda d: d.get("guthaben_bisher"),
        attr_fn=lambda d: {
            "tendenz": None if d.get("guthaben_bisher") is None else (
                "Guthaben" if d.get("guthaben_bisher", 0) >= 0 else "Nachzahlung"
            ),
            "kosten_bisher": d.get("kosten_bisher"),
        },
    ),
    VertragSensorDescription(
        key="verbrauch_letzte_laufzeit",
        translation_key="verbrauch_letzte_laufzeit",
        icon="mdi:history",
        state_class=SensorStateClass.MEASUREMENT,
        energie_only=True,
        value_fn=lambda d: d.get("verbrauch_letzte_laufzeit"),
    ),
    VertragSensorDescription(
        key="empfohlener_abschlag",
        translation_key="empfohlener_abschlag",
        mit_abschlag_only=True,
        icon="mdi:cash-check",
        state_class=SensorStateClass.MEASUREMENT,
        energie_only=True,
        value_fn=lambda d: d.get("empfohlener_abschlag"),
        attr_fn=lambda d: {
            "verbrauch_letzte_laufzeit": d.get("verbrauch_letzte_laufzeit"),
            "verbrauch_letzte_laufzeit_monate": d.get("verbrauch_letzte_laufzeit_monate"),
            "aktueller_abschlag": d.get("abschlag"),
            "differenz": (
                round(d["empfohlener_abschlag"] - d["abschlag"], 2)
                if d.get("empfohlener_abschlag") is not None and d.get("abschlag") is not None
                else None
            ),
        },
    ),
    VertragSensorDescription(
        key="abschlag_anpassung_empfohlen",
        translation_key="abschlag_anpassung_empfohlen",
        mit_abschlag_only=True,
        icon="mdi:cash-sync",
        icon_fn=_abschlag_anpassung_icon,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("abschlag_anpassung_empfohlen"),
        attr_fn=lambda d: {
            "aktueller_abschlag": d.get(CONF_ABSCHLAG),
            "differenz": (
                round(d["abschlag_anpassung_empfohlen"] - d[CONF_ABSCHLAG], 2)
                if d.get("abschlag_anpassung_empfohlen") is not None and d.get(CONF_ABSCHLAG) is not None
                else None
            ),
            # unter 2 Restmonaten ist der Wert ein einzelner Monatsbetrag fuer die ganze Restnachzahlung: dann passt
            # eher der Abschlag fuer eine ganze Laufzeit
            "kurz_vor_ende": d.get("abschlag_kurz_vor_ende"),
            "abschlag_naechste_laufzeit": d.get("abschlag_naechste_laufzeit"),
        },
    ),
    # ---- Einspeisung (Sparte feed_in, Issue 200): + heisst, man bekommt Geld, - man muss zahlen ----
    VertragSensorDescription(
        key="einspeisung_bisher",
        translation_key="einspeisung_bisher",
        icon="mdi:transmission-tower-export",
        state_class=SensorStateClass.MEASUREMENT,
        feed_in_only=True,
        value_fn=lambda d: d.get("einspeisung_bisher"),
        attr_fn=lambda d: {
            "abrechnungsjahr_von": d.get("abrechnungsjahr_von"),
            "abrechnungsjahr_bis": d.get("abrechnungsjahr_bis"),
            "hinweis": d.get("verguetung_hinweis") if d.get("verguetung_hinweis") == "implausible_meter" else None,
        },
    ),
    VertragSensorDescription(
        key="einspeisung_gesamt",
        translation_key="einspeisung_gesamt",
        icon="mdi:transmission-tower-export",
        state_class=SensorStateClass.MEASUREMENT,  # kein "total": eine Korrektur laut Abrechnung darf den Wert aendern
        feed_in_only=True,
        value_fn=lambda d: d.get("einspeisung_gesamt_kwh"),
        attr_fn=lambda d: {
            "verguetung_gesamt": d.get("verguetung_gesamt"),
            "saldo_gesamt": d.get("saldo_gesamt"),
            "abrechnungsjahre": d.get("jahre_gesamt"),
        },
    ),
    VertragSensorDescription(
        key="einspeisung_hochgerechnet",
        translation_key="einspeisung_hochgerechnet",
        icon="mdi:chart-line",
        state_class=SensorStateClass.MEASUREMENT,
        feed_in_only=True,
        value_fn=lambda d: d.get("einspeisung_hochgerechnet"),
        attr_fn=lambda d: {"methode": d.get("einspeisung_methode")},
    ),
    VertragSensorDescription(
        key="verguetung_satz",
        translation_key="verguetung_satz",
        icon="mdi:cash-plus",
        state_class=SensorStateClass.MEASUREMENT,
        feed_in_only=True,
        value_fn=lambda d: d.get("verguetung_satz"),
        attr_fn=lambda d: {
            "quelle": d.get("verguetung_quelle"),
            "hinweis": d.get("verguetung_hinweis"),
            "zwei_stufen": d.get("verguetung_stufen"),
        },
    ),
    VertragSensorDescription(
        key="verguetung_bisher",
        translation_key="verguetung_bisher",
        currency_icon=True,
        state_class=SensorStateClass.MEASUREMENT,
        feed_in_only=True,
        value_fn=lambda d: d.get("verguetung_bisher"),
        attr_fn=lambda d: {
            "messstellenbetrieb": d.get("messstelle_bisher"),
            "ausgezahlt": d.get("ausgezahlt_bisher"),
        },
    ),
    VertragSensorDescription(
        key="einspeisung_saldo",
        translation_key="einspeisung_saldo",
        icon="mdi:calculator-variant",
        icon_fn=_guthaben_icon_fn("einspeisung_saldo"),
        state_class=SensorStateClass.MEASUREMENT,
        feed_in_only=True,
        value_fn=lambda d: d.get("einspeisung_saldo"),
        attr_fn=lambda d: {
            "tendenz": None if d.get("einspeisung_saldo") is None else (
                "bekommst du" if d.get("einspeisung_saldo", 0) >= 0 else "musst du zahlen"
            ),
            "verguetung_bisher": d.get("verguetung_bisher"),
            "messstellenbetrieb": d.get("messstelle_bisher"),
            "ausgezahlt": d.get("ausgezahlt_bisher"),
        },
    ),
    VertragSensorDescription(
        key="einspeisung_saldo_prognose",
        translation_key="einspeisung_saldo_prognose",
        icon="mdi:calculator-variant",
        icon_fn=_guthaben_icon_fn("einspeisung_saldo_prognose"),
        state_class=SensorStateClass.MEASUREMENT,
        feed_in_only=True,
        value_fn=lambda d: d.get("einspeisung_saldo_prognose"),
        attr_fn=lambda d: {
            "verguetung_prognose": d.get("verguetung_prognose"),
            "messstellenbetrieb_prognose": d.get("messstelle_prognose"),
            "methode": d.get("einspeisung_methode"),
        },
    ),
    VertragSensorDescription(
        key="einspeisung_abschlag_empfohlen",
        translation_key="einspeisung_abschlag_empfohlen",
        icon="mdi:cash-check",
        state_class=SensorStateClass.MEASUREMENT,
        feed_in_only=True,
        mit_abschlag_only=True,
        value_fn=lambda d: d.get("einspeisung_abschlag_empfohlen"),
        attr_fn=lambda d: {"aktueller_abschlag": d.get(CONF_ABSCHLAG)},
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: "TariffyConfigEntry",
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    # Kunden-, Zaehlernummer und Kennzeichen sind keine Sensoren mehr (jeder Benutzer von Home Assistant koennte sie lesen);
    # sie stehen im Panel fuer Administratoren. Die Eintraege frueherer Versionen werden aus der Registry entfernt.
    registry = er.async_get(hass)
    for key in ENTFERNTE_SENSOREN:
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_{key}")
        if entity_id:
            registry.async_remove(entity_id)
    sparte = coordinator.data.get(CONF_SPARTE)
    ist_energie = sparte in ENERGIE_SPARTEN
    ist_gas = sparte == GAS_SPARTE
    ist_wasser = sparte == WASSER_SPARTE
    ist_strom = sparte in ("electricity", "strom", SPARTE_ELECTRICITY_HT_NT)
    ist_ht_nt = sparte == SPARTE_ELECTRICITY_HT_NT
    ist_versicherung = sparte == SPARTE_INSURANCE
    hat_tag_nacht = bool(coordinator.data.get("hat_tag_nacht"))
    hat_tiered = bool(coordinator.data.get("ist_tiered"))
    hat_aussen = bool(coordinator.data.get("aussenzaehler"))
    ist_kredit = sparte == SPARTE_LOAN
    ist_leasing = sparte == SPARTE_LEASING
    ist_feed_in = sparte == SPARTE_FEED_IN
    ohne_abschlag = bool(coordinator.data.get(CONF_OHNE_ABSCHLAG))

    def _passend(desc: VertragSensorDescription) -> bool:
        if desc.feed_in_only and not ist_feed_in:
            return False
        if ist_feed_in and not desc.feed_in_only and desc.key not in FEED_IN_ALLGEMEIN:
            # eine Einspeisung hat ihre eigenen Sensoren und die allgemeinen (Laufzeit, Anbieter, Erinnerung)
            return False
        if desc.energie_only and not ist_energie:
            return False
        if desc.gas_only and not ist_gas:
            return False
        if desc.wasser_only and not ist_wasser:
            return False
        if desc.strom_only and not ist_strom:
            return False
        if desc.tag_nacht_only and not hat_tag_nacht:
            return False
        if desc.tiered_only and not hat_tiered:
            return False
        if desc.ht_nt_only and not ist_ht_nt:
            return False
        if desc.versicherung_only and not (ist_versicherung or (desc.leasing_too and ist_leasing)):
            return False
        if desc.aussen_only and not hat_aussen:
            return False
        if desc.loan_only and not ist_kredit:
            return False
        if desc.zinsbindung_only and not coordinator.data.get("kredit_zinsbindung_ende"):
            return False
        if desc.gutschrift_only and not coordinator.data.get("gutschrift_aktiv"):
            return False
        if desc.leasing_only and not ist_leasing:
            return False
        if desc.mit_abschlag_only and ohne_abschlag:
            return False
        if desc.ohne_abschlag_only and not ohne_abschlag:
            return False
        return True

    async_add_entities(
        VertragSensor(coordinator, entry, desc) for desc in SENSOREN if _passend(desc)
    )


class VertragSensor(CoordinatorEntity[TariffyCoordinator], SensorEntity):
    _attr_has_entity_name = True
    entity_description: VertragSensorDescription

    def __init__(
        self,
        coordinator: TariffyCoordinator,
        entry: "TariffyConfigEntry",
        description: VertragSensorDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        d = coordinator.data or {}
        sparte = d.get(CONF_SPARTE)
        currency = d.get("currency", "EUR")
        wasser_einheit = d.get("wasser_einheit", "m³")
        _sparte_model = {SPARTE_ELECTRICITY_HT_NT: "Electricity (HT/NT)"}.get(
            sparte, (sparte or "").capitalize()
        )
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer=d.get(CONF_ANBIETER) or None,
            model=_sparte_model or None,
        )
        key = description.key
        if key in (CONF_ARBEITSPREIS, "arbeitspreis_abwasser", "arbeitspreis_gesamt_wasser", CONF_EINSPEISEVERGUETUNG, "arbeitspreis_nacht", "effektiver_arbeitspreis", CONF_ARBEITSPREIS_NT):
            if sparte == WASSER_SPARTE:
                self._attr_native_unit_of_measurement = f"{currency}/{wasser_einheit}"
            else:
                self._attr_native_unit_of_measurement = f"{currency}/kWh"
        elif key in (CONF_ABSCHLAG, "grundpreis"):
            self._attr_native_unit_of_measurement = f"{currency}/Monat"
        elif key == "jahreskosten":
            self._attr_native_unit_of_measurement = currency
        elif key in ("prognose_real", "bonus", "kosten_bisher", "kosten_monat", "prognose_monat", "guthaben_bisher", "kosten_ht_bisher", "kosten_nt_bisher", "garten_kosten", "abwasser_kosten", "kredit_restschuld", "kredit_gezahlt", "kredit_restsumme", "kredit_zinsen_bisher", "kredit_getilgt", "kredit_restschuld_zinsbindung", "leasing_km_kosten"):
            self._attr_native_unit_of_measurement = currency
        elif key in ("verbrauch_bisher", "verbrauch_hochgerechnet", "verbrauch_letzte_laufzeit", "garten_verbrauch", "abwasserpflichtiger_verbrauch"):
            if sparte in (GAS_SPARTE, WASSER_SPARTE):
                # verbrauch_bisher/hochgerechnet sind der ROHE Delta-Wert des
                # verbrauch_sensor, in dessen tatsaechlicher Einheit (meist m³
                # bei Gas-/Wasserzaehlern) - NICHT in gas_einheit/wasser_einheit,
                # die nur die Einheit der manuell eingetragenen Jahresverbrauch-
                # Schaetzung beschreiben. Reale Sensor-Einheit hat Vorrang,
                # Config-Feld nur als Fallback falls der Sensor (noch) fehlt.
                fallback = d.get("gas_einheit", "m³") if sparte == GAS_SPARTE else d.get("wasser_einheit", "m³")
                sensor_id = entry.data.get(CONF_VERBRAUCH_SENSOR)
                state = coordinator.hass.states.get(sensor_id) if sensor_id else None
                sensor_unit = state.attributes.get("unit_of_measurement") if state else None
                if str(sensor_unit or "").strip().lower() in ("wh", "mwh"):
                    sensor_unit = VERBRAUCH_KWH_EINHEIT  # the consumption is calculated in kWh
                self._attr_native_unit_of_measurement = sensor_unit or fallback
            else:
                self._attr_native_unit_of_measurement = VERBRAUCH_KWH_EINHEIT
        elif key in ("empfohlener_abschlag", "abschlag_anpassung_empfohlen", "einspeisung_abschlag_empfohlen"):
            self._attr_native_unit_of_measurement = f"{currency}/Monat"
        elif key == "kredit_fortschritt":
            self._attr_native_unit_of_measurement = "%"
        elif key == "gutschrift_bisher":
            self._attr_native_unit_of_measurement = currency
        elif key in ("einspeisung_bisher", "einspeisung_hochgerechnet", "einspeisung_gesamt", "gutschrift_menge"):
            self._attr_native_unit_of_measurement = VERBRAUCH_KWH_EINHEIT
        elif key == "verguetung_satz":
            self._attr_native_unit_of_measurement = f"{currency}/kWh"
        elif key in ("verguetung_bisher", "einspeisung_saldo", "einspeisung_saldo_prognose"):
            self._attr_native_unit_of_measurement = currency

    @property
    def icon(self) -> str | None:
        if self.entity_description.icon_fn is not None:
            return self.entity_description.icon_fn(self.coordinator.data or {})
        eigenes = (self.coordinator.data or {}).get(CONF_ICON)
        if eigenes:  # das eigene Icon des Vertrags; Sensoren mit Statusicon (Guthaben/Nachzahlung) behalten ihres
            return str(eigenes)
        if self.entity_description.currency_icon:
            currency = (self.coordinator.data or {}).get("currency", "EUR")
            return _CURRENCY_ICON.get(currency, "mdi:cash")
        return self.entity_description.icon

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.attr_fn is not None:
            return self.entity_description.attr_fn(self.coordinator.data)
        return None
